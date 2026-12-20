#!/usr/bin/env python3
"""Objective evidence for a human listening gate (E2A Learn V004, 2026-12-20). Nobody here can hear: this measures.

For one audio file and one point (a voice cut, a level dip...) it writes a review clip and a JSON of:
  - envelope      10 ms RMS (dBFS) from point-0.5 s to point+0.5 s
  - short_term    EBU R128 short-term (3 s) and momentary (0.4 s) loudness every 0.1 s over the clip
  - silences      ffmpeg silencedetect (-45 dB, 80 ms) inside the clip
  - clicks        samples where the 2nd difference exceeds 6x the clip's 99.5th percentile (HF transients)
  - jumps         10 ms windows whose level changes by >= 20 dB from the previous one (abrupt starts / stops)
  - flatness      spectral flatness (0 tonal .. 1 noise) of 40 ms frames around the point
  - pause_at_point  length of the low-level gap (< -45 dBFS) that contains / is nearest to the point
For a whole file (--mix) it also reports speech vs pause loudness using the narration words (props words):
  speech_lufs   median momentary loudness inside words, pause_lufs   median inside pauses >= 0.5 s,
  speech_over_pause_lu = the voice-to-bed contrast a listener hears.

  python3 learn/tools/audio_review.py audio.wav --point 14.2 --clip-start 10.5 --clip-len 8 --clip out.wav --json out.json
  python3 learn/tools/audio_review.py audio.wav --mix --props props.json --json mix.json
"""
import argparse, json, re, subprocess, sys
import numpy as np

SR = 48000


def load(path, ss=None, t=None, sr=SR):
    cmd = ['ffmpeg', '-nostdin', '-v', 'error']
    if ss is not None:
        cmd += ['-ss', f'{ss:.3f}']
    if t is not None:
        cmd += ['-t', f'{t:.3f}']
    cmd += ['-i', path, '-vn', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32).astype(np.float64)


def env_db(x, win=0.01):
    n = int(win * SR)
    m = len(x) // n
    return 20 * np.log10(np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1)) + 1e-9)


def ebur_series(path, ss=None, t=None):
    cmd = ['ffmpeg', '-nostdin', '-hide_banner']
    if ss is not None:
        cmd += ['-ss', f'{ss:.3f}']
    if t is not None:
        cmd += ['-t', f'{t:.3f}']
    cmd += ['-i', path, '-vn', '-af', 'ebur128=framelog=info', '-f', 'null', '-']
    err = subprocess.run(cmd, capture_output=True, text=True).stderr
    rows = re.findall(r't:\s*([\d.]+)\s+TARGET:.*?M:\s*(-?[\d.]+|-inf)\s+S:\s*(-?[\d.]+|-inf)', err)
    f = lambda v: None if 'inf' in v else float(v)
    return [(float(t_), f(m), f(s)) for t_, m, s in rows]


def silences(path, ss, t, db=-45, d=0.08):
    err = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-ss', f'{ss:.3f}', '-t', f'{t:.3f}', '-i', path, '-vn', '-af',
                          f'silencedetect=n={db}dB:d={d}', '-f', 'null', '-'], capture_output=True, text=True).stderr
    st = [float(v) for v in re.findall(r'silence_start: (-?[\d.]+)', err)]
    en = [float(v) for v in re.findall(r'silence_end: ([\d.]+)', err)]
    return [[round(ss + a, 3), round(ss + b, 3), round(b - a, 3)] for a, b in zip(st, en)]


def clicks(x, t0, k=6.0):
    d = np.abs(np.diff(x, 2))
    thr = k * (np.percentile(d, 99.5) + 1e-9)
    idx = np.where(d > thr)[0]
    out, last = [], -SR
    for i in idx:
        if i - last > SR // 100:
            out.append(round(t0 + i / SR, 4))
        last = i
    return out


def jumps(e, t0, step=20.0, win=0.01):
    de = np.diff(e)
    return [{'t': round(t0 + (i + 1) * win, 3), 'from_db': round(float(e[i]), 1), 'to_db': round(float(e[i + 1]), 1)}
            for i in np.where(np.abs(de) >= step)[0]]


