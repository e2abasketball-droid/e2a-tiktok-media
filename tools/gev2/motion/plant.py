#!/usr/bin/env python3
"""E2A Graphics Engine V3: last pass on the legs of a compiled body (M2), measured in world space.

    python3 tools/gev2/motion/plant.py in.anim.json out.anim.json [--no-pin] [--no-hops]

pin     a planted foot does not travel. Every stance is found as the slide judge finds it (motion/slide.py: support point = the lower or, when both
        are down, the slower of heel and ball, so a pivot on the ball or the heel is not touched); when the support point still drifts more than
        PIN_MIN, the ankle is moved back by the integrated drift (two-bone leg IK, the foot keeps its own turn), anchored on the middle of the
        stance, with short ramps outside the stance (the foot is in the air there). An intentional pivot keeps its turn: only translation is removed.
hops    a man who walks or stands always has a foot on the floor (behaviour.py 'hops'): in a short stretch with both feet up at walking speed
        the foot that just pushed off stays on the ball of its foot until the other one lands (a later push-off, the usual gait), or, when the
        same foot comes down again, the hanging foot is put down where it hangs (a real step instead of a hop on one leg).
Legs only: the trunk, arms, hands and ball are not moved, so the hand and ball judges see the same file.
"""
import argparse
import os
import sys

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))]
from engine import IX, Foot, fk, leg_ik  # noqa: E402
from mx import gauss, qrot, segdist, smooth01  # noqa: E402

FPS = 60
Z_ON, V_ON, BOTH = 0.035, 2.4, 0.008          # the stance of motion/slide.py
PIN_MIN = 0.004                               # m of drift left alone
AIR, JUMP, WALK, HOP = 0.02, 0.10, 1.8, 3     # the hops of behaviour.py (HOP in frames: a little stricter than the judge's 5)


def _runs(c):
    d = np.diff(np.concatenate([[0], np.asarray(c, bool).astype(int), [0]]))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def _legs(rig, sc):
    L1, L2 = [], []
    for s in 'LR':
        th, sh, ft = (rig.index[f'{b}.{s}'] for b in ('thigh', 'shin', 'foot'))
        L1.append(np.linalg.norm(rig.head[sh] - rig.head[th]) * sc)
        L2.append(np.linalg.norm(rig.head[ft] - rig.head[sh]) * sc)
    return L1, L2


def points(rig, qc, hips, sc):
    """ankle, heel and ball of both feet (n, 2, 3) each"""
    n = len(qc)
    P = fk(rig, qc, hips, sc)
    A, H, B = [], [], []
    for s in 'LR':
        F = Foot(rig, s, sc)
        fi = IX[f'foot.{s}']
        A.append(P[:, fi])
        H.append(P[:, fi] + qrot(qc[:, fi], np.broadcast_to(F.heel, (n, 3))))
        B.append(P[:, fi] + qrot(qc[:, fi], np.broadcast_to(F.ball, (n, 3))))
    return P, np.stack(A, 1), np.stack(H, 1), np.stack(B, 1)


def move_ankles(rig, qc, hips, sc, D):
    """D (n, 2, 3): wanted change of each ankle; thigh and shin turn (world changes), the foot keeps its world turn"""
    qc = qc.copy()
    L1, L2 = _legs(rig, sc)
    P = fk(rig, qc, hips, sc)
    for i, s in enumerate('LR'):
        if not np.abs(D[:, i]).max() > 1e-5:
            continue
        th, sh, ft = (IX[f'{b}.{s}'] for b in ('thigh', 'shin', 'foot'))
        m = np.abs(D[:, i]).max(1) > 1e-6
        (qt, qs), _, _ = leg_ik(qc[m, th], qc[m, sh], P[m, th], P[m, sh], P[m, ft], P[m, ft] + D[m, i], L1[i], L2[i], 0.998)
        qc[m, th], qc[m, sh] = qt, qs
    return qc


