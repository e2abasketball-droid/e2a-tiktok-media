#!/usr/bin/env python3
"""Hands and shoes stay outside of the other players: last look at all pairs of bodies, after the ball is fitted to the hands.

    python3 tools/gev2/motion/contacts.py --anim x.anim.json [--play P.json] [--out y.anim.json] [--report r.json]      (default: writes into the same file)

Arms  a forearm or a hand that is inside another body moves out of it, back towards the own ribs, over about a quarter of a second (elbow by two-bone
      IK, the hand keeps its direction). What is left is a legal light contact: LIGHT metres. Hands on the ball never move.
      A hand between two men, where the way home leads through one of them: 26 directions and six lengths, the shortest one with room.
Feet  two shoes in the same place: the foot that swings passes beside the planted one; of two planted feet the one that arrives later stands
      a little further out, for its whole stance, so nothing slides.
Heads a pass that would go through a head: the defender leans out of its way.
Wrists hand and forearm turn together: no wrist twisted beyond what an arm can do.
Toes  that snap flat in one frame at a landing take 0.1 s.
Pelvis, trunk, ball and every mark of the play stay where they are.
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
from anim import Anim, Rig, qconj, qmul, qnorm, qrot  # noqa: E402
from behave import arm_ik, leg_ik  # noqa: E402
from gev2.ball.common import capsules, refresh_arm_morphs  # noqa: E402
from engine import IX, fk  # noqa: E402
from layers import REST, soften_arms  # noqa: E402
from mx import axang, gauss, rotvec, smooth01, unit, yaw_of  # noqa: E402

FPS = 60
LIGHT = {'trunk': 0.012, 'head': 0.0, 'thigh': 0.02, 'shin': 0.03, 'upperarm': 0.03, 'forearm': 0.03, 'hand': 0.03}   # m a hand may be inside
WIDTH, SIGMA = 8, 4.0         # frames: a push is held this long to both sides, then smoothed
ROUNDS = 8
SHOE = 0.052                  # m: half the width of a shoe (the capsules of the judge are 0.045)
PRESSED = 0.05               # m: as far as the arms of a set screener give way
MAXPUSH = 0.55               # m, and never past the place where the hand is at rest in front of the own ribs
SQUEEZED = 0.05              # m: a hand that is still that deep inside after all rounds is between two men; every way out is tried
WAYS = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if x or y or z], float)
FURTHER = (0.06, 0.10, 0.14, 0.18, 0.24, 0.30)


def kind(name):
    return name.rstrip('LR') if name not in ('trunk', 'head') else name


def seg(P, a, b):
    d = b - a
    u = np.clip(((P - a) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-12), 0, 1)
    q = a + d * u[..., None]
    v = P - q
    return np.linalg.norm(v, axis=-1), v


def envelope(lam):
    """length of the push (n,): smooth in time and never shorter than what one frame needs"""
    d = lam.copy()
    for k in range(1, WIDTH + 1):
        d[k:] = np.maximum(d[k:], lam[:-k])
        d[:-k] = np.maximum(d[:-k], lam[k:])
    return gauss(d[:, None], SIGMA)


def arm_points(rig, qc, hips, sc, s):
    P = fk(rig, qc, hips, sc)
    fr = rig.fingers[s]
    h = IX[f'hand.{s}']
    at = lambda x: P[:, h] + qrot(qc[:, h], np.broadcast_to((np.asarray(x) - rig.head[h]) * sc, (len(qc), 3)))      # noqa: E731
    e, w = P[:, IX[f'forearm.{s}']], P[:, h]
    return np.stack([e, e + (w - e) / 3, e + (w - e) * 2 / 3, w, at(fr['palm']), at(fr['T'])], 1), np.array([0.045, 0.04, 0.038, 0.035, 0.03, 0.022]) * sc, P


def on_ball(A, pid, n, pad=10):
    """(n, 2) weights 1 = this hand is on the ball (with `pad` frames to both sides)"""
    X = A.ball.pos
    J = A.joints(pid)
    out = np.zeros((n, 2))
    for k, s in enumerate('LR'):
        c = np.linalg.norm(J['palm' + s] - X, axis=1) < 0.19
        e = c.astype(float)
        for d in range(1, pad):
            e[d:] = np.maximum(e[d:], c[:-d])
            e[:-d] = np.maximum(e[:-d], c[d:])
        out[:, k] = np.clip(gauss(e[:, None], 2.5)[:, 0], 0, 1)
    return out


def arms(A, screens=()):
    """screens = [(player, first frame, last frame)]: a man who sets a screen keeps his fists on his own body when somebody runs into him"""
    n = A.n
    S = {}
    for pid, p in A.players.items():
        rig = Rig.get(p.rig)
        S[pid] = dict(rig=rig, qc=qmul(p.q, np.broadcast_to(qconj(rig.R), p.q.shape)), push=np.zeros((2, n, 3)), ball=on_ball(A, pid, n), hit=set(), max={},
                      best=[(1e9, np.zeros((n, 3))), (1e9, np.zeros((n, 3)))])
        y = gauss(np.unwrap(yaw_of(S[pid]['qc'][:, IX['chest']]))[:, None], 6)[:, 0]
        S[pid]['fwd'], S[pid]['left'] = np.stack([np.cos(y), np.sin(y), 0 * y], 1), np.stack([-np.sin(y), np.cos(y), 0 * y], 1)
    q0 = {k: v['qc'].copy() for k, v in S.items()}
    ids = list(A.players)
    near = {(i, j): np.linalg.norm(A.players[i].hips[:, :2] - A.players[j].hips[:, :2], axis=1) < 1.7 for i in ids for j in ids if i != j}

    def pose(i):
        p, st = A.players[i], S[i]
        qc = q0[i].copy()
        for k, s in enumerate('LR'):
            if s not in st['hit']:
                continue
            pu = st['push'][k]
            w = smooth01(np.linalg.norm(pu, axis=1) / 0.01)
            pts, _, P = arm_points(st['rig'], q0[i], p.hips, p.sc, s)
            pole = unit(pts[:, 0] + 0.7 * pu - 0.5 * (P[:, IX[f'upperarm.{s}']] + pts[:, 3] + pu) + 1e-9)
            qc = arm_ik(st['rig'], qc, p.hips, p.sc, s, palm_at(st['rig'], q0[i], P, p.sc, s) + pu, q0[i][:, IX[f'hand.{s}']], w, None, pole, w)[0]
            for b in ('clavicle', 'upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb'):       # untouched frames stay bit for bit
                z = IX[f'{b}.{s}']
                qc[w <= 0, z] = q0[i][w <= 0, z]
        st['qc'] = qc
        p.q = qmul(qc, np.broadcast_to(st['rig'].R, qc.shape))

    for it in range(ROUNDS + 1):
        C = {k: capsules(A, k) for k in ids}
        moved = 0.0
        for i in ids:
            p, st = A.players[i], S[i]
            foes = [j for j in ids if j != i and near[i, j].any()]
            if not foes:
                continue
            for k, s in enumerate('LR'):
                pts, rad, P = arm_points(st['rig'], st['qc'], p.hips, p.sc, s)
                sh = P[:, IX[f'upperarm.{s}']]
                cand, bm = [], np.zeros(n)
                for j in foes:
                    m = np.where(near[i, j] & (st['ball'][:, k] < 0.5))[0]
                    if not len(m):
                        continue
                    for name, a, b, r in C[j]:
                        kd = kind(name)
                        if kd not in LIGHT:
                            continue
                        R = r + rad - LIGHT[kd]
                        d, v = seg(pts[m], a[m][:, None], b[m][:, None])
                        x = (R[None] - d).argmax(1)
                        dm = R[x] - d[np.arange(len(m)), x]
                        g = np.where(dm > 0)[0]
                        if len(g):
                            vv = v[g, x[g]]
                            ax = unit(b[m[g]] - a[m[g]])
                            cand.append((m[g], vv, ax, R[x[g]], dm[g]))
                            bm[m[g]] = np.maximum(bm[m[g]], dm[g])
                # the way out: back to the own body (hands in front of the ribs), a little along the surface normal of the other one
                lam, nrm = np.zeros(n), np.zeros((n, 3))
                for m, vv, ax, R, dm in cand:
                    nrm[m] += unit(vv) * dm[:, None]
                home = sh + (0.26 * st['fwd'] + 0.05 * (1 if s == 'L' else -1) * st['left']) * p.sc - [0, 0, 0.30 * p.sc] - pts[:, 3]
                far = smooth01(np.linalg.norm(home, axis=1, keepdims=True) / 0.15)       # a hand that is home already leaves along the normal
                U = unit(gauss(unit(home) * far + (1.6 - far) * unit(gauss(nrm, 5) + 1e-9), 3) + 1e-9)
                if cand:
                    for m, vv, ax, R, dm in cand:
                        w = U[m] - ax * (U[m] * ax).sum(1, keepdims=True)          # what moves it away from the axis of the capsule
                        c = np.maximum(np.linalg.norm(w, axis=1), 0.35)
                        w = w / c[:, None]
                        z = (vv * w).sum(1)
                        lam[m] = np.maximum(lam[m], (-z + np.sqrt(np.maximum(z * z + R * R - (vv * vv).sum(1), 0))) / c)
                left = float(np.maximum(bm - 0.003, 0).sum())
                if left < st['best'][k][0] - 1e-6:
                    st['best'][k] = (left, st['push'][k].copy())
                if bm.max() < 0.003 or it == ROUNDS:
                    continue
                moved = max(moved, float(bm.max()))
                st['push'][k] += U * envelope(np.minimum(lam, 0.15)) * (1 - st['ball'][:, k:k + 1])
                L = np.linalg.norm(st['push'][k], axis=1, keepdims=True)
                if k not in st['max']:                       # not only in the first round: an arm that makes room can touch the next man
                    st['max'][k] = np.clip(gauss(np.linalg.norm(home, axis=1, keepdims=True), 4) + 0.06, 0.10, MAXPUSH)
                    for who, f0, f1 in screens:
                        if who == i:
                            w = smooth01((np.arange(n) - f0 + 8) / 8) * smooth01((f1 + 8 - np.arange(n)) / 8)
                            st['max'][k] = np.minimum(st['max'][k], (PRESSED + (1 - w) * MAXPUSH)[:, None])
                st['push'][k] *= np.minimum(1, st['max'][k] / np.maximum(L, 1e-6))
                st['hit'].add(s)
            if st['hit'] and it < ROUNDS:
                pose(i)
        if moved < 0.004:
            break
    for i in ids:
        if S[i]['hit']:
            for k in (0, 1):                                                          # the round that left the least, not the last one
                S[i]['push'][k] = S[i]['best'][k][1]
            pose(i)

    def inside(i, k, C):
        """(n,) metres that arm k of player i is inside other bodies now"""
        p, st, out = A.players[i], S[i], np.zeros(n)
        pts, rad, _ = arm_points(st['rig'], st['qc'], p.hips, p.sc, 'LR'[k])
        for j, caps in C.items():
            m = np.where(near[i, j] & (st['ball'][:, k] < 0.5))[0]
            for name, a, b, r in caps:
                if len(m) and kind(name) in LIGHT:
                    d, _ = seg(pts[m], a[m][:, None], b[m][:, None])
                    out[m] = np.maximum(out[m], (r + rad - LIGHT[kind(name)] - d).max(1))
        return out

    for i in ids:
        for k in (0, 1):
            if 'LR'[k] not in S[i]['hit']:
                continue
            C = {j: capsules(A, j) for j in ids if j != i and near[i, j].any()}
            deep = inside(i, k, C)
            if deep.max() <= SQUEEZED:
                continue
            env = envelope((deep > 0.02).astype(float)).clip(0, 1)                    # one way out for the whole contact
            was, best = S[i]['push'][k].copy(), (float(np.maximum(deep - 0.003, 0).sum()), None)
            for start in (was, was * (1 - env)):                                      # from where the rounds left it, and from its own place
                for far in FURTHER:
                    for way in WAYS:
                        S[i]['push'][k] = start + env * far * unit(way)
                        pose(i)
                        cost = float(np.maximum(inside(i, k, C) - 0.003, 0).sum()) + 0.3 * far
                        if cost < best[0]:
                            best = (cost, S[i]['push'][k].copy())
            S[i]['push'][k] = was if best[1] is None else best[1]
            pose(i)
    rep = []
    for i in ids:
        if S[i]['hit']:
            p, st = A.players[i], S[i]
            hit = np.max([np.linalg.norm(st['push'][k], axis=1) for k in (0, 1)], 0) > 0        # an arm that has to hurry takes its time
            soft = soften_arms(st['qc'], np.maximum(st['ball'], 1.0 - gauss(hit.astype(float)[:, None], 6).clip(0, 1)))
            ch = np.abs(soft - st['qc']).reshape(n, -1).max(1) > 1e-7
            p.q[ch] = qmul(soft, np.broadcast_to(st['rig'].R, soft.shape))[ch]
            refresh_arm_morphs(A, i)
            for k, s in enumerate('LR'):
                m = np.linalg.norm(S[i]['push'][k], axis=1)
                f = 0
                while f < n:
                    if m[f] > 0.01:
                        g = f
                        while g < n and m[g] > 0.01:
                            g += 1
                        rep.append({'who': i, 'hand': s, 't': [round(f / FPS, 2), round(g / FPS, 2)], 'push': round(float(m[f:g].max()), 3)})
                        f = g
                    f += 1
    return rep


def palm_at(rig, qc, P, sc, s):
    h = IX[f'hand.{s}']
    return P[:, h] + qrot(qc[:, h], np.broadcast_to((np.asarray(rig.fingers[s]['palm']) - rig.head[h]) * sc, (len(qc), 3)))


def soles(A, pid):
    J = A.joints(pid)
    r = {s: (J['heel' + s], J['toe' + s]) for s in 'LR'}
    p = A.players[pid]
    rig = Rig.get(p.rig)
    H = rig.fk(p.q, p.hips, p.sc)
    for s in 'LR':
        r[s] = (rig.point(p.q, H, p.sc, f'foot.{s}', rig.restJoints[f'heel{s}'] + [0, -0.03, 0.04]), rig.point(p.q, H, p.sc, f'foot.{s}', rig.restJoints[f'toe{s}']))
    return r


def seg2(p1, q1, p2, q2):
    """closest points of two segments, frame by frame (sampled: a shoe is short)"""
    u = np.linspace(0, 1, 9)
    a = p1[:, None] + (q1 - p1)[:, None] * u[None, :, None]
    b = p2[:, None] + (q2 - p2)[:, None] * u[None, :, None]
    d = np.linalg.norm(a[:, :, None] - b[:, None], axis=-1).reshape(len(p1), -1)
    k = d.argmin(1)
    i = np.arange(len(p1))
    return d[i, k], a[i, k // 9] - b[i, k % 9]


def stances(sup):
    out, f, n = [], 0, len(sup)
    while f < n:
        if sup[f] > 0.5:
            g = f
            while g < n and sup[g] > 0.5:
                g += 1
            out.append((f, g))
            f = g
        f += 1
    return out


def carry(sup, m, f, g):
    """weight (n,) of a small shift of one foot at frame m: a planted foot is moved for its whole stance and the swings before and after bring it
    there; a swinging foot makes a small detour"""
    n, w, S = len(sup), np.zeros(len(sup)), stances(sup)
    k = next((z for z in S if z[0] <= m < z[1]), None)
    if k:
        f0, g0 = k
        lo = max([z[1] for z in S if z[1] <= f0], default=0)
        hi = min([z[0] for z in S if z[0] >= g0], default=n)
        w[f0:g0] = 1
        if f0 > lo:
            w[lo:f0] = smooth01((np.arange(lo, f0) - lo) / (f0 - lo))
        if hi > g0:
            w[g0:hi] = 1 - smooth01((np.arange(g0, hi) - g0 + 1) / (hi - g0))
        if (f0 == lo and f0 > 0) or (g0 == hi and hi < n):       # no swing to hide it in
            return None
        return w
    lo = max([z[1] for z in S if z[1] <= m], default=0)
    hi = min([z[0] for z in S if z[0] > m], default=n)
    x = np.arange(lo, hi)
    w[lo:hi] = smooth01((x - lo + 1) / max(4, min(10, f - lo + 1))) * smooth01((hi - x) / max(4, min(10, hi - g + 1)))
    return w


def carries(sup, m, f, g, near=6):
    """the ways to shift one foot at frame m: its own (`carry`), and for a foot in the air that is about to land or has just left also the shift of
    that stance: a detour that has to be over when the shoe lands is no way out"""
    out, S = [carry(sup, m, f, g)], stances(sup)
    if sup[m] <= 0.5:
        out += [carry(sup, z[0], f, g) for z in S if 0 < z[0] - m <= near] + [carry(sup, z[1] - 1, f, g) for z in S if 0 <= m - z[1] < near]
    return [w for w in out if w is not None]


def feet(A, tries=24):
    """shoes beside each other instead of inside each other: the deepest contact first; every way out is tried and only a real improvement is kept"""
    n, rep, ids = A.n, [], list(A.players)
    Z = {(i, k): soles(A, i)['LR'[k]] for i in ids for k in (0, 1)}
    off = {k: np.zeros((n, 3)) for k in Z}
    root = {i: gauss(A.players[i].hips[:, :2], 4) for i in ids}
    sup = {(i, k): A.players[i].feet[:, k, 3] for i, k in Z}
    legs, hold = {}, {i: on_ball(A, i, n, 30).max(1) for i in ids}                             # rather the man without the ball
    for i in ids:
        J = A.joints(i)
        for k, s in enumerate('LR'):
            legs[i, k] = (J['hip' + s], J['an' + s], 0.99 * float(np.linalg.norm(J['hip' + s][0] - J['kn' + s][0]) + np.linalg.norm(J['kn' + s][0] - J['an' + s][0])))
    near = {(i, j): np.linalg.norm(root[i] - root[j], axis=1) < 1.5 for i in ids for j in ids if i != j}

    def gap(a, b, o=0.0, fr=slice(None)):
        d, v = seg2(*[(x + off[a] + o)[fr] for x in Z[a]], *[(x + off[b])[fr] for x in Z[b]])
        return SHOE * (A.players[a[0]].sc + A.players[b[0]].sc) - d, v

    pairs = [((i, a), (j, b)) for x, i in enumerate(ids) for j in ids[x + 1:] if near[i, j].any() for a in (0, 1) for b in (0, 1)]
    dead = np.zeros(n, bool)
    dep = {k: gap(*k)[0] for k in pairs}
    for _ in range(tries):
        best = max(((float(np.where(dead, 0, dep[k]).max()), k) for k in pairs), default=(0, None), key=lambda x: x[0])
        if best[0] < 0.008:
            break
        a, b = best[1]
        D = np.where(dead, 0, dep[a, b])
        m = int(D.argmax())
        f, g = next(z for z in stances((dep[a, b] > 0.004).astype(float)) if z[0] <= m < z[1])
        v = gap(a, b)[1][m] * [1, 1, 0]
        opts = []
        for who, oth, sg, w in [(a, b, 1, w) for w in carries(sup[a], m, f, g)] + [(b, a, -1, w) for w in carries(sup[b], m, f, g)]:
            fr = np.where(w > 0)[0]
            fr = fr[(fr > m - 90) & (fr < m + 90)]
            others = [k for k in Z if k[0] != who[0] and near[who[0], k[0]][fr].any()]
            was = max(float(gap(who, k, fr=fr)[0].max()) for k in others)
            u0 = unit((v * sg)[None] + 1e-9)[0]
            to = unit(np.append(root[who[0]][m] - root[oth[0]][m], 0)[None])[0]             # towards the own body
            over = [np.array([0, 0, 1.0]), unit((u0 + [0, 0, 1.0])[None])[0], unit((to + [0, 0, 1.0])[None])[0]] if not w[sup[who] > 0.5].any() else []     # a foot in the air also steps over it
            for u in [u0, -u0, to, unit((u0 + to)[None] + 1e-9)[0], np.array([-u0[1], u0[0], 0]), np.array([u0[1], -u0[0], 0])] + over:     # -u0: two shoes that cross
                for amp in (best[0] + 0.004, best[0] * 1.6 + 0.004, 0.13):
                    o = u * amp * w[:, None]
                    now = max(float(gap(who, k, o, fr)[0].max()) for k in others)
                    own = Z[who[0], 1 - who[1]]                                                       # not into the other shoe of the same player
                    d, _ = seg2(*[(x + off[who] + o)[fr] for x in Z[who]], *[(x + off[who[0], 1 - who[1]])[fr] for x in own])
                    hip, ank, long = legs[who]
                    far = float((np.linalg.norm((ank + off[who] + o - hip)[fr], axis=1) - np.maximum(long, np.linalg.norm((ank - hip)[fr], axis=1))).max())     # a leg has its length
                    so = float(np.linalg.norm(off[who] + o, axis=1).max())                              # all it moved so far: two men share a long way
                    opts.append((max(now, 0) + 0.15 * so + 2 * max(0, 0.09 - float(d.min())) + 2 * max(0, far) + (0.01 if sup[who][m] > 0.5 else 0) + 0.01 * hold[who[0]][m], now, was, amp,
                                 who, oth, o))
        opts.sort(key=lambda x: x[0])
        if not opts or opts[0][1] > 0.6 * best[0]:
            dead[max(0, f - 3):g + 3] = True
            continue
        _, now, was, amp, who, oth, o = opts[0]
        off[who] += o
        for k in pairs:
            if who in k:
                dep[k] = gap(*k)[0]
        rep.append({'who': who[0], 'foot': 'LR'[who[1]], 't': round(m / FPS, 2), 'other': oth[0], 'depth': round(best[0], 3), 'after': round(max(now, 0), 3), 'moved': round(float(amp), 3)})
    for i in ids:
        if not any(np.abs(off[i, k]).max() > 0 for k in (0, 1)):
            continue
        p = A.players[i]
        rig = Rig.get(p.rig)
        qc = qmul(p.q, np.broadcast_to(qconj(rig.R), p.q.shape))
        ft = p.feet.copy()
        for k, s in enumerate('LR'):
            o = off[i, k]
            m = np.abs(o).max(1) > 1e-5
            if not m.any():
                continue
            T, Sh, F = IX[f'thigh.{s}'], IX[f'shin.{s}'], IX[f'foot.{s}']
            P = fk(rig, qc, p.hips, p.sc)
            l1 = np.linalg.norm(rig.head[Sh] - rig.head[T]) * p.sc
            l2 = np.linalg.norm(rig.head[F] - rig.head[Sh]) * p.sc
            (a_, b_), _, _ = leg_ik(qc[:, T], qc[:, Sh], P[:, T], P[:, Sh], P[:, F], P[:, F] + o, l1, l2)
            qc[m, T], qc[m, Sh] = a_[m], b_[m]
            ft[:, k, :2] += o[:, :2]
        q = p.q.copy()
        ch = np.abs(off[i, 0]).max(1) + np.abs(off[i, 1]).max(1) > 1e-5
        q[ch] = qmul(qc, np.broadcast_to(rig.R, qc.shape))[ch]
        p.q, p.feet = q, ft
    return rep


def toes(A, lim=1300.0):
    """toes that snap flat in one or two frames at a landing take about 0.1 s"""
    c = 0
    for i, p in A.players.items():
        for s in 'LR':
            f, t = IX[f'foot.{s}'], IX[f'toe.{s}']
            w = np.degrees(np.linalg.norm(rotvec(qmul(p.q[1:, t], qconj(p.q[:-1, t]))), axis=-1)) * FPS
            bad = np.zeros(A.n)
            bad[1:] = w > lim
            if not bad.any():
                continue
            c += int(bad.sum())
            r = qmul(qconj(p.q[:, f]), p.q[:, t])
            r = r * np.cumprod(np.concatenate([[1.0], np.where((r[1:] * r[:-1]).sum(-1) < 0, -1.0, 1.0)]))[:, None]
            m = np.clip(1.5 * gauss(np.convolve(bad, np.ones(9), 'same').clip(0, 1)[:, None], 2), 0, 1)
            q = p.q.copy()
            q[:, t] = np.where(m > 1e-3, qmul(p.q[:, f], qnorm(r * (1 - m) + gauss(r, 2.5) * m)), p.q[:, t])
            p.q = q
    return c


def swing_toes(A, rest=10.0, keep=0.15):
    """A toe that carries no weight lies in line with its shoe. The motion library keeps the bend of the push-off (up to 80 degrees) until the next
    step: in a close picture the sole bends up like rubber. The bend goes as far as the floor allows: a foot that pushes off or lands on its ball keeps
    what it needs. Returns [frames in the air with more than 20 degrees before, after]"""
    before = after = 0
    for p in A.players.values():
        rig = Rig.get(p.rig)
        for s in 'LR':
            f, t = IX[f'foot.{s}'], IX[f'toe.{s}']
            r = rotvec(qmul(qconj(p.q[:, f]), p.q[:, t]))
            a = np.degrees(np.linalg.norm(r, axis=-1))
            H = rig.fk(p.q, p.hips, p.sc)
            ball = rig.restJoints[f'ball{s}']
            z = rig.point(p.q, H, p.sc, f'foot.{s}', ball)[:, 2]
            axis = r / np.maximum(1e-6, np.radians(a))[:, None]

            def bend(d):
                q = p.q.copy()
                q[:, t] = qmul(p.q[:, f], qnorm(np.concatenate([axis * np.sin(np.radians(a - d) / 2)[:, None], np.cos(np.radians(a - d) / 2)[:, None]], -1)))
                return q

            tip = lambda q: rig.point(q, H, p.sc, f'toe.{s}', ball + np.array([0, -0.09, 0.0]))[:, 2]   # noqa: E731
            low = np.minimum(tip(p.q), 0.003)

            def allowed(d):
                """as much of the change as the floor allows: a foot that pushes off keeps its bend"""
                k, go = np.zeros(A.n), np.ones(A.n, bool)
                for u in np.linspace(0.1, 1.0, 10):
                    go &= tip(bend(d * u)) >= low
                    k = np.where(go, u, k)
                return d * k

            d = allowed(gauss(allowed(np.maximum(0.0, a - rest) * (1 - keep))[:, None], 1.5)[:, 0])
            air = z > 0.025
            before += int((air & (a > 20)).sum())
            after += int((air & (a - d > 20)).sum())
            p.q = bend(d)
    return [before, after]


def dodge(A, room=0.02):
    """a pass that would go through the head of a defender: he sees it and leans out of its way (trunk and neck, a quarter of a second)"""
    rep, n = [], A.n
    state = np.empty(n, object)
    rle = A.ball.state_rle or [[0, '']]
    for k, (i, v) in enumerate(rle):
        state[i:rle[k + 1][0] if k + 1 < len(rle) else n] = v
    fly = state == 'pass'
    X = A.ball.pos
    for pid, p in A.players.items():
        rig = Rig.get(p.rig)
        cap = next(c for c in capsules(A, pid) if c[0] == 'head')
        d, v = seg(X, cap[1], cap[2])
        g = np.where(fly, d - cap[3] - 0.121 - room, 1.0)
        for f0, f1 in stances((g < 0).astype(float)):
            m = f0 + int(g[f0:f1].argmin())
            hd = 0.5 * (cap[1][m] + cap[2][m])
            path = unit((X[min(n - 1, m + 3)] - X[max(0, m - 3)])[None])[0]
            out = -v[m] - path * (-v[m] @ path)                                       # away from the ball, across its path
            out = unit((out * [1, 1, 0.35])[None] + 1e-9)[0]
            amp = float(-g[m]) + 0.01
            w = smooth01(1 - np.abs(np.arange(n) - m) / 26.0) * 1.0
            q = qmul(p.q, np.broadcast_to(qconj(rig.R), p.q.shape))
            pel = A.joints(pid)['pelvis'][m]
            nk = A.joints(pid)['neck'][m]
            for lever, bones, share in ((hd - pel, ('spine', 'chest', 'neck', 'head', 'clavicle', 'upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb'), 0.7), (hd - nk, ('neck', 'head'), 0.3)):
                ax = np.cross(lever, out)
                a = min(amp * share / max(np.linalg.norm(lever), 0.1) / max(float(np.linalg.norm(np.cross(unit(lever[None])[0], out))), 0.3), np.radians(16))
                r = axang(np.broadcast_to(unit(ax[None])[0], (n, 3)), a * w)
                for i, b in enumerate(A.bones):
                    if b.split('.')[0] in bones:
                        q[:, i] = qmul(r, q[:, i])
            ch = w > 0
            p.q = np.where(ch[:, None, None], qmul(q, np.broadcast_to(rig.R, q.shape)), p.q)
            rep.append({'who': pid, 't': round(m / FPS, 2), 'inside': round(float(-(g[m] + room)), 3)})
    return rep


def wrists(A, limit=105.0, share=0.62):
    """a hand turns with the forearm, not at the wrist (a skin twisted by 170 degrees looks like a sweet wrapper). The roll of the hand against the
    upper arm is shared: 62 % in the forearm (up to 85 degrees), the rest at the wrist. What no arm can do (wrist bent more than 85 degrees, roll far
    over the limit) is replaced for a free hand by the way from the last possible pose to the next one; a roll over `limit` is turned back"""
    n, c, before, after = A.n, lambda a: (a + 180) % 360 - 180, 0, 0        # noqa: E731
    for i, p in A.players.items():
        rig = Rig.get(p.rig)
        qc = qmul(p.q, np.broadcast_to(qconj(rig.R), p.q.shape))
        ball = on_ball(A, i, n, 7)
        for k, s in enumerate('LR'):
            U, F, H = (IX[f'{b}.{s}'] for b in ('upperarm', 'forearm', 'hand'))
            fing = [IX[f'{b}.{s}'] for b in ('fingers1', 'fingers2', 'thumb')]
            r0 = unit(REST[f'forearm.{s}'][0])
            fd = unit(qrot(qc[:, F], np.broadcast_to(r0, (n, 3))))

            def twist(a, b):
                r = qmul(a, qconj(b))
                return c(2 * np.degrees(np.arctan2((r[:, :3] * fd).sum(-1), r[:, 3])))
            b = twist(qc[:, F], qc[:, U])
            before += int((np.abs(twist(qc[:, H], qc[:, F])) > 70).sum())
            ref = qmul(axang(fd, -np.radians(b)), qc[:, F])                                         # the forearm without its roll
            hand = qc[:, H].copy()
            bend = np.degrees(np.arccos(np.clip((qrot(hand, np.broadcast_to(r0, (n, 3))) * fd).sum(-1), -1, 1)))
            bad = ((bend > 85) | (np.abs(twist(hand, ref)) > 140)) & (ball[:, k] < 0.3)
            if bad.any():
                bad = (np.convolve(bad.astype(float), np.ones(9), 'same') > 0) & (ball[:, k] < 0.6)
                L = qmul(qconj(ref), hand)
                for f, g in stances(bad.astype(float)):
                    if f == 0 and g == n:
                        continue
                    x = smooth01((np.arange(f, g) - f + 1) / (g - f + 1))[:, None]
                    q0, q1 = L[max(f - 1, 0)] if f else L[g], L[g] if g < n else L[f - 1]
                    q1 = q1 if (q0 * q1).sum() >= 0 else -q1
                    v = rotvec(qmul(q1[None], qconj(q0[None])))[0]
                    a = np.linalg.norm(v)
                    L[f:g] = qmul(axang(np.broadcast_to(v / max(a, 1e-9), (g - f, 3)), a * x[:, 0]), np.broadcast_to(q0, (g - f, 4)))
                hand = np.where(bad[:, None], qnorm(qmul(ref, L)), hand)
            T = twist(hand, ref)
            over = np.convolve((np.abs(T) > limit).astype(float), np.ones(25), 'same').clip(0, 1)      # a normal hand stays as it is
            over = gauss(over[:, None], 5)[:, 0] * (1 - ball[:, k])
            dT = c(gauss(np.clip(T, -limit, limit)[:, None], 6)[:, 0] - T) * over
            hand = qmul(axang(fd, np.radians(dT)), hand)
            lo = gauss(np.clip(share * (T + dT), -85, 85)[:, None], 4)[:, 0]
            qc[:, F] = qmul(axang(fd, np.radians(lo)), ref)
            dq = qmul(hand, qconj(qc[:, H]))
            for x in [H] + fing:
                qc[:, x] = qmul(dq, qc[:, x])
            after += int((np.abs(twist(qc[:, H], qc[:, F])) > 70).sum())
        p.q = qmul(qc, np.broadcast_to(rig.R, qc.shape))
        refresh_arm_morphs(A, i)
    return [before, after]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--anim', required=True)
    ap.add_argument('--play', help='play file: who sets a screen, and when')
    ap.add_argument('--out')
    ap.add_argument('--report')
    a = ap.parse_args()
    A = Anim.load(a.anim)
    screens = []
    if a.play:
        with open(a.play) as f:
            screens = [(k, int(x['from'] * FPS), int(x['to'] * FPS)) for k, v in (json.load(f).get('actions') or {}).items() for x in v if x['type'] == 'screen']
    rep = {'play': A.play, 'dodge': dodge(A), 'feet': feet(A), 'arms': arms(A, screens), 'toe_frames': toes(A), 'bent_toes_in_the_air': swing_toes(A), 'twisted_wrist_frames': wrists(A)}
    A.save(a.out or a.anim)
    if a.report:
        with open(a.report, 'w') as f:
            json.dump(rep, f, indent=1)
    print('contacts', A.play, f"{len(rep['arms'])} arm moves, {len(rep['feet'])} foot moves, frames with a wrist twisted over 70 degrees {rep['twisted_wrist_frames'][0]} -> {rep['twisted_wrist_frames'][1]}, "
          f"with a bent toe in the air {rep['bent_toes_in_the_air'][0]} -> {rep['bent_toes_in_the_air'][1]}")
    for k in ('dodge', 'feet', 'arms'):
        for x in rep[k]:
            print('  ', k, json.dumps(x))


if __name__ == '__main__':
    main()
