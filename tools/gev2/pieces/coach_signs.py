#!/usr/bin/env python3
"""Gestures of a coach, written into finished bodies (Coaching Lab V003). Reads `signs` of a play:
  {"player": "O4", "sign": "stop" | "point", "from": s, "to": s, "hand": "R", "at": [x, y, z]}
stop = the arm goes up in front of him, palm to the players; point = a straight arm towards `at`. The other arm rests, the head looks where the gesture goes. Trunk, legs and feet stay as they are, so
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
    if s['sign'] == 'stop':
        tgt = sh + (0.24 * fwd + 0.15 * side + 0.55 * up) * sc
        ax, nm = unit(up + 0.10 * fwd), fwd
        pole = unit(side - 0.5 * up)
    else:
        to = np.array(s['at'], float) - sh
        d = unit(to)
        tgt = sh + d * 0.66 * sc
        ax, nm = d, unit(-up + 0.35 * (-side))
        pole = unit(-up + 0.4 * side)
    nm = unit(nm - ax * (nm * ax).sum(-1, keepdims=True))
    dq = align(np.broadcast_to(ax0, (n, 3)), np.broadcast_to(n0, (n, 3)), ax, nm)         # world change of the hand from the rest pose
    q, over = arm_ik(rig, q, hips, sc, h, tgt, dq, w, pole=pole, wpole=w)
    got = palm(rig, q, fk(rig, q, hips, sc), sc, h)
    full = w > 0.99
    miss = float(np.linalg.norm((got - tgt)[full], axis=1).max()) if full.any() else 0.0
    if s['sign'] == 'point':
        q = look_at(q, hips, fk(rig, q, hips, sc), np.broadcast_to(np.array(s['at'], float), (n, 3)), w=0.8 * w)
    p.q = qmul(q, rig.R)
    if p.hands is not None:
        z = p.hands
        for kind in ('grip', 'fist', 'flick', 'open'):
            key = f'{kind}.{h}'
            goal = {'stop': {'open': 0.8}, 'point': {'open': 0.35}}[s['sign']].get(kind, 0.0)
            z[key] = z.get(key, np.zeros(n)) * (1 - w) + goal * w
    return miss


def main():
    play, path = json.load(open(sys.argv[1])), sys.argv[2]
    A = Anim.load(path)
    if A.extra.get('coachSigns'):
        raise SystemExit(f'{path}: the signs are already in')
    for s in play.get('signs', []):
        m = gesture(A.players[s['player']], s, A.fps)
        print(play['id'], s['player'], s['sign'], s['from'], 'palm off its place %.3f m' % m)
    A.extra['coachSigns'] = len(play.get('signs', []))
    A.save(path)


if __name__ == '__main__':
    main()
