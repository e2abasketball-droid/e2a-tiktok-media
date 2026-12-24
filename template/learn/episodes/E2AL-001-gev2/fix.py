#!/usr/bin/env python3
"""E2AL-001 V7 props -> gev2 remake props: only body-space fixes the new (wider) gev2 bodies need. Lesson, timing and tactics unchanged.
Usage: fix.py <V7 e2al001.props.json (media branch i3bskk)> props.json"""
import json, sys

p = json.load(open(sys.argv[1]))
plays = p['episode']['plays']

# c5-skip: X2 sits under the high post 0.63 m from O4; the gev2 bodies touch (11.5 cm, 14 frames from 6.5 s). Settle him 0.25 m further
# from O4 (toward the ball side he guards), easing in from 3.0 s, before he arrives (3.97 s). Same spot for the lesson ("under the high post").
tr = plays['c5-skip']['tracks']['X2']
for q in tr:
    u = min(1.0, max(0.0, (q[0] - 3.0) / 0.97))
    u = u * u * (3 - 2 * u)
    q[1] = round(q[1] - 0.25 * u, 4)
    q[2] = round(q[2] + 0.05 * u, 4)

json.dump(p, open(sys.argv[2], 'w'), separators=(',', ':'))
print('wrote', sys.argv[2])
