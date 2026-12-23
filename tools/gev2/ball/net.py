#!/usr/bin/env python3
"""BALL / net and ring reaction: Python twin of template/src/gev2/ball/net.ts (same formulas, same numbers), for Blender, QC and
the per-frame parameters written into a baked file.

  python3 tools/gev2/ball/net.py x.anim.json --out net.json       per-frame response parameters of the clip
"""
import argparse
import json
import math

LOOPS, ROWS, LENGTH, R_TOP, R_NECK, R_BOTTOM, NECK, HOOP, BALL_R, CORD = 12, 6, 0.45, 0.225, 0.104, 0.116, 0.80, (0.0, 1.575, 3.05), 0.121, 0.004
TAU = 2 * math.pi
REST = {'bulgeZ': 0.0, 'bulgeR': 0.0, 'hold': 0.0, 'pull': [0.0, 0.0], 'after': -1.0, 'whip': 0.0, 'hz': 2.0, 'dec': 5.0, 'swing': [0.0, 0.0], 'stretch': 0.0, 'rim': [0.0, 0.0, 0.0]}
# throw of the hem (m at 6 m/s), its rhythm (Hz), how fast it dies (1/s), drag on the way through (share of the length)
FINISH = {'clean': (0.150, 2.3, 4.6, 0.10), 'bank': (0.130, 2.1, 4.0, 0.09), 'layup': (0.150, 1.9, 4.6, 0.09), 'rim': (0.120, 1.9, 4.0, 0.08), 'dunk': (0.230, 2.6, 4.2, 0.17)}


def clamp(x, a, b):
    return max(a, min(b, x))


def smooth(x):
    u = clamp(x, 0, 1)
    return u * u * (3 - 2 * u)


def own(k, n):
    """a fixed small number of a cord, -1 .. 1: no two hang the same"""
    x = math.sin(k * 12.9898 + n * 78.233) * 43758.5453
    return 2 * (x - math.floor(x)) - 1


def rest_radius(s):
    """radius of the hanging net at depth share s: in to the neck, a little out again at the hem"""
    u = clamp(s, 0, 1.2)
    a, b = clamp(u / NECK, 0, 1), clamp((u - NECK) / (1 - NECK), 0, 1)
    return R_NECK + (R_TOP - R_NECK) * (1 - a) ** 1.75 + (R_BOTTOM - R_NECK) * b * b


def finish(make, events):
    """how the ball got in: clean, bank, layup, rim or dunk"""
    v = make['v'] if isinstance(make.get('v'), (list, tuple)) else [0, 0, -5]

    def near(k, a, b):
        return any(e['k'] == k and make['t'] - a < e['t'] < make['t'] + b for e in events)
    if near('hang', 0.1, 0.4):
        return 'dunk'
    if near('board', 0.6, 0.02):
        return 'bank'
    if near('rim', 0.6, -0.005):
        return 'rim'
    return 'layup' if math.sqrt(v[0]**2 + v[1]**2 + v[2]**2) < 4.2 else 'clean'


def cross(vz, length):
    """seconds the ball needs from the ring plane until its middle is `length` lower: gravity against the cords (same law as shot.free_ball)"""
    v, d, n = max(0.8, abs(vz)), 0.0, 0
    while d < length and n < 200:
        v += (9.81 - 3.4 * max(0, v - 2)) * 0.004
        d += v * 0.004
        n += 1
    return n * 0.004


def rim_shake(t, events):
    x = y = z = 0.0
    for e in events:
        if e['k'] == 'hang':            # hands on the ring from t to t1: its front goes down by v metres, then rings out
            t1, d, w = e.get('t1', e['t']), e.get('v', 0.03), t - e['t']

            def load(x):
                s = clamp(x / 0.1, 0, 1)
                return d * s * s * (3 - 2 * s) * (1 + 0.3 * math.exp(-7 * x) * math.sin(TAU * 4.5 * x))
            if w > 0 and t < t1 + 1.2:
                z -= load(w) if t <= t1 else load(t1 - e['t']) * math.exp(-6 * (t - t1)) * math.cos(TAU * 5.5 * (t - t1))
            continue
        if e['k'] not in ('rim', 'board'):
            continue
        u = t - e['t']
        if u < 0 or u > 0.9:
            continue
        v = e.get('v')
        v = v if isinstance(v, (int, float)) else 4
        a = min(0.014, (0.0022 if e['k'] == 'rim' else 0.0007) * v) * math.exp(-6.5 * u)
        z -= a * math.sin(TAU * 7.2 * u + 0.35)
        x += 0.25 * a * math.sin(TAU * 9.1 * u)
        y += 0.15 * a * math.sin(TAU * 8.3 * u)
    return [x, y, z]


def response(t, ball, events):
    out = {**REST, 'pull': [0.0, 0.0], 'swing': [0.0, 0.0], 'rim': rim_shake(t, events)}
    for e in events:
        if e['k'] != 'make':
            continue
        v = e['v'] if isinstance(e.get('v'), (list, tuple)) else [0, 0, -5]
        kind = finish(e, events)
        whip, hz, dec, drag = FINISH[kind]
        hard = clamp(math.sqrt(v[0]**2 + v[1]**2 + v[2]**2) / 6, 1 if kind == 'dunk' else 0.5, 1.25)
        tau = t - e['t']
        if tau < -0.06 or tau > 1.6:
            continue
        ln = LENGTH * (1 + drag * hard)
        if ball is not None:
            d = HOOP[2] - ball[2]
            if -BALL_R < d < ln + BALL_R and math.hypot(ball[0] - HOOP[0], ball[1] - HOOP[1]) < 0.3:
                go = smooth((ln + BALL_R - d) / 0.13)
                out['bulgeZ'], out['bulgeR'] = d, BALL_R + CORD
                out['hold'] = smooth((d + 0.02) / 0.14) * go
                inn = smooth((d + BALL_R) / 0.16) * go
                out['pull'] = [(ball[0] - HOOP[0]) * inn, (ball[1] - HOOP[1]) * inn]
                out['stretch'] = drag * hard * smooth((d + 0.02) / (0.8 * LENGTH)) * go
        u = tau - cross(v[2], ln) - 0.01
        if u > 0:
            sw = 0.016 * math.exp(-0.8 * dec * u) * math.sin(TAU * 1.35 * u)
            out.update(after=u, whip=whip * hard, hz=hz, dec=dec, swing=[sw * v[0], sw * v[1]])
    return out