def stances(heel, ball, fps=FPS):
    """slide.py's stances of one foot, with the integrated drift c (k, 2) of the support point over the trimmed frames [a2, b2)"""
    vh = np.gradient(heel[:, :2], axis=0) * fps
    vb = np.gradient(ball[:, :2], axis=0) * fps
    sh, sb = np.linalg.norm(vh, axis=1), np.linalg.norm(vb, axis=1)
    zh, zb = heel[:, 2], ball[:, 2]
    use_b = np.where(np.abs(zh - zb) < BOTH, sb <= sh, zb < zh)
    v = np.where(use_b[:, None], vb, vh)
    sp = np.linalg.norm(v, axis=1)
    on = (np.minimum(zh, zb) < Z_ON) & (sp < V_ON)
    out = []
    for a, b in _runs(on):
        if b - a < max(3, int(0.05 * fps)):
            continue
        a2, b2, k = a, b, 0
        while k < 2 and b2 - a2 > 4 and sp[a2] > 0.35:
            a2 += 1; k += 1
        k = 0
        while k < 2 and b2 - a2 > 4 and sp[b2 - 1] > 0.35:
            b2 -= 1; k += 1
        c = np.concatenate([[[0, 0]], np.cumsum(v[a2:b2], 0) / fps])
        out.append((a, b, a2, b2, c, float(np.linalg.norm(c.max(0) - c.min(0)))))
    return out


def pin(rig, qc, hips, sc, lo=PIN_MIN, iters=5, ramp=6, keep=None):
    """removes the drift of planted feet; keep (n,) bool: frames not to touch (planned whole-body windows). Returns qc and the list of fixes"""
    n = len(qc)
    fixed = []
    for it in range(iters):
        _, _, H, B = points(rig, qc, hips, sc)
        D = np.zeros((n, 2, 3))
        for i in range(2):
            for a, b, a2, b2, c, dr in stances(H[:, i], B[:, i]):
                if dr <= lo:
                    continue
                if keep is not None and keep[a:b].mean() > 0.5:
                    continue
                k = len(c)
                w = np.hanning(k + 2)[1:-1] + 0.05
                ref = (c * w[:, None]).sum(0) / w.sum()
                d = np.zeros((n, 2))
                e2 = min(n, a2 + k)
                d[a2:e2] = (ref - c)[:e2 - a2]
                d[a:a2] = d[a2]
                d[e2:b] = d[e2 - 1]
                b = max(b, e2)
                f = np.arange(n)
                up = smooth01((f - (a - ramp)) / ramp)
                dn = smooth01(((b - 1 + ramp) - f) / ramp)
                d[:a] = d[a] * up[:a, None]
                d[b:] = d[b - 1] * dn[b:, None]
                D[:, i, :2] += d
                if it == 0:
                    fixed.append(('LR'[i], round(a / FPS, 2), round(b / FPS, 2), round(100 * dr, 2)))
        if not np.abs(D).max() > 1e-5:
            break
        qc = move_ankles(rig, qc, hips, sc, D)
    return qc, fixed


def air_runs(H, B, hips, fps=FPS, skip=None):
    """behaviour.py's hops: stretches with both feet more than AIR up, at walking speed and low"""
    lo = np.min(np.concatenate([H[:, :, 2], B[:, :, 2]], 1), 1)
    lo = lo - np.percentile(lo, 8)
    v = np.linalg.norm(np.gradient(gauss(hips[:, :2], 4), axis=0), axis=1) * fps
    out = []
    for a, b in _runs(lo > AIR):
        if b - a < HOP or float(lo[a:b].max()) >= JUMP or float(v[a:b].mean()) >= WALK:
            continue
        if skip is not None and skip[a:b].any():
            continue
        out.append((a, b))
    return out


def _cross(rig, qc, hips, sc, lo, hi):
    """frames in [lo, hi) with the feet or the shins of the man inside each other (the measure of motion/slide.py)"""
    P, _, H, _ = points(rig, qc[lo:hi], hips[lo:hi], sc)
    tip = [P[:, IX[f'toe.{s}']] + qrot(qc[lo:hi, IX[f'toe.{s}']], np.broadcast_to(_tip(rig, s, sc), (hi - lo, 3))) for s in 'LR']
    fd = segdist(H[:, 0], tip[0], H[:, 1], tip[1])
    sd = segdist(P[:, IX['shin.L']], P[:, IX['foot.L']], P[:, IX['shin.R']], P[:, IX['foot.R']])
    return int((fd < 1.55 * 0.045 * sc).sum() + (sd < 0.075 * sc).sum())


