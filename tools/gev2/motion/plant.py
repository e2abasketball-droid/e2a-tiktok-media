#!/usr/bin/env python3
"""E2A Graphics Engine V3: last pass on the legs of a compiled body (M2), measured in world space.

    python3 tools/gev2/motion/plant.py in.anim.json out.anim.json [--no-pin] [--no-air]

pin     a planted foot does not travel. Every stance is found as the slide judge finds it (motion/slide.py: support point = the lower or, when both
        are down, the slower of heel and ball, so a pivot on the ball or the heel is not touched); when the support point still drifts more than
        PIN_MIN, the ankle is moved back by the integrated drift (two-bone leg IK, the foot keeps its own turn), anchored on the middle of the
        stance, with short ramps outside the stance (the foot is in the air there). An intentional pivot keeps its turn: only translation is removed.
air     a man who walks or stands always has a foot on the floor (behaviour.py 'hops') and a runner is not longer in the air than a runner is
        ('floats'). The flight is made shorter in time, not filled with extra steps: the foot that pushed off stays a few frames longer on its
        ball, the other one lands a few frames earlier, and the two swings go through the same path in the time that is left, faster only where
        they were slow. So a swing keeps its height and its peak speed. Only a man on one leg who hops puts his hanging foot down.
judge   a repair counts if it leaves no air, no foot that skates or whips (motion/swing.py), no new crossed feet or shins and no new bone pop.
        Otherwise the legs stay as they were and the judges go on saying so.
Legs only: the trunk, arms, hands and ball are not moved, so the hand and ball judges see the same file.
"""
import argparse
import os
import sys

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))]
from engine import IX, Foot, fk, leg_ik, nlerp  # noqa: E402
from mx import axang, gauss, qmul, qrot, segdist, smooth01, unit  # noqa: E402
from swing import moments  # noqa: E402

FPS = 60
Z_ON, V_ON, BOTH = 0.035, 2.4, 0.008          # the stance of motion/slide.py
PIN_MIN = 0.004                               # m of drift left alone
AIR, JUMP, WALK, HOP = 0.02, 0.10, 1.8, 3     # the hops of behaviour.py (HOP in frames: a little stricter than the judge's 5)
FLIGHT = 8                                    # frames in the air of a runner at 4 to 5 m/s (0.13 s)
REACH = 0.996                                 # a pushing leg is nearly straight (10 degrees of knee), never locked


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


def low_points(H, B):
    """height of the lower point of each shoe (n, 2) over its usual floor, as behaviour.py measures it"""
    low = np.minimum(H[..., 2], B[..., 2])
    return low - np.percentile(low.min(1), 8)


def air_runs(H, B, hips, fps=FPS, skip=None):
    """[(a, b, walking)]: stretches without a foot on the floor that no coach would accept. walking = the hops of behaviour.py (slow and low), otherwise its floats: lower than
    15 cm and longer than gravity allows for that height"""
    lo = low_points(H, B).min(1)
    v = np.linalg.norm(np.gradient(gauss(hips[:, :2], 4), axis=0), axis=1) * fps
    out = []
    for a, b in _runs(lo > AIR):
        h = float(lo[a:b].max())
        if b - a < HOP or a < 2 or b > len(lo) - 3 or (skip is not None and skip[a:b].any()):
            continue
        walking = h < JUMP and float(v[a:b].mean()) < WALK
        if walking or (h < 0.15 and (b - a) / fps > 1.15 * 2 * np.sqrt(2 * h / 9.81) + 1 / fps):
            out.append((a, b, walking))
    return out


