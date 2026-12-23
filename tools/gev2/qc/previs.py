#!/usr/bin/env python3
"""simple figures instead of a render, to look at cameras (frames.json from scripts/gev2-cam.mts previs):
previs.py frames.json out.jpg [columns]   contact sheet
previs.py frames.json out.mp4 [fps]       clip: the camera moving
White = attack, blue = defence; players the shot is not about are paler. Thin lines: safe area (top 12 %, bottom 20 %)."""
import json
import pathlib
import subprocess
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
_P = pathlib.Path(__file__).resolve().parents[3] / 'template/public'
BOLD, WORD = (str(_P / n) if (_P / n).exists() else FONT for n in ('inter.woff2', 'anton.woff2'))      # the fonts of the film when they are there
RULE = {'attack': (255, 206, 92), 'space': (190, 214, 255), 'defence': (190, 214, 255)}
FLOOR = {'apron': (20, 34, 66), 'wood': (196, 154, 104), 'paint': (30, 50, 92)}
SKIN = (196, 142, 106)
KIT = {'O': ((240, 240, 236), (214, 216, 220)), 'X': ((40, 72, 138), (30, 54, 108))}     # trunk, legs
#      trunk head thighs shins upper arms forearms (order of Stage.capsules)
PARTS = ['kit', 'skin', 'legs', 'legs', 'skin', 'skin', 'skin', 'skin', 'skin', 'skin']


def font(face, size):
    g = ImageFont.truetype(face, size)
    if face.endswith('inter.woff2'):
        g.set_variation_by_axes([650 if b'eight' in q['name'] else q['default'] for q in g.get_variation_axes()])      # subtitles of the film: semi bold
    return g


def mix(a, b, k):
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


def capsule(d, a, b, r, col):
    d.line([a, b], fill=col, width=max(1, round(2 * r)))
    for q in (a, b):
        d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=col)


