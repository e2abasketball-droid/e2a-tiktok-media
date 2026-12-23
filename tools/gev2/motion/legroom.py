#!/usr/bin/env python3
"""E2A Graphics Engine V3: legs of two men that pass through each other (thigh in thigh, shin in thigh) are moved apart by turning each leg about
its own hip-ankle line (the knee swings out, the foot stays where it is and keeps its turn; trunk, arms, hands and ball are not moved).

    python3 tools/gev2/motion/legroom.py in.anim.json out.anim.json [--keep 0.01]

Measured with the capsules of motion/behaviour.py ('overlap': more than 3 cm inside each other). Frames where a pair of leg capsules is deeper than
KEEP get a swing of the knees, half for each man, smoothed over SIGMA frames; at most MAX_DEG. A screen keeps its contact: only legs are
separated, the trunks of a screener and his man may still meet. Runs on the final file (after motion/clearance.py). GEV2_LEGROOM=0 = off.
"""
import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, '..'))]
from anim import Anim  # noqa: E402
from mx import axang, gauss, qmul, unit  # noqa: E402

LEGS = (('thigh', 'hip', 'kn', 0.075), ('shin', 'kn', 'an', 0.05))       # behaviour.py BODY radii
KEEP, MAX_DEG, SIGMA, ITERS = 0.012, 28.0, 3.0, 14


def closest(p1, q1, p2, q2):
    """closest points of two segment sets (n, 3): returns c1, c2, s (parameter on segment 1)"""
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e, f = (d1 * d1).sum(-1), (d2 * d2).sum(-1), (d2 * r).sum(-1)
    c, b = (d1 * r).sum(-1), (d1 * d2).sum(-1)
    den = np.maximum(a * e - b * b, 1e-12)
    s = np.clip((b * f - c * e) / den, 0, 1)
    t = np.clip((b * s + f) / np.maximum(e, 1e-12), 0, 1)
    s = np.clip((b * t - c) / np.maximum(a, 1e-12), 0, 1)
    return p1 + d1 * s[:, None], p2 + d2 * t[:, None], s


def wanted(A, J, keep=KEEP, lock=None, stuck=()):
    """per player and side: (n,) knee displacement wanted (signed swing angle, degrees)"""
    n = A.n
    ang = {(k, s): np.zeros(n) for k in A.players for s in 'LR'}
    ids = list(A.players)
    out = []
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            near = np.linalg.norm((J[a]['pelvis'] - J[b]['pelvis'])[:, :2], axis=1) < 1.3
            if not near.any():
                continue
            for sa in 'LR':
                for _, a0, a1, ra in LEGS:
                    for sb in 'LR':
                        for _, b0, b1, rb in LEGS:
                            pa0, pa1, pb0, pb1 = J[a][a0 + sa], J[a][a1 + sa], J[b][b0 + sb], J[b][b1 + sb]
                            ca, cb, sa_ = closest(pa0, pa1, pb0, pb1)
                            _, _, sb_ = closest(pb0, pb1, pa0, pa1)
                            g = np.linalg.norm(ca - cb, axis=1) - ra * A.players[a].sc - rb * A.players[b].sc
                            bad = near & (g < -keep)
                            if not bad.any():
                                continue
                            need = np.where(bad, -keep - g, 0.0)
                            out.append((a, sa, b, sb, round(float(-g.min()), 3)))
                            dirv = ca - cb
                            dirv[:, 2] = 0
                            dirv = unit(dirv)
                            for who, s, sign, lev in ((a, sa, 1.0, np.where(a0 == 'hip', sa_, 1.0)), (b, sb, -1.0, np.where(b0 == 'hip', sb_, 1.0))):
                                if (who, s) in stuck:                  # this knee would cross his own other leg: the other man gives all the room
                                    continue
                                share = 1.0 if ((b, sb) if who == a else (a, sa)) in stuck else 0.5
                                hip, kn, an = J[who]['hip' + s], J[who]['kn' + s], J[who]['an' + s]
                                ax = unit(an - hip)
                                rel = kn - hip
                                rad = rel - (rel * ax).sum(-1, keepdims=True) * ax
                                r = np.maximum(np.linalg.norm(rad, axis=1), 0.04)
                                tan = unit(np.cross(ax, rad))
                                c = (tan * dirv).sum(-1) * sign            # +1: a positive swing moves this knee away from the other man
                                c = np.where(np.abs(c) < 0.3, np.where(c < 0, -0.3, 0.3), c)
                                deg = np.degrees(share * need / (r * np.maximum(lev, 0.35))) / np.abs(c) * np.sign(c)      # lev: the point of the thigh that touches moves lev times the knee
                                if lock is not None and (who, s) in lock:      # the knee keeps the side it went to in the first pass (no flip-flop)
                                    deg = np.abs(deg) * lock[(who, s)]
                                cur = ang[(who, s)]
                                ang[(who, s)] = np.where(np.abs(deg) > np.abs(cur), deg, cur)
    return ang, out


