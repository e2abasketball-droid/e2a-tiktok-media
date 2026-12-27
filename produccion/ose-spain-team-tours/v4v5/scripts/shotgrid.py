"""Grid of B-roll shots: 2x2 frames per shot (start, 1/3, 2/3, end) from the full-res source, honoring speed."""
import sys, subprocess, numpy as np, os
sys.path.insert(0, '/tmp/ose4/scripts'); sys.path.insert(0, '/tmp/ose2/edit')
import tl4, srcs
from PIL import Image, ImageDraw, ImageFont
font = ImageFont.load_default(); tw, th = 130, 231
only = set(sys.argv[2:])
tiles = []
for sid, a, b, src, si, sp, z, c, note in tl4.shots():
    if only and sid not in only: continue
    if not only and src in tl4.VOICE_TAKES: continue
    n = (b - a) / tl4.FPS * sp
    T = Image.new('RGB', (tw * 2, th * 2 + 14), (20, 20, 20)); d = ImageDraw.Draw(T)
    for k, f in enumerate((0.02, 0.36, 0.68, 0.98)):
        t = si + n * f
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', srcs.path(src), '-frames:v', '1', '-vf', f'scale={tw}:{th}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(r) == tw * th * 3: T.paste(Image.frombytes('RGB', (tw, th), r), ((k % 2) * tw, 14 + (k // 2) * th))
        d.text(((k % 2) * tw + 2, 14 + (k // 2) * th + 2), f'{t:.2f}', fill=(120, 230, 255), font=font)
    d.text((2, 1), f'{sid} {src} {a/30:.2f}-{b/30:.2f} x{sp}', fill=(255, 230, 80), font=font)
    tiles.append(T)
cols = 7; rows = (len(tiles) + cols - 1) // cols
S = Image.new('RGB', (cols * tw * 2 + (cols - 1) * 6, rows * (th * 2 + 14) + (rows - 1) * 6), (0, 0, 0))
for i, T in enumerate(tiles): S.paste(T, ((i % cols) * (tw * 2 + 6), (i // cols) * (th * 2 + 20)))
S.save(sys.argv[1], quality=85)
