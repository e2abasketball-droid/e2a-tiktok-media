#!/usr/bin/env python3
"""E2A LAB — adaptive music mixer (numpy + ffmpeg; reads stems, never overwrites inputs, no API call).

Voice has absolute priority. The music gain is automated in 10 ms frames, in this order:
  1 DUCK      phrase-level voice-activity ducking to a speech-band voice-over-music margin (default 18 dB), slow
              attack / release ramps + slope cap (tools/lab/audio/audio_qc2.py ducking_curve; no compressor on the music)
  2 LIFT      significant pauses (>= --pause-min s, default 0.6) let the music come back up by <= --pause-lift dB
  3 ACCENTS   events JSON ([{"t": 12.4, "kind": "transition|key|accent", "db": 3, "dur": 0.5}]) or --auto-events N
              (the N longest sentence-boundary pauses): a smooth swell; inside speech it is capped at --accent-speech-max dB
              so the margin never drops more than that
  4 TENSION   --tension T0 T1: the music is low-passed (1.2 kHz) and opened back to full band across [T0, T1] with a
              gain ramp of --tension-db (build-up into a reveal)
  G GUARD     voice priority: any speech frame that would sit < --guard-margin dB (default 12) over the gain-applied
              music in the speech band pulls the music down by the deficit (0.3 s hold, 0.4 s release)
  5 ENDING    the music ends on the final phrase: with --bpm (and --beat0, first downbeat in s) it is CUT on the first bar
              line >= last word end + 0.25 s (60 ms fade, no click); otherwise a cosine fade ending --tail s after the last
              word. The program ends there (+ 50 ms), so voice is never cut.
Then voice + music (+ sfx) are summed and mastered to -14 LUFS with a fixed gain and a true-peak limiter only if needed
(TP <= -1 dBTP; audio_qc2.master). Stems are written with the same master gain (they sum to the pre-limiter mix).

  python3 tools/lab/audio/adaptive_mix.py --voice v.wav --music m.mp3 [--sfx s.wav] [--words w.json] \
      [--events ev.json | --auto-events 3] [--tension 10 14] [--bpm 120 --beat0 0.0] --out DIR \
      [--compare-mix delivered_mix.wav] [--compare-music delivered_music.wav] [--music-trim -18]
Writes DIR/01_voice.wav 02_music_adaptive.wav [03_sfx.wav] mix_master.wav mix_master.mp3 curves.json curves.png report.json
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audio_qc2 as AQ  # noqa: E402

SR = AQ.SR
HOP = AQ.HOP


def mono(x):
    return x.mean(axis=1) if x.ndim > 1 else x


def fit(x, n):
    return x[:n] if len(x) >= n else np.r_[x, np.zeros(n - len(x))]


def sentence_gaps(words):
    """(gap_start, gap_end, next_word_start) after words ending a sentence, sorted longest first."""
    out = []
    for a, b in zip(words, words[1:]):
        if a['text'].rstrip('"\'').endswith(('.', '?', '!')) and b['start'] > a['end']:
            out.append((a['end'], b['start']))
    return sorted(out, key=lambda g: g[0] - g[1])


def auto_events(words, n, speech=None):
    if words:
        gaps = sentence_gaps(words)[:n]
        return [{'t': round((a + b) / 2, 2), 'kind': 'transition', 'db': 3.0, 'dur': max(0.2, b - a), 'auto': True}
                for a, b in sorted(gaps)]
    if speech is None:
        return []
    gl = [(a, b) for a, b in AQ.runs(~speech) if a > 0 and b < len(speech)]
    gl = sorted(gl, key=lambda g: g[0] - g[1])[:n]
    return [{'t': round((a + b) / 2 * HOP, 2), 'kind': 'transition', 'db': 3.0, 'dur': (b - a) * HOP, 'auto': True} for a, b in sorted(gl)]


def bump(L, t, db, dur, attack=0.12, release=0.35):
    """Smooth raised-cosine swell (dB per frame)."""
    g = np.zeros(L)
    t0, t1, t2, t3 = t - attack, t, t + dur, t + dur + release
    tt = np.arange(L) * HOP
    up = (tt >= t0) & (tt < t1)
    g[up] = db * 0.5 * (1 - np.cos(np.pi * (tt[up] - t0) / attack))
    g[(tt >= t1) & (tt < t2)] = db
    dn = (tt >= t2) & (tt < t3)
    g[dn] = db * 0.5 * (1 + np.cos(np.pi * (tt[dn] - t2) / release))
    return g


def smooth_lin(x, sec):
    k = max(1, int(sec / HOP))
    return np.convolve(np.pad(x, (k // 2, k - 1 - k // 2), mode='edge'), np.ones(k) / k, mode='valid')


def voice_guard(v, m, g, sm, guard_margin=12.0, hold_s=0.3, release=0.4, attack=0.06):
    """Voice priority: wherever a speech frame would sit < guard_margin dB over the (gain-applied) music in the speech
    band, pull the music down by the deficit (max-hold 0.3 s look-around, 60 ms attack, 0.4 s release). Returns (g, guard_db)."""
    vdb = AQ.band_db(AQ.resample(v, SR, AQ.ASR))
    mdb = AQ.band_db(AQ.resample(m, SR, AQ.ASR))
    L = min(len(g), len(vdb), len(mdb))
    vs = AQ.smooth_db(vdb[:L], 30)
    ms = AQ.smooth_db(mdb[:L], 30) + g[:L]
    deficit = np.where(sm[:L], np.maximum(0.0, guard_margin - (vs - ms)), 0.0)
    k = max(1, int(hold_s / HOP))
    held = np.array([deficit[max(0, i - k):i + k + 1].max() for i in range(L)])
    out = np.empty(L)
    y, ar, aa = 0.0, np.exp(-HOP / release), np.exp(-HOP / attack)
    for i in range(L):
        c = aa if held[i] > y else ar
        y = c * y + (1 - c) * held[i]
        out[i] = y
    out = smooth_lin(out, 0.05)
    gg = g.copy()
    gg[:L] -= out
    return gg, np.r_[-out, np.zeros(len(g) - L)]


def ending_plan(last_word_end, music_len_s, bpm=None, beat0=0.0, tail=1.0, fade=2.0, min_after=0.25, max_after=3.0):
    """Where/how the music ends. Returns dict(mode, end_s, fade_start_s, fade_s)."""
    if bpm:
        bar = 4 * 60.0 / bpm
        k = np.ceil((last_word_end + min_after - beat0) / bar)
        cut = beat0 + k * bar
        if cut - last_word_end <= max_after and cut <= music_len_s:
            return {'mode': 'bar_cut', 'end_s': round(float(cut), 3), 'fade_start_s': round(float(cut) - 0.06, 3), 'fade_s': 0.06,
                    'bar_s': round(bar, 3)}
    end = min(last_word_end + tail, music_len_s)
    fs = max(end - fade, last_word_end - 0.5, 0.0)
    return {'mode': 'fade', 'end_s': round(end, 3), 'fade_start_s': round(fs, 3), 'fade_s': round(end - fs, 3)}


def ending_env(n, plan, sr=SR):
    t = np.arange(n) / sr
    e = np.ones(n)
    a, b = plan['fade_start_s'], plan['end_s']
    m = (t >= a) & (t < b)
    e[m] = 0.5 * (1 + np.cos(np.pi * (t[m] - a) / max(b - a, 1e-3)))
    e[t >= b] = 0
    return e


def lowpass(x, fc, sr=SR):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / sr)
    X *= 1 / np.sqrt(1 + (f / fc) ** 8)          # 4th-order Butterworth magnitude, zero phase
    return np.fft.irfft(X, len(x))


def estimate_bpm(music, sr=SR):
    """Onset-envelope autocorrelation, 70-180 BPM. Returns (bpm, confidence 0..1, beat0). EXPERIMENT."""
    h = int(0.01 * sr)
    k = len(music) // h
    e = np.sqrt(np.mean(music[:k * h].reshape(k, h) ** 2, axis=1))
    on = np.maximum(np.diff(np.log(e + 1e-6)), 0)
    on -= on.mean()
    ac = np.correlate(on, on, 'full')[len(on) - 1:]
    lags = np.arange(len(ac))
    sel = (lags >= int(6000 / 180)) & (lags <= int(6000 / 70))
    if not sel.any():
        return None, 0.0, 0.0
    L = lags[sel][np.argmax(ac[sel])]
    conf = float(ac[L] / (ac[0] + 1e-12))
    phase = np.argmax([on[p::L].sum() for p in range(L)])
    return round(6000.0 / L, 1), round(conf, 2), round(phase * 0.01, 2)


def build(voice, music, sfx=None, words=None, events=None, auto_n=0, tension=None, tension_db=4.0, bpm=None, beat0=0.0,
          target_margin=18.0, pause_min=0.6, pause_lift=4.0, accent_speech_max=1.5, tail=1.0, fade=2.0, music_trim=0.0, guard_margin=12.0, program_s=None):
    music = music * 10 ** (music_trim / 20)
    last = words[-1]['end'] if words else None
    v16 = AQ.resample(voice, SR, AQ.ASR)
    vdb = AQ.band_db(v16)
    sm_v = AQ.speech_mask(vdb, words, len(vdb))
    if last is None:
        r = AQ.runs(sm_v)
        last = r[-1][1] * HOP if r else len(voice) / SR
    plan = ending_plan(last, len(music) / SR, bpm, beat0, tail, fade)
    if program_s and program_s - 0.05 - plan['end_s'] > 1.0:
        # the video runs on after the last word (end card): the music carries it and ends with the program,
        # never leaving a silence (owner: no silence > ~2.9 s); bar cut on the last bar line inside the program if BPM known
        plan = ending_plan(last, min(len(music) / SR, program_s - 0.05), bpm, beat0, tail=program_s - 0.05 - last,
                           fade=max(fade, 2.5), max_after=program_s - 0.05 - last)
    n = int(round((plan['end_s'] + 0.05) * SR))
    if program_s:                     # the video length wins
        n = max(n, int(round(program_s * SR)))
        plan['silent_tail_s'] = round(n / SR - plan['end_s'], 3)
    v, m = fit(voice, n), fit(music, n)
    s = fit(sfx, n) if sfx is not None else None
    duck, sm = AQ.ducking_curve(v, m, words, target_margin=target_margin, min_gap_s=pause_min, gap_lift_max=pause_lift)
    L = len(duck)
    sm = sm[:L]
    ev = list(events or []) + (auto_events(words, auto_n, sm) if auto_n else [])
    acc = np.zeros(L)
    for e in ev:
        acc += bump(L, float(e['t']), float(e.get('db', 3.0)), float(e.get('dur', 0.5)))
    hold = AQ.hold_mask(sm, 0.25)
    acc = np.where(hold, np.minimum(acc, accent_speech_max), acc)
    acc = smooth_lin(acc, 0.08)
    ten = np.zeros(L)
    w = np.ones(n)
    if tension:
        t0, t1 = tension
        pre = 0.5                     # smooth entry: dip + close the filter over 0.5 s before t0, then build to t1
        shape = lambda tt: np.where(tt < t0 - pre, 0.0, np.where(tt < t0, 0.5 * (1 - np.cos(np.pi * (tt - t0 + pre) / pre)),
                                    np.where(tt < t1, 1 - (tt - t0) / max(t1 - t0, 1e-3), 0.0)))
        ten = -tension_db * shape(np.arange(L) * HOP)
        w = 1 - shape(np.arange(n) / SR)
    g = duck + acc + ten
    g, guard = voice_guard(v, m, g, sm, guard_margin)
    m_lp = lowpass(m, 1200.0) if tension else m
    m_shaped = (w * m + (1 - w) * m_lp) if tension else m
    env = ending_env(n, plan)
    m_out = m_shaped * AQ.curve_to_samples(g, n) * env
    mix = v + m_out + (s if s is not None else 0)
    return {'voice': v, 'music': m_out, 'sfx': s, 'mix': mix, 'gain_db': g, 'duck_db': duck, 'accent_db': acc, 'tension_db': ten,
            'speech': sm, 'events': ev, 'guard_db': guard, 'ending': plan, 'last_word_end': round(float(last), 3), 'n': n}


def master_loop(x, target=-14.0, tp_ceiling=-1.2, tol=0.3, iters=4):
    """audio_qc2.master (fixed gain + true-peak limiter only if needed), repeated because the limiter lowers the integrated
    loudness: re-gain the ORIGINAL by the measured shortfall until within +-tol LU. Never a compressor."""
    tgt = target
    for _ in range(iters):
        y, rep = AQ.master(x, target=tgt, tp_ceiling=tp_ceiling)
        err = target - rep['post']['lufs']
        if abs(err) <= tol:
            break
        tgt += err
    rep['requested_target'] = round(tgt, 2)
    return y, rep


def margin_series(voice, music):
    vdb = AQ.band_db(AQ.resample(voice, SR, AQ.ASR))
    mdb = AQ.band_db(AQ.resample(music, SR, AQ.ASR))
    L = min(len(vdb), len(mdb))
    sm = AQ.speech_mask(vdb[:L], None, L)
    return AQ.margin_profile(vdb[:L], mdb[:L], sm)


def draw_png(path, R, title, margin_a=None, margin_b=None):
    from PIL import Image, ImageDraw
    W, H = 1600, 900
    im = Image.new('RGB', (W, H), (11, 28, 61))
    d = ImageDraw.Draw(im)
    gold, white, grey, red = (201, 162, 77), (240, 240, 240), (120, 135, 165), (220, 80, 80)
    L = len(R['gain_db'])
    T = L * HOP
    x0, x1 = 90, W - 30
    X = lambda t: x0 + (x1 - x0) * t / T
    d.text((x0, 12), title, fill=white)
    panels = [(60, 300, 'music gain (dB): duck + pause lift + accents + tension', -20, 6),
              (340, 580, 'voice speech-band level (dB) + speech frames', -90, -10),
              (620, 860, 'voice over music margin, 0.5 s windows (dB): A delivered (grey) vs B adaptive (gold); 12 dB warn line', -5, 40)]
    for top, bot, lab, lo, hi in panels:
        d.rectangle([x0, top, x1, bot], outline=grey)
        d.text((x0 + 4, top + 4), lab, fill=white)
        for k in range(int(np.ceil(lo / 5) * 5), hi + 1, 5 if hi - lo <= 30 else 10):
            y = bot - (bot - top) * (k - lo) / (hi - lo)
            d.line([x0 - 5, y, x0, y], fill=grey)
            d.text((10, y - 6), f'{k:+d}', fill=grey)
    for s in range(0, int(T) + 1, 5):
        d.text((X(s) - 6, 864), f'{s}s', fill=grey)
    Y = lambda v, top, bot, lo, hi: bot - (bot - top) * (np.clip(v, lo, hi) - lo) / (hi - lo)
    # panel 1
    top, bot, _, lo, hi = panels[0]
    tt = np.arange(L) * HOP
    if R['ending']['mode']:
        d.line([X(R['ending']['end_s']), top, X(R['ending']['end_s']), bot], fill=red, width=2)
        d.text((X(R['ending']['end_s']) - 120, bot - 18), f"end: {R['ending']['mode']}", fill=red)
    for e in R['events']:
        d.line([X(e['t']), top, X(e['t']), bot], fill=(90, 160, 220))
    step = max(1, L // 1500)
    pts = [(X(tt[i]), Y(R['gain_db'][i], top, bot, lo, hi)) for i in range(0, L, step)]
    d.line(pts, fill=gold, width=2)
    pts = [(X(tt[i]), Y(R['duck_db'][i], top, bot, lo, hi)) for i in range(0, L, step)]
    d.line(pts, fill=grey, width=1)
    # panel 2
    top, bot, _, lo, hi = panels[1]
    vdb = AQ.band_db(AQ.resample(R['voice'], SR, AQ.ASR))[:L]
    for i in range(0, min(L, len(vdb)), step):
        if R['speech'][i]:
            d.line([X(tt[i]), bot - 8, X(tt[i]), bot - 2], fill=gold)
    d.line([(X(tt[i]), Y(vdb[i], top, bot, lo, hi)) for i in range(0, min(L, len(vdb)), step)], fill=white, width=1)
    # panel 3
    top, bot, _, lo, hi = panels[2]
    y12 = Y(12, top, bot, lo, hi)
    d.line([x0, y12, x1, y12], fill=red)
    for ser, col in ((margin_a, grey), (margin_b, gold)):
        if ser:
            d.line([(X(t), Y(v, top, bot, lo, hi)) for t, v in ser if t <= T], fill=col, width=2)
    im.save(path)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--voice', required=True); ap.add_argument('--music', required=True); ap.add_argument('--sfx')
    ap.add_argument('--words'); ap.add_argument('--events'); ap.add_argument('--auto-events', type=int, default=0)
    ap.add_argument('--tension', type=float, nargs=2); ap.add_argument('--tension-db', type=float, default=4.0)
    ap.add_argument('--bpm', help='number or "auto" (EXPERIMENT: onset autocorrelation; used only if confidence >= 0.3)')
    ap.add_argument('--beat0', type=float, default=0.0)
    ap.add_argument('--target-margin', type=float, default=18.0); ap.add_argument('--pause-min', type=float, default=0.6)
    ap.add_argument('--pause-lift', type=float, default=4.0); ap.add_argument('--tail', type=float, default=1.0)
    ap.add_argument('--fade', type=float, default=2.0); ap.add_argument('--guard-margin', type=float, default=12.0)
    ap.add_argument('--program-s', type=float, help='program (video) length: pad to it; the music still ends on the last phrase'); ap.add_argument('--music-trim', type=float, default=0.0)
    ap.add_argument('--compare-mix'); ap.add_argument('--compare-music')
    ap.add_argument('--compare-voice', help='voice stem of the delivered mix (processed voice) for A; default --voice')
    ap.add_argument('--title', default='E2A adaptive mix'); ap.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    voice = mono(AQ.load(a.voice))
    music = mono(AQ.load(a.music))
    sfx = mono(AQ.load(a.sfx)) if a.sfx else None
    words = AQ.load_words(a.words) if a.words else None
    events = json.load(open(a.events)) if a.events else None
    if isinstance(events, dict):
        events = events.get('events', [])
    bpm, beat0, bpm_info = None, a.beat0, None
    if a.bpm == 'auto':
        b, conf, ph = estimate_bpm(music * 10 ** (a.music_trim / 20))
        bpm_info = {'bpm': b, 'confidence': conf, 'beat0': ph}
        if b and conf >= 0.3:
            bpm, beat0 = b, ph
    elif a.bpm:
        bpm = float(a.bpm)
    R = build(voice, music, sfx, words, events, a.auto_events, a.tension, a.tension_db, bpm, beat0, a.target_margin,
              a.pause_min, a.pause_lift, tail=a.tail, fade=a.fade, music_trim=a.music_trim, guard_margin=a.guard_margin, program_s=a.program_s)
    mixed, mrep = master_loop(R['mix'])
    gain = 10 ** (mrep['gain_db'] / 20)   # stems carry the master gain (pre-limiter)
    AQ.write_wav(os.path.join(a.out, '01_voice.wav'), R['voice'] * gain)
    AQ.write_wav(os.path.join(a.out, '02_music_adaptive.wav'), R['music'] * gain)
    if R['sfx'] is not None:
        AQ.write_wav(os.path.join(a.out, '03_sfx.wav'), R['sfx'] * gain)
    mp = os.path.join(a.out, 'mix_master.wav')
    AQ.write_wav(mp, mixed)
    import subprocess
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp, '-c:a', 'libmp3lame', '-b:a', '192k', os.path.join(a.out, 'mix_master.mp3')], check=True)
    qb = AQ.analyze(R['voice'], R['music'], R['sfx'], mp, words)
    rep = {'tool': 'E2A adaptive_mix (lab)', 'inputs': {k: getattr(a, k) for k in ('voice', 'music', 'sfx', 'words', 'events', 'compare_mix', 'compare_music')},
           'params': {k: getattr(a, k) for k in ('auto_events', 'tension', 'tension_db', 'target_margin', 'pause_min', 'pause_lift', 'tail', 'fade', 'music_trim')},
           'bpm': bpm, 'beat0': beat0, 'bpm_estimate': bpm_info, 'ending': R['ending'], 'last_word_end_s': R['last_word_end'],
           'events': R['events'], 'master': mrep, 'B_adaptive_qc': {c['id']: {'severity': c['severity'], 'msg': c['msg']} for c in qb['checks']}}
    ma = None
    if a.compare_music or a.compare_mix:
        cv = mono(AQ.load(a.compare_voice)) if a.compare_voice else voice
        if a.compare_music:
            am = mono(AQ.load(a.compare_music))
            voice_a = cv
            n = min(len(voice_a), len(am))
            qa = AQ.analyze(voice_a[:n], am[:n], None, a.compare_mix, words)
            ma = margin_series(voice_a[:n], am[:n])
        else:
            mx = mono(AQ.load(a.compare_mix))
            res, g_, lag, share = AQ.estimate_music_from_mix(mx, cv)
            n = min(len(cv), len(res))
            qa = AQ.analyze(cv[:n] * g_, res[:n], None, a.compare_mix, words)
            ma = margin_series(cv[:n] * g_, res[:n])
            rep['A_music_estimated_from_mix'] = {'voice_gain': round(g_, 3), 'lag_samples': int(lag), 'voice_share': round(share, 3)}
        rep['A_delivered_qc'] = {c['id']: {'severity': c['severity'], 'msg': c['msg']} for c in qa['checks']}
    mb = margin_series(R['voice'], R['music'])
    curves = {'hop_s': HOP, 'gain_db': np.round(R['gain_db'], 2).tolist(), 'duck_db': np.round(R['duck_db'], 2).tolist(),
              'accent_db': np.round(R['accent_db'], 2).tolist(), 'tension_db': np.round(R['tension_db'], 2).tolist(), 'guard_db': np.round(R['guard_db'], 2).tolist(),
              'margin_A': ma, 'margin_B': mb}
    json.dump(curves, open(os.path.join(a.out, 'curves.json'), 'w'))
    json.dump(rep, open(os.path.join(a.out, 'report.json'), 'w'), indent=1, default=float)
    draw_png(os.path.join(a.out, 'curves.png'), R, a.title, ma, mb)
    print(json.dumps({'ending': R['ending'], 'master_post': mrep['post'], 'limiter': mrep['limiter'],
                      'B_VMR': rep['B_adaptive_qc']['VMR']['msg'], 'A_VMR': rep.get('A_delivered_qc', {}).get('VMR', {}).get('msg')}, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