def at(row, turn, t, r, m1, m2):
    """point of the net: row 0..ROWS (whole = knot, between = on a cord), turn = place on the ring in loops"""
    s = row / ROWS
    d, rad = s * LENGTH * (1 + r['stretch'] * s) + 0.005 * s * m2, rest_radius(s) + 0.0035 * s * m1
    if r['bulgeR'] > 0:
        q, R = d - r['bulgeZ'], r['bulgeR']
        need, zc = math.sqrt(max(0, R * R - q * q)), r['bulgeZ'] - 0.35 * R
        u = clamp(d / zc, 0, 1) if zc > 0.02 else 1
        if d < zc:
            rad += 0.7 * r['hold'] * u * (R_TOP + (max(0.937 * R, rest_radius(zc / (LENGTH * (1 + r['stretch'])))) - R_TOP) * u - rad)
        else:
            rad -= 0.014 * r['hold'] * s * math.exp(-((q - R) * (q - R)) / 0.004)
        rad = max(rad, need)
    tw, u = 0.0, r['after'] - 0.030 * (1 - s)
    if u > 0 and r['whip'] > 0:
        w = r['whip'] * math.exp(-r['dec'] * u) * math.sin(TAU * r['hz'] * u) * min(1, u / 0.03)
        d -= w * s**2.2 * (1 + 0.22 * m1)
        rad += (0.42 if w > 0 else 0.16) * w * s**1.4 * (1 + 0.35 * m2) + 0.45 * max(0, w) * s**2.2 * math.sin(math.pi * s)
        tw = 0.30 * w * s
    rad = max(rad, 0.03)
    a = TAU * turn / LOOPS + tw
    p = clamp(d / max(0.06, r['bulgeZ']), 0, 1) if r['bulgeR'] > 0 else 0
    idle, e = 0.0015 * s * s, s**1.5
    x = HOOP[0] + r['pull'][0] * p + r['swing'][0] * e + idle * math.sin(TAU * 0.31 * t) + rad * math.cos(a) + r['rim'][0]
    y = HOOP[1] + r['pull'][1] * p + r['swing'][1] * e + idle * math.sin(TAU * 0.23 * t + 1) + rad * math.sin(a) + r['rim'][1]
    return [x, y, HOOP[2] - d + r['rim'][2] * clamp((y - 1.2) / 0.6, 0, 1)]


def point(row, strand, t, r=REST):
    return at(row, strand + (0.5 if row % 2 else 0), t, r, own(strand + 13 * row, 1), own(strand + 13 * row, 2))


def paths(t, r=REST, steps=4):
    """the way of every cord from its upper to its lower knot"""
    out = []
    for row in range(ROWS):
        for k in range(LOOPS):
            for j in (0, 1 if row % 2 else -1):
                b, k0, k1 = (k + j + LOOPS) % LOOPS, k + (0.5 if row % 2 else 0), k + j + (0 if row % 2 else 0.5)
                a1, a2, b1, b2 = own(k + 13 * row, 1), own(k + 13 * row, 2), own(b + 13 * (row + 1), 1), own(b + 13 * (row + 1), 2)
                way = []
                for i in range(steps + 1):
                    u = i / steps
                    way.append(at(row + u, k0 + (k1 - k0) * (0.7 * u + 0.3 * smooth(u)), t, r, a1 * (1 - u) + b1 * u, a2 * (1 - u) + b2 * u))
                out.append(way)
    return out


def knots(t, r=REST):
    return [point(row, k, t, r) for row in range(ROWS + 1) for k in range(LOOPS)]


def cords():
    out = []
    for row in range(ROWS):
        for k in range(LOOPS):
            a, b = row * LOOPS + k, (row + 1) * LOOPS
            out += [(a, b + k), (a, b + (k + (1 if row % 2 else LOOPS - 1)) % LOOPS)]
    return out


def clip(pos, fps, events):
    """per-frame parameters of a clip, only the frames where something moves: [[frame, response], ...]"""
    out = []
    for f in range(len(pos)):
        r = response(f / fps, [float(x) for x in pos[f]], events)
        if r['bulgeR'] or r['whip'] > 1e-4 or max(map(abs, r['rim'])) > 1e-5:
            out.append([f, {k: (round(v, 5) if not isinstance(v, list) else [round(x, 5) for x in v]) for k, v in r.items()}])
    return out


if __name__ == '__main__':
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from anim import Anim
    ap = argparse.ArgumentParser()
    ap.add_argument('anim'); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    A = Anim.load(a.anim)
    ev = ((A.extra or {}).get('ball') or {}).get('events') or []
    c = clip(A.ball.pos, A.fps, ev)
    json.dump({'play': A.play, 'fps': A.fps, 'events': [e for e in ev if e['k'] in ('make', 'rim', 'board')], 'frames': c}, open(a.out, 'w'))
    print(f'net {A.play}: {len(c)} frames with movement -> {a.out}')
