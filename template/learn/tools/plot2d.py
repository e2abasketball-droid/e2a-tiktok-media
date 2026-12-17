#!/usr/bin/env python3
"""E2A LEARN - quick 2D review strip of a play (coach view, basket at the top), for checking choreography before any 3D
render. Gold = offense, white = defense, orange dot = ball, thin lines = the last 1.2 s of movement.

  python3 learn/tools/plot2d.py tactical/plays/e2al4-drop-good.json [--times 0,2,3,4] --out /tmp/strip.png
"""
import argparse, json, math, os, sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from validate import pos, holder_at  # noqa: E402

S, W, H = 34, 15.4, 12.2          # px per metre, court window (m)


def to_px(x, y, ox):
    return ox + (W / 2 + x) * S, (y + 0.4) * S


def ball_xy(pl, t):
    for e in pl['ball']:
        if e['type'] == 'pass' and e['t0'] <= t <= e['t1']:
            a, b = pos(pl, e['from'], e['t0']), pos(pl, e['to'], e['t1'])
            f = (t - e['t0']) / max(1e-6, e['t1'] - e['t0'])
            return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]
        if e['type'] in ('shot', 'layup') and e['t0'] <= t <= e['t1']:
            a = pos(pl, e['player'], e['t0'])
            f = (t - e['t0']) / max(1e-6, e['t1'] - e['t0'])
            return [a[0] + (0 - a[0]) * f, a[1] + (1.575 - a[1]) * f]
    h = holder_at(pl, t)
    return pos(pl, h, t) if h else None


def panel(d, pl, t, ox, font):
    # court (coach frame: x right = -engine x)
    c = lambda x, y: to_px(x, y, ox)
    d.rectangle([c(-7.5, -0.4), c(7.5, 11.8)], fill=(18, 40, 80))
    d.rectangle([c(-2.45, 0), c(2.45, 5.8)], outline=(200, 200, 200))
    pts = [c(6.75 * math.sin(a), 1.575 + 6.75 * math.cos(a)) for a in [i * math.pi / 60 - math.pi / 2 * 0.98 for i in range(int(60 * 0.98) + 1)]]
    d.line([c(-6.6, 0), c(-6.6, 2.99)], fill=(200, 200, 200)); d.line([c(6.6, 0), c(6.6, 2.99)], fill=(200, 200, 200))
    d.line(pts, fill=(200, 200, 200))
    cx, cy = c(0, 1.575)
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], outline=(255, 140, 0), width=2)
    for k in [p['id'] for p in pl['players']]:
        tr = [pos(pl, k, max(0, t - 1.2 + i * 0.1)) for i in range(13)]
        tr = [(-p[0], p[1]) for p in tr]
        d.line([c(*p) for p in tr], fill=(201, 162, 77) if k[0] == 'O' else (220, 220, 220), width=1)
        x, y = tr[-1]
        px, py = c(x, y)
        r = 0.32 * S
        if k[0] == 'O':
            d.ellipse([px - r, py - r, px + r, py + r], fill=(201, 162, 77))
            d.text((px - 6, py - 7), k[1], fill=(11, 28, 61), font=font)
        else:
            d.ellipse([px - r, py - r, px + r, py + r], outline=(255, 255, 255), width=2)
            d.text((px - 6, py - 7), k[1], fill=(255, 255, 255), font=font)
    b = ball_xy(pl, t)
    if b:
        bx, by = c(-b[0], b[1])
        d.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=(255, 120, 0))
    d.text(c(-7.3, 11.2), f't = {t:.2f}', fill=(255, 255, 255), font=font)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('play')
    ap.add_argument('--times')
    ap.add_argument('--n', type=int, default=8)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    pl = json.load(open(a.play))
    ts = [float(x) for x in a.times.split(',')] if a.times else [pl['duration'] * i / (a.n - 1) for i in range(a.n)]
    pw = int(W * S) + 10
    img = Image.new('RGB', (pw * len(ts), int(H * S) + 30), (8, 16, 34))
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
    except Exception:
        font = ImageFont.load_default()
    for i, t in enumerate(ts):
        panel(d, pl, t, i * pw, font)
    d.text((6, int(H * S) + 8), pl['title'], fill=(255, 255, 255), font=font)
    img.save(a.out)
