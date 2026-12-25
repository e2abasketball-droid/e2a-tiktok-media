#!/usr/bin/env python3
"""E2AL-052 remake on Graphics Engine V3: props post-pass that takes attackers off the 3-point line (shared 031-060 QC rule).
The new bodies have real feet: a corner player at |x| 6.85 (line 6.6) and perimeter players parked within 0.2 m of the arc read as
standing on the line. Only slow (parked) attacker keyframes move; timings, ball events and every other track stay as they are.
  corner (y < 3.2, 6.75 <= |x| <= 6.92): |x| += 0.10 (-> ~6.95, as 042/051)
  arc (y >= 2.99, -0.15 < d < 0.22, speed < 0.6 m/s): pushed out from the basket to d = 0.25
usage: fix_spots.py in.props.json out.props.json   (prints every change)"""
import json, math, sys

BASKET = (0.0, 1.575)


def dist_arc(x, y):
    return math.hypot(x - BASKET[0], y - BASKET[1]) - 6.75


def speed(tr, i):
    v = 0.0
    for j in (i - 1, i + 1):
        if 0 <= j < len(tr) and tr[j][0] != tr[i][0]:
            v = max(v, math.hypot(tr[j][1] - tr[i][1], tr[j][2] - tr[i][2]) / abs(tr[j][0] - tr[i][0]))
    return v


def smoothstep(a, b, x):
    u = min(1.0, max(0.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


def target(k, v):
    """offset (dx, dy) that takes a parked keyframe off the line, or None"""
    t, x, y = k[0], k[1], k[2]
    if v >= 0.6:
        return None
    if y < 3.2 and 6.75 <= abs(x) <= 6.92:
        return (math.copysign(6.95 - abs(x), x), 0.0)
    d = dist_arc(x, y)
    if y >= 2.99 and -0.15 < d < 0.22:
        r = math.hypot(x - BASKET[0], y - BASKET[1]); m = 0.25 - d
        return ((x - BASKET[0]) / r * m, (y - BASKET[1]) / r * m)
    return None


def main(src, dst, blend=0.6):
    props = json.load(open(src))
    used = {s['play'] for s in props['episode']['shots']}
    n = 0
    for pid, pl in props['episode']['plays'].items():
        for who, tr in pl['tracks'].items():
            if not who.startswith('O'):
                continue
            orig = [list(k) for k in tr]
            park = [(k[0], o) for i, k in enumerate(orig) for o in [target(k, speed(orig, i))] if o]
            if not park:
                continue
            for i, k in enumerate(tr):
                # nearest parked key in time; its offset fades out over `blend` s (arrive / leave smoothly, no jump)
                tj, o = min(park, key=lambda p: abs(p[0] - k[0]))
                w = 1 - smoothstep(0, blend, abs(tj - k[0]))
                if w <= 0:
                    continue
                k[1], k[2] = round(orig[i][1] + o[0] * w, 4), round(orig[i][2] + o[1] * w, 4)
                n += 1
            a, b = park[0], park[-1]
            print('%-14s %s parked t=%.2f-%.2f (%.2f,%.2f) offset (%.2f,%.2f)%s' % (pid, who, a[0], b[0], *orig[[k[0] for k in orig].index(a[0])][1:3], *a[1], '' if pid in used else '  [not on screen]'))
    json.dump(props, open(dst, 'w'))
    print('moved keyframes:', n)


if __name__ == '__main__':
    main(*sys.argv[1:3])
