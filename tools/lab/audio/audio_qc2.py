#!/usr/bin/env python3
"""E2A LAB — Audio Intelligence QC v2 (numpy + ffmpeg only; reads files, never overwrites inputs).

"Voice first": the voice must dominate, music energetic but never competing, no ball-bounce SFX (that one is enforced by
tools/audio/e2a_audio_gate.py G12). Owner targets: -14 LUFS +-1 LU, true peak <= -1 dBTP, keep dynamics (fixed gain +
limiter only), one continuous take, real STT of the last 10 s (outside this tool: tools/e2a_script_integrity.py).

  # full analysis from stems (+ optional words JSON, script, final mix)
  python3 tools/lab/audio/audio_qc2.py analyze --voice 01_VOICE.wav --music 02_MUSIC.wav [--sfx 04_SFX.wav] \
          [--mix mix_master.wav] [--words words.json] [--script script.txt] [--json qc.json] [--md qc.md]
  # smart ducking: gain curve (WAV + ffmpeg volume expression) + ducked music + -14 LUFS remix, measured before/after
  python3 tools/lab/audio/audio_qc2.py duck --voice v.wav --music m.wav [--sfx s.wav] --out DIR [--target-margin 18]
  # rank finished mixes (mix-only) with the voice stem as reference: music estimated as mix - g*voice (aligned)
  python3 tools/lab/audio/audio_qc2.py rank --voice v.wav --mixes a.mp3 b.mp3 c.mp3 [--start 0 --dur 15]

Severity: ERROR (blocks delivery) / WARN (needs a decision) / HUMAN (a person must listen) / PASS / INFO.
Metric: voice-over-music margin in the speech band (300 Hz-4 kHz, 40 ms STFT, 10 ms hop) on speech frames only.
Calibration (one owner decision, Last Man V002, 2026-12-20): V001 level was "too loud"; -6 dB chosen; -9 dB "almost
inaudible". Thresholds: ERROR < 8 dB, WARN < 12 dB, HUMAN > 24 dB (music may vanish on a phone).
Claude cannot hear: every report ends with a HUMAN listening item.
"""
import argparse
import json
import os
import re
import subprocess
import sys

import numpy as np

SR = 48000
ASR = 16000            # analysis rate for spectral measures (speech band <= 4 kHz)
HOP = 0.01
WIN = 0.04
BAND = (300.0, 4000.0)
TH = {'margin_error_db': 8.0, 'margin_warn_db': 12.0, 'margin_high_db': 24.0, 'window_s': 0.5, 'error_window_frac': 0.10,
      'gap_lift_warn_db': 8.0, 'pump_warn_db': 3.0, 'min_gap_s': 1.0, 'long_silence_warn_s': 2.9,
      'digital_silence_db': -70.0, 'digital_silence_s': 0.25, 'tail_min_s': 0.35,
      'lufs': (-15.0, -13.0), 'tp_max': -1.0}


# ---------------------------------------------------------------- io
def load(path, sr=SR, ch=1):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', str(ch), '-ar', str(sr), '-f', 'f32le', '-'],
                       capture_output=True, check=True).stdout
    x = np.frombuffer(b, dtype=np.float32).astype(np.float64)
    return x.reshape(-1, ch) if ch > 1 else x


def write_wav(path, x, sr=SR, codec='pcm_s24le'):
    x = np.asarray(x, dtype=np.float32)
    ch = 1 if x.ndim == 1 else x.shape[1]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', str(ch), '-i', '-', '-c:a', codec, path],
                   input=x.tobytes(), check=True)


