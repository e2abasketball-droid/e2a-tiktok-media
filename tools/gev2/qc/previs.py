#!/usr/bin/env python3
"""wire frames of a shot list (frames.json from scripts/gev2-cam.mts previs):
previs.py frames.json out.jpg [columns]   contact sheet
previs.py frames.json out.mp4 [fps]       clip: the camera moving, without a render"""
import json
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def draw(f, W, H):
    u = W / 333                             # line width that suits the size
    im = Image.new('RGB', (W, H), (12, 24, 50))
    d = ImageDraw.Draw(im)
    P = lambda p: (p[0] * W, p[1] * H)      # noqa: E731
    for li, L in enumerate(f['lines']):
        run = []
        for p in L + [None]:
            if p is None:
                if len(run) > 1:
                    d.line(run, fill=(226, 87, 30) if li == 4 else (200, 205, 215), width=max(1, round(2 * u)))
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
    b = f['ball']
    if b[3] > 0.2:
        r = max(2.0, b[2] * f['k'] * H)
        d.ellipse([b[0] * W - r, b[1] * H - r, b[0] * W + r, b[1] * H + r], fill=(235, 110, 40), outline=(0, 0, 0))
    for y in (0.12, 0.80):
        d.line([(0, y * H), (W, y * H)], fill=(70, 90, 130), width=1)
    d.text((5 * u, 3 * u), 'S%d  clip %.2f  t %.2f' % (f['shot'], f['clip'], f['t']), font=ImageFont.truetype(FONT, round(15 * u)), fill=(255, 220, 120))
    d.rectangle([0, 0, W - 1, H - 1], outline=(30, 45, 80))
    return im


def main(src, out, n):
    F = json.load(open(src))
    if out.endswith('.mp4'):
        W, H = 540, 2 * round(270 / F[0]['aspect'])
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(n), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for f in F:
            p.stdin.write(draw(f, W, H).tobytes())
        p.stdin.close()
        print(out, (W, H), len(F), 'frames', 'ffmpeg exit', p.wait())
        return
    cols = int(n)
    W = 2000 // cols
    H = round(W / F[0]['aspect'])
    S = Image.new('RGB', (W * cols, H * ((len(F) + cols - 1) // cols)), (8, 16, 34))
    for i, f in enumerate(F):
        S.paste(draw(f, W, H), ((i % cols) * W, (i // cols) * H))
    S.save(out, quality=88)
    print(out, S.size)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 6)
