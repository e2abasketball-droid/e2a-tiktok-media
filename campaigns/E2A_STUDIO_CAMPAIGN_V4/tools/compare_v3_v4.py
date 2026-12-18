#!/usr/bin/env python3
"""V3 vs V4 visual comparison: same timestamps, V3 on top row, V4 below (phone-size frames)."""
import subprocess, sys
from PIL import Image, ImageDraw
V3, V4, OUT = sys.argv[1:4]
T = [0.5, 2.0, 4.0, 7.5, 10.5, 13.5, 15.0, 17.5, 19.5, 22.5, 24.5, 26.5, 28.5, 31.5]
w, h = 180, 320
W = Image.new('RGB', (w * len(T), h * 2 + 40), (10, 10, 12)); d = ImageDraw.Draw(W)
for row, f in enumerate((V3, V4)):
    for i, t in enumerate(T):
        o = f'/tmp/v4/cmp_{row}_{i}.png'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', f, '-frames:v', '1', '-vf', f'scale={w}:{h}', o])
        try: W.paste(Image.open(o), (w * i, 20 + row * (h + 20)))
        except Exception: pass
        if row == 0: d.text((w * i + 4, 4), f'{t:.1f} s', fill=(255, 255, 0))
d.text((4, h + 22), 'V4 (bottom)  vs  V3 (top)', fill=(255, 255, 255))
W.save(OUT, quality=88)