def _pops(qc, lo, hi, fps=FPS):
    """frames in [lo, hi) with a bone that turns faster than slide.py's limit (1700 deg/s)"""
    from mx import qconj, qmul, rotvec
    q = qc[max(0, lo - 1):hi, :21]
    w = np.linalg.norm(rotvec(qmul(q[1:], qconj(q[:-1]))), axis=-1) * fps
    return int((np.degrees(w).max(1) > 1700).sum())


def _tip(rig, s, sc):
    t = rig.index[f'toe.{s}']
    return (rig.restJoints[f'ball{s}'] + np.array([0, -0.09, 0.0]) - rig.head[t]) * sc


def _floor(rig, qc, hips, sc, D):
    """no heel or ball under the floor after the change D"""
    _, _, H, B = points(rig, qc, hips, sc)
    z = np.minimum(H[..., 2], B[..., 2]) + D[..., 2]
    D[..., 2] += np.maximum(0, -z)
    return D


def _touch(n, P_, tgt, low, s0, s1, r=6, hold=3, start=True, end=True):
    """change (n, 3) of one ankle that puts the point P_ (n, 3) on the floor at tgt over [s0, s1): the height comes back over r frames, the
    place stays `hold` frames longer, so the foot is up before it moves (no planted frame that still travels)"""
    f = np.arange(n)
    d = np.zeros((n, 3))
    x0, x1 = max(0, s0 - hold) if start else s0, min(n, s1 + hold) if end else s1
    d[x0:x1, :2] = tgt[:2] - P_[x0:x1, :2]
    d[s0:s1, 2] = -low[s0:s1]
    for k, (u0, u1) in ((slice(0, 2), (x0, x1)), (2, (s0, s1))):
        if start and u0 > 0:
            d[:u0, k] = d[u0, k] * (smooth01((f[:u0] - (u0 - r)) / r) if k == 2 else smooth01((f[:u0] - (u0 - r)) / r)[:, None])
        if end and u1 < n:
            d[u1:, k] = d[u1 - 1, k] * (smooth01(((u1 - 1 + r) - f[u1:]) / r) if k == 2 else smooth01(((u1 - 1 + r) - f[u1:]) / r)[:, None])
    return d


def _plans(n, a, b, H, B, low):
    """candidate changes of the ankles (n, 2, 3) that put a foot on the floor in [a, b)"""
    a0, b1 = max(0, a - 1), min(n - 1, b)
    f = np.arange(n)
    out = []
    for i in range(2):
        if low[a0, i] < AIR:          # the foot that pushed off at a stays on the ball of its foot until the other one is down
            e = min(n, b + 1)
            tgt = B[a0, i]
            d = np.zeros((n, 3))
            d[a:e, :2] = tgt[:2] - B[a:e, i, :2]
            d[a:e, 2] = np.where(B[a:e, i, 2] > tgt[2], tgt[2] - B[a:e, i, 2], 0)
            wz = smooth01(((e - 1 + 3) - f) / 3)
            wx = smooth01(((e - 1 + 6) - f) / 6)
            d[e:, :2] = d[e - 1, :2] * wx[e:, None]
            d[e:, 2] = d[e - 1, 2] * wz[e:]
            D = np.zeros((n, 2, 3)); D[:, i] = d
            out.append(('push-off', i, D))
        if low[b1, i] < AIR:          # the foot that lands at b lands at a
            s0 = max(0, a - 1)
            P_ = B[:, i] if B[b1, i, 2] <= H[b1, i, 2] else H[:, i]
            tgt = P_[b1]
            d = _touch(n, P_, tgt, low[:, i], s0, b1, end=False)
            D = np.zeros((n, 2, 3)); D[:, i] = d
            out.append(('early', i, D))
        # the hanging foot comes down where it hangs: a real step
        m = (a + b) // 2
        P_ = H[:, i] if H[m, i, 2] < B[m, i, 2] else B[:, i]
        tgt = P_[m].copy()
        s0, s1 = max(0, a - 2), min(n, b + 2)
        d = _touch(n, P_, tgt, low[:, i], s0, s1)
        D = np.zeros((n, 2, 3)); D[:, i] = d
        out.append(('step', i, D))
    return out


