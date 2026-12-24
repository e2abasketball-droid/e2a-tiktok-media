#!/usr/bin/env python3
"""E2A Graphics Engine V3: the swing leg of a running man folds at the knee (owner, reel z212: "the back leg goes up straight and flat to the floor").

    python3 tools/gev2/motion/swingfold.py in.anim.json out.anim.json [--only O1] [--report r.json]

A sprinter's foot leaves the floor with an almost straight knee, then the heel comes up towards the seat and the thigh brings the leg through;
the knee is most bent early in the swing (a quarter to a third of it) and opens again before the foot lands. Captured clips stretched to a faster path
keep the push-off leg straight long after toe-off: the leg trails behind the man like a split.
Fix, per swing of a foot (both heel and ball above the floor, the hips moving faster than MIN_SPEED): the knee angle may not be larger than a profile
that starts at the toe-off angle, reaches a speed-dependent fold (FOLD_FAST at 4 m/s, FOLD_SLOW at 2 m/s) at PEAK (25 %) of the swing and returns to
the original angle before the landing. Only the shin turns (about the hinge of its thigh) and the foot and toe go with it; the thigh, trunk, arms,
hands and ball are not moved; frames with a foot on the floor are never touched, so planted feet and the pin of motion/plant.py stay as they are.
GEV2_SWING=0 = the legs of V3 round 1.
"""
import argparse
import os
import sys

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))]
from engine import IX, fk  # noqa: E402
from mx import axang, gauss, qmul, qrot, smooth01, unit  # noqa: E402

FPS = 60
UP = 0.03                         # m: heel AND ball above this = the foot is in the air
FREE = 0.045                      # m: only frames with the foot this high are changed (the slide judge's stance ends at 3.5 cm)
MIN_SPEED = 1.8                   # m/s of the hips (2-D): walking swings are left alone
FOLD_FAST, FOLD_SLOW = 95.0, 128.0  # deg (180 = straight knee) at 4 and 2 m/s
PEAK, BACK = 0.25, 0.80           # fraction of the swing where the fold is deepest / where the profile is back to the original angle
MIN_SWING = 8                     # frames
FACING = 0.6                      # cos: only a man who runs the way his hips face (no slides, no back-pedal)
THIGH = os.environ.get('GEV2_SWING_THIGH', '1') != '0'   # the thigh comes through: not more than THIGH_TO behind the vertical at THIGH_AT of the swing
THIGH_AT, THIGH_TO = 0.3, 10.0


def _knee(P, s):
    a, b, c = P[:, IX[f'thigh.{s}']], P[:, IX[f'shin.{s}']], P[:, IX[f'foot.{s}']]
    u, v = a - b, c - b
    return np.degrees(np.arccos(np.clip((u * v).sum(-1) / np.linalg.norm(u, axis=-1) / np.linalg.norm(v, axis=-1), -1, 1)))


def _foot_z(rig, qc, P, sc, s):
    from engine import Foot
    F = Foot(rig, s, sc)
    fi = IX[f'foot.{s}']
    n = len(qc)
    h = P[:, fi] + qrot(qc[:, fi], np.broadcast_to(F.heel, (n, 3)))
    b = P[:, fi] + qrot(qc[:, fi], np.broadcast_to(F.ball, (n, 3)))
    return np.minimum(h[:, 2], b[:, 2])


def _runs(c):
    d = np.diff(np.concatenate([[0], np.asarray(c, bool).astype(int), [0]]))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def profile(k0, k_end, fold, m):
    """knee limit over a swing of m frames: k0 at toe-off, fold at PEAK, the original landing angle from BACK on"""
    s = np.arange(m) / max(1, m - 1)
    down = k0 + (fold - k0) * smooth01(s / PEAK)
    up = fold + (k_end - fold) * smooth01((s - PEAK) / (BACK - PEAK))
    return np.where(s < PEAK, down, np.where(s < BACK, up, 1e9))


def _behind(P, s, fwd):
    """angle of the thigh behind the vertical in the running direction (deg, + = knee behind the hip)"""
    t = P[:, IX[f'shin.{s}']] - P[:, IX[f'thigh.{s}']]
    return np.degrees(np.arctan2(-(t[:, :2] * fwd).sum(-1), -t[:, 2]))


def _turn(rig, qc, hips, sc, s, add, bones, fn, closes):
    """turn the given leg bones by add (deg, per frame) about the hinge of the thigh, in the sense that makes fn smaller"""
    m = add > 0.05
    if not m.any():
        return qc
    th = IX[f'thigh.{s}']
    ax = unit(qrot(qc[m, th], np.broadcast_to([1.0, 0, 0], (int(m.sum()), 3))))
    before = fn(fk(rig, qc, hips, sc))[m]
    q2 = qc.copy()
    R = axang(ax, np.radians(add[m]))
    for bi in bones:
        q2[m, bi] = qmul(R, qc[m, bi])
    if (fn(fk(rig, q2, hips, sc))[m] - before).mean() > 0:
        R = axang(ax, -np.radians(add[m]))
        for bi in bones:
            q2[m, bi] = qmul(R, qc[m, bi])
    return q2