def self_cross(A, J, k):
    """(n,) frames in which the shins of one man are inside each other (the measure of motion/slide.py)"""
    from mx import segdist
    return segdist(J[k]['knL'], J[k]['anL'], J[k]['knR'], J[k]['anR']) < 0.075 * A.players[k].sc


def apply(A, J, ang):
    for (k, s), d in ang.items():
        if not np.abs(d).max() > 0.05:
            continue
        d = np.clip(gauss(d[:, None], SIGMA)[:, 0] * 1.6, -MAX_DEG, MAX_DEG)      # the smoothing lowers the peak: give it back
        m = np.abs(d) > 0.02
        p = A.players[k]
        from anim import Rig
        rig = Rig.get(p.rig)
        th, sh = rig.index[f'thigh.{s}'], rig.index[f'shin.{s}']
        ax = unit(J[k]['an' + s][m] - J[k]['hip' + s][m])
        R = axang(ax, np.radians(d[m]))
        p.q[m, th] = qmul(R, p.q[m, th])
        p.q[m, sh] = qmul(R, p.q[m, sh])


def run(A, keep=KEEP, iters=ITERS):
    import copy
    rep, lock, stuck = [], {}, set()
    J = {k: A.joints(k) for k in A.players}
    base = {k: self_cross(A, J, k) for k in A.players}
    start = {k: p.q.copy() for k, p in A.players.items()}
    it = 0
    while it < iters:
        J = {k: A.joints(k) for k in A.players}
        ang, out = wanted(A, J, keep, lock, stuck)
        if it == 0 and not rep:
            rep = out
            lock = {k: float(np.sign(d[np.abs(d).argmax()])) for k, d in ang.items() if np.abs(d).max() > 0}
        if not out:
            break
        apply(A, J, ang)
        J = {k: A.joints(k) for k in A.players}
        bad = {(k, s) for (k, s), d in ang.items() if np.abs(d).max() > 0.05 and (self_cross(A, J, k) & ~base[k]).any()}
        if bad - stuck:                              # a knee that crosses his own shins: start again, that leg stays, his partner moves for both
            stuck |= bad
            for k, p in A.players.items():
                p.q = start[k].copy()
            it = 0
            continue
        it += 1
    return rep


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src')
    ap.add_argument('dst')
    ap.add_argument('--keep', type=float, default=KEEP)
    a = ap.parse_args()
    A = Anim.load(a.src)
    rep = run(A, a.keep) if os.environ.get('GEV2_LEGROOM', '1') != '0' else []
    seen = sorted({(x[0], x[2]) for x in rep})
    if rep:
        print('legroom', {f'{p}/{q}': max(x[4] for x in rep if (x[0], x[2]) == (p, q)) for p, q in seen})
    A.save(a.dst)


if __name__ == '__main__':
    main()