def ebur128(path_or_array, sr=SR):
    """Integrated LUFS, LRA, true peak (dBTP) with ffmpeg ebur128 (peak=true)."""
    tmp = None
    if not isinstance(path_or_array, str):
        tmp = f'/tmp/aqc2_{os.getpid()}_{np.random.randint(1e9)}.wav'
        write_wav(tmp, path_or_array, sr, 'pcm_f32le')
        path = tmp
    else:
        path = path_or_array
    p = subprocess.run(['ffmpeg', '-nostats', '-hide_banner', '-i', path, '-filter_complex', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True)
    if tmp:
        os.remove(tmp)
    s = p.stderr[p.stderr.rfind('Summary:'):]
    g = lambda k: float(re.search(k + r':\s+(-?[\d.]+|-inf)', s).group(1).replace('-inf', '-120'))
    return {'lufs': g('I'), 'lra': g('LRA'), 'tp_dbtp': g('Peak')}


def load_words(path, offset=0.0):
    if not path:
        return None
    W = json.load(open(path))
    W = W['words'] if isinstance(W, dict) else W
    return [{'text': w['text'], 'start': float(w['start']) + offset, 'end': float(w['end']) + offset}
            for w in W if w.get('type', 'word') == 'word' and w['text'].strip() and not w['text'].strip().startswith('[')]


# ---------------------------------------------------------------- measures
def band_db(x, sr=ASR, band=BAND, hop=HOP, win=WIN):
    """Speech-band power per frame in dB (Hann STFT)."""
    h, w = int(hop * sr), int(win * sr)
    x = np.pad(x, (w // 2, w))
    n = max(1, (len(x) - w) // h)
    idx = np.arange(n)[:, None] * h + np.arange(w)[None, :]
    F = np.fft.rfft(x[idx] * np.hanning(w)[None, :], axis=1)
    f = np.fft.rfftfreq(w, 1 / sr)
    sel = (f >= band[0]) & (f <= band[1])
    p = np.sum(np.abs(F[:, sel]) ** 2, axis=1) / (w * np.sum(np.hanning(w) ** 2) / w)
    return 10 * np.log10(p + 1e-14)


def smooth_db(db, n):
    """Moving average in the power domain over n frames (phrase-level level, not syllables)."""
    if n <= 1:
        return db
    p = 10 ** (db / 10)
    k = np.ones(n) / n
    return 10 * np.log10(np.convolve(np.pad(p, (n // 2, n - 1 - n // 2), mode='edge'), k, mode='valid') + 1e-14)


def runs(mask):
    """[(start, end)) index runs where mask is True."""
    m = np.r_[False, mask.astype(bool), False]
    d = np.diff(m.astype(int))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def speech_mask(vdb, words=None, n=None, hop=HOP):
    n = n or len(vdb)
    m = np.zeros(n, bool)
    if words:
        for w in words:     # active frames inside each word (word spans include closures / silence)
            a, b = int(w['start'] / hop), min(n, int(np.ceil(w['end'] / hop)))
            if b > a:
                seg = vdb[a:b]
                m[a:b] = seg > max(seg.max() - 25.0, -75.0)
        return m
    ref = np.percentile(vdb, 95)
    m = vdb[:n] > max(ref - 25.0, -75.0)
    # close holes < 0.12 s (consonant closures), drop blips < 0.06 s
    for a, b in runs(~m):
        if b - a < int(0.12 / hop) and a > 0 and b < n:
            m[a:b] = True
    for a, b in runs(m):
        if b - a < int(0.06 / hop):
            m[a:b] = False
    return m


def hold_mask(m, min_gap_s=TH['min_gap_s'], hop=HOP):
    """Speech region = speech + natural pauses shorter than min_gap (the music must not pump in them)."""
    r = m.copy()
    for a, b in runs(~m):
        if b - a < int(min_gap_s / hop) and a > 0 and b < len(m):
            r[a:b] = True
    return r


def margin_profile(vdb, mdb, m, hop=HOP, window_s=TH['window_s']):
    k = int(window_s / hop)
    out = []
    for i in range(0, len(m), k):
        s = m[i:i + k]
        if s.mean() >= 0.3:
            d = (vdb[i:i + k] - mdb[i:i + k])[s]
            out.append((round(i * hop, 2), float(np.median(d))))
    return out


def estimate_music_from_mix(mix, voice, sr=SR):
    """Mix-only mode: align the voice stem to the mix (cross-correlation), least-squares gain, residual = music + SFX
    (+ codec noise / limiter leakage). Returns residual, gain, lag (samples), voice share of the mix energy."""
    n = min(len(mix), len(voice))
    a, b = mix[:n], voice[:n]
    N = 1 << int(np.ceil(np.log2(2 * n)))
    c = np.fft.irfft(np.fft.rfft(a, N) * np.conj(np.fft.rfft(b, N)), N)
    lim = int(0.5 * sr)
    cand = np.r_[c[:lim], c[-lim:]]
    k = int(np.argmax(np.abs(cand)))
    lag = k if k < lim else k - 2 * lim
    vb = np.roll(np.pad(b, (0, max(0, lag))), lag)[:n] if lag >= 0 else np.r_[b[-lag:], np.zeros(-lag)][:n]
    g = float(np.dot(a, vb) / (np.dot(vb, vb) + 1e-12))
    r = a - g * vb
    return r, g, lag, float(1 - np.sum(r ** 2) / (np.sum(a ** 2) + 1e-12))


# ---------------------------------------------------------------- checks
def check_cuts(v, words=None, sr=SR):
    """Hard discontinuities in the voice stem: level jumps between 2 ms frames to/from near digital silence
    (a natural word decays over >= 10 ms). Inside a word -> ERROR (word cut), elsewhere WARN. Plus edge checks."""
    h = int(0.002 * sr)
    n = len(v) // h
    e = 10 * np.log10(np.mean(v[:n * h].reshape(n, h) ** 2, axis=1) + 1e-14)
    peak = np.percentile(e, 99)
    hot = peak - 25
    ev = []
    for i in range(1, n):
        if e[i - 1] > hot and e[i] < -80:
            ev.append(('cut_out', i * h / sr))
        elif e[i - 1] < -80 and e[i] > hot:
            ev.append(('cut_in', i * h / sr))
    res = []
    for kind, t in ev:
        inw = any(w['start'] + 0.01 < t < w['end'] - 0.01 for w in (words or []))
        res.append({'t': round(t, 3), 'kind': kind, 'inside_word': inw})
    edge = {'start_db': float(e[0]), 'end_db': float(e[-1]), 'hot_threshold_db': float(hot)}
    return res, edge


def repeated_phrases(words, script=None, nmin=3, nmax=6):
    if not words:
        return []
    norm = lambda t: re.sub(r"[^a-z' ]", '', t.lower().replace('-', ' ')).strip()
    toks = [norm(w['text']) for w in words]
    stoks = [norm(t) for t in re.findall(r"[A-Za-z'\-]+", script)] if script else None
    found = {}
    for n in range(nmax, nmin - 1, -1):
        seen = {}
        for i in range(len(toks) - n + 1):
            g = tuple(toks[i:i + n])
            if '' in g:
                continue
            seen.setdefault(g, []).append(i)
        for g, idx in seen.items():
            if len(idx) < 2:
                continue
            if any(set(g) <= set(k) and ' '.join(g) in ' '.join(k) for k in found):
                continue
            in_script = 0
            if stoks:
                in_script = sum(1 for j in range(len(stoks) - n + 1) if tuple(stoks[j:j + n]) == g)
            if in_script >= len(idx):
                continue          # the script itself repeats it (intentional)
            found[g] = [round(words[i]['start'], 2) for i in idx]
    return [{'phrase': ' '.join(g), 'times_s': t, 'n': len(g)} for g, t in found.items()]


def analyze(voice, music, sfx=None, mix=None, words=None, script=None, th=TH, sr=SR):
    """voice/music/sfx: mono float arrays at sr (pre-master stems, same timeline). mix: path or (L,R) array."""
    R = []
    put = lambda cid, sev, msg, data=None: R.append({'id': cid, 'severity': sev, 'msg': msg, **({'data': data} if data is not None else {})})
    n = min(len(voice), len(music))
    voice, music = voice[:n], music[:n]
    dur = n / sr
    v16 = resample(voice, sr, ASR)
    m16 = resample(music + (sfx[:n] if sfx is not None else 0), sr, ASR)
    vdb, mdb = band_db(v16), band_db(m16)
    L = min(len(vdb), len(mdb))
    vdb, mdb = vdb[:L], mdb[:L]
    sm = speech_mask(vdb, words, L)
    region = hold_mask(sm)

    # 1 voice-to-music ratio over time
    d = (vdb - mdb)[sm]
    prof = margin_profile(vdb, mdb, sm)
    med = float(np.median(d)) if d.size else float('nan')
    p10 = float(np.percentile(d, 10)) if d.size else float('nan')
    low_w = [(t, round(x, 1)) for t, x in prof if x < th['margin_warn_db']]
    err_w = [(t, round(x, 1)) for t, x in prof if x < th['margin_error_db']]
    frac = float(np.mean(d < th['margin_warn_db'])) if d.size else 0.0
    err_frac = len(err_w) / max(len(prof), 1)
    # ERROR = music competes systematically (median below the warn line, or >= 10 % of speech windows below 8 dB);
    # isolated low windows (word tails, a soft word over a hit) are WARN and listed with their times
    sev = ('ERROR' if (med < th['margin_warn_db'] or err_frac >= th['error_window_frac']) else
           'WARN' if low_w else ('HUMAN' if med > th['margin_high_db'] else 'PASS'))
    msg = (f"voice over music (speech band, speech frames): median {med:.1f} dB, p10 {p10:.1f} dB; "
           f"{len(low_w)}/{len(prof)} 0.5 s windows < {th['margin_warn_db']:.0f} dB, {len(err_w)} < {th['margin_error_db']:.0f} dB; "
           f"{100 * frac:.0f}% of speech frames < {th['margin_warn_db']:.0f} dB")
    if sev == 'HUMAN':
        msg += f" — margin > {th['margin_high_db']:.0f} dB: music may be inaudible on a phone (owner rejected 24.9 dB in Last Man V002)"
    put('VMR', sev, msg, {'median_db': round(med, 2), 'p10_db': round(p10, 2), 'low_windows': low_w[:40], 'error_windows': err_w[:40],
                          'frac_below_warn': round(frac, 3)})

    # 2 ducking quality
    ms = smooth_db(mdb, 30)
    gaps = [(a, b) for a, b in runs(~sm) if b - a >= int(th['min_gap_s'] / HOP)]
    shorts = [(a, b) for a, b in runs(~sm) if 0 < a and b < L and int(0.15 / HOP) <= b - a < int(th['min_gap_s'] / HOP)]
    m_speech = float(np.median(ms[sm])) if sm.any() else float('nan')
    gap_idx = np.concatenate([np.arange(a, b) for a, b in gaps]) if gaps else np.array([], int)
    lift = float(np.median(ms[gap_idx]) - m_speech) if gap_idx.size else 0.0
    rises = []
    for a, b in shorts:
        pre = ms[max(0, a - 30):a]
        if pre.size:
            rises.append(float(np.max(ms[a:b]) - np.median(pre)))
    pump = float(np.median(rises)) if rises else 0.0
    sev = 'WARN' if lift > th['gap_lift_warn_db'] or pump > th['pump_warn_db'] else 'PASS'
    put('DUCK', sev, f"music gap lift {lift:+.1f} dB (gaps >= {th['min_gap_s']} s, limit {th['gap_lift_warn_db']:.0f}); "
                     f"median rise inside {len(rises)} natural pauses {pump:+.1f} dB (pumping limit {th['pump_warn_db']:.0f})",
        {'gap_lift_db': round(lift, 2), 'pause_rise_db': round(pump, 2), 'n_gaps': len(gaps), 'n_pauses': len(rises)})

    # 3 silence gaps in the narration
    vg = []
    if words:
        for a, b in zip(words, words[1:]):
            if b['start'] - a['end'] > 0.75:
                vg.append((round(a['end'], 2), round(b['start'] - a['end'], 2), a['text']))
    else:
        for a, b in runs(~sm):
            if a > 0 and b < L and (b - a) * HOP > 0.75:
                vg.append((round(a * HOP, 2), round((b - a) * HOP, 2), ''))
    longg = [g for g in vg if g[1] > th['long_silence_warn_s']]
    put('GAPS', 'WARN' if longg else ('HUMAN' if vg else 'PASS'),
        f"{len(vg)} narration gaps > 0.75 s (editorial pauses need a visual reason), {len(longg)} > {th['long_silence_warn_s']} s", vg[:30])

    # 4 word cuts / onset clipping
    cuts, edge = check_cuts(voice, words, sr)
    inw = [c for c in cuts if c['inside_word']]
    edge_bad = edge['start_db'] > edge['hot_threshold_db'] or edge['end_db'] > edge['hot_threshold_db']
    put('CUTS', 'ERROR' if inw or edge_bad else ('WARN' if cuts else 'PASS'),
        f"{len(cuts)} hard discontinuities in the voice stem ({len(inw)} inside words); stem edges start {edge['start_db']:.0f} / end {edge['end_db']:.0f} dBFS",
        {'events': cuts[:30], 'edge': edge})

    # 5 repeated phrases (needs words)
    if words:
        rep = repeated_phrases(words, script)
        put('REPEAT', 'WARN' if any(r['n'] >= 5 for r in rep) else ('HUMAN' if rep else 'PASS'),
            f"{len(rep)} repeated phrases not repeated in the script" + ('' if script else ' (no script given: intentional repeats also listed)'), rep[:20])
    else:
        put('REPEAT', 'INFO', 'no words JSON: repeated-phrase check skipped (use real STT words)')

    # 6 abrupt ending
    last = (words[-1]['end'] if words else (runs(sm)[-1][1] * HOP if sm.any() else 0.0))
    tail = dur - last
    mus_end = music[-int(0.03 * sr):]
    mus_ref = music[-int(1.5 * sr):-int(0.5 * sr)]
    e_end = 20 * np.log10(np.sqrt(np.mean(mus_end ** 2)) + 1e-12)
    e_ref = 20 * np.log10(np.sqrt(np.mean(mus_ref ** 2)) + 1e-12) if mus_ref.size else -120
    no_fade = e_end > -45 and (e_ref - e_end) < 6
    sev = 'ERROR' if tail < th['tail_min_s'] else ('WARN' if no_fade else 'PASS')
    put('ENDING', sev, f"last word ends {last:.2f} s, tail {tail:.2f} s (min {th['tail_min_s']}); music last 30 ms {e_end:.1f} dBFS vs "
                       f"{e_ref:.1f} dBFS 1.5-0.5 s before ({'NO FADE' if no_fade else 'fades'})",
        {'tail_s': round(tail, 3), 'music_end_db': round(e_end, 1), 'music_ref_db': round(e_ref, 1)})

    # 7 mix: loudness, true peak, clipping, digital silence
    if mix is not None:
        mx = load(mix, sr, 2) if isinstance(mix, str) else mix
        lu = ebur128(mix if isinstance(mix, str) else mx, sr)
        clip = int(np.sum(np.abs(mx) >= 0.999))
        ok = th['lufs'][0] <= lu['lufs'] <= th['lufs'][1] and lu['tp_dbtp'] <= th['tp_max'] and clip == 0
        put('LOUD', 'PASS' if ok else 'ERROR', f"mix {lu['lufs']:.1f} LUFS (target -14 +-1), LRA {lu['lra']:.1f} LU, TP {lu['tp_dbtp']:.1f} dBTP "
                                              f"(max {th['tp_max']}), samples >= 0.999: {clip}", {**lu, 'clipped': clip})
        mm = mx.mean(axis=1)
        h = int(0.01 * sr)
        k = len(mm) // h
        e = 20 * np.log10(np.sqrt(np.mean(mm[:k * h].reshape(k, h) ** 2, axis=1)) + 1e-12)
        sil = [(round(a * 0.01, 2), round((b - a) * 0.01, 2)) for a, b in runs(e < th['digital_silence_db'])
               if (b - a) * 0.01 > th['digital_silence_s'] and a > 0 and b < k]
        put('DROPOUT', 'ERROR' if sil else 'PASS', f"{len(sil)} digital silences > {th['digital_silence_s']} s inside the mix", sil[:20])
        tail_db = float(e[-1])
        if tail_db > -40:
            put('MIX_END', 'WARN', f'mix ends hot ({tail_db:.0f} dBFS in the last 10 ms): click / cut risk at the loop point')
    put('LISTEN', 'HUMAN', 'Perceptual listening pending (headphones, phone speaker, low volume): Claude analyses signal only.')
    order = {'ERROR': 3, 'WARN': 2, 'HUMAN': 1, 'PASS': 0, 'INFO': 0}
    overall = max((r['severity'] for r in R if r['id'] != 'LISTEN'), key=lambda s: order[s])
    return {'tool': 'E2A audio_qc2 (lab)', 'duration_s': round(dur, 3), 'overall': overall, 'checks': R,
            'speech_frames': int(sm.sum()), 'thresholds': {k: v for k, v in th.items()}}


def resample(x, sr_in, sr_out):
    if sr_in == sr_out:
        return x
    n = int(round(len(x) * sr_out / sr_in))
    if sr_in % sr_out == 0:                   # integer decimation with an FFT low-pass
        X = np.fft.rfft(x)
        f = np.fft.rfftfreq(len(x), 1 / sr_in)
        X[f > 0.45 * sr_out] = 0
        return np.fft.irfft(X, len(x))[::sr_in // sr_out][:n]
    return np.interp(np.arange(n) * sr_in / sr_out, np.arange(len(x)), x)


# ---------------------------------------------------------------- smart ducking
def ducking_curve(voice, music, words=None, sr=SR, target_margin=18.0, floor_duck=2.0, max_duck=12.0, attack=0.08,
                  release=0.45, lookahead=0.05, min_gap_s=TH['min_gap_s'], max_slope_db_per_s=50.0, trim_db=0.0, smooth_s=0.3, gap_lift_max=6.0):
    """Sidechain-style music gain automation (dB per 10 ms frame). One duck depth per phrase, deep enough that ~80 % of
    the phrase's speech frames keep the speech-band margin >= target_margin; holds through natural pauses < min_gap
    (no pumping); returns in real gaps (capped by gap_lift_max).
    Slow attack/release + slope cap keep the music's own dynamics (no compressor on the music)."""
    v16, m16 = resample(voice, sr, ASR), resample(music, sr, ASR)
    vdb, mdb = band_db(v16), band_db(m16)
    L = min(len(vdb), len(mdb))
    vdb, mdb = vdb[:L], mdb[:L]
    sm = speech_mask(vdb, words, L)
    region = hold_mask(sm, min_gap_s)
    k = max(1, int(smooth_s / HOP))
    vs = smooth_db(np.where(sm, vdb, np.nan_to_num(vdb)), k)
    # phrase-level voice level: hold the speech level through pauses (interpolate over non-speech frames)
    idx = np.arange(L)
    if sm.any():
        vs = np.interp(idx, idx[sm], smooth_db(vdb, k)[sm])
    ms = smooth_db(mdb + trim_db, k)
    need = np.minimum(0.0, (vs - ms) - target_margin)
    need = np.minimum(need, -floor_duck)
    need = np.maximum(need, -max_duck)
    # ONE gain per phrase (speech region between real gaps): the duck depth is the phrase's 20th-percentile need, so the
    # music keeps its own dynamics inside the phrase (no inverse-compression riding every beat); changes only at gaps
    g = np.zeros(L)
    for a_, b_ in runs(region):
        sp = sm[a_:b_]
        g[a_:b_] = float(np.percentile(need[a_:b_][sp], 20)) if sp.any() else -floor_duck
    g += trim_db
    # gap lift cap: in real gaps the music comes back, but at most gap_lift_max above its ducked speech level
    # (a music bed that already carries its own ducking would otherwise jump 10+ dB between phrases)
    gaps = ~region
    if region.any() and gaps.any():
        lift = float(np.median((ms + g)[gaps]) - np.median((ms + g)[sm]))
        if lift > gap_lift_max:
            g[gaps] -= lift - gap_lift_max
    # lookahead: start ducking before the phrase
    la = int(lookahead / HOP)
    if la > 0:
        g = np.array([g[i:i + la + 1].min() for i in range(L)])
    # asymmetric one-pole (dB), then slope cap
    aa, ar = np.exp(-HOP / attack), np.exp(-HOP / release)
    out = np.empty(L)
    y = g[0]
    step = max_slope_db_per_s * HOP
    for i in range(L):
        c = aa if g[i] < y else ar
        yn = c * y + (1 - c) * g[i]
        yn = min(max(yn, y - step), y + step)
        out[i] = y = yn
    return out, sm


def curve_to_samples(gdb, n, sr=SR):
    t = np.arange(len(gdb)) * HOP
    return 10 ** (np.interp(np.arange(n) / sr, t, gdb) / 20)


def rdp(t, y, tol):
    """Ramer-Douglas-Peucker simplification of a polyline (indices kept)."""
    keep = np.zeros(len(t), bool)
    keep[0] = keep[-1] = True
    stack = [(0, len(t) - 1)]
    while stack:
        a, b = stack.pop()
        if b <= a + 1:
            continue
        yy = y[a] + (y[b] - y[a]) * (t[a + 1:b] - t[a]) / (t[b] - t[a])
        e = np.abs(y[a + 1:b] - yy)
        i = int(np.argmax(e))
        if e[i] > tol:
            m = a + 1 + i
            keep[m] = True
            stack += [(a, m), (m, b)]
    return np.where(keep)[0]


def ffmpeg_volume_filter(gdb, tol=0.25):
    """Piecewise-linear dB curve as an ffmpeg filter string (10 ms granularity via asetnsamples)."""
    t = np.arange(len(gdb)) * HOP
    k = rdp(t, gdb, tol)
    terms = []
    for a, b in zip(k, k[1:]):
        t0, t1, y0, y1 = t[a], t[b], gdb[a], gdb[b]
        sl = (y1 - y0) / (t1 - t0)
        terms.append(f"gte(t,{t0:.2f})*lt(t,{t1:.2f})*({y0:.2f}{sl:+.3f}*(t-{t0:.2f}))")
    terms.append(f"gte(t,{t[k[-1]]:.2f})*({gdb[k[-1]]:.2f})")
    expr = '+'.join(terms)
    return f"asetnsamples=n=480:p=0,volume=volume='pow(10,({expr})/20)':eval=frame", len(k)


def master(x, sr=SR, target=-14.0, tp_ceiling=-1.2):
    """Fixed gain to the target + true-peak-safe limiter only if needed (4x oversampled alimiter). No compression."""
    pre = ebur128(x, sr)
    y = x * 10 ** ((target - pre['lufs']) / 20)
    lim = False
    post = ebur128(y, sr)
    if post['tp_dbtp'] > tp_ceiling:
        tmp_i, tmp_o = f'/tmp/aqc2_m_{os.getpid()}.wav', f'/tmp/aqc2_mo_{os.getpid()}.wav'
        write_wav(tmp_i, y, sr, 'pcm_f32le')
        lin = 10 ** ((tp_ceiling - 0.3) / 20)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp_i, '-af',
                        f'aresample=192000,alimiter=limit={lin:.4f}:attack=2:release=60:level=disabled,aresample={sr}',
                        '-c:a', 'pcm_f32le', tmp_o], check=True)
        y = load(tmp_o, sr, 2 if y.ndim > 1 else 1)
        os.remove(tmp_i); os.remove(tmp_o)
        lim = True
        post = ebur128(y, sr)
    return y, {'pre': pre, 'post': post, 'gain_db': round(target - pre['lufs'], 2), 'limiter': lim}


# ---------------------------------------------------------------- CLI
def to_md(rep, title='E2A audio_qc2'):
    L = [f'# {title}', '', f"Overall: **{rep['overall']}** (+ human listening pending)", '', '| Check | Severity | Result |', '|---|---|---|']
    L += [f"| {c['id']} | {c['severity']} | {c['msg']} |" for c in rep['checks']]
    return '\n'.join(L) + '\n'


def cmd_analyze(a):
    v = load(a.voice)
    m = load(a.music)
    s = load(a.sfx) if a.sfx else None
    W = load_words(a.words, a.offset)
    sc = open(a.script).read() if a.script else None
    rep = analyze(v, m, s, a.mix, W, sc)
    for c in rep['checks']:
        print(f"{c['id']:8s} {c['severity']:6s} {c['msg']}")
    print('OVERALL', rep['overall'])
    if a.json:
        json.dump(rep, open(a.json, 'w'), indent=1)
    if a.md:
        open(a.md, 'w').write(to_md(rep))
    return 2 if rep['overall'] == 'ERROR' else 0


def cmd_duck(a):
    os.makedirs(a.out, exist_ok=True)
    v2, m2 = load(a.voice, SR, 2), load(a.music, SR, 2)
    s2 = load(a.sfx, SR, 2) if a.sfx else np.zeros_like(v2)
    n = min(len(v2), len(m2), len(s2))
    v2, m2, s2 = v2[:n], m2[:n], s2[:n]
    W = load_words(a.words, a.offset)
    g, sm = ducking_curve(v2.mean(1), m2.mean(1), W, target_margin=a.target_margin, floor_duck=a.floor_duck,
                          max_duck=a.max_duck, trim_db=a.trim, gap_lift_max=a.gap_lift)
    gs = curve_to_samples(g, n)
    if a.fade_out > 0:                    # music bed longer than the program: equal-power fade instead of a hard cut
        r_ = int(a.fade_out * SR)
        gs[-r_:] *= np.cos(np.linspace(0, np.pi / 2, r_)) ** 2
    md = m2 * gs[:, None]
    write_wav(os.path.join(a.out, 'gain_curve.wav'), gs.astype(np.float32), SR, 'pcm_f32le')
    filt, nseg = ffmpeg_volume_filter(g)
    open(os.path.join(a.out, 'ffmpeg_music_filter.txt'), 'w').write(filt + '\n')
    json.dump({'hop_s': HOP, 'gain_db': [round(x, 2) for x in g]}, open(os.path.join(a.out, 'gain_curve.json'), 'w'))
    write_wav(os.path.join(a.out, 'music_ducked.wav'), md)
    pre = v2 + md + s2
    mixed, mrep = master(pre)
    write_wav(os.path.join(a.out, 'remix_ducked_master.wav'), mixed)
    before = analyze(v2.mean(1), m2.mean(1), s2.mean(1), a.mix, W) if a.mix else analyze(v2.mean(1), m2.mean(1), s2.mean(1), None, W)
    after = analyze(v2.mean(1), md.mean(1), s2.mean(1), mixed, W)
    summ = {'curve': {'min_db': round(float(g.min()), 2), 'median_speech_db': round(float(np.median(g[sm[:len(g)]])), 2) if sm.any() else 0,
                      'median_gap_db': round(float(np.median(g[~sm[:len(g)]])), 2) if (~sm).any() else 0, 'ffmpeg_segments': nseg},
            'master': mrep, 'before': before, 'after': after,
            'params': {'gap_lift': a.gap_lift, 'target_margin': a.target_margin, 'floor_duck': a.floor_duck, 'max_duck': a.max_duck, 'trim_db': a.trim}}
    json.dump(summ, open(os.path.join(a.out, 'duck_report.json'), 'w'), indent=1)
    vm = lambda r: next(c for c in r['checks'] if c['id'] == 'VMR')['data']['median_db']
    print(f"curve min {g.min():.1f} dB; speech-band margin before {vm(before):.1f} dB -> after {vm(after):.1f} dB; "
          f"master {mrep['post']['lufs']:.1f} LUFS / TP {mrep['post']['tp_dbtp']:.1f} / LRA {mrep['post']['lra']:.1f} (limiter {mrep['limiter']})")
    return 0


def cmd_rank(a):
    v = load(a.voice)
    i0, i1 = int(a.start * SR), int((a.start + a.dur) * SR) if a.dur else None
    rows = []
    for p in a.mixes:
        mx = load(p)[i0:i1]
        r, g, lag, share = estimate_music_from_mix(mx, v[i0:i1] if i1 else v[i0:])
        vb = np.roll(v[i0:i0 + len(mx)], lag) * g
        rep = analyze(vb, r)
        c = next(c for c in rep['checks'] if c['id'] == 'VMR')
        rows.append({'mix': os.path.basename(p), 'margin_median_db': c['data']['median_db'], 'p10_db': c['data']['p10_db'],
                     'severity': c['severity'], 'voice_gain': round(g, 3), 'lag_samples': lag, 'voice_energy_share': round(share, 3)})
    def score(rw):   # voice-first: inside 12..24 dB best, closest to 18 dB; below 12 is worse than above 24
        m = rw['margin_median_db']
        return (0 if 12 <= m <= 24 else (2 if m < 12 else 1), abs(m - 18))
    rows.sort(key=score)
    for k, rw in enumerate(rows, 1):
        rw['rank'] = k
        m = rw['margin_median_db']
        rw['band'] = 'voice-first window 12-24 dB' if 12 <= m <= 24 else ('music competes (< 12 dB)' if m < 12 else 'music may vanish (> 24 dB)')
        print(f"{k}. {rw['mix']}: est. margin {m:.1f} dB (p10 {rw['p10_db']:.1f}) -> {rw['band']}  [voice share {rw['voice_energy_share']}]")
    print('note: mix-only estimates read ~1.5-2 dB LOW vs stems (codec noise / limiter leak in the residual); use for ranking, '
          'use analyze on stems for the gate')
    if a.json:
        json.dump(rows, open(a.json, 'w'), indent=1)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('analyze')
    for f in ('--voice', '--music'):
        p.add_argument(f, required=True)
    for f in ('--sfx', '--mix', '--words', '--script', '--json', '--md'):
        p.add_argument(f)
    p.add_argument('--offset', type=float, default=0.0)
    d = sub.add_parser('duck')
    for f in ('--voice', '--music', '--out'):
        d.add_argument(f, required=True)
    for f in ('--sfx', '--words', '--mix'):
        d.add_argument(f)
    d.add_argument('--offset', type=float, default=0.0)
    d.add_argument('--target-margin', type=float, default=18.0)
    d.add_argument('--floor-duck', type=float, default=2.0)
    d.add_argument('--max-duck', type=float, default=12.0)
    d.add_argument('--fade-out', type=float, default=0.0, help='fade the music over the last N s (raw beds longer than the program)')
    d.add_argument('--gap-lift', type=float, default=6.0, help='max music rise in real gaps vs its ducked speech level (dB)')
    d.add_argument('--trim', type=float, default=0.0, help='static music offset in dB applied everywhere (e.g. +2 to give gaps more energy)')
    r = sub.add_parser('rank')
    r.add_argument('--voice', required=True)
    r.add_argument('--mixes', nargs='+', required=True)
    r.add_argument('--start', type=float, default=0.0)
    r.add_argument('--dur', type=float)
    r.add_argument('--json')
    a = ap.parse_args(argv)
    return {'analyze': cmd_analyze, 'duck': cmd_duck, 'rank': cmd_rank}[a.cmd](a)


if __name__ == '__main__':
    sys.exit(main())
