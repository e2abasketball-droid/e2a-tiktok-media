#!/usr/bin/env python3
"""Gestures of a coach, written into finished bodies (Coaching Lab V003). Reads `signs` of a play:
  {"player": "O4", "sign": "stop" | "point", "from": s, "to": s, "hand": "R", "at": [x, y, z]}
stop = the arm goes up in front of him, palm to the players; point = a straight arm towards `at`.
Since V004 also (any player may use them): call = one hand up beside the head, open, "I am alone"; beckon = the arm out to `at`, the forearm waves people in; show = the open hand presents `at`, elbow bent (softer
than point); hip = that hand rests on the hip bone; clap = both hands meet in front of the chest, `beats` times. `soft` (0..1) bends the elbow of a point. The other arm rests, the head looks where the gesture goes. Trunk, legs and feet stay as they are, so
nothing slides. Run it once, after tools/gev2/bodies.py (the file remembers it; a second run is refused).
  python3 tools/gev2/pieces/coach_signs.py play.json x.anim.json
"""
import json, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', 'motion')]
from anim import Anim, Rig, qconj, qmul  # noqa: E402
from engine import IX, fk  # noqa: E402
from layers import arm_ik, look_at, palm  # noqa: E402
from mx import align, gauss, smooth01, unit, yaw_of  # noqa: E402


def ramp(n, fps, a, b, up=0.38, down=0.5):
    t = np.arange(n) / fps
    return smooth01((t - a) / up) * smooth01((b - t) / down)


def gesture(p, s, fps):
    rig, hips, sc = Rig.get(p.rig), p.hips, p.sc
    q = qmul(p.q, qconj(rig.R))                                                          # layers.py works on the change from the rest pose
    n, h = len(q), s.get('hand', 'R')
    w = ramp(n, fps, s['from'], s['to'])
    P = fk(rig, q, hips, sc)
    sh = P[:, IX[f'upperarm.{h}']]
    fr = rig.fingers[h]
    ax0 = unit(np.array(fr['K'], float) - np.array(fr['W'], float))                       # rest: wrist -> knuckles
    n0 = np.array(fr['palmN'], float)                                                     # rest: out of the palm
    n0 = unit(n0 - ax0 * (n0 @ ax0))
    cy = gauss(np.unwrap(yaw_of(q[:, IX['chest']]))[:, None], 6)[:, 0]
    fwd = np.stack([np.cos(cy), np.sin(cy), np.zeros(n)], -1)
    side = np.stack([-np.sin(cy), np.cos(cy), np.zeros(n)], -1) * (1 if h == 'L' else -1)
    up = np.broadcast_to([0, 0, 1.0], (n, 3))
    k = s['sign']
    t = np.arange(n) / fps
    if k == 'call':
        sway = 0.035 * np.sin(2 * np.pi * 1.5 * (t - s['from']))[:, None]                # an arm that asks for the ball is never still
        tgt = sh + (0.10 * fwd + (0.20 + sway) * side + 0.60 * up) * sc
        ax, nm = unit(up + 0.25 * side), fwd
        pole = unit(side - 0.3 * up)
    elif k == 'beckon':
        d = unit(np.array(s['at'], float) - sh)
        wave = (0.5 - 0.5 * np.cos(2 * np.pi * 1.25 * np.clip(t - s['from'] - 0.35, 0, None)))[:, None]      # 0 = arm out, 1 = hand back at the shoulder
        tgt = sh + (d * (0.56 - 0.24 * wave) + up * (0.02 + 0.17 * wave)) * sc
        ax, nm = unit(d * (1 - 0.55 * wave) + up * (0.25 + 0.75 * wave)), unit(up * (1 - 0.8 * wave) - d * wave)
        pole = unit(-up + 0.5 * side)
    elif k == 'show':
        d = unit(np.array(s['at'], float) - sh)
        tgt = sh + (d * 0.50 - up * 0.04) * sc
        ax, nm = unit(d + 0.12 * up), unit(up + 0.5 * (-side))
        pole = unit(-up + 0.5 * side)
    elif k == 'hip':
        tgt = P[:, IX['hips']] + (0.185 * side + 0.02 * fwd + 0.045 * up) * sc
        ax, nm = unit(fwd - 0.5 * up - 0.25 * side), -side
        pole = unit(side - 0.55 * fwd)
    elif k == 'clap':
        u = np.clip((t - s['from'] - 0.3) * s.get('rate', 2.6), 0, None)
        gap = 0.028 + 0.115 * (0.5 + 0.5 * np.cos(2 * np.pi * u))[:, None]
        tgt = P[:, IX['chest']] + (0.40 * fwd + 0.02 * up + gap * side) * sc
        ax, nm = unit(fwd + 0.55 * up + 0.1 * side), -side
        pole = unit(side - up)
    elif s['sign'] == 'stop':
        tgt = sh + (0.24 * fwd + 0.15 * side + 0.55 * up) * sc
        ax, nm = unit(up + 0.10 * fwd), fwd
        pole = unit(side - 0.5 * up)
    else:
        to = np.array(s['at'], float) - sh
        d = unit(to)
        tgt = sh + d * (0.66 - 0.12 * s.get('soft', 0.0)) * sc
        ax, nm = d, unit(-up + 0.35 * (-side))
        pole = unit(-up + 0.4 * side)
    nm = unit(nm - ax * (nm * ax).sum(-1, keepdims=True))
    dq = align(np.broadcast_to(ax0, (n, 3)), np.broadcast_to(n0, (n, 3)), ax, nm)         # world change of the hand from the rest pose
    q, over = arm_ik(rig, q, hips, sc, h, tgt, dq, w, pole=pole, wpole=w)
    got = palm(rig, q, fk(rig, q, hips, sc), sc, h)
    full = w > 0.99
    miss = float(np.linalg.norm((got - tgt)[full], axis=1).max()) if full.any() else 0.0
    if s['sign'] in ('point', 'show', 'beckon'):
        q = look_at(q, hips, fk(rig, q, hips, sc), np.broadcast_to(np.array(s['at'], float), (n, 3)), w=0.8 * w)
    p.q = qmul(q, rig.R)
    if p.hands is not None:
        z = p.hands
        for kind in ('grip', 'fist', 'flick', 'open'):
            key = f'{kind}.{h}'
            goal = {'stop': {'open': 0.8}, 'point': {'open': 0.35}, 'call': {'open': 0.8}, 'beckon': {'open': 0.4}, 'show': {'open': 0.6}, 'hip': {'grip': 0.25}, 'clap': {'open': 0.4}}[s['sign']].get(kind, 0.0)
            z[key] = z.get(key, np.zeros(n)) * (1 - w) + goal * w
    return miss


def main():
    play, path = json.load(open(sys.argv[1])), sys.argv[2]
    A = Anim.load(path)
    if A.extra.get('coachSigns'):
        raise SystemExit(f'{path}: the signs are already in')
    todo = [q for s in play.get('signs', []) for q in ([{**s, 'hand': 'L'}, {**s, 'hand': 'R'}] if s['sign'] == 'clap' else [s])]
    for s in todo:
        m = gesture(A.players[s['player']], s, A.fps)
        print(play['id'], s['player'], s['sign'], s['from'], 'palm off its place %.3f m' % m)
    A.extra['coachSigns'] = len(play.get('signs', []))
    A.save(path)


if __name__ == '__main__':
    main()
