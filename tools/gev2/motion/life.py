#!/usr/bin/env python3
"""Life for the close-up: wrists, fingers, shoulders and heads of players who wait, slide or run without the ball.

    python3 tools/gev2/motion/life.py --play P.json --anim x.anim.json [--out y.anim.json]      (default: writes into the same file)

The captured motion moves arms and trunk; the fingers of the rig stood still and somebody who waits for two seconds held his wrists like a statue.
Small, slow, never in step: every joint of every player has its own drifting rhythm (0.15 to 0.9 Hz), so no loop can be seen.
  breath     shoulders and upper arms 1 to 2 degrees, about 15 breaths a minute, faster for somebody who has just run
  waiting    trunk 2 degrees, upper arms 3, elbows 5: hands that come up and sink a few centimetres
  wrist      5 degrees up and down (8 for somebody who waits), 3 sideways, 5 of forearm roll; the hand hangs behind a quick arm (overlap)
  fingers    9 to 14 degrees of bend, the outer half of the fingers later than the inner half; thumb 5
  head       3 degrees round and down on top of the look at the ball
A hand on the ball, a catch, a pass, a shot, a contest and hands on the ring are left alone. Pelvis, legs and feet are never touched.
"""
import pathlib
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, '..')), os.path.abspath(os.path.join(HERE, '..', 'ball'))]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))      # tools/: `common` and `states` by their full names, the Lab has them too
from anim import Anim, Rig, qconj, qmul, qrot  # noqa: E402
from gev2.ball.common import refresh_arm_morphs  # noqa: E402
from contacts import on_ball  # noqa: E402
from engine import IX  # noqa: E402
from mx import axang, gauss, rotvec, smooth01, unit, yaw_of  # noqa: E402

FPS = 60
HAND = ('hand', 'fingers1', 'fingers2', 'thumb')


def drift(r, n, f, k=3):
    """a slow signal without a period, about -1..1: some sines whose rhythm drifts"""
    t = np.arange(n) / FPS
    s = np.zeros(n)
    for i in range(k):
        g = f * r.uniform(0.6, 1.55)
        s += r.uniform(0.6, 1.0) * np.sin(2 * np.pi * g * t + r.uniform(0, 2 * np.pi) + 1.1 * np.sin(2 * np.pi * 0.13 * r.uniform(0.7, 1.4) * t + r.uniform(0, 2 * np.pi)))
    return s / (0.62 * k)


def free_hands(A, play, pid):
    """(n, 2) 1 = nothing to do with the ball"""
    n = A.n
    b = on_ball(A, pid, n, 40)            # also between two touches of a dribble
    ev = np.zeros(n)
    f = np.arange(n)
    win = lambda a, z, e=14: smooth01((f - a + e) / e) * smooth01((z + e - f) / e)        # noqa: E731
    for e in play['ball']:
        t0, t1 = e.get('t0', 0) * FPS, e.get('t1', 0) * FPS
        if e['type'] == 'pass' and e['from'] == pid:
            ev = np.maximum(ev, win(t0 - 22, t0 + 20))
        if e['type'] == 'pass' and e['to'] == pid:
            ev = np.maximum(ev, win(t1 - 16, t1 + 10))
        if e['type'] in ('shot', 'layup'):
            near = np.linalg.norm(A.players[pid].hips[:, :2] - A.players[e['player']].hips[:, :2], axis=1)[min(n - 1, int(t0))]
            if e['player'] == pid:
                ev = np.maximum(ev, win(t0 - 40, t0 + (70 if e.get('dunk') else 34)))
            elif A.players[pid].team != A.players[e['player']].team and near < 2.3:
                ev = np.maximum(ev, win(t0 - 26, t0 + 24))
    return (1 - b) * (1 - ev[:, None])


