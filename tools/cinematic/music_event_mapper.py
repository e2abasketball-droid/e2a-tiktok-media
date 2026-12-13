#!/usr/bin/env python3
"""E2A Music Event Mapper (numpy only, no librosa): signal analysis of a music file for music-first editing.

Outputs candidates only (signal analysis is NOT a listening review):
  start (first sample > -60 dBFS), end, peak, tempo (flux autocorrelation), DP beat grid (Ellis-style),
  bar-phase guess (low confidence unless low-band evidence is strong), onset accents (top spectral-flux peaks),
  RMS envelope (0.25 s), section-boundary candidates (log-spectrum novelty over a checkerboard kernel).
Usage: music_event_mapper.py analyze IN.wav --out analysis.json [--trim-pre 0.04]
  All times are SOURCE_AUDIO_TIME seconds; with --trim-pre the JSON also gives EDIT time = source - (start - trim_pre).
"""
import argparse, json, wave, numpy as np

def load(path):
    w = wave.open(path); sr = w.getframerate(); n = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth()
    dt = {2: np.int16, 4: np.int32}[sw]
    x = np.frombuffer(w.readframes(n), dtype=dt).reshape(-1, ch).astype(np.float64) / float(np.iinfo(dt).max)
    return x, sr

def db(v): return 20 * np.log10(np.maximum(v, 1e-12))

