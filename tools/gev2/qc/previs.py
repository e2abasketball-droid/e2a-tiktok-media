#!/usr/bin/env python3
"""wire-frame contact sheet of a shot list: previs.py frames.json out.jpg [columns]   (frames.json from scripts/gev2-cam.mts previs)"""
import json
import sys

from PIL import Image, ImageDraw, ImageFont

F = json.load(open(sys.argv[1]))
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 6
W = 2000 // cols
H = round(W / F[0]['aspect'])
rows = (len(F) + cols - 1) // cols
S = Image.new('RGB', (W * cols, H * rows), (8, 16, 34))
ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
for i, f in enumerate(F):
    im = Image.new('RGB', (W, H), (12, 24, 50))
    d = ImageDraw.Draw(im)
    P = lambda p: (p[0] * W, p[1] * H)      # noqa: E731
    for li, L in enumerate(f['lines']):
        run = []
        for p in L + [None]:
            if p is None:
                if len(run) > 1:
                    d.line(run, fill=(226, 87, 30) if li == 4 else (200, 205, 215), width=2)
                run = []
            else:
                run.append(P(p))
    for c in f['caps']:
        r = max(1.0, c['r'] * f['k'] * H)
        col = (242, 193, 78) if c['id'][0] == 'O' else (150, 190, 235)
        a, b = P(c['a']), P(c['b'])
        d.line([a, b], fill=col, width=max(1, int(2 * r)))
        for q in (a, b):
            d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=col, outline=(20, 30, 50))
    seen = set()
    for c in reversed(f['caps']):
        if c['id'] not in seen and c['r'] < 1:
            seen.add(c['id'])
    b = f['ball']
    if b[3] > 0.2:
        r = max(2.0, b[2] * f['k'] * H)
        d.ellipse([b[0] * W - r, b[1] * H - r, b[0] * W + r, b[1] * H + r], fill=(235, 110, 40), outline=(0, 0, 0))
    for y in (0.12, 0.80):
        d.line([(0, y * H), (W, y * H)], fill=(70, 90, 130), width=1)
    d.text((5, 3), 'S%d  clip %.2f  t %.2f' % (f['shot'], f['clip'], f['t']), font=ft, fill=(255, 220, 120))
    d.rectangle([0, 0, W - 1, H - 1], outline=(30, 45, 80))
    S.paste(im, ((i % cols) * W, (i // cols) * H))
S.save(sys.argv[2], quality=88)
print(sys.argv[2], S.size)