def life(A, play):
    n = A.n
    for idx, pid in enumerate(sorted(A.players)):
        p = A.players[pid]
        rig = Rig.get(p.rig)
        r = np.random.default_rng(9100 + 17 * idx)
        free = np.stack([gauss(x[:, None], 2)[:, 0] for x in free_hands(A, play, pid).T], 1).clip(0, 1)
        qc = qmul(p.q, np.broadcast_to(qconj(rig.R), p.q.shape))
        v = np.linalg.norm(np.gradient(gauss(p.hips[:, :2], 6), axis=0), axis=1) * FPS
        calm = gauss((1 - smooth01((v - 0.5) / 1.6))[:, None], 14)[:, 0]
        # breath: rate and depth follow the work of the last seconds
        work = np.zeros(n)
        for f in range(1, n):
            work[f] = work[f - 1] + (min(1.0, v[f] / 4.0) - work[f - 1]) / (2.5 * FPS)
        phase = 2 * np.pi * np.cumsum(0.25 + 0.22 * work) / FPS + r.uniform(0, 2 * np.pi)
        breath = (np.sin(phase) + 0.25 * np.sin(2 * phase + 0.6)) * (0.8 + 0.9 * work)
        yaw = gauss(np.unwrap(yaw_of(qc[:, IX['chest']]))[:, None], 4)[:, 0]
        fw, lf = np.stack([np.cos(yaw), np.sin(yaw), 0 * yaw], 1), np.stack([-np.sin(yaw), np.cos(yaw), 0 * yaw], 1)
        z = np.broadcast_to([0, 0, 1.0], (n, 3))
        both = free.min(1)                                # somebody who waits is never a block: the trunk turns and leans a little, arms and head go with it
        q = qmul(axang(z, np.radians(2.0) * drift(r, n, 0.26) * calm * both), axang(lf, np.radians(1.3) * drift(r, n, 0.31) * calm * both))
        for i, b in enumerate(A.bones):
            if b.split('.')[0] in ('chest', 'neck', 'head', 'clavicle', 'upperarm', 'forearm') + HAND:
                qc[:, i] = qmul(q, qc[:, i])
        for k, s in enumerate('LR'):
            g = 1 if s == 'L' else -1
            w = free[:, k]
            if w.max() <= 0:
                continue
            arm = [IX[f'{b}.{s}'] for b in ('upperarm', 'forearm') + HAND]

            def turn(bones, axis, ang):
                q = axang(axis, ang)
                for b in bones:
                    qc[:, b] = qmul(q, qc[:, b])
            # shoulder: the breath lifts it, the upper arm opens a little (forward axis: left arm up = negative turn)
            up = np.radians(0.9) * breath * w
            turn([IX[f'clavicle.{s}']] + arm, fw, -g * up)
            turn(arm, fw, -g * (np.radians(1.3) * breath * 0.6 + np.radians(2.6) * drift(r, n, 0.34)) * w * (0.35 + 0.65 * calm))
            turn(arm, lf, -np.radians(3.2) * drift(r, n, 0.36) * w * calm)
            # elbow
            fr = rig.fingers[s]
            along, pn = unit(np.array(fr['K'], float) - np.array(fr['W'], float)), unit(np.array(fr['palmN'], float))
            bend = unit(np.cross(along, pn))                                          # fingers towards the palm = positive turn
            W = lambda b, a: qrot(qc[:, IX[f'{b}.{s}']], np.broadcast_to(a, (n, 3)))    # noqa: E731
            fa = unit(qrot(qc[:, IX[f'forearm.{s}']], np.broadcast_to(unit(rig.head[IX[f'hand.{s}']] - rig.head[IX[f'forearm.{s}']]), (n, 3))))
            turn(arm[1:], unit(np.cross(fa, np.array([0, 0, 1.0])) + 1e-6), np.radians(5.0) * drift(r, n, 0.42) * w * calm)
            # roll of the forearm, then the wrist: slow life and a hand that comes after a quick arm
            turn([arm[1]], fa, np.radians(2.5) * drift(r, n, 0.30) * w)
            roll = np.radians(4.5) * drift(r, n, 0.40) * w
            turn(arm[2:], fa, roll)
            om = np.zeros((n, 3))
            q = qc[:, IX[f'forearm.{s}']]
            om[1:] = rotvec(qmul(q[1:], qconj(q[:-1]))) * FPS
            om = gauss(om, 2.5)
            ax = W('hand', bend)
            lag = np.clip(-0.030 * (np.concatenate([om[:2], om[:-2]]) * ax).sum(1), -np.radians(11), np.radians(11))
            turn(arm[2:], ax, (gauss(lag[:, None], 2)[:, 0] + np.radians(4.6) * (1 + 0.7 * calm) * drift(r, n, 0.55)) * w)
            turn(arm[2:], W('hand', pn), np.radians(3.2) * drift(r, n, 0.45) * w)
            # fingers
            f1, f2, th = (IX[f'{b}.{s}'] for b in ('fingers1', 'fingers2', 'thumb'))
            d = drift(r, n, 0.55)
            d2 = 0.7 * np.concatenate([np.repeat(d[:1], 7), d[:-7]]) + 0.45 * drift(r, n, 0.7)
            soft = np.clip(0.020 * (om * ax).sum(1), -np.radians(8), np.radians(8))
            a1, a2 = (np.radians(9.0) * (1 + 0.4 * calm) * d + gauss(soft[:, None], 3)[:, 0]) * w, np.radians(11.0) * (1 + 0.3 * calm) * d2 * w
            ax = W('hand', bend)
            turn([f1, f2], ax, a1)
            turn([f2], ax, np.maximum(a2, -np.radians(7)))
            turn([th], ax, np.radians(4.5) * drift(r, n, 0.48) * w)
        m = 0.3 + 0.7 * calm
        for b in ('neck', 'head'):
            q = qmul(axang(np.broadcast_to([0, 0, 1.0], (n, 3)), np.radians(1.9) * drift(r, n, 0.36) * m), axang(lf, np.radians(1.3) * (drift(r, n, 0.40) - 0.4 * breath) * m))
            for i in ([IX['neck'], IX['head']] if b == 'neck' else [IX['head']]):
                qc[:, i] = qmul(q, qc[:, i])
        p.q = qmul(qc, np.broadcast_to(rig.R, qc.shape))
        refresh_arm_morphs(A, pid)
    return A


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--play', required=True)
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out')
    a = ap.parse_args()
    A = Anim.load(a.anim)
    with open(a.play) as f:
        life(A, json.load(f))
    A.save(a.out or a.anim)
    print('life', A.play, a.out or a.anim)


if __name__ == '__main__':
    main()
