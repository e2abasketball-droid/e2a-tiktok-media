#!/usr/bin/env python3
"""Mix dropout fix (E2A Learn V004, 2026-12-20), companion of mix_dropout_audit.py. Audio only, 0 credits, no new voice.

Each A-DROPOUT is a narration pause that meets a hole of the intro pad in the E2A bed (see mix_dropout_audit.py). The
voice is NOT touched: the fix fills the hole of the MUSIC only, the way a legato pad would, with the bed's own sound:

  fill(t) = g * music(t - D)      added to the master inside the hole (raised-cosine ramps of --ramp s on both sides)

  D  one beat (or the smallest beat multiple whose shifted window holds no hole): the pad sustain of the same bar, on the
     same rhythmic grid (beat estimated from the bed envelope, --beat to force it).
  g  the bed gain in the master around that moment (sidechain ducking + loudness gain), least squares of master vs music
     over the music-only 10 ms frames within +-0.8 s (frames where master and music correlate >= 0.95 at lag 0).

Nothing else changes: outside the windows the output PCM is identical to the decoded master; same length.

  python3 learn/tools/mix_dropout_fix.py --master master.mp4 --music public/e2alNNN/music.mp3 --audit audit.json \
      --out fixed.wav [--report fix.json]
"""
import argparse, json, sys, os, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mix_dropout_audit import load, env_db, find_dropouts, SR, WIN  # noqa: E402


def estimate_beat(music, t0=0.5, t1=12.0, lo=0.25, hi=1.0):
    """Beat period (s) from the autocorrelation of the bed's 10 ms envelope in the intro."""
    e = env_db(music[int(t0 * SR):int(t1 * SR)])
    e = np.clip(e, -70, None)
    e = e - e.mean()
    ac = np.correlate(e, e, 'full')[len(e) - 1:]
    a, b = int(lo / WIN), int(hi / WIN)
    k = a + int(np.argmax(ac[a:b]))
    return k * WIN


def estimate_lag(master, music, t0=0.3, t1=2.4, max_lag=0.1):
    """Samples by which the bed is delayed in the master (decoder priming): master(t) ~ g*music(t - lag).
    Measured on the intro card (music only, before the first word)."""
    L = int(max_lag * SR)
    a = master[int(t0 * SR):int(t1 * SR)].astype(np.float64)
    b = music[max(0, int(t0 * SR) - L):int(t1 * SR) + L].astype(np.float64)
    off = int(t0 * SR) - max(0, int(t0 * SR) - L)
    c = np.correlate(b, a, 'valid')
    k = int(np.argmax(np.abs(c)))
    seg = b[k:k + len(a)]
    corr = float(c[k] / (np.sqrt((a ** 2).sum() * (seg ** 2).sum()) + 1e-12))
    return off - k, corr


def music_gain(master, music, t0, t1, span=0.8, min_corr=0.95, frame=0.01):
    """g such that master ~= g*music on music-only frames around [t0, t1] (the hole itself excluded)."""
    n = int(frame * SR)
    a, b = max(0, int((t0 - span) * SR)), min(len(master), len(music), int((t1 + span) * SR))
    num = den = 0.0
    used = 0
    for i in range(a, b - n, n):
        if int(t0 * SR) - n <= i <= int(t1 * SR):
            continue
        x, y = master[i:i + n].astype(np.float64), music[i:i + n].astype(np.float64)
        ey = (y ** 2).sum()
        if ey < n * 10 ** (-60 / 10):
            continue
        c = (x * y).sum() / (np.sqrt((x ** 2).sum() * ey) + 1e-12)
        if c >= min_corr:
            num += (x * y).sum()
            den += ey
            used += 1
    return (num / den if den > 0 else None), used


def window(n_total, i0, i1, ramp):
    w = np.zeros(n_total)
    r = int(ramp * SR)
    a, b = max(0, i0 - r), min(n_total, i1 + r)
    w[i0:i1] = 1.0
    if i0 > a:
        w[a:i0] = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, i0 - a))
    if b > i1:
        w[i1:b] = 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, b - i1))
    return w, a, b


