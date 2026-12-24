#!/usr/bin/env python3
"""Lab shotarc: unit tests of the analytic rebound model (tools/lab/shotarc/rebound_bake.py) + the committed bake play.
  python3 -I tools/lab/shotarc/test_rebound_bake.py
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rebound_bake as rb  # noqa: E402

fails = 0


def ok(name, cond, info=''):
    global fails
    fails += 0 if cond else 1
    print(('PASS ' if cond else 'FAIL ') + name + ('  ' + info if info else ''))


R = rb.C['BALL_R']
# 1 floor drop: bounce height ~ e^2 * drop; quadratic drag costs ~5 % at 5-6 m/s (measured: analytic 1.186 m, Rapier with the same drag 1.181 m)
k, ev, made = rb.simulate([3, 6, 1.8], [0, 0, 0], 1.6)
top = max(x[3] for x in k[100:])
exp = R + rb.C['E']['floor'] ** 2 * (1.8 - R)
ok('floor drop 1.8 m bounces to e^2 h with drag (-3..-7 %)', -0.07 < (top - exp) / exp < -0.03, f'{top:.3f} vs {exp:.3f}')
# 2 board: normal hit reverses vy with e
k, ev, made = rb.simulate([0, 2.5, 3.4], [0, -6, 0], 0.25)
vy = (k[-1][2] - k[-2][2]) * 120
ok('board normal hit: vy out = e * vy in (+-5 %)', abs(vy - 0.65 * 6) / 3.9 < 0.05 and any(e[0] == 'board' for e in ev), f'{vy:.2f} m/s')
# 3 a ball dropped through the middle of the ring is detected as MADE
k, ev, made = rb.simulate([0, 1.575, 3.6], [0, 0, 0], 0.5)
ok('drop through the ring centre = made', made)
# 4 a drop on top of the ring tube bounces up (rim contact)
k, ev, made = rb.simulate([0, 1.575 + rb.C['RING_R'], 3.6], [0, 0, 0], 0.5)
ok('drop on the ring tube: rim contact, no make', any(e[0] == 'rim' for e in ev) and not made)
# 5 never below the floor, deterministic
k1, _, _ = rb.simulate([1, 3, 3.2], [2, -3, -4], 2.0)
k2, _, _ = rb.simulate([1, 3, 3.2], [2, -3, -4], 2.0)
ok('ball centre never below its radius', min(x[3] for x in k1) >= R - 1e-6)
ok('deterministic', k1 == k2)
# 6 committed bake play: missPath starts at the flight end, dense, bounded speed
play = json.load(open(os.path.join(rb.PLAYS, 'zone32d-c-shot-boxout-rbake.json')))
e = next(b for b in play['ball'] if b['type'] == 'shot')
mp = e['missPath']
sp = max(math.dist(mp[i][1:], mp[i + 1][1:]) / (mp[i + 1][0] - mp[i][0]) for i in range(len(mp) - 1))
ok('bake play: missPath starts at dt 0, 120 Hz keys', mp[0][0] == 0 and abs(mp[1][0] - 1 / 120) < 1e-4, f'{len(mp)} keys')
ok('bake play: speed <= 26 m/s (ball validator bound)', sp <= 26, f'max {sp:.2f} m/s')
ok('bake play: ends at the next event / play end', abs(mp[-1][0] - (play['duration'] - e['t1'])) < 1e-3)
print('ALL PASS' if not fails else f'{fails} FAIL')
sys.exit(1 if fails else 0)