def draw(f, W, H, ss=2, label=True):
    w, h = W, H
    W, H = W * ss, H * ss
    u = W / 360
    im = Image.new('RGB', (W, H), (11, 20, 42))
    d = ImageDraw.Draw(im)
    if 'card' in f:                         # closing card: the line only, the logo stands in the finished picture
        d.rectangle([0, 0, W, H], fill=(11, 28, 61))
        L = textwrap.wrap(f['card'], 20)
        for i, t in enumerate(L):
            d.text((W / 2, H * 0.58 + i * 30 * u), t, font=font(BOLD, round(23 * u)), fill=(255, 255, 255), anchor='mm')
        return im.resize((w, h), Image.LANCZOS)
    P = lambda p: (p[0] * W, p[1] * H)      # noqa: E731

    def path(L, col, width):
        run = []
        for p in L + [None]:
            if p is None:
                if len(run) > 1:
                    d.line(run, fill=col, width=max(1, round(width * u)), joint='curve')
                run = []
            else:
                run.append(P(p))

    for name, A in f['floor']:
        if len(A) > 2:
            d.polygon([P(p) for p in A], fill=FLOOR[name])
    for L in f['lines']:
        path(L, (244, 240, 230), 1.6)
    for b in f['bodies']:
        if len(b['shadow']) > 2:
            d.polygon([P(p) for p in b['shadow']], fill=(118, 90, 60))
    if len(f['ballShadow']) > 2:
        d.polygon([P(p) for p in f['ballShadow']], fill=(104, 78, 52))

    for q in (f.get('over') or {}).get('rings', []):
        path(q['p'], RULE.get(q['role'], (255, 255, 255)), 2.4)

    def hoop():
        path(f['post'], (58, 76, 118), 5)
        if len(f['board']) > 2:
            d.polygon([P(p) for p in f['board']], fill=(150, 170, 200), outline=(240, 242, 246))
        path(f['rim'], (232, 96, 32), 2.6)

    def ball(ring=False):
        b = f['ball']
        if b[3] > 0.2:
            r = max(2.0 * ss, b[2] * f['k'] * H)
            q = [b[0] * W - r, b[1] * H - r, b[0] * W + r, b[1] * H + r]
            d.ellipse(q, fill=None if ring else (236, 118, 44), outline=(236, 118, 44) if ring else (60, 24, 8), width=max(1, round(0.8 * u)))

    def body(b):
        kit, legs = KIT[b['id'][0]]
        C = {'kit': kit, 'legs': legs, 'skin': SKIN}
        fade = 0.0 if b['need'] or not f['need'] else 0.45
        caps = [(c, P(c['a']), P(c['b']), max(1.0, c['r'] * f['k'] * H), mix(C[n], (120, 116, 116), fade)) for c, n in zip(b['caps'], PARTS)]
        for c, p, q, r, _ in caps:
            capsule(d, p, q, r + 1.1 * u, (22, 26, 40))
        for c, p, q, r, col in sorted(caps, key=lambda x: -x[0]['d']):
            capsule(d, p, q, r, mix(col, (10, 14, 30), 0.28))
            o = -0.26 * r
            capsule(d, (p[0] + o, p[1] + o), (q[0] + o, q[1] + o), r * 0.66, col)

    items = [(b['d'], 1, lambda b=b: body(b)) for b in f['bodies']] + [(f['ball'][3], 2, ball), (f['hoopD'], 0, hoop)]
    for _, _, fn in sorted(items, key=lambda x: (-x[0], x[1])):
        fn()
    ball(ring=True)                         # always marked, also when somebody is in front of it
    for y in (0.12, 0.80):
        d.line([(0, y * H), (W, y * H)], fill=(96, 116, 158), width=ss)
    ft = ImageFont.truetype(FONT, round(12 * u))
    for b in f['bodies']:
        if b['need'] or not f['need']:
            p = P(b['top'])
            d.text((p[0], p[1] - 5 * u), b['id'], font=ft, fill=(255, 255, 255), stroke_width=round(1.4 * u), stroke_fill=(12, 18, 36), anchor='ms')
    o = f.get('over') or {}
    for q in o.get('arcs', []):
        path(q['p'], mix((14, 24, 48), (255, 206, 92) if q['taken'] else (214, 232, 255), q['k']), 3.4 if q['taken'] else 2.2)

    def word(text, x, y, wide, rule=None):
        size, face = 40, WORD if rule else BOLD
        size = max(6, round(size * wide * W / max(1, font(face, size).getlength(text))))
        g = font(face, size)
        d.text((x * W, y * H), text, font=g, fill=(255, 255, 255), stroke_width=max(1, round(0.9 * u)), stroke_fill=(12, 18, 36), anchor='mm')
        if rule:
            d.line([(x * W - 14 * u, y * H + 0.72 * size), (x * W + 14 * u, y * H + 0.72 * size)], fill=rule, width=max(1, round(2 * u)))
    for q in o.get('words', []):
        word(q['text'], q['x'], q['y'], q['w'], RULE.get(q['role'], (255, 255, 255)))
    lines = (o.get('cue') or '').split('\n')
    for i, t in enumerate(lines if o.get('cue') else []):
        word(t, 0.5, 0.7375 + (i - (len(lines) - 1) / 2) * 0.034, 0.0224 * len(t))
    if label:
        d.text((6 * u, 4 * u), 'S%d  clip %.2f  t %.2f' % (f['shot'], f['clip'], f['t']), font=ImageFont.truetype(FONT, round(13 * u)), fill=(255, 220, 120), stroke_width=round(u), stroke_fill=(12, 18, 36))
    return im.resize((w, h), Image.LANCZOS)


def main(src, out, n):
    F = json.load(open(src))
    if out.endswith('.mp4'):
        W, H = 540, 2 * round(270 / F[0]['aspect'])
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(n), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for f in F:
            p.stdin.write(draw(f, W, H).tobytes())
        p.stdin.close()
        print(out, (W, H), len(F), 'frames, ffmpeg exit', p.wait())
        return
    cols = int(n)
    W = 2000 // cols
    H = round(W / F[0]['aspect'])
    S = Image.new('RGB', (W * cols, H * ((len(F) + cols - 1) // cols)), (8, 16, 34))
    for i, f in enumerate(F):
        S.paste(draw(f, W - 3, H - 3), ((i % cols) * W, (i // cols) * H))
    S.save(out, quality=88)
    print(out, S.size)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 6)