def click_score(x, t0, t1):
    """Peak of the 2nd difference (HF transient) inside [t0,t1] relative to the 95th percentile of the 1 s around it (dB)."""
    d = np.abs(np.diff(x.astype(np.float64), 2))
    i0, i1 = int(t0 * SR), int(t1 * SR)
    a, b = max(0, i0 - SR // 2), min(len(d), i1 + SR // 2)
    base = np.percentile(d[a:b], 95) + 1e-9
    return round(float(20 * np.log10(d[i0:i1].max() / base + 1e-12)), 1) if i1 > i0 else None


def fix(master, music, dropouts, beat=None, ramp=0.06, pad=0.03, gmax=4.0):
    y = master.astype(np.float64).copy()
    menv = env_db(music)
    beat = beat or estimate_beat(music)
    out = []
    for d in dropouts:
        t0, t1 = d['t'] - pad, d['end'] + pad
        g, used = music_gain(master, music, d['t'], d['end'])
        rec = {'t': d['t'], 'end': d['end'], 'beat_s': round(beat, 4), 'gain': None if g is None else round(float(g), 4),
               'frames_used': used}
        if g is None or not (0 < g < gmax):
            rec['status'] = 'skipped: no music-only frames to measure the bed gain'
            out.append(rec)
            continue
        ctx = float(np.median(menv[max(0, int(t0 / WIN) - 100):int(t1 / WIN) + 100]))
        D = None
        for k in range(1, 9):
            s0, s1 = t0 - k * beat - ramp, t1 - k * beat + ramp
            if s0 < 0:
                break
            seg = menv[int(s0 / WIN):int(s1 / WIN)]
            if len(seg) and seg.min() > ctx - 10:
                D = k * beat
                break
        if D is None:
            rec['status'] = 'skipped: no hole-free bed window one to eight beats earlier'
            out.append(rec)
            continue
        i0, i1 = int(t0 * SR), int(t1 * SR)
        w, a, b = window(len(y), i0, i1, ramp)
        sh = int(round(D * SR))
        fill = np.zeros(b - a)
        src = music[a - sh:b - sh].astype(np.float64)
        fill[:len(src)] = src
        y[a:b] += g * w[a:b] * fill
        rec.update({'shift_s': round(D, 4), 'window': [round(a / SR, 3), round(b / SR, 3)], 'status': 'filled'})
        out.append(rec)
    return y.astype(np.float32), out


def write_wav(y, path):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le',
                    path], input=np.ascontiguousarray(y, dtype=np.float32).tobytes(), check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--master', required=True)
    ap.add_argument('--music', required=True)
    ap.add_argument('--audit', help='mix_dropout_audit.py --json output (default: detect here with the audit defaults)')
    ap.add_argument('--start', type=float, default=0.0)
    ap.add_argument('--end', type=float)
    ap.add_argument('--only', type=float, nargs='*', help='fix only the dropouts that start at these seconds (+-0.05)')
    ap.add_argument('--beat', type=float)
    ap.add_argument('--out', required=True)
    ap.add_argument('--report')
    a = ap.parse_args()
    m = load(a.master)
    mu = load(a.music)
    if len(mu) < len(m):
        mu = np.concatenate([mu, np.zeros(len(m) - len(mu), np.float32)])
    lag, lag_corr = estimate_lag(m, mu)
    if lag > 0:
        mu = np.concatenate([np.zeros(lag, np.float32), mu])
    elif lag < 0:
        mu = mu[-lag:]
    if len(mu) < len(m):
        mu = np.concatenate([mu, np.zeros(len(m) - len(mu), np.float32)])
    mu = mu[:len(m)]
    if a.audit:
        drops = json.load(open(a.audit))['dropouts']
    else:
        drops = find_dropouts(env_db(m), start_s=a.start, end_s=a.end)
    if a.only:
        drops = [d for d in drops if any(abs(d['t'] - t) <= 0.05 for t in a.only)]
    # adjacent runs (< 0.25 s apart) are one hole: merge
    merged = []
    for d in sorted(drops, key=lambda d: d['t']):
        if merged and d['t'] - merged[-1]['end'] < 0.25:
            merged[-1]['end'] = d['end']
        else:
            merged.append(dict(t=d['t'], end=d['end']))
    y, recs = fix(m, mu, merged, a.beat)
    after = env_db(y)
    for r in recs:
        i0, i1 = int(r['t'] / WIN), int(r['end'] / WIN)
        r['before_mean_db'] = round(float(env_db(m)[i0:i1].mean()), 1)
        r['after_mean_db'] = round(float(after[i0:i1].mean()), 1)
        r['after_min_db'] = round(float(after[i0:i1].min()), 1)
        r['click_before_db'] = click_score(m, r['t'] - 0.1, r['end'] + 0.1)
        r['click_after_db'] = click_score(y, r['t'] - 0.1, r['end'] + 0.1)
    touched = np.zeros(len(m), bool)
    for r in recs:
        if r['status'] == 'filled':
            touched[int(r['window'][0] * SR):int(r['window'][1] * SR)] = True
    same_outside = bool(np.array_equal(y[~touched], m[~touched]))
    write_wav(y, a.out)
    rep = {'master': a.master, 'music': a.music, 'out': a.out, 'music_lag_samples': lag, 'music_lag_corr': round(lag_corr, 4), 'samples': len(y), 'identical_outside_windows': same_outside,
           'fixes': recs}
    for r in recs:
        print(f"{r['t']:7.2f}-{r['end']:.2f}  {r['status']:<10} g={r['gain']} D={r.get('shift_s')}  "
              f"{r.get('before_mean_db')} -> {r.get('after_mean_db')} dB (min {r.get('after_min_db')})  click {r.get('click_before_db')} -> {r.get('click_after_db')}")
    print('music lag', lag, 'samples, corr', round(lag_corr, 4), '| identical outside windows:', same_outside)
    if a.report:
        json.dump(rep, open(a.report, 'w'), indent=1)


if __name__ == '__main__':
    main()