def flatness(x, t0, point, span=0.3, frame=0.04):
    n = int(frame * SR)
    out = []
    for c in np.arange(point - span, point + span, frame):
        i = int((c - t0) * SR)
        if i < 0 or i + n > len(x):
            continue
        s = np.abs(np.fft.rfft(x[i:i + n] * np.hanning(n))) ** 2 + 1e-12
        out.append([round(float(c), 3), round(float(np.exp(np.mean(np.log(s))) / np.mean(s)), 3),
                    round(float(10 * np.log10(np.mean(s))), 1)])
    return out


def pause_at(e, t0, point, thr=-45.0, win=0.01):
    i = int((point - t0) / win)
    i = min(max(i, 0), len(e) - 1)
    low = e < thr
    if not low[i]:
        cand = np.where(low)[0]
        if not len(cand):
            return None
        i = int(cand[np.argmin(np.abs(cand - i))])
    a = i
    while a > 0 and low[a - 1]:
        a -= 1
    b = i
    while b < len(e) - 1 and low[b + 1]:
        b += 1
    return {'start': round(t0 + a * win, 3), 'end': round(t0 + (b + 1) * win, 3), 'ms': int(round((b + 1 - a) * win * 1000)),
            'min_db': round(float(e[a:b + 1].min()), 1)}


def review_point(path, point, clip_start, clip_len, clip=None):
    x = load(path, clip_start, clip_len)
    e = env_db(x)
    lo, hi = int((point - 0.5 - clip_start) / 0.01), int((point + 0.5 - clip_start) / 0.01)
    rep = {
        'file': path, 'point': point, 'clip': [clip_start, clip_len],
        'envelope_db': [[round(clip_start + i * 0.01, 2), round(float(e[i]), 1)] for i in range(max(0, lo), min(len(e), hi))],
        'short_term': [[round(clip_start + t, 2), m, s] for t, m, s in ebur_series(path, clip_start, clip_len)],
        'silences': silences(path, clip_start, clip_len),
        'clicks': clicks(x, clip_start),
        'jumps_20db': jumps(e, clip_start),
        'flatness': flatness(x, clip_start, point),
        'pause_at_point': pause_at(e, clip_start, point),
    }
    if clip:
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{clip_start:.3f}', '-t', f'{clip_len:.3f}', '-i', path,
                        '-vn', '-ac', '1', '-ar', str(SR), '-c:a', 'pcm_s16le', clip], check=True)
        rep['clip_file'] = clip
    return rep


def review_mix(path, words):
    ser = ebur_series(path)
    t = np.array([r[0] for r in ser])
    m = np.array([r[1] if r[1] is not None else -70 for r in ser])
    inword = np.zeros(len(t), bool)
    for w in words:
        inword |= (t >= w['start'] + 0.2) & (t <= w['end'] + 0.2)     # momentary window is 0.4 s: centre it
    gaps = [(a['end'], b['start']) for a, b in zip(words, words[1:]) if b['start'] - a['end'] >= 0.5]
    inpause = np.zeros(len(t), bool)
    for a, b in gaps:
        inpause |= (t >= a + 0.4) & (t <= b)
    sp, pa = float(np.median(m[inword])), float(np.median(m[inpause])) if inpause.any() else None
    x = load(path)
    e = env_db(x)
    return {'file': path, 'speech_lufs_momentary_median': round(sp, 1),
            'pause_lufs_momentary_median': None if pa is None else round(pa, 1),
            'speech_over_pause_lu': None if pa is None else round(sp - pa, 1), 'pauses_ge_0_5s': len(gaps),
            'env_p05_p50_p95_db': [round(float(v), 1) for v in np.percentile(e, [5, 50, 95])]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('audio')
    ap.add_argument('--point', type=float)
    ap.add_argument('--clip-start', type=float)
    ap.add_argument('--clip-len', type=float, default=8.0)
    ap.add_argument('--clip')
    ap.add_argument('--mix', action='store_true')
    ap.add_argument('--props')
    ap.add_argument('--json')
    a = ap.parse_args()
    if a.mix:
        p = json.load(open(a.props))
        rep = review_mix(a.audio, p.get('episode', p)['words'])
    else:
        cs = a.clip_start if a.clip_start is not None else max(0.0, a.point - a.clip_len / 2)
        rep = review_point(a.audio, a.point, cs, a.clip_len, a.clip)
    if a.json:
        json.dump(rep, open(a.json, 'w'), indent=1)
    short = {k: v for k, v in rep.items() if k not in ('envelope_db', 'short_term', 'flatness')}
    print(json.dumps(short, indent=1))


if __name__ == '__main__':
    sys.exit(main())
