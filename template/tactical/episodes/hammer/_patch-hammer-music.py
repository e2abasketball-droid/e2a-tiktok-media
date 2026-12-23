#!/usr/bin/env python3
"""EP03 Hammer: fill the two 0.1 s digital dropouts of the owner WAV (src 7.601-7.705, 20.575-20.679) with a correlation-matched
earlier copy of the same music + 12 ms crossfades. Nothing else changes. Usage: python3 _patch-hammer-music.py IN.wav OUT.wav
Then trim: ffmpeg -ss 1.20 -i OUT.wav public/hammer/music_edit.wav (EDIT = SOURCE - 1.20)."""
import wave, numpy as np, json, sys
src, out = sys.argv[1], sys.argv[2]
w = wave.open(src); sr = w.getframerate(); n = w.getnframes()
x = np.frombuffer(w.readframes(n), np.int16).reshape(-1, 2).astype(np.float64)
gaps = [(7.601, 7.705), (20.575, 20.679)]
rep = []
for gs, ge in gaps:
    a, b = int(gs * sr), int(ge * sr)
    pad = int(0.012 * sr); ref = x[a - int(0.08 * sr):a].mean(1)
    best = None
    for L in np.arange(0.25, 1.6, 0.001):
        k = int(L * sr); c = x[a - int(0.08 * sr) - k:a - k].mean(1)
        sc = np.dot(ref, c) / (np.linalg.norm(ref) * np.linalg.norm(c) + 1e-9)
        if best is None or sc > best[0]: best = (sc, k)
    k = best[1]
    seg = x[a - pad - k:b + pad - k].copy()
    fade = np.linspace(0, 1, pad)[:, None]
    x[a - pad:a] = x[a - pad:a] * (1 - fade) + seg[:pad] * fade
    x[a:b] = seg[pad:pad + (b - a)]
    x[b:b + pad] = seg[pad + (b - a):] * (1 - fade) + x[b:b + pad] * fade
    rep.append({'gap_src': [gs, ge], 'filled_from_src': [round((a - k) / sr, 3), round((b - k) / sr, 3)], 'lag_s': round(k / sr, 3), 'corr': round(best[0], 3)})
o = wave.open(out, 'w'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(sr)
o.writeframes(np.clip(x, -32768, 32767).astype(np.int16).tobytes()); o.close()
print(json.dumps(rep))