def swings(rig, qc, hips, sc, skip=None, fps=FPS):
    """per side, the swings to treat: (a, b, speed) with the foot in the air, long enough, at running speed, outside skipped frames"""
    P = fk(rig, qc, hips, sc)
    vel = np.gradient(gauss(hips[:, :2], 3), axis=0) * fps
    v = np.linalg.norm(vel, axis=1)
    face = qrot(qc[:, 0], np.broadcast_to([0, -1.0, 0], (len(qc), 3)))[:, :2]           # rest forward = -y
    face = (face * vel).sum(-1) / np.maximum(np.linalg.norm(face, axis=1) * v, 1e-6)     # cos(running direction, pelvis facing)
    n = len(qc)
    out = {}
    for s in 'LR':
        z = _foot_z(rig, qc, P, sc, s)
        out[s] = [(a, b, float(np.median(v[a:b]))) for a, b in _runs(z > UP)
                  if b - a >= MIN_SWING and a > 0 and b < n and not (skip is not None and skip[a:b].any()) and np.median(v[a:b]) >= MIN_SPEED and np.median(face[a:b]) >= FACING]
    return out


def run(rig, qc, hips, sc, skip=None, fps=FPS):
    """returns qc and the list of swings changed (side, t0, t1, largest knee fold added, largest thigh turn added; degrees)"""
    n = len(qc)
    qc = qc.copy()
    vel = np.gradient(gauss(hips[:, :2], 3), axis=0) * fps
    fwd = vel / np.maximum(np.linalg.norm(vel, axis=1), 1e-6)[:, None]
    S = swings(rig, qc, hips, sc, skip, fps)
    out = []
    for s in 'LR':
        if not S[s]:
            continue
        leg = [IX[f'{b}.{s}'] for b in ('thigh', 'shin', 'foot', 'toe')]
        P = fk(rig, qc, hips, sc)
        K = _knee(P, s)
        fold, air, rep = np.zeros(n), np.zeros(n, bool), {}
        z0 = _foot_z(rig, qc, P, sc, s)
        high = z0 > FREE
        soft = smooth01((z0 - FREE) / 0.03)          # comes in over 3 cm of foot height: no jump of the toe at the edge (slide.py bone pops)
        for a, b, sp in S[s]:
            f = FOLD_SLOW + (FOLD_FAST - FOLD_SLOW) * float(np.clip((sp - 2.0) / 2.0, 0, 1))
            d = np.maximum(0, K[a:b] - profile(K[a], K[b - 1], f, b - a))
            air[a:b] = high[a:b]
            if d.max() >= 4:
                fold[a:b] = d
                rep[a] = [s, round(a / fps, 2), round(b / fps, 2), round(float(d.max()), 1), 0.0]
        fold = gauss(fold[:, None], 2.0)[:, 0] * air * soft
        qc = _turn(rig, qc, hips, sc, s, fold, leg[1:], lambda P_, s=s: _knee(P_, s), True)
        if THIGH:
            P = fk(rig, qc, hips, sc)
            Bh = _behind(P, s, fwd)
            th = np.zeros(n)
            for a, b, sp in S[s]:
                x = np.arange(b - a) / max(1, b - a - 1)
                lim = np.where(x < THIGH_AT, Bh[a] + (THIGH_TO - Bh[a]) * smooth01(x / THIGH_AT), THIGH_TO + 200 * smooth01((x - THIGH_AT) / THIGH_AT))
                d = np.maximum(0, Bh[a:b] - lim)
                if d.max() >= 3:
                    th[a:b] = d
                    rep.setdefault(a, [s, round(a / fps, 2), round(b / fps, 2), 0.0, 0.0])[4] = round(float(d.max()), 1)
            th = gauss(th[:, None], 2.0)[:, 0] * air * soft
            for _ in range(4):                       # the swinging foot may not come down to the floor: less thigh where it would
                q2 = _turn(rig, qc, hips, sc, s, th, leg, lambda P_, s=s: _behind(P_, s, fwd), True)
                z = _foot_z(rig, q2, fk(rig, q2, hips, sc), sc, s)
                low = air & (z < FREE)
                if not low.any():
                    break
                th = gauss((th * np.where(low, 0.4, 1.0))[:, None], 1.0)[:, 0] * air * soft
            qc = q2
        out += list(rep.values())
    return qc, out


def main():
    from anim import Anim, Rig
    from mx import qconj
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src')
    ap.add_argument('dst')
    ap.add_argument('--only')
    a = ap.parse_args()
    A = Anim.load(a.src)
    for pid, p in A.players.items():
        if a.only and pid not in a.only.split(','):
            continue
        rig = Rig.get(p.rig)
        R = np.broadcast_to(rig.R, p.q.shape)
        qc = qmul(p.q, qconj(R))
        qc2, rep = run(rig, qc, p.hips, p.sc)
        if rep:
            print(pid, rep)
        p.q = qmul(qc2, R)
    A.save(a.dst)


if __name__ == '__main__':
    main()