def flat_toes(qc, down, r=6):
    """a toe that a fix put on the floor lies in line with its shoe, with r-frame ramps (no snap when a later pass straightens it)"""
    from engine import nlerp
    qc = qc.copy()
    for i, s in enumerate('LR'):
        if not down[:, i].any():
            continue
        w = gauss(down[:, i].astype(float)[:, None], r / 2.5)[:, 0]
        w = np.clip(w / max(w.max(), 1e-6), 0, 1)[:, None]
        f, t = IX[f'foot.{s}'], IX[f'toe.{s}']
        qc[:, t] = nlerp(qc[:, t], qc[:, f], w)
    return qc


def float_runs(H, B, hips, fps=FPS, skip=None, high=0.15):
    """behaviour.py's floats that are not jumps: both feet up, lower than `high`, longer than gravity allows for that height"""
    lo = np.min(np.concatenate([H[:, :, 2], B[:, :, 2]], 1), 1)
    lo = lo - np.percentile(lo, 8)
    out = []
    for a, b in _runs(lo > AIR):
        h = float(lo[a:b].max())
        if b - a < 3 or h >= high or (b - a) / fps <= 1.15 * 2 * np.sqrt(2 * h / 9.81) + 1 / fps:
            continue
        if skip is not None and skip[a:b].any():
            continue
        out.append((a, b))
    return out


def run_steps(rig, qc, hips, sc, skip=None, fps=FPS, every=9):
    """a long skim with both feet off the floor (a computed close-out whose feet never land) becomes quick steps that land, one foot after the other"""
    n = len(qc)
    fixes = []
    run_steps.down = np.zeros((n, 2), bool)
    _, _, H, B = points(rig, qc, hips, sc)
    for a, b in float_runs(H, B, hips, fps, skip):
        low = np.minimum(H[..., 2], B[..., 2])
        lo, hi = max(0, a - 20), min(n, b + 20)
        c0, p0 = _cross(rig, qc, hips, sc, lo, hi), _pops(qc, lo, hi)
        best = None
        for first, every, r, hold in [(f, e, r, h) for r, h in ((6, 2), (8, 2), (6, 0), (8, 0)) for e in (9, 11, 13) for f in (0, 1)] + [(f, e, r, h) for r, h in ((6, 2), (8, 0), (10, 0)) for e in (7, 15) for f in (0, 1)]:
            D = np.zeros((n, 2, 3))
            f = np.arange(n)
            k = max(2, int(round((b - a) / every)))
            edges = np.linspace(a, b, k + 1).round().astype(int)
            for j in range(k):
                i = (first + j) % 2
                s0, s1 = max(0, edges[j] - 1), min(n, edges[j + 1] + 1)
                m = (s0 + s1) // 2
                P_ = H[:, i] if H[m, i, 2] < B[m, i, 2] else B[:, i]
                d = _touch(n, P_, P_[m], low[:, i], s0, s1, r=r, hold=hold)
                D[:, i] += d
            D = _floor(rig, qc, hips, sc, D)
            q2 = move_ankles(rig, qc, hips, sc, D)
            _, _, H2, B2 = points(rig, q2, hips, sc)
            left = sum(min(y, b) - max(x, a) for x, y in float_runs(H2, B2, hips, fps) + air_runs(H2, B2, hips, fps) if x < b and y > a)
            cr = _cross(rig, q2, hips, sc, lo, hi) - c0 + 2 * max(0, _pops(q2, lo, hi) - p0)
            cost = 10 * left + 5 * max(cr, 0)
            if best is None or cost < best[0]:
                best = (cost, first, q2, left, cr)
            if cost == 0:
                break
        if best and best[3] == 0 and best[4] <= 0:
            qc = best[2]
            fixes.append(('steps', 'LR'[best[1]], round(a / fps, 2), round(b / fps, 2)))
            _, _, H, B = points(rig, qc, hips, sc)
            w = slice(max(0, a - 3), min(n, b + 3))
            run_steps.down[w] |= np.minimum(H[w, :, 2], B[w, :, 2]) < 0.01
            qc = flat_toes(qc, run_steps.down)
        else:
            fixes.append(('refused', round(a / fps, 2), round(b / fps, 2), best[3], best[4]))
    return qc, fixes


