#!/usr/bin/env python3
"""BALL / net and ring reaction: Python twin of template/src/gev2/ball/net.ts (same formulas, same numbers), for Blender, QC and
the per-frame parameters written into a baked file.

  python3 tools/gev2/ball/net.py x.anim.json --out net.json       per-frame response parameters of the clip
"""
import argparse
import json
import math

LOOPS, ROWS, LENGTH, R_TOP, R_BOTTOM, HOOP, BALL_R, CORD = 12, 6, 0.45, 0.225, 0.15, (0.0, 1.575, 3.05), 0.121, 0.006
TAU = 2 * math.pi
REST = {'bulgeZ': 0.0, 'bulgeR': 0.0, 'pull': [0.0, 0.0], 'whip': 0.0, 'swing': [0.0, 0.0], 'stretch': 0.0, 'rim': [0.0, 0.0, 0.0]}


def clamp(x, a, b):
    return max(a, min(b, x))


def rest_radius(s):
    return R_BOTTOM + (R_TOP - R_BOTTOM) * (1 - clamp(s, 0, 1)) ** 1.6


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
        speed = math.sqrt(v[0]**2 + v[1]**2 + v[2]**2)
        tau = t - e['t']
        if tau < -0.06 or tau > 2.2:
            continue
        cross = LENGTH / max(2.4, 0.8 * abs(v[2]))
        if ball is not None:
            d = HOOP[2] - ball[2]
            if -BALL_R < d < LENGTH + BALL_R and math.hypot(ball[0] - HOOP[0], ball[1] - HOOP[1]) < 0.3:
                inn = clamp((d + BALL_R) / 0.1, 0, 1) * clamp((LENGTH + BALL_R - d) / 0.06, 0, 1)
                out['bulgeZ'], out['bulgeR'] = d, BALL_R + CORD
                out['pull'] = [(ball[0] - HOOP[0]) * inn, (ball[1] - HOOP[1]) * inn]
                out['stretch'] = 0.09 * inn * clamp(speed / 6, 0.3, 1.2)
        u = tau - cross
        if u > 0:
            amp, dec = 0.15 * clamp(speed / 6, 0.3, 1.25), math.exp(-3.6 * u)
            out['whip'] += amp * dec * math.sin(TAU * 2.1 * u) * min(1, u / 0.04)
            sw = 0.02 * dec * math.sin(TAU * 1.25 * u)
            out['swing'] = [out['swing'][0] + sw * v[0], out['swing'][1] + sw * v[1]]
    return out


def point(row, strand, t, r=REST):
    s = row / ROWS
    d = s * LENGTH * (1 + r['stretch'] * s)
    rad = rest_radius(s)
    if r['bulgeR'] > 0:
        q = d - r['bulgeZ']
        need = math.sqrt(max(0, r['bulgeR']**2 - q * q))
        rad = max(rad - 0.02 * math.exp(-(q * q) / (0.13 * 0.13)) * s, need)
    w = s * s * r['whip']
    d -= w
    rad += 0.35 * w
    a = TAU * (strand + (0.5 if row % 2 else 0)) / LOOPS
    p = clamp(d / max(0.06, r['bulgeZ']), 0, 1) if r['bulgeR'] > 0 else 0
    idle, e = 0.0015 * s * s, s**1.5
    x = HOOP[0] + r['pull'][0] * p + r['swing'][0] * e + idle * math.sin(TAU * 0.31 * t) + rad * math.cos(a) + r['rim'][0]
    y = HOOP[1] + r['pull'][1] * p + r['swing'][1] * e + idle * math.sin(TAU * 0.23 * t + 1) + rad * math.sin(a) + r['rim'][1]
    return [x, y, HOOP[2] - d + r['rim'][2] * clamp((y - 1.2) / 0.6, 0, 1)]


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
        if r['bulgeR'] or abs(r['whip']) > 1e-4 or max(map(abs, r['swing'])) > 1e-4 or max(map(abs, r['rim'])) > 1e-5:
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
