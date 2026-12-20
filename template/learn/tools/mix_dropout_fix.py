#!/usr/bin/env python3
"""Mix dropout fix (E2A Learn V004, 2026-12-20), companion of mix_dropout_audit.py. Audio only, 0 credits, no new voice.

Each A-DROPOUT is a narration pause that meets a hole of the intro pad in the E2A bed (see mix_dropout_audit.py). The
voice is NOT touched: the fix fills the hole of the MUSIC only, the way a legato pad would, with the bed's own sound:

  fill(t) = g * music(t - D)      added to the master inside the hole (raised-cosine ramps of --ramp s on both sides)

  D  0.3-1.6 s: the bed window D earlier must hold no hole and no transient (no drum hit moved off its beat), and the
     0.25 s before it must sound like the 0.25 s before the hole (log-spectrum correlation): the same pad chord.
  g  the bed gain in the master around that moment (sidechain ducking + loudness gain), least squares of master vs music
     over the music-only 10 ms frames within +-0.8 s (then +-2 s, +-4 s) (frames where master and music correlate >= 0.95).
  cap  the filled hole is never louder than the quietest normal bed around it (10th percentile of the master's 10 ms
     levels within +-3 s, holes excluded) minus 1 dB: a pause should sound like the other pauses, not like a swell.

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


def _lag_one(master, music, t0, t1, L):
    a = master[int(t0 * SR):int(t1 * SR)].astype(np.float64)
    b = music[max(0, int(t0 * SR) - L):int(t1 * SR) + L].astype(np.float64)
    off = int(t0 * SR) - max(0, int(t0 * SR) - L)
    c = np.correlate(b, a, 'valid')
    k = int(np.argmax(np.abs(c)))
    seg = b[k:k + len(a)]
    return off - k, float(c[k] / (np.sqrt((a ** 2).sum() * (seg ** 2).sum()) + 1e-12))


def estimate_lag(master, music, t0=0.3, t1=2.4, max_lag=0.1, win=0.4):
    """Samples by which the bed is delayed in the master (decoder priming): master(t) ~ g*music(t - lag).
    Measured on the intro card (music only, before the first word) in 0.4 s windows: the lag of the best-correlated
    window wins (an intro sting or a breath in one window does not spoil it)."""
    L = int(max_lag * SR)
    res = [_lag_one(master, music, s, s + win, L) for s in np.arange(t0, max(t0 + win, t1) - win + 1e-9, win / 2)]
    lag, corr = max(res, key=lambda r: r[1])
    return lag, corr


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


def spec(x, n=2048):
    if len(x) < n:
        x = np.pad(x, (0, n - len(x)))
    fr = [np.abs(np.fft.rfft(x[i:i + n] * np.hanning(n))) for i in range(0, len(x) - n + 1, n // 2)]
    return np.log10(np.mean(fr, 0)[:400] + 1e-9)          # 0-9.4 kHz


def hf_crest(x):
    x = x.astype(np.float64)
    r = np.sqrt(np.mean(x ** 2)) + 1e-12
    return float(np.abs(np.diff(x, 2)).max() / r)


def choose_shift(music, menv, t0, t1, ramp, lo=0.3, hi=1.6, step=0.01, ctx_s=1.0, look=0.25, max_crest=8.0):
    """Shift D for the fill: the bed window D earlier must hold no hole and no transient (drum hit) and sound like the
    bed just before the hole (log-spectrum correlation of the 0.25 s before the hole with the 0.25 s before the source)."""
    ctx = float(np.median(menv[max(0, int((t0 - ctx_s) / WIN)):int((t1 + ctx_s) / WIN)]))
    ref = music[max(0, int((t0 - look) * SR)):int(t0 * SR)].astype(np.float64)
    sr_ = spec(ref)
    best, bestD = -2.0, None
    for D in np.arange(lo, hi + 1e-9, step):
        s0, s1 = t0 - D - ramp, t1 - D + ramp
        if s0 - look < 0:
            break
        seg = menv[int(s0 / WIN):int(s1 / WIN)]
        if not len(seg) or seg.min() < ctx - 10:
            continue
        src = music[int(s0 * SR):int(s1 * SR)]
        if hf_crest(src) > max_crest:          # a sustained pad sits at 3-5; a drum hit or pluck attack at 12-20
            continue
        c = float(np.corrcoef(sr_, spec(music[int((t0 - D - look) * SR):int((t0 - D) * SR)].astype(np.float64)))[0, 1])
        if c > best:
            best, bestD = c, round(float(D), 3)
    return bestD


def bed_reference(menv_master, t0, t1, span=3.0, floor=-55.0):
    """Quietest normal level of the master around the hole (10th percentile of the 10 ms levels within +-span s, holes
    excluded): a pause with the bed playing. The fill must not be louder than this."""
    a, b = max(0, int((t0 - span) / WIN)), int((t1 + span) / WIN)
    seg = menv_master[a:b]
    seg = seg[seg > floor]
    return float(np.percentile(seg, 10)) if len(seg) else None


def fix(master, music, dropouts, beat=None, ramp=0.06, pad=0.03, gmax=10.0, spans=(0.8, 2.0, 4.0), headroom=1.0):
    y = master.astype(np.float64).copy()
    menv = env_db(music)
    xenv = env_db(master)
    beat = beat or estimate_beat(music)
    out = []
    for d in dropouts:
        t0, t1 = d['t'] - pad, d['end'] + pad
        g, used, span = None, 0, None
        for sp in spans:                     # widen the search for music-only frames when the hole sits between words
            g, used = music_gain(master, music, d['t'], d['end'], span=sp)
            if g is not None and 0 < g < gmax:
                span = sp
                break
        rec = {'t': d['t'], 'end': d['end'], 'beat_s': round(beat, 4), 'gain': None if g is None else round(float(g), 4),
               'frames_used': used, 'gain_span_s': span}
        if span is None:
            rec['status'] = 'skipped: no music-only frames to measure the bed gain'
            out.append(rec)
            continue
        D = choose_shift(music, menv, t0, t1, ramp)
        if D is None:
            rec['status'] = 'skipped: no hole-free, transient-free bed window 0.3-1.6 s earlier'
            out.append(rec)
            continue
        i0, i1 = int(t0 * SR), int(t1 * SR)
        w, a, b = window(len(y), i0, i1, ramp)
        sh = int(round(D * SR))
        fill = np.zeros(b - a)
        src = music[a - sh:b - sh].astype(np.float64)
        fill[:len(src)] = src
        fill *= g * w[a:b]
        # level cap: the filled hole may not be louder than the quietest normal bed around it (minus headroom)
        ref = bed_reference(xenv, d['t'], d['end'])
        core = fill[i0 - a:i1 - a]
        lvl = float(20 * np.log10(np.sqrt(np.mean(core ** 2)) + 1e-12)) if len(core) else -120.0
        scale = 1.0
        if ref is not None and lvl > ref - headroom:
            scale = 10 ** ((ref - headroom - lvl) / 20)
            fill *= scale
        y[a:b] += fill
        rec.update({'shift_s': round(D, 4), 'window': [round(a / SR, 3), round(b / SR, 3)], 'status': 'filled',
                    '_apply': {'i0': i0, 'i1': i1, 'sh': sh, 'g': float(g), 'scale': float(scale), 'ramp': ramp},
                    'bed_ref_db': None if ref is None else round(ref, 1), 'fill_db': round(lvl + 20 * np.log10(scale), 1),
                    'cap_scale_db': round(20 * np.log10(scale), 1)})
        out.append(rec)
    return y.astype(np.float32), out


def apply_fills(master_ch, music_ch, recs):
    """Same fills on every channel of a multi-channel master (stereo masters: 049, 051): gain, shift, window and cap come
    from the mono analysis, the bed comes from the matching music channel."""
    y = master_ch.astype(np.float64).copy()
    for r in recs:
        p = r.get('_apply')
        if not p:
            continue
        w, a, b = window(y.shape[0], p['i0'], p['i1'], p['ramp'])
        for c in range(y.shape[1]):
            src = music_ch[a - p['sh']:b - p['sh'], min(c, music_ch.shape[1] - 1)].astype(np.float64)
            fill = np.zeros(b - a)
            fill[:len(src)] = src
            y[a:b, c] += fill * p['g'] * p['scale'] * w[a:b]
    return y.astype(np.float32)


def load_ch(path, ch):
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-i', path, '-vn', '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-']
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32)
    return x.reshape(-1, ch).copy()


def channels(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries', 'stream=channels', '-of', 'csv=p=0',
                          path], capture_output=True, text=True).stdout.strip()
    return int(out or 1)


def write_wav(y, path):
    y = np.asarray(y, dtype=np.float32)
    ch = 1 if y.ndim == 1 else y.shape[1]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-c:a', 'pcm_s24le',
                    path], input=np.ascontiguousarray(y).tobytes(), check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--master', required=True)
    ap.add_argument('--music', required=True)
    ap.add_argument('--audit', help='mix_dropout_audit.py --json output (default: detect here with the audit defaults)')
    ap.add_argument('--start', type=float, default=0.0)
    ap.add_argument('--end', type=float)
    ap.add_argument('--only', type=float, nargs='*', help='fix only the dropouts that start at these seconds (+-0.05)')
    ap.add_argument('--beat', type=float)
    ap.add_argument('--lag-window', type=float, nargs=2, default=[0.3, 2.4],
                    help='music-only stretch (intro card, before the first word) used to measure the bed delay')
    ap.add_argument('--out', required=True)
    ap.add_argument('--report')
    a = ap.parse_args()
    m = load(a.master)
    mu = load(a.music)
    if len(mu) < len(m):
        mu = np.concatenate([mu, np.zeros(len(m) - len(mu), np.float32)])
    lag, lag_corr = estimate_lag(m, mu, *a.lag_window)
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
    # adjacent runs (< 0.12 s apart: a blip inside one hole) are one hole: merge
    merged = []
    for d in sorted(drops, key=lambda d: d['t']):
        if merged and d['t'] - merged[-1]['end'] < 0.12:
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
    nch = channels(a.master)
    if nch > 1:
        mc = load_ch(a.master, nch)
        uc = load_ch(a.music, nch)
        uc = np.concatenate([np.zeros((lag, nch), np.float32), uc]) if lag > 0 else uc[-lag:] if lag < 0 else uc
        if len(uc) < len(mc):
            uc = np.concatenate([uc, np.zeros((len(mc) - len(uc), nch), np.float32)])
        uc = uc[:len(mc)]
        yc = apply_fills(mc, uc, recs)
        same_outside = bool(np.array_equal(yc[~touched[:len(yc)]], mc[~touched[:len(mc)]]))
        write_wav(yc, a.out)
    else:
        same_outside = bool(np.array_equal(y[~touched], m[~touched]))
        write_wav(y, a.out)
    for r in recs:
        r.pop('_apply', None)
    rep = {'master': a.master, 'music': a.music, 'out': a.out, 'channels': nch, 'music_lag_samples': lag, 'music_lag_corr': round(lag_corr, 4), 'samples': len(y), 'identical_outside_windows': same_outside,
           'fixes': recs}
    for r in recs:
        print(f"{r['t']:7.2f}-{r['end']:.2f}  {r['status']:<10} g={r['gain']} D={r.get('shift_s')}  "
              f"{r.get('before_mean_db')} -> {r.get('after_mean_db')} dB (min {r.get('after_min_db')})  click {r.get('click_before_db')} -> {r.get('click_after_db')}")
    print('music lag', lag, 'samples, corr', round(lag_corr, 4), '| identical outside windows:', same_outside)
    if a.report:
        json.dump(rep, open(a.report, 'w'), indent=1)


if __name__ == '__main__':
    main()
