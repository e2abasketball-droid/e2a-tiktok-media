#!/usr/bin/env python3
"""E2A LEARN - 2D review strip of a FULL-COURT play (2026-12-08, E2AL-005), drawn like the side camera: the offense
inbounds from the LEFT and attacks to the RIGHT, the right sideline (coach sx > 0) at the bottom. Gold = offense,
white/navy = defense (D1-D5), orange = ball, thin lines = the last 1.2 s of movement.

  python3 learn/tools/plotfc.py tactical/plays/e2al5-trap1.json [--times 0,1.5,3] --out /tmp/strip.png
"""
import argparse, json, os, sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from validate import pos, holder_at  # noqa: E402

S = 26
PW, PH = int(30 * S), int(16.6 * S)


def px(x, y):          # engine (x = -sx, y) -> panel pixels
    return (29.0 - y) * S, (7.5 - x + 0.8) * S


def ball_xy(pl, t):
    for e in pl['ball']:
        if e['type'] == 'pass' and e['t0'] <= t <= e['t1']:
            a, b = pos(pl, e['from'], e['t0']), pos(pl, e['to'], e['t1'])
            f = (t - e['t0']) / max(1e-6, e['t1'] - e['t0'])
            return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]
    h = holder_at(pl, t)
    return pos(pl, h, t) if h else None


def court(d, ox, oy):
    P = lambda x, y: (ox + px(x, y)[0], oy + px(x, y)[1])
    q = [P(7.5, 28), P(-7.5, 0)]
    d.rectangle([min(q[0][0], q[1][0]), min(q[0][1], q[1][1]), max(q[0][0], q[1][0]), max(q[0][1], q[1][1])], outline=(230, 230, 230), width=2)
    d.line([P(7.5, 14), P(-7.5, 14)], fill=(230, 230, 230), width=2)
    for yb in (0, 28):
        s = 1 if yb == 0 else -1
        q = [P(2.45, yb), P(-2.45, yb + s * 5.8)]
        d.rectangle([min(q[0][0], q[1][0]), min(q[0][1], q[1][1]), max(q[0][0], q[1][0]), max(q[0][1], q[1][1])], outline=(200, 200, 200))
        cx, cy = P(0, yb + s * 1.575)
        d.ellipse([cx - 6.75 * S, cy - 6.75 * S, cx + 6.75 * S, cy + 6.75 * S], outline=(120, 120, 120))
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], outline=(255, 140, 0), width=2)
    cx, cy = P(0, 14)
    d.ellipse([cx - 1.8 * S, cy - 1.8 * S, cx + 1.8 * S, cy + 1.8 * S], outline=(200, 200, 200))


def strip(pl, times, out):
    im = Image.new('RGB', (PW, PH * len(times)), (24, 36, 58))
    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
    except OSError:
        f = ImageFont.load_default()
    lab = pl.get('learnMeta', {}).get('labels', {})
    for i, t in enumerate(times):
        oy = i * PH
        court(d, 0, oy)
        for pid in [p['id'] for p in pl['players']]:
            tr = [pos(pl, pid, max(0, t - 1.2 + k * 0.1)) for k in range(13)]
            d.line([(px(*q)[0], oy + px(*q)[1]) for q in tr], fill=(140, 140, 140), width=1)
            x, y = px(*pos(pl, pid, t))
            col = (201, 162, 77) if pid[0] == 'O' else (240, 240, 240)
            d.ellipse([x - 9, oy + y - 9, x + 9, oy + y + 9], fill=col if pid[0] == 'O' else (11, 28, 61), outline=col, width=2)
            d.text((x + 10, oy + y - 20), lab.get(pid, pid), fill=col, font=f)
        b = ball_xy(pl, t)
        if b:
            x, y = px(*b)
            d.ellipse([x - 5, oy + y - 5, x + 5, oy + y + 5], fill=(255, 120, 0))
        d.text((8, oy + 6), f"{pl['id']}  t={t:.2f}", fill=(255, 255, 255), font=f)
    im.save(out)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('play')
    ap.add_argument('--times')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    pl = json.load(open(a.play))
    ts = [float(v) for v in a.times.split(',')] if a.times else [round(pl['duration'] * k / 4, 2) for k in range(5)]
    strip(pl, ts, a.out)