class Leg:
    """one leg of the file whose foot can be held on the floor for some frames"""

    def __init__(self, rig, qc, hips, sc, i):
        self.qc, self.F, self.P = qc, Foot(rig, 'LR'[i], sc), fk(rig, qc, hips, sc)
        self.th, self.sh, self.ft, self.to = (IX[f"{b}.{'LR'[i]}"] for b in ('thigh', 'shin', 'foot', 'toe'))
        self.ball, self.heel = (self.P[:, self.ft] + qrot(qc[:, self.ft], np.broadcast_to(v, (len(qc), 3))) for v in (self.F.ball, self.F.heel))
        self.l1, self.l2 = (x[i] for x in _legs(rig, sc))
        self.pitch = np.arcsin(np.clip((self.heel[:, 2] - self.ball[:, 2]) / self.F.L, -1, 1))          # + = heel up

    def hold(self, qc, s0, s1, ref, before=0, after=0, push=0):
        """qc with this foot at frames [s0, s1) as it stands at frame ref, on the floor. before, after = frames in which it leaves its own way and comes back to it (0 = it is already there).
        push = frames in which the heel comes up over the ball, up to 68 degrees: the ankle goes forward and up, so the leg reaches farther behind. Returns qc, the greatest stretch 0..1"""
        f = np.arange(max(0, s0 - before), min(len(qc), s1 + after))
        ramp = lambda n0, n1: (smooth01((f - (s0 - n0)) / max(n0, 1)) if n0 else (f >= s0) * 1.0) * (smooth01(((s1 - 1 + n1) - f) / max(n1, 1)) if n1 else (f < s1) * 1.0)
        w, wz = ramp(before, after), ramp((before + 1) // 2, (after + 1) // 2)                  # up and down in half the time: the foot is off the floor while it is fast
        low = float(min(self.ball[ref, 2], self.heel[ref, 2]))
        goal = self.ball[ref] - [0, 0, max(low, 0.0)]
        ball = self.ball[f].copy()
        e0, e1 = goal - self.ball[s0], goal - self.ball[s1 - 1]                                 # how far its own way is from the place at both ends
        side = np.where((f < s0)[:, None], e0, np.where((f >= s1)[:, None], e1, goal - ball))
        ball += side * np.stack([w, w, wz], -1)
        q, t = (nlerp(self.qc[f, b], np.broadcast_to(self.qc[ref, b], (len(f), 4)), w[:, None]) for b in (self.ft, self.to))
        if push and self.pitch[ref] > -0.05:
            top = max(0.0, min(np.radians(68) - self.pitch[ref], np.radians(7) * push))
            up = top * smooth01((f - (s1 - 1 - push)) / push) * np.where(f < s1, 1, w)
            d = unit(qrot(q, np.broadcast_to(self.F.ball - self.F.heel, ball.shape)) * [1, 1, 0])
            q = qmul(axang(np.cross([0, 0, 1.0], d), up), q)
        under = np.minimum(np.minimum(ball[:, 2], (ball + qrot(q, np.broadcast_to(self.F.heel - self.F.ball, ball.shape)))[:, 2]), 0)
        ball[:, 2] -= under
        ankle, hip = ball - qrot(q, np.broadcast_to(self.F.ball, ball.shape)), self.P[f, self.th]
        (qt, qs), _, _ = leg_ik(self.qc[f, self.th], self.qc[f, self.sh], hip, self.P[f, self.sh], self.P[f, self.ft], ankle, self.l1, self.l2, 0.998)
        qc = qc.copy()
        qc[f, self.th], qc[f, self.sh], qc[f, self.ft], qc[f, self.to] = qt, qs, q, t
        return qc, float((np.linalg.norm(ankle - hip, axis=1) / (self.l1 + self.l2)).max())


def _faults(rig, qc, hips, sc, lo, hi):
    """what may not grow: crossed feet and shins, bones that snap, feet that skate, ankles that whip (cm)"""
    _, A, H, B = points(rig, qc[lo:hi], hips[lo:hi], sc)
    m = [e for i in range(2) for e in moments(H[:, i], B[:, i], A[:, i], FPS)]
    return np.array([_cross(rig, qc, hips, sc, lo, hi), _pops(qc, lo, hi), sum(e[3] for e in m if e[0] == 'skim'), sum(e[2] - e[1] for e in m if e[0] == 'whip')], float)


def _phase(on, i, a, b):
    """last frame before a and first frame from b on in which foot i is on the floor (None = it is not in the file)"""
    P, Q = np.where(on[:a, i])[0], np.where(on[b:, i])[0]
    return (int(P[-1]), int(b + Q[0])) if len(P) and len(Q) else None


def _ways(legs, on, low, a, b, walking, speed):
    """candidates for the stretch [a, b), best first: (name, function qc -> (qc, stretch), [(foot, from, to)] held on the floor)"""
    off, land = [[i for i in range(2) if on[f, i]] for f in (a - 1, b)]
    # the foot that pushed off stays longer on its ball, the other one lands earlier
    for i in off:
        for j in land:
            if i == j:
                continue
            P, Q = _phase(on, i, a, b)[0], _phase(on, j, a, b)[1]
            for air in range(0, HOP + 2) if walking else range(FLIGHT, b - a):
                need = b - a - air + (1 if walking and air == 0 else 0)                       # a walker has both feet down for a moment
                for early in sorted(range(need + 1), key=lambda e: abs(e - 0.4 * need)):
                    late = need - early
                    for r in (8, 11, 6):
                        def way(qc, i=i, j=j, late=late, early=early, P=P, Q=Q, r=r):
                            qc, r1 = legs[i].hold(qc, P, P + late + 1, P, after=r, push=late) if late else (qc, 0.0)
                            qc, r2 = legs[j].hold(qc, Q - early, Q + 1, Q, before=r) if early else (qc, 0.0)
                            return qc, max(r1, r2)
                        yield f'flight {b - a} to {air}', way, [(i, P, P + late + 1), (j, Q - early, Q + 1)]
    # a foot that stands still in the air: the step is there, 8 or 10 cm too high
    for j in range(2):
        c = max(0, a - 6)
        for s0, s1 in _runs((speed[c:b + 6, j] < 2.9) & (low[c:b + 6, j] > AIR)):
            s0, s1 = s0 + c, s1 + c
            if s1 - s0 < 5 or s1 <= a or s0 >= b:
                continue
            for r in (6, 8, 5):
                yield 'stand', lambda qc, j=j, s0=s0, s1=s1, r=r: legs[j].hold(qc, s0, s1, (s0 + s1) // 2, before=r, after=r), [(j, s0, s1)]
    # a hop on one leg: the hanging foot comes down where it hangs
    for j in range(2) if walking else ():
        if j in off and j in land:
            continue
        for m in sorted(range(a, b), key=lambda m: abs(2 * m - a - b)):
            for r in (8, 11):
                yield 'step', lambda qc, j=j, m=m, r=r: legs[j].hold(qc, a - 1, b + 1, m, before=r, after=r), [(j, a - 1, b + 1)]


def ground(rig, qc, hips, sc, skip=None, fps=FPS):
    """no stretch without a foot on the floor that is longer than a real one. Returns qc, the list of repairs and the frames in which a repair holds a foot down (n, 2)"""
    n, rep, down, tried = len(qc), [], np.zeros((len(qc), 2), bool), set()
    for _ in range(12):
        _, A, H, B = points(rig, qc, hips, sc)
        todo = [r for r in air_runs(H, B, hips, fps, skip) if not any(abs(r[0] - x) < 4 for x in tried)]
        if not todo:
            break
        a, b, walking = todo[0]
        tried.add(a)
        legs, low = [Leg(rig, qc, hips, sc, i) for i in range(2)], low_points(H, B)
        speed = np.linalg.norm(np.gradient(A, axis=0), axis=-1) * fps
        lo, hi = max(0, a - 45), min(n, b + 45)
        before, best = _faults(rig, qc, hips, sc, lo, hi), None
        for name, way, held in _ways(legs, low <= AIR, low, a, b, walking, speed):
            q2, reach = way(qc)
            if reach > REACH or (_faults(rig, q2, hips, sc, lo, hi) > before).any():
                continue
            _, _, H2, B2 = points(rig, q2, hips, sc)
            if not any(x < b + 3 and y > a - 3 for x, y, _ in air_runs(H2, B2, hips, fps)):
                best = (name, q2, held, reach)
                break
        if best is None:
            rep.append(('kept', round(a / fps, 2), round(b / fps, 2)))
            continue
        qc = best[1]
        for i, x, y in best[2]:
            down[x:y, i] = True
        rep.append((best[0], round(a / fps, 2), round(b / fps, 2), 'reach %.2f' % best[3]))
    return qc, rep, down


def flat_toes(qc, down, r=6):
    """a toe that a repair put on the floor lies in line with its shoe, with r-frame ramps (no snap when a later pass straightens it)"""
    qc = qc.copy()
    for i, s in enumerate('LR'):
        if not down[:, i].any():
            continue
        w = gauss(down[:, i].astype(float)[:, None], r / 2.5)[:, 0]
        w = np.clip(w / max(w.max(), 1e-6), 0, 1)[:, None]
        f, t = IX[f'foot.{s}'], IX[f'toe.{s}']
        qc[:, t] = nlerp(qc[:, t], qc[:, f], w)
    return qc


def run(rig, qc, hips, sc, skip=None, do_pin=True, do_air=True, feet=None):
    """both passes; feet (n, 2, 4) = the support track of the file (anchor, support 0..1): a foot that a repair holds down is marked on it"""
    rep, down = {}, np.zeros((len(qc), 2), bool)
    if do_air:
        qc, rep['air'], down = ground(rig, qc, hips, sc, skip)
    if do_pin:
        qc, rep['pin'] = pin(rig, qc, hips, sc, keep=None)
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
    ap.add_argument('--no-air', action='store_true')
    ap.add_argument('--only')
    a = ap.parse_args()
    A = Anim.load(a.src)
    for pid, p in A.players.items():
        if a.only and pid not in a.only.split(','):
            continue
        rig = Rig.get(p.rig)
        R = np.broadcast_to(rig.R, p.q.shape)
        qc = qmul(p.q, qconj(R))
        qc2, rep = run(rig, qc, p.hips, p.sc, do_pin=not a.no_pin, do_air=not a.no_air, feet=p.feet)
        if any(rep.values()):
            print(pid, rep)
        p.q = qmul(qc2, R)
    A.save(a.dst)


if __name__ == '__main__':
    main()
