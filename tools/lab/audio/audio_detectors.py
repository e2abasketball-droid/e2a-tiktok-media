#!/usr/bin/env python3
"""E2A LAB — audio QC detectors (numpy + ffmpeg, no API call). Each detector returns findings classed as

  AUTO                  decided by a number: verdict FAIL (blocks delivery) / WARN (a person decides) / PASS
  HUMAN-LISTEN-PENDING  the signal is suspicious but only a listener can say if it is a defect (intentional hit, synth
                        timbre, editorial pause ...). Claude cannot hear: these stay open until a person listens.

Detectors (id: what -> class):
  CUT_NARRATION   voice stem starts/ends while speaking, a word runs past the audio end, hard cuts inside words -> AUTO
  ABRUPT_END      mix ends hot without a fade (last 30 ms vs 1.0-0.5 s before) -> AUTO; music stops < 0.2 s after
                  the last word -> HUMAN-LISTEN-PENDING
  LONG_SILENCE    mix silence (50 ms RMS < -50 dBFS) > 2.9 s (owner: no silence > ~2.9 s) -> AUTO FAIL; 1.5-2.9 s -> HUMAN
  CLIPPING        >= 3 consecutive samples at |x| >= 0.999 -> AUTO FAIL; sample peak > -1 dBFS -> AUTO WARN
  DISTORTION      flat-top plateaus below full scale (hard clipping then gain) -> HUMAN (> 5 runs/s), AUTO WARN (> 50/s)
  MUSIC_LOUD      speech-band voice-over-music margin (audio_qc2 metric): median < 12 dB FAIL, low windows WARN,
                  > 24 dB HUMAN (music may vanish on a phone)
  LEVEL_JUMP      400 ms level jumps between loud windows: > 10 dB HUMAN (could be an intended accent), > 18 dB AUTO WARN
  AV_DESYNC       phrase onsets in the audio vs the words JSON (= the timeline subtitles / cuts use), median offset:
                  |lag| > 120 ms AUTO FAIL, 60-120 ms WARN (alignment noise +-40 ms); scattered (MAD > 80 ms) or < 3 matches -> HUMAN;
                  words past the audio end -> FAIL
  TOO_FAST        WPM over the speech span: > 210 FAIL, > 204 WARN (3.4 w/s, e2a_script_integrity), < 132 WARN;
                  any 5 s window > 240 WPM WARN
  DURATION        audio vs video length > 0.1 s FAIL; outside the target range FAIL; last word < 0.15 s before end FAIL

  python3 tools/lab/audio/audio_detectors.py --voice v.wav [--music m.wav] [--mix mix.wav] [--words w.json] \
          [--video-s 35.2] [--range 30 45] [--json out.json]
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
# the energy onset (speech mask, -25 dB) precedes the aligned word start (breath / consonant attack): measured median
# over in-sync raw takes with their own TTS / Scribe words (tools/tests/test_lab_audio_detectors.py documents it)
WORD_END_SLACK_S = 0.25  # TTS / Scribe alignments end 0.04-0.13 s after the file end on intact takes (measured)
ONSET_BIAS_S = -0.03   # 12 corpus takes: -0.02..-0.04 s
AUTO, HUMAN = 'AUTO', 'HUMAN-LISTEN-PENDING'
TH = {'end_hot_db': -40.0, 'end_drop_db': 6.0, 'silence_dbfs': -50.0, 'silence_fail_s': 2.9, 'silence_human_s': 1.5,
      'clip_level': 0.999, 'clip_run': 3, 'peak_warn_dbfs': -1.0, 'plateau_run': 4, 'distort_human_per_s': 5.0,
      'distort_warn_per_s': 50.0, 'margin_fail_db': 12.0, 'margin_high_db': 24.0, 'jump_human_db': 10.0, 'jump_warn_db': 18.0,
      'jump_floor_dbfs': -45.0, 'desync_fail_s': 0.12, 'desync_warn_s': 0.06, 'wpm_fail': 210.0, 'wpm_warn': 204.0,
      'wpm_slow': 132.0, 'wpm_local': 240.0, 'dur_tol_s': 0.1, 'voice_tail_s': 0.15}


def F(did, cls, verdict, msg, data=None):
    return {'id': did, 'cls': cls, 'verdict': verdict, 'msg': msg, **({'data': data} if data is not None else {})}


def mono(x):
    return x.mean(axis=1) if getattr(x, 'ndim', 1) > 1 else x


def frame_db(x, sr, win):
    h = max(1, int(win * sr))
    k = len(x) // h
    if k == 0:
        return np.array([-120.0])
    return 20 * np.log10(np.sqrt(np.mean(x[:k * h].reshape(k, h) ** 2, axis=1)) + 1e-12)


# ------------------------------------------------------------------------------------------------ detectors
def cut_narration(voice, sr=SR, words=None):
    v = mono(voice)
    e = frame_db(v, sr, 0.01)
    hot = np.percentile(e, 99) - 30
    out = []
    if e[-3:].max() > hot:
        out.append(F('CUT_NARRATION', AUTO, 'FAIL', f'voice stem ends while speaking (last 30 ms {e[-3:].max():.0f} dBFS > {hot:.0f})'))
    if e[:2].max() > hot:
        out.append(F('CUT_NARRATION', AUTO, 'WARN', f'voice stem starts mid-sound (first 20 ms {e[:2].max():.0f} dBFS)'))
    dur = len(v) / sr
    if words and words[-1]['end'] > dur + WORD_END_SLACK_S:
        out.append(F('CUT_NARRATION', AUTO, 'FAIL', f'last word ends {words[-1]["end"]:.2f} s, audio ends {dur:.2f} s: the word is cut'))
    cuts, _ = AQ.check_cuts(v, words, sr)
    inw = [c for c in cuts if c['inside_word']]
    if inw:
        out.append(F('CUT_NARRATION', AUTO, 'FAIL', f'{len(inw)} hard cuts inside words', inw[:10]))
    elif cuts:
        out.append(F('CUT_NARRATION', AUTO, 'WARN', f'{len(cuts)} hard discontinuities (to/from digital silence) outside words', cuts[:10]))
    return out or [F('CUT_NARRATION', AUTO, 'PASS', 'voice starts and ends in silence, no hard cuts')]


def abrupt_end(mix, sr=SR, last_word_end=None, music=None):
    x = mono(mix)
    end = 20 * np.log10(np.sqrt(np.mean(x[-int(0.03 * sr):] ** 2)) + 1e-12)
    ref = 20 * np.log10(np.sqrt(np.mean(x[-int(1.0 * sr):-int(0.5 * sr)] ** 2)) + 1e-12) if len(x) > sr else end
    out = []
    if end > TH['end_hot_db'] and ref - end < TH['end_drop_db']:
        out.append(F('ABRUPT_END', AUTO, 'FAIL', f'mix ends hot without a fade: last 30 ms {end:.1f} dBFS vs {ref:.1f} dBFS 1.0-0.5 s before'))
    if last_word_end is not None and music is not None:
        m = frame_db(mono(music), sr, 0.05)
        alive = np.where(m > -50)[0]
        mend = (alive[-1] + 1) * 0.05 if alive.size else 0.0
        if mend < last_word_end + 0.2:
            out.append(F('ABRUPT_END', HUMAN, 'WARN', f'music stops at {mend:.2f} s, {mend - last_word_end:+.2f} s after the last word: listen if the ending breathes'))
    return out or [F('ABRUPT_END', AUTO, 'PASS', f'ending fades (last 30 ms {end:.1f} dBFS)')]


def long_silence(x, sr=SR):
    e = frame_db(mono(x), sr, 0.05)
    runs = [(a * 0.05, (b - a) * 0.05) for a, b in AQ.runs(e < TH['silence_dbfs'])]
    inner = [(round(t, 2), round(d, 2)) for t, d in runs if t > 0 and t + d < len(e) * 0.05 - 1e-6]
    fail = [r for r in inner if r[1] > TH['silence_fail_s']]
    hum = [r for r in inner if TH['silence_human_s'] < r[1] <= TH['silence_fail_s']]
    out = []
    if fail:
        out.append(F('LONG_SILENCE', AUTO, 'FAIL', f'{len(fail)} silences > {TH["silence_fail_s"]} s (owner rule: no silence > ~2.9 s)', fail))
    if hum:
        out.append(F('LONG_SILENCE', HUMAN, 'WARN', f'{len(hum)} silences of {TH["silence_human_s"]}-{TH["silence_fail_s"]} s: is each an intended beat?', hum))
    lead = runs[0][1] if runs and runs[0][0] == 0 else 0.0
    if lead > 0.5:
        out.append(F('LONG_SILENCE', AUTO, 'WARN', f'{lead:.2f} s of silence at the start (hook loses the first second)'))
    return out or [F('LONG_SILENCE', AUTO, 'PASS', f'no silence > {TH["silence_human_s"]} s inside the program')]


def clipping(x, sr=SR):
    a = np.abs(x).reshape(-1) if x.ndim == 1 else np.abs(x).max(axis=1)
    hot = a >= TH['clip_level']
    runs = [(s, e) for s, e in AQ.runs(hot) if e - s >= TH['clip_run']]
    pk = 20 * np.log10(a.max() + 1e-12)
    out = []
    if runs:
        out.append(F('CLIPPING', AUTO, 'FAIL', f'{len(runs)} clipped runs (>= {TH["clip_run"]} samples at full scale)',
                     [round(s / sr, 3) for s, _ in runs[:20]]))
    elif pk > TH['peak_warn_dbfs']:
        out.append(F('CLIPPING', AUTO, 'WARN', f'sample peak {pk:.2f} dBFS > {TH["peak_warn_dbfs"]} (true peak likely above the -1 dBTP limit)'))
    return out or [F('CLIPPING', AUTO, 'PASS', f'no clipping, sample peak {pk:.1f} dBFS')]


def distortion(x, sr=SR):
    """Flat tops below full scale: >= plateau_run consecutive samples equal within 1e-4 at a level > 0.1 that is also the
    block (50 ms) maximum. A clean signal (speech, music, sine) has rounded peaks."""
    a = mono(x)
    h = int(0.05 * sr)
    k = len(a) // h
    if k == 0:
        return [F('DISTORTION', AUTO, 'PASS', 'too short')]
    blk = np.abs(a[:k * h]).reshape(k, h)
    bmax = np.repeat(blk.max(axis=1), h)
    aa = np.abs(a[:k * h])
    flat = (np.abs(np.diff(aa, prepend=aa[0])) < 1e-4) & (aa > 0.1) & (aa >= 0.98 * bmax)
    n = sum(1 for s, e in AQ.runs(flat) if e - s >= TH['plateau_run'] - 1)
    rate = n / (len(a) / sr)
    if rate > TH['distort_warn_per_s']:
        return [F('DISTORTION', AUTO, 'WARN', f'{rate:.0f} flat-top plateaus / s: hard clipping baked in (then gained down)', {'runs': n})]
    if rate > TH['distort_human_per_s']:
        return [F('DISTORTION', HUMAN, 'WARN', f'{rate:.1f} flat-top plateaus / s: listen for distortion (could be a square-wave synth)', {'runs': n})]
    return [F('DISTORTION', AUTO, 'PASS', f'{rate:.1f} flat-top plateaus / s')]


def music_loud(voice, music, sr=SR, words=None):
    v16, m16 = AQ.resample(mono(voice), sr, AQ.ASR), AQ.resample(mono(music), sr, AQ.ASR)
    vdb, mdb = AQ.band_db(v16), AQ.band_db(m16)
    L = min(len(vdb), len(mdb))
    sm = AQ.speech_mask(vdb[:L], words, L)
    if not sm.any():
        return [F('MUSIC_LOUD', AUTO, 'WARN', 'no speech frames found')]
    d = (vdb[:L] - mdb[:L])[sm]
    prof = AQ.margin_profile(vdb[:L], mdb[:L], sm)
    med = float(np.median(d))
    low = [(t, round(x, 1)) for t, x in prof if x < TH['margin_fail_db']]
    data = {'median_db': round(med, 2), 'low_windows': low[:30]}
    if med < TH['margin_fail_db']:
        return [F('MUSIC_LOUD', AUTO, 'FAIL', f'music too loud: voice only {med:.1f} dB over music (median, speech band; min {TH["margin_fail_db"]})', data)]
    if low:
        return [F('MUSIC_LOUD', AUTO, 'WARN', f'median margin {med:.1f} dB but {len(low)} 0.5 s windows < {TH["margin_fail_db"]} dB', data)]
    if med > TH['margin_high_db']:
        return [F('MUSIC_LOUD', HUMAN, 'WARN', f'margin {med:.1f} dB > {TH["margin_high_db"]}: music may be inaudible on a phone', data)]
    return [F('MUSIC_LOUD', AUTO, 'PASS', f'voice {med:.1f} dB over music (median)', data)]


def level_jumps(x, sr=SR, label='mix'):
    a = mono(x)
    h = int(0.1 * sr)
    k = len(a) // h
    if k < 8:
        return [F('LEVEL_JUMP', AUTO, 'PASS', 'too short')]
    p = np.mean(a[:k * h].reshape(k, h) ** 2, axis=1)
    lv = 10 * np.log10(np.convolve(p, np.ones(4) / 4, mode='valid') + 1e-12)   # 400 ms windows, 100 ms hop
    j = lv[4:] - lv[:-4]                                                      # next window vs previous (non-overlapping)
    both = (lv[4:] > TH['jump_floor_dbfs']) & (lv[:-4] > TH['jump_floor_dbfs'])
    big = np.abs(j) * both
    ev = lambda thr: [(round((i + 4) * 0.1, 1), round(float(j[i]), 1)) for i in np.where(big > thr)[0]]
    warn, hum = ev(TH['jump_warn_db']), ev(TH['jump_human_db'])
    if warn:
        return [F('LEVEL_JUMP', AUTO, 'WARN', f'{label}: {len(warn)} level jumps > {TH["jump_warn_db"]} dB between loud 400 ms windows', warn[:20])]
    if hum:
        return [F('LEVEL_JUMP', HUMAN, 'WARN', f'{label}: {len(hum)} level jumps > {TH["jump_human_db"]} dB: intended accent or a mix error?', hum[:20])]
    return [F('LEVEL_JUMP', AUTO, 'PASS', f'no level jump > {TH["jump_human_db"]} dB')]


def av_desync(audio, words, sr=SR, max_lag=0.5):
    a = mono(audio)
    dur = len(a) / sr
    if not words:
        return [F('AV_DESYNC', HUMAN, 'WARN', 'no words JSON: sync not measurable')]
    if words[-1]['end'] > dur + WORD_END_SLACK_S:
        return [F('AV_DESYNC', AUTO, 'FAIL', f'words run to {words[-1]["end"]:.2f} s but the audio is {dur:.2f} s: wrong take or timeline')]
    vdb = AQ.band_db(AQ.resample(a, sr, AQ.ASR))
    sm = AQ.speech_mask(vdb, None, len(vdb))
    # phrase onsets in the audio (speech after >= 0.15 s of non-speech) vs word starts after a >= 0.1 s word gap
    aon = [s_ * AQ.HOP for s_, e_ in AQ.runs(sm) if s_ == 0 or not sm[max(0, s_ - 15):s_].any()]
    won = [w['start'] for i, w in enumerate(words) if i == 0 or w['start'] - words[i - 1]['end'] >= 0.1]
    pairs = []
    for i, x in enumerate(aon):            # mutual nearest neighbours only (no in-phrase word gap is matched to a phrase)
        if not won:
            break
        j = int(np.argmin([abs(x - t) for t in won]))
        k = int(np.argmin([abs(y - won[j]) for y in aon]))
        if k == i and abs(x - won[j]) <= max_lag:
            pairs.append(x - won[j] - ONSET_BIAS_S)
    if len(pairs) < 3:
        return [F('AV_DESYNC', HUMAN, 'WARN', f'only {len(pairs)} phrase onsets matched: check sync by eye')]
    off = np.array(pairs)
    lag = float(np.median(off))
    mad = float(np.median(np.abs(off - lag)))
    peak, prom = 1.0 - min(1.0, mad / 0.1), float(len(pairs))
    data = {'lag_s': round(lag, 3), 'mad_s': round(mad, 3), 'pairs': len(pairs)}
    if mad > 0.08:
        return [F('AV_DESYNC', HUMAN, 'WARN', f'phrase onsets scatter {mad * 1000:.0f} ms around {lag * 1000:+.0f} ms (MAD): check sync by eye', data)]
    if abs(lag) > TH['desync_fail_s']:
        return [F('AV_DESYNC', AUTO, 'FAIL', f'audio is {lag * 1000:+.0f} ms vs the words timeline (limit {TH["desync_fail_s"] * 1000:.0f} ms): subtitles / cuts out of sync', data)]
    if abs(lag) > TH['desync_warn_s']:
        return [F('AV_DESYNC', AUTO, 'WARN', f'audio {lag * 1000:+.0f} ms vs the words timeline', data)]
    return [F('AV_DESYNC', AUTO, 'PASS', f'in sync ({lag * 1000:+.0f} ms median over {len(pairs)} phrase onsets, MAD {mad * 1000:.0f} ms)', data)]


def too_fast(words):
    if not words or len(words) < 5:
        return [F('TOO_FAST', HUMAN, 'WARN', 'no words JSON: pace not measured')]
    span = words[-1]['end'] - words[0]['start']
    wpm = 60 * len(words) / max(span, 1e-6)
    st = np.array([w['start'] for w in words])
    loc = []
    for t in np.arange(words[0]['start'], words[-1]['end'] - 5 + 1e-9, 0.5):
        c = int(np.sum((st >= t) & (st < t + 5)))
        if c * 12 > TH['wpm_local']:
            loc.append((round(float(t), 1), c * 12))
    data = {'wpm': round(wpm, 1), 'fast_windows': loc[:20]}
    if wpm > TH['wpm_fail']:
        return [F('TOO_FAST', AUTO, 'FAIL', f'narration {wpm:.0f} WPM > {TH["wpm_fail"]:.0f} (Nathaniel approved reference: 204)', data)]
    if wpm > TH['wpm_warn']:
        return [F('TOO_FAST', AUTO, 'WARN', f'narration {wpm:.0f} WPM > {TH["wpm_warn"]:.0f} (3.4 w/s)', data)]
    if loc:
        return [F('TOO_FAST', AUTO, 'WARN', f'{len(loc)} 5 s windows above {TH["wpm_local"]:.0f} WPM (overall {wpm:.0f})', data)]
    if wpm < TH['wpm_slow']:
        return [F('TOO_FAST', AUTO, 'WARN', f'narration {wpm:.0f} WPM < {TH["wpm_slow"]:.0f}: drags (2.2 w/s)', data)]
    return [F('TOO_FAST', AUTO, 'PASS', f'{wpm:.0f} WPM', data)]


def duration(audio_s, video_s=None, rng=None, last_word_end=None):
    out = []
    if video_s is not None and abs(audio_s - video_s) > TH['dur_tol_s']:
        out.append(F('DURATION', AUTO, 'FAIL', f'audio {audio_s:.2f} s vs video {video_s:.2f} s (tolerance {TH["dur_tol_s"]} s)'))
    prog = video_s if video_s is not None else audio_s
    if rng and not (rng[0] <= prog <= rng[1]):
        out.append(F('DURATION', AUTO, 'FAIL', f'program {prog:.2f} s outside the target {rng[0]}-{rng[1]} s'))
    if last_word_end is not None and last_word_end > prog - TH['voice_tail_s']:
        out.append(F('DURATION', AUTO, 'FAIL', f'last word ends {last_word_end:.2f} s, program {prog:.2f} s: < {TH["voice_tail_s"]} s tail (voice cut risk)'))
    return out or [F('DURATION', AUTO, 'PASS', f'program {prog:.2f} s')]


# ------------------------------------------------------------------------------------------------ runner
def run_all(voice=None, music=None, mix=None, words=None, video_s=None, rng=None, sr=SR):
    R = []
    lw = words[-1]['end'] if words else None
    if voice is not None:
        R += cut_narration(voice, sr, words)
        R += av_desync(voice, words, sr) if words else []
    if voice is not None and music is not None:
        R += music_loud(voice, music, sr, words)
    if mix is not None:
        R += abrupt_end(mix, sr, lw, music)
        R += long_silence(mix, sr) + clipping(mix, sr) + distortion(mix, sr)
        # level jumps are judged on the BED (music + sfx): speech phrases entering over a quiet bed are not jumps
        if music is not None:
            R += level_jumps(music, sr, 'music stem')
        elif voice is not None:
            res, _, _, _ = AQ.estimate_music_from_mix(mono(mix), mono(voice))
            R += level_jumps(res, sr, 'bed estimated as mix - voice')
        else:
            R += level_jumps(mix, sr, 'mix (no stems: speech onsets may be flagged)')
        if voice is None and words:
            R += av_desync(mix, words, sr)
    if words:
        R += too_fast(words)
    ref = mix if mix is not None else voice
    if ref is not None:
        R += duration(len(ref) / sr, video_s, rng, lw)
    return R


def summary(R):
    c = {'AUTO_FAIL': 0, 'AUTO_WARN': 0, 'HUMAN': 0, 'PASS': 0}
    for f in R:
        if f['cls'] == HUMAN:
            c['HUMAN'] += 1
        elif f['verdict'] == 'FAIL':
            c['AUTO_FAIL'] += 1
        elif f['verdict'] == 'WARN':
            c['AUTO_WARN'] += 1
        else:
            c['PASS'] += 1
    return c


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--voice'); ap.add_argument('--music'); ap.add_argument('--mix'); ap.add_argument('--words')
    ap.add_argument('--video-s', type=float); ap.add_argument('--range', type=float, nargs=2); ap.add_argument('--json')
    a = ap.parse_args(argv)
    ld = lambda p, ch=1: AQ.load(p, SR, ch) if p else None
    R = run_all(ld(a.voice), ld(a.music), ld(a.mix, 2), AQ.load_words(a.words) if a.words else None, a.video_s, a.range)
    rep = {'tool': 'E2A audio_detectors (lab)', 'summary': summary(R), 'findings': R, 'thresholds': TH}
    if a.json:
        json.dump(rep, open(a.json, 'w'), indent=1, default=float)
    for f in R:
        print(f"{f['cls']:22s} {f['verdict']:5s} {f['id']:14s} {f['msg']}")
    print(rep['summary'])
    return 1 if rep['summary']['AUTO_FAIL'] else 0


if __name__ == '__main__':
    sys.exit(main())
