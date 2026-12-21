#!/usr/bin/env python3
"""Quick 2D contact sheet of engine plays (coach frame, basket up) for authoring / QC.
    python3 tools/learn_situations/sheet.py OUT.png play1.json [play2.json ...] [--times 0,1,2,3] [--pause T]
One row per play, one column per time; ball holder ringed gold, passes/shots as the ball dot."""
import json, math, sys
from PIL import Image, ImageDraw
sys.path.insert(0, __import__('os').path.dirname(__file__))
from sitlib import ppos

NAVY, GOLD, WHITE, RED = (11, 28, 61), (201, 162, 77), (255, 255, 255), (200, 40, 40)
S = 18  # px per metre


def court(dr, ox, oy, y1=14.0):
    X = lambda sx: ox + (sx + 7.5) * S
    Y = lambda y: oy + y * S
    dr.rectangle([X(-7.5), Y(0), X(7.5), Y(y1)], fill=(24, 44, 84), outline=WHITE)
    dr.rectangle([X(-2.45), Y(0), X(2.45), Y(5.8)], outline=WHITE)
    dr.ellipse([X(-0.23), Y(1.575 - 0.23), X(0.23), Y(1.575 + 0.23)], outline=GOLD, width=2)
    pts = [(X(6.6), Y(0)), (X(6.6), Y(2.99))]
    a0 = math.atan2(2.99 - 1.575, 6.6)
    for i in range(61):
        a = a0 + (math.pi - 2 * a0) * i / 60
        pts.append((X(6.75 * math.cos(a)), Y(1.575 + 6.75 * math.sin(a))))
    pts += [(X(-6.6), Y(2.99)), (X(-6.6), Y(0))]
    dr.line(pts, fill=WHITE, width=1)
    return X, Y


def ball_at(p, t):
    for e in p['ball']:
        a, b = (e['from'], e['to']) if e['type'] == 'hold' else (e['t0'], e['t1'])
        if a - 1e-9 <= t <= b + 1e-9:
            if e['type'] == 'hold':
                return e['player'], ppos(p['tracks'][e['player']], t)
            if e['type'] in ('pass', 'reb'):
                src = ppos(p['tracks'][e['from'] if e['type'] == 'pass' else e['player']], a) if e['type'] == 'pass' else (0, 1.575)
                dst = ppos(p['tracks'][e['to'] if e['type'] == 'pass' else e['player']], b)
                u = (t - a) / max(1e-9, b - a)
                return None, (src[0] + (dst[0] - src[0]) * u, src[1] + (dst[1] - src[1]) * u)
            src = ppos(p['tracks'][e['player']], a)
            u = (t - a) / max(1e-9, b - a)
            return None, (src[0] * (1 - u), src[1] + (1.575 - src[1]) * u)
    return None, None


def main(argv):
    out = argv[0]
    files = [a for a in argv[1:] if a.endswith('.json')]
    times = None
    if '--times' in argv:
        times = [float(x) for x in argv[argv.index('--times') + 1].split(',')]
    plays = [json.load(open(f)) for f in files]
    if times is None:
        dmax = max(p['duration'] for p in plays)
        times = [round(dmax * i / 7, 2) for i in range(8)]
    y1 = 14.0
    for p in plays:
        for tr in p['tracks'].values():
            y1 = max(y1, max(w[2] for w in tr) + 1)
    y1 = min(y1, 28)
    W, H = int(15 * S) + 10, int(y1 * S) + 30
    img = Image.new('RGB', (W * len(times), H * len(plays)), NAVY)
    dr = ImageDraw.Draw(img)
    for r, p in enumerate(plays):
        for c, t in enumerate(times):
            ox, oy = c * W + 5, r * H + 22
            X, Y = court(dr, ox, oy, y1)
            dr.text((ox, oy - 18), f"{p['id'][:34]} t={t}", fill=WHITE)
            if t > p['duration'] + 1e-6:
                continue
            h, bp = ball_at(p, t)
            for pid, tr in p['tracks'].items():
                x, y = ppos(tr, t)
                sx = -x
                col = WHITE if pid.startswith('O') else RED
                dr.ellipse([X(sx) - 7, Y(y) - 7, X(sx) + 7, Y(y) + 7], fill=col if pid.startswith('X') else NAVY, outline=col, width=2)
                dr.text((X(sx) - 5, Y(y) - 6), pid[1], fill=WHITE)
                if pid == h:
                    dr.ellipse([X(sx) - 10, Y(y) - 10, X(sx) + 10, Y(y) + 10], outline=GOLD, width=2)
            if bp and not h:
                dr.ellipse([X(-bp[0]) - 4, Y(bp[1]) - 4, X(-bp[0]) + 4, Y(bp[1]) + 4], fill=GOLD)
    img.save(out)
    print(out, img.size)


if __name__ == '__main__':
    main(sys.argv[1:])
