#!/usr/bin/env python3
"""E2A LEARN - 2D review strips for HALF-COURT TRAP plays up to the centre line and 2 m of backcourt (E2AL-036, copy of strips.py; any play JSON, coach view, basket at the top): N frames per play side by side, with
marks. For QC by eye before the 3D render. Offence white, defence gold (X ids), ball orange, pass in flight dashed.
  python3 learn/tools/strips.py out_dir tactical/plays/e2al12-*.json [--n 6]
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont

S = 26            # px per metre
W, H = int(15.2 * S), int(15.0 * S)


def P(x, y):      # coach frame -> image (basket at the top)
    return (W / 2 + x * S, 0.3 * S + y * S)


def pos(pl, k, t):
    w = pl['tracks'][k]
    if t <= w[0][0]:
        return (-w[0][1], w[0][2])
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return (-(a[1] + f * (b[1] - a[1])), a[2] + f * (b[2] - a[2]))
    return (-w[-1][1], w[-1][2])


def ball(pl, t):
    for e in pl['ball']:
        if e['type'] == 'hold' and e['from'] <= t <= e['to']:
            return pos(pl, e['player'], t), e['player']
        if e['type'] == 'pass' and e['t0'] <= t <= e['t1']:
            a, b = pos(pl, e['from'], e['t0']), pos(pl, e['to'], e['t1'])
            f = (t - e['t0']) / (e['t1'] - e['t0'])
            return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), None
        if e['type'] in ('shot', 'layup', 'reb') and e['t0'] <= t <= e['t1']:
            return (0.0, 1.575), None
    return (0.0, 1.575), None


def court(d):
    d.rectangle([P(-7.5, 0), P(7.5, 14)], outline=(90, 110, 150), width=2)
    d.line([P(-7.5, 14), P(7.5, 14)], fill=(220, 60, 50), width=3)
    d.rectangle([P(-2.45, 0), P(2.45, 5.8)], outline=(90, 110, 150), width=2)
    r = 6.75
    pts = [P(r * math.sin(a), 1.575 + r * math.cos(a)) for a in [i * math.pi / 180 for i in range(-78, 79, 3)]]
    d.line([P(-6.6, 0)] + pts + [P(6.6, 0)], fill=(90, 110, 150), width=2)
    x, y = P(0, 1.575)
    d.ellipse([x - 7, y - 7, x + 7, y + 7], outline=(230, 120, 40), width=2)


def frame(pl, t, font):
    im = Image.new('RGB', (W, H), (11, 28, 61))
    d = ImageDraw.Draw(im)
    court(d)
    for k in pl['tracks']:
        tr = [pos(pl, k, max(0, t - i * 0.1)) for i in range(12)]
        d.line([P(*p) for p in tr], fill=(120, 120, 120) if k[0] == 'O' else (140, 115, 60), width=2)
    for k in pl['tracks']:
        x, y = P(*pos(pl, k, t))
        col = (245, 245, 245) if k[0] == 'O' else (201, 162, 77)
        d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=col)
        d.text((x - 8, y - 7), k[1] if k[0] == 'O' else 'X' + k[1], fill=(11, 28, 61), font=font)
    b, h = ball(pl, t)
    x, y = P(*b)
    d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(240, 120, 30))
    d.text((6, H - 22), f'{t:5.2f}s', fill=(255, 255, 255), font=font)
    return im


if __name__ == '__main__':
    out = sys.argv[1]
    n = int(sys.argv[sys.argv.index('--n') + 1]) if '--n' in sys.argv else 6
    os.makedirs(out, exist_ok=True)
    font = ImageFont.load_default()
    for f in [a for a in sys.argv[2:] if a.endswith('.json')]:
        pl = json.load(open(f))
        ts = [float(x) for x in sys.argv[sys.argv.index('--times') + 1].split(',')] if '--times' in sys.argv else [pl['duration'] * i / (n - 1) for i in range(n)]
        n = len(ts)
        strip = Image.new('RGB', (W * n, H + 24), (0, 0, 0))
        for i, t in enumerate(ts):
            strip.paste(frame(pl, t, font), (W * i, 24))
        ImageDraw.Draw(strip).text((6, 4), pl['id'] + '  ' + pl['title'], fill=(255, 255, 255), font=font)
        strip.save(os.path.join(out, pl['id'] + '.png'))