def analyze(path, trim_pre=0.04, hop=512, nfft=2048):
    x, sr = load(path); m = x.mean(1); n = len(m)
    thr = np.where(np.abs(m) > 10 ** (-60 / 20))[0]
    start, end = thr[0] / sr, thr[-1] / sr
    win = np.hanning(nfft)
    idx = np.arange(0, n - nfft, hop)
    S = np.abs(np.fft.rfft(np.stack([m[i:i + nfft] * win for i in idx]), axis=1))
    L = np.log1p(100 * S); freqs = np.fft.rfftfreq(nfft, 1 / sr)
    ft = (idx + nfft / 2) / sr; dt = hop / sr
    flux = np.concatenate([[0], np.maximum(0, np.diff(L, axis=0)).sum(1)])
    low = np.concatenate([[0], np.maximum(0, np.diff(L[:, freqs < 150], axis=0)).sum(1)])
    a = int((start + 0.5) / dt)
    f = flux - np.convolve(flux, np.ones(16) / 16, 'same'); f = np.maximum(f, 0)
    # tempo
    fa = f[a:] - f[a:].mean(); ac = np.correlate(fa, fa, 'full')[len(fa) - 1:]
    cands = []
    for bpm in np.arange(60, 200, 0.25):
        l = 60 / bpm * sr / hop
        cands.append((float(ac[int(round(l))] + 0.5 * ac[int(round(2 * l))]), float(bpm)))
    cands.sort(reverse=True); bpm = cands[0][1]
    # DP beat tracking
    period = 60 / bpm / dt; tight = 100.0
    score = f.astype(float).copy(); back = np.full(len(f), -1)
    for i in range(a, len(f)):
        lo, hi = int(i - 2 * period), int(i - period / 2)
        if lo < a: continue
        prev = np.arange(lo, hi)
        pen = -tight * np.log((i - prev) / period) ** 2
        j = np.argmax(score[prev] + pen); score[i] = f[i] + score[prev][j] + pen[j]; back[i] = prev[j]
    endf = int(end / dt) - 2
    i = a + int(np.argmax(score[endf - int(period):endf])) + (endf - int(period) - a)
    beats = []
    while i >= 0: beats.append(i); i = back[i]
    beats = np.array(beats[::-1]); bt = ft[beats]
    ibi = np.diff(bt)
    # bar phase (4/4 assumed): low-band + overall flux per phase
    lb = np.array([low[beats[k::4]].mean() for k in range(4)]); fb = np.array([f[beats[k::4]].mean() for k in range(4)])
    ph = int(np.argmax(lb / lb.mean() + fb / fb.mean()))
    conf = float((np.sort(lb)[-1] - np.sort(lb)[-2]) / (lb.mean() + 1e-9))
    # accents: local maxima of flux, top by prominence, min spacing 0.4 s
    pk = [i for i in range(a + 2, len(f) - 2) if f[i] == f[i - 3:i + 4].max() and f[i] > 0]
    pk.sort(key=lambda i: -f[i]); acc = []
    for i in pk:
        if all(abs(ft[i] - ft[j]) > 0.4 for j in acc): acc.append(i)
        if len(acc) >= 40: break
    acc.sort(); fmed = np.median(f[beats])
    # RMS envelope 0.25 s
    hw = int(0.25 * sr); rms = [(round(k * 0.25, 2), round(float(db(np.sqrt((m[k * hw:(k + 1) * hw] ** 2).mean()))), 1)) for k in range(n // hw)]
    # novelty (checkerboard on downsampled log-spectrum, 64 bands, 0.25 s frames)
    bands = np.array_split(np.arange(L.shape[1]), 64)
    B = np.stack([L[:, b].mean(1) for b in bands], 1)
    step = int(0.25 / dt); Bd = np.stack([B[i:i + step].mean(0) for i in range(0, len(B) - step, step)])
    Bd = (Bd - Bd.mean(0)) / (Bd.std(0) + 1e-9); Bd /= np.linalg.norm(Bd, axis=1, keepdims=True) + 1e-9
    SSM = Bd @ Bd.T; K = 16; g = np.outer(np.r_[-np.ones(K), np.ones(K)], np.r_[-np.ones(K), np.ones(K)])
    nov = np.zeros(len(Bd))
    for i in range(K, len(Bd) - K): nov[i] = (SSM[i - K:i + K, i - K:i + K] * g).sum()
    nov = np.maximum(nov, 0); nt = np.arange(len(Bd)) * 0.25 + 0.125
    npk = [i for i in range(2, len(nov) - 2) if nov[i] == nov[max(0, i - 8):i + 9].max() and nov[i] > 0 and start + 2 < nt[i] < end - 1]
    npk.sort(key=lambda i: -nov[i]); npk = sorted(npk[:10]); nmax = nov.max() + 1e-9
    off = start - trim_pre
    return dict(tool='E2A Music Event Mapper v1 (numpy signal analysis; candidates, not a listening review)', file=path,
        sr=sr, duration=round(n / sr, 3), music_start_src=round(start, 3), music_end_src=round(end, 3), peak_dbfs=round(float(db(np.abs(x).max())), 2),
        trim_pre=trim_pre, edit_offset=round(off, 3), note_time='EDIT = SOURCE - edit_offset',
        tempo=dict(bpm=bpm, candidates=[c[1] for c in cands[:6]], ibi_mean=round(float(ibi.mean()), 4), ibi_std=round(float(ibi.std()), 4),
                   bpm_from_ibi=round(60 / float(np.median(ibi)), 2)),
        beats_src=[round(float(t), 3) for t in bt],
        bar_phase=dict(assumed_meter='4/4', downbeat_index=ph, confidence=round(conf, 3), note='low confidence if < 0.15'),
        accents=[dict(src=round(float(ft[i]), 3), edit=round(float(ft[i] - off), 3), strength=round(float(f[i] / fmed), 2),
                      on_beat=bool(np.min(np.abs(bt - ft[i])) < 0.05)) for i in acc],
        sections=[dict(src=round(float(nt[i]), 2), edit=round(float(nt[i] - off), 2), novelty=round(float(nov[i] / nmax), 3)) for i in npk],
        rms_025=rms)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('inp'); ap.add_argument('--out', required=True)
    ap.add_argument('--trim-pre', type=float, default=0.04); A = ap.parse_args()
    r = analyze(A.inp, A.trim_pre); json.dump(r, open(A.out, 'w'), indent=1)
    print(json.dumps({k: r[k] for k in ('music_start_src', 'music_end_src', 'peak_dbfs', 'edit_offset', 'tempo', 'bar_phase')}, indent=1))
    print('sections', r['sections']); print('top accents', sorted(r['accents'], key=lambda a: -a['strength'])[:15])
