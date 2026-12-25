#!/usr/bin/env python3
"""E2AL-056 gev2 remake: the only basketball change vs V6 props.

Corner spacers stood at x = +-6.75, y = 1.35: their feet were on the corner three-point line (FIBA corner line 6.60 m from
the centre line + 5 cm width), seen on the gev2 sheet. Same fix as E2AL-017 (6.75 -> 6.95): a smooth spatial warp around
both corner spots moves every track point there 0.20 m toward the sideline (full shift within 0.4 m of the spot, cosine
fall-off to 0 at 1.6 m). Continuous in space and time, so cuts, closeouts and passes keep their shape; the ball and the
graphics follow players by id. No other change.

  python3 fix.py props.V6.json props.json
"""
import json, math, sys

SPOT_X, SPOT_Y, SHIFT, R0, R1 = 6.75, 1.35, 0.20, 0.4, 1.6


def warp(x, y):
    sx = 1 if x >= 0 else -1
    r = math.hypot(abs(x) - SPOT_X, y - SPOT_Y)
    w = 1.0 if r <= R0 else 0.0 if r >= R1 else 0.5 * (1 + math.cos(math.pi * (r - R0) / (R1 - R0)))
    return round(x + sx * SHIFT * w, 4), y


src, dst = sys.argv[1], sys.argv[2]
p = json.load(open(src))
moved = {}
for k, pl in p['episode']['plays'].items():
    for pid, tr in pl['tracks'].items():
        for q in tr:
            nx, _ = warp(q[1], q[2])
            if nx != q[1]:
                moved[k] = moved.get(k, 0) + 1
            q[1] = nx
json.dump(p, open(dst, 'w'))
print('points moved per play:', moved)
