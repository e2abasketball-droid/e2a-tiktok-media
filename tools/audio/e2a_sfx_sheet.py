#!/usr/bin/env python3
"""Waveform + spectrogram contact sheet of the E2A Sound Design Library (visual check of envelopes and bands).
  python3 tools/audio/e2a_sfx_sheet.py template/public/sfx/e2a out.png"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2a_sfx_analyze import load

root, out = sys.argv[1], sys.argv[2]
lib = json.load(open(os.path.join(root, 'library.json')))
W, H, PAD = 520, 120, 6
cols = 2
rows = (len(lib['sounds']) + cols - 1) // cols
img = Image.new('RGB', (cols * (W + PAD) + PAD, rows * (H + 22 + PAD) + PAD), (11, 28, 61))
d = ImageDraw.Draw(img)
for k, s in enumerate(lib['sounds']):
    x = load(os.path.join(root, s['file'])).mean(axis=0)
    ox, oy = PAD + (k % cols) * (W + PAD), PAD + (k // cols) * (H + 22 + PAD)
    d.text((ox, oy), f"{s['category_name']} | {s['id']} | {s['duration_s']:.2f}s", fill=(201, 162, 77))
    oy += 16
    # spectrogram (top 70 px, 0-12 kHz, log mag)
    n, hop = 1024, max(64, len(x) // W)
    fr = [np.abs(np.fft.rfft(np.pad(x[i:i + n], (0, max(0, n - len(x[i:i + n])))) * np.hanning(n)))[:256] for i in range(0, max(1, len(x) - 1), hop)]
    S = 20 * np.log10(np.array(fr).T + 1e-6); S = np.clip((S - S.max() + 70) / 70, 0, 1)
    sp = Image.fromarray((S[::-1] * 255).astype(np.uint8)).resize((W, 70))
    img.paste(Image.merge('RGB', (sp, sp.point(lambda v: v * 0.8), sp.point(lambda v: v * 0.4))), (ox, oy))
    # waveform envelope (bottom 46 px)
    seg = np.array_split(np.abs(x), W)
    for i, sg in enumerate(seg):
        a = float(sg.max()) if len(sg) else 0
        h = int(a * 22)
        d.line([(ox + i, oy + 70 + 24 - h), (ox + i, oy + 70 + 24 + h)], fill=(255, 255, 255))
img.save(out)
print('wrote', out, img.size)
