#!/usr/bin/env python3
"""E2A before/after narration waveform (numpy + Pillow, no matplotlib).
Draws each track's envelope on the same time scale and paints every silence >= --min (default 0.35 s, < speech
median - 30 dB) in red with its duration, so artificial pauses are visible at a glance.
  python3 tools/e2a_waveform_compare.py --a V1.wav --la "V1 ..." --b V2.wav --lb "V2 ..." --out cmp.png"""
import argparse, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def load(p, sr=16000):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768, sr


def env_db(x, sr, hop=0.01):
    n = int(sr * hop); m = len(x) // n
    r = np.sqrt(np.mean(x[:m * n].reshape(m, n) ** 2, axis=1) + 1e-12)
    return 20 * np.log10(r)


def silences(db, hop, mn):
    thr = np.median(db[db > -60]) - 30 if np.any(db > -60) else -60
    s, out = None, []
    for i, v in enumerate(np.append(db, 0)):
        if v < thr and s is None:
            s = i
        elif v >= thr and s is not None:
            if (i - s) * hop >= mn and s > 0 and i < len(db):
                out.append((s * hop, i * hop))
            s = None
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--a'); ap.add_argument('--la'); ap.add_argument('--b'); ap.add_argument('--lb'); ap.add_argument('--out')
    ap.add_argument('--min', type=float, default=0.35)
    a = ap.parse_args()
    W, H, pad = 2000, 300, 70
    tracks = [(a.a, a.la), (a.b, a.lb)]
    data = []
    for p, lab in tracks:
        x, sr = load(p); db = env_db(x, sr); data.append((x, sr, db, lab))
    T = max(len(x) / sr for x, sr, _, _ in data)
    img = Image.new('RGB', (W, pad + len(data) * (H + pad)), (11, 28, 61))
    d = ImageDraw.Draw(img)
    try:
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22); fs = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
    except OSError:
        f = fs = ImageFont.load_default()
    X = lambda t: 40 + (W - 80) * t / T
    for k in range(int(T) + 1):
        d.line([(X(k), pad - 10), (X(k), img.height - 20)], fill=(30, 50, 90))
        if k % 5 == 0:
            d.text((X(k) + 2, img.height - 22), f'{k}s', fill=(180, 180, 200), font=fs)
    for j, (x, sr, db, lab) in enumerate(data):
        y0 = pad + j * (H + pad); mid = y0 + H / 2
        sil = silences(db, 0.01, a.min)
        tot = sum(e - s for s, e in sil)
        d.text((40, y0 - 40), f'{lab}   |   {len(x) / sr:.1f} s   |   silences >= {a.min:.2f} s: {len(sil)}, total {tot:.2f} s', fill=(201, 162, 77), font=f)
        for s, e in sil:
            d.rectangle([X(s), y0, X(e), y0 + H], fill=(120, 25, 35))
            d.text((X(s) + 1, y0 + 2), f'{e - s:.2f}', fill=(255, 200, 200), font=fs)
        n = W - 80; step = max(1, len(x) // n)
        for i in range(n):
            t0 = i * T / n
            a0 = int(t0 * sr); seg = x[a0:a0 + max(1, int(sr * T / n))]
            if len(seg) == 0:
                continue
            pk = float(np.max(np.abs(seg)))
            d.line([(40 + i, mid - pk * H / 2), (40 + i, mid + pk * H / 2)], fill=(230, 230, 240))
    img.save(a.out)
    print(a.out)


if __name__ == '__main__':
    main()