def hops(rig, qc, hips, sc, skip=None, fps=FPS):
    """no stretch at walking speed without a foot on the floor: of the candidate fixes of each stretch, the one that leaves no air,
    no feet or shins inside each other and moves the foot least. Returns qc and the list of fixes"""
    n = len(qc)
    fixes = []
    down = np.zeros((n, 2), bool)
    for _ in range(3):
        _, A, H, B = points(rig, qc, hips, sc)
        R = air_runs(H, B, hips, fps, skip)
        if not R:
            break
        low = np.minimum(H[..., 2], B[..., 2])
        for a, b in R:
            lo, hi = max(0, a - 20), min(n, b + 20)
            c0, p0 = _cross(rig, qc, hips, sc, lo, hi), _pops(qc, lo, hi)
            best = None
            for kind, i, D in _plans(n, a, b, H, B, low):
                D = _floor(rig, qc, hips, sc, D)
                q2 = move_ankles(rig, qc, hips, sc, D)
                _, _, H2, B2 = points(rig, q2, hips, sc)
                left = sum(min(y, b + 3) - max(x, a - 3) for x, y in air_runs(H2, B2, hips, fps) if x < b + 3 and y > a - 3)
                cr = _cross(rig, q2, hips, sc, lo, hi) - c0 + 2 * max(0, _pops(q2, lo, hi) - p0)
                cost = 10 * left + 5 * max(cr, 0) + float(np.linalg.norm(D[..., :2], axis=-1).sum()) / max(1, b - a)
                if best is None or cost < best[0]:
                    best = (cost, kind, i, q2, left, cr)
            if best and best[4] == 0 and best[5] <= 0:
                qc = best[3]
                fixes.append((best[1], 'LR'[best[2]], round(a / fps, 2), round(b / fps, 2), best[5]))
                _, A, H, B = points(rig, qc, hips, sc)
                low = np.minimum(H[..., 2], B[..., 2])
                k = best[2]
                w = slice(max(0, a - 3), min(n, b + 3))
                down[w, k] |= low[w, k] < 0.01
    hops.down = down
    return qc, fixes


def run(rig, qc, hips, sc, skip=None, do_pin=True, do_hops=True, feet=None, do_floats=True):
    """both passes; feet (n, 2, 4) = the support track of the file (anchor, support 0..1): a foot that a fix put down is marked on it"""
    rep = {}
    if do_floats:
        qc, rep['floats'] = run_steps(rig, qc, hips, sc, skip)
    if do_hops:
        qc, rep['hops'] = hops(rig, qc, hips, sc, skip)
    if do_pin:
        qc, rep['pin'] = pin(rig, qc, hips, sc, keep=None)
    down = np.zeros((len(qc), 2), bool)
    if do_hops:
        down |= hops.down
    if do_floats:
        down |= run_steps.down
    if feet is not None and down.any():
        _, _, _, B = points(rig, qc, hips, sc)
        for i in range(2):
            m = down[:, i] & (feet[:, i, 3] < 0.5)
            feet[m, i, :2] = B[m, i, :2]
            feet[m, i, 3] = 1.0
    return qc, rep


def main():
    from anim import Anim, Rig
    from mx import qconj, qmul
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src')
    ap.add_argument('dst')
    ap.add_argument('--no-pin', action='store_true')
    ap.add_argument('--no-hops', action='store_true')
    ap.add_argument('--only')
    a = ap.parse_args()
    A = Anim.load(a.src)
    for pid, p in A.players.items():
        if a.only and pid not in a.only.split(','):
            continue
        rig = Rig.get(p.rig)
        R = np.broadcast_to(rig.R, p.q.shape)
        qc = qmul(p.q, qconj(R))
        qc2, rep = run(rig, qc, p.hips, p.sc, do_pin=not a.no_pin, do_hops=not a.no_hops, feet=p.feet)
        if any(rep.values()):
            print(pid, rep)
        p.q = qmul(qc2, R)
    A.save(a.dst)


if __name__ == '__main__':
    main()
