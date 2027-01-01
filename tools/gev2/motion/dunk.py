#!/usr/bin/env python3
"""Two-hand dunk: replaces the finish of one player in a finished animation file (bodies, ball, net and rim events).

  python3 tools/gev2/motion/dunk.py --play P.json --anim x.anim.json [--out y.anim.json]     the play has a layup with "dunk": true, "hands": 2
  python3 tools/gev2/motion/dunk.py --derive gev2-spain gev2-spain-dunk                       writes the play file from the layup version

The catch and the first step stay as they are. From there the whole body is built: last step with the brake, take-off from one foot with the
other knee up, ball from the chest over the head, pushed down through the ring with both hands, a short hang, landing on both feet.
Physics, not drawing: in the air the CENTRE OF MASS of the posed body (de Leva masses) flies on a parabola and the pelvis follows from it;
while he hangs, the centre of mass swings on the arms (a rope that only pulls), and it falls from there. The ball is in both hands until its
centre is through the ring, then it falls through the net (ball/shot.py). Times are offsets from the make (event t1)."""
import pathlib
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, '..')), os.path.abspath(os.path.join(HERE, '..', 'ball'))]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))      # tools/: `common` and `states` by their full names, the Lab has them too
import impact  # noqa: E402
from anim import Anim, Rig, qconj, qmul, qrot, rle  # noqa: E402
from engine import Foot, decay, fk, foot_angles, foot_quat, leg_ik  # noqa: E402
from layers import IX, REST, arm_ik, cloth, morphs, splice  # noqa: E402
from net import rim_shake  # noqa: E402
from mx import align, axang, expmap, gauss, qz, rotvec, smooth01, unit, wrap, yaw_of  # noqa: E402

FPS, G, HOLD = 60, 9.81, 0.133
RIM, RING = np.array([0.0, 1.575, 3.05]), 0.234
UP = np.array([0, 0, 1.0])
#      offsets from the make (s). splice = he lands from the catch on the foot of the last push
T = dict(splice=-0.81, push=-0.655, plant=-0.615, low=-0.545, takeoff=-0.385, grab=0.060, letgo=0.36)
EARLY = 7                           # frames before that landing at which the dunk takes over: it chooses where the foot comes down
PELVIS = 1.925                      # height of the pelvis at the make: the lowest one from which both palms still push the ball through the plane of the ring
SEAT = (0.104, 0.016)               # where a tube of 19 mm lies in the closed hand of the athlete (m from the wrist: along the fingers, in front of the palm), measured on the mesh
SCALE = 0.9594                      # PELVIS and LOW are for a man of 2.015 m (sc of the rig); a smaller one has to jump higher: 1.17 m of trunk and arm per unit of sc
R_MAKE = 0.485                      # pelvis to the axis of the ring at the make: the forearms pass in front of the iron
STEP, AHEAD = (0.55, 0.95), 0.40    # length of the last step (m), and how far in front of the pelvis the last foot comes down
ONE = 0.07                          # the left hand leaves the ring first (s)
SWING = 7.0                         # how much his arms stop the forward speed on the ring (1/s): his head stays in front of the net, hips and legs swing
LOW, SAVE = 0.888, 0.24              # lowest pelvis before the push; the step that saves the balance after the landing (m)
LEAN = dict(                        # forward lean of the trunk (degrees, offsets from the make): shoulders low over the last step, up through the push, a crunch over the ring
    hips=((-0.86, 10), (-0.74, 19), (-0.63, 25), (-0.54, 20), (-0.385, 4), (-0.21, -5), (-0.05, 3), (0.06, 6), (0.20, -20), (0.36, -7)),
    chest=((-0.86, 14), (-0.74, 29), (-0.63, 38), (-0.54, 31), (-0.385, 9), (-0.22, -7), (-0.07, 9), (0.05, 17), (0.20, 1), (0.36, 3)),
    head=((-0.86, 0), (-0.74, 4), (-0.63, 5), (-0.54, -4), (-0.385, -18), (-0.20, -25), (-0.05, 0), (0.06, 12), (0.20, 8), (0.36, 8)))
TURNS = 3                           # passes of that turn (the forearm moves with the hand)
EASE = 0.7                          # share by which the fingers of the held ball turn (in the plane of the palm) towards the forearm before the dunk (V2.1: 0)
PHI = np.radians(35)                # hands on the ring, angle from the line player - ring
MASS = {'trunk': 0.4346, 'head': 0.0694, 'upperarm': 0.0271, 'forearm': 0.0162, 'hand': 0.0061, 'thigh': 0.1416, 'shin': 0.0433, 'foot': 0.0137}


def keys(t, K):
    """smooth monotone curve through [(time, value or vector)], flat at both ends and at every turn (Fritsch-Carlson)"""
    x = np.array([k[0] for k in K], float)
    y = np.array([np.atleast_1d(k[1]) for k in K], float)
    h = np.diff(x)[:, None]
    d = np.diff(y, axis=0) / h
    m = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        ok = d[i - 1] * d[i] > 0
        m[i] = np.where(ok, (a + b) / np.where(ok, a / np.where(ok, d[i - 1], 1) + b / np.where(ok, d[i], 1), 1), 0)
    t = np.asarray(t, float)
    i = np.clip(np.searchsorted(x, t, 'right') - 1, 0, len(x) - 2)
    u = np.clip((t - x[i]) / h[i, 0], 0, 1)[:, None]
    r = (2 * u**3 - 3 * u**2 + 1) * y[i] + (u**3 - 2 * u**2 + u) * h[i] * m[i] + (-2 * u**3 + 3 * u**2) * y[i + 1] + (u**3 - u**2) * h[i] * m[i + 1]
    return r[:, 0] if np.ndim(K[0][1]) == 0 else r


def herm(t, t0, p0, v0, t1, p1, v1):
    T_ = t1 - t0
    u = np.clip((t - t0) / T_, 0, 1)
    u = u.reshape(u.shape + (1,) * np.ndim(p0))
    return (2 * u**3 - 3 * u**2 + 1) * p0 + (u**3 - 2 * u**2 + u) * T_ * v0 + (-2 * u**3 + 3 * u**2) * p1 + (u**3 - u**2) * T_ * v1


def com(rig, qc, P, sc):
    """centre of mass of the posed body"""
    j = lambda b: P[:, IX[b]]                                                   # noqa: E731
    c = MASS['trunk'] * (0.47 * j('hips') + 0.53 * j('neck'))
    c = c + MASS['head'] * (j('head') + qrot(qc[:, IX['head']], np.broadcast_to(np.array([0, 0, 0.09 * sc]), P[:, 0].shape)))
    for s in 'LR':
        tip = j(f'hand.{s}') + 0.10 * unit(j(f'hand.{s}') - j(f'forearm.{s}'))
        toe = j(f'toe.{s}')
        for b, a, z, k in (('upperarm', j(f'upperarm.{s}'), j(f'forearm.{s}'), 0.577), ('forearm', j(f'forearm.{s}'), j(f'hand.{s}'), 0.457), ('hand', j(f'hand.{s}'), tip, 0.7),
                           ('thigh', j(f'thigh.{s}'), j(f'shin.{s}'), 0.41), ('shin', j(f'shin.{s}'), j(f'foot.{s}'), 0.446), ('foot', j(f'foot.{s}'), toe, 0.5)):
            c = c + MASS[b] * (a * (1 - k) + z * k)
    return c


def swing(x, v, pivot, F, L0, T_, hz=960, stop=12.0):
    """the centre of mass hangs on the arms: gravity, a rope that only pulls (stiff, damped) and arms that stop the forward speed"""
    w, z, X, dt = 24.0, 0.65, [], 1.0 / hz
    x, v = x.copy(), v.copy()
    for i in range(int(round(T_ * hz)) + 1):
        if i % (hz // FPS) == 0:
            X.append(x.copy())
        d = x - pivot
        L = np.linalg.norm(d)
        a = -G * UP
        if L > L0:
            a = a - d / L * max(0.0, w * w * (L - L0) + 2 * z * w * float(v @ d) / L)
        a = a - stop * F * float(v @ F)
        v = v + a * dt
        x = x + v * dt
    return np.array(X), v


def grip(rig, s, d, nn):
    """hand rotation (change from rest) with the fingers along d and the palm facing nn (made orthogonal to d)"""
    nn = unit(nn)
    d = unit(d - (d * nn).sum(-1, keepdims=True) * nn)
    N = len(d)
    r0 = REST[f'hand.{s}']
    return align(np.broadcast_to(r0[1], (N, 3)), np.broadcast_to(r0[0], (N, 3)), nn, d)


def dunk(A, play, e):
    """changes A in place; returns a report"""
    pid = e['player']
    p = A.players[pid]
    rig, sc, n = Rig.get(p.rig), p.sc, A.n
    f = np.arange(n)
    t = f / FPS
    tm = e['t1']
    K = {k: tm + v for k, v in {**T, **(e.get('plan') or {})}.items()}
    fr = {k: int(round(v * FPS)) for k, v in K.items()}
    qa, ha = qmul(p.q, np.broadcast_to(qconj(rig.R), p.q.shape)), p.hips.copy()
    Pa = fk(rig, qa, ha, sc)
    X0 = A.ball.pos.copy()
    feet0 = p.feet.copy()
    # ---- directions: e_ from the ring to the player, F forward, S to his left
    a1 = fr['splice']                                                           # he lands from the catch on his right foot
    a0 = a1 - EARLY                                                             # trunk, arms, ball and both feet belong to the dunk from here, the pelvis from a1
    K['start'] = a0 / FPS
    e_ = unit((ha[a1] - RIM) * [1, 1, 0])
    F, S = -e_, np.array([e_[1], -e_[0], 0.0])
    yF = np.arctan2(F[1], F[0])
    at = lambda r, l, z=0.0: RIM * [1, 1, 0] + np.asarray(r)[..., None] * e_ + np.asarray(l)[..., None] * S + np.asarray(z)[..., None] * UP   # noqa: E731
    rad = lambda x: ((x - RIM) * e_).sum(-1)                                    # noqa: E731
    lat = lambda x: ((x - RIM) * S).sum(-1)                                     # noqa: E731
    FT = {s: Foot(rig, s, sc) for s in 'LR'}
    # ---- the standing end of the file, moved to where he lands
    still = (feet0[1:, :, 3].min(1) > 0.5) & (np.abs(np.diff(feet0[:, :, :2], axis=0)).max((1, 2)) < 1e-3)
    fz, flen = longest(still, fr['letgo'])
    ballA = {s: Pa[:, IX[f'foot.{s}']] + qrot(qa[:, IX[f'foot.{s}']], np.broadcast_to(FT[s].ball, (n, 3))) for s in 'LR'}
    cA = 0.5 * (ballA['L'][fz] + ballA['R'][fz]) * [1, 1, 0]
    v_ = (ballA['L'][fz] - ballA['R'][fz])[:2]
    turn = float(wrap(yF + np.pi / 2 + np.radians(-9) - np.arctan2(v_[1], v_[0])))
    # ---- the two feet of the last step: the first one comes down under him, the second one a real step further on
    r1 = rad(ha[a1]) - 0.14
    rL = max(r1 - float(np.clip(r1 - 1.02, *STEP)), 0.92)
    rt = rL - 0.125                                                             # pelvis at the last touch of the floor
    # ---- posture of the trunk: forward lean of pelvis, chest, head (degrees); positive = forward
    k = lambda *q: keys(t, [(tm + a, b) for a, b in q])                         # noqa: E731
    fall = 0.40                                                                 # (recomputed) letgo -> landing
    out = None
    for it in range(4):
        tl = K['letgo'] + fall
        dl = tl - tm
        lean = {'hips': k(*LEAN['hips'], (dl, 10), (dl + 0.22, 28), (dl + 0.62, 5)),
                'chest': k(*LEAN['chest'], (dl, 15), (dl + 0.22, 37), (dl + 0.62, 7)),
                'head': k(*LEAN['head'], (dl, 16), (dl + 0.22, 16), (dl + 0.62, 2))}
        qb = qa.copy()
        yq = np.broadcast_to(qz(np.array(yF + np.pi / 2)), (n, 4))
        tilt = lambda deg, axis=S: axang(np.broadcast_to(axis, (n, 3)), np.radians(deg))    # noqa: E731
        qb[:, IX['hips']] = qmul(tilt(lean['hips']), yq)
        qb[:, IX['spine']] = qmul(tilt(0.5 * (lean['hips'] + lean['chest'])), yq)
        qb[:, IX['chest']] = qmul(tilt(lean['chest']), yq)
        qb[:, IX['neck']] = qmul(tilt(0.5 * (lean['chest'] + lean['head'])), yq)
        qb[:, IX['head']] = qmul(tilt(lean['head']), yq)
        # ---- legs in the air: thigh forward, shin back (degrees, world), toes pointed (against the shin), leg out to the side
        air = {'R': dict(th=k((-0.70, -14), (-0.60, 14), (-0.50, 56), (-0.385, 92), (-0.28, 80), (-0.14, 42), (0.0, 20), (0.10, 34), (0.21, 52), (0.36, 14), (0.46, 20)),
                         sh=k((-0.70, 40), (-0.60, 86), (-0.50, 66), (-0.385, 14), (-0.28, 14), (-0.14, 26), (0.0, 34), (0.10, 24), (0.21, 4), (0.36, 34), (0.46, 24)),
                         pl=k((-0.70, 22), (-0.55, 24), (-0.385, 6), (-0.20, 26), (0.46, 18)), out=k((-0.70, 1), (-0.385, 3), (0.0, 6), (0.46, 9))),
               'L': dict(th=k((-0.385, -12), (-0.27, -20), (-0.12, -12), (0.0, 0), (0.10, 22), (0.21, 44), (0.36, 8), (0.46, 14)),
                         sh=k((-0.385, 12), (-0.27, 30), (-0.12, 44), (0.0, 48), (0.10, 34), (0.21, 10), (0.36, 40), (0.46, 26)),
                         pl=k((-0.385, 50), (-0.25, 34), (0.46, 18)), out=k((-0.385, 1), (0.0, 6), (0.46, 9)))}
        for s, g in (('L', 1), ('R', -1)):
            w = air[s]
            side = axang(np.broadcast_to(F, (n, 3)), np.radians(g * w['out']))
            toe_out = qmul(np.broadcast_to(qz(np.array(g * np.radians(7))), (n, 4)), yq)
            qb[:, IX[f'thigh.{s}']] = qmul(side, qmul(tilt(-w['th']), toe_out))
            qb[:, IX[f'shin.{s}']] = qmul(side, qmul(tilt(w['sh']), toe_out))
            q_, _ = foot_quat(FT[s], np.full(n, yF + g * np.radians(8)), np.radians(w['sh'] + w['pl']), np.zeros(n))
            qb[:, IX[f'foot.{s}']] = qb[:, IX[f'toe.{s}']] = q_
        # ---- where the feet stand
        plantL = at(rL, 0.055)
        anchorR = at(r1, float(np.clip(lat(ballA['R'][a1]), -0.13, -0.06)))
        # ---- pelvis: stance by curves, flight and hang from the centre of mass
        top = PELVIS + 1.17 * round(SCALE - sc, 3)
        hb = ha.copy() if out is None else out['h'].copy()
        if out is None:
            hb[a1:] = at(np.interp(t[a1:], [K['splice'], K['takeoff'], tm, n / FPS], [2.0, rt, R_MAKE, 0.3]), 0 * t[a1:], np.interp(t[a1:], [K['splice'], K['takeoff'], tm, tl, n / FPS], [0.98, 1.20, top, 1.1, 1.1]))
        arms(rig, qb, hb, sc, t, tm, tl, K, F, S, e_, A, pid, X0, Pa, qa, final=False)
        P = fk(rig, qb, hb, sc)
        c = com(rig, qb, P, sc) - hb
        c[a0:] = gauss(c[a0:], 1.2)
        i0, i1, ig, il = fr['takeoff'], fr['make'] if 'make' in fr else int(round(tm * FPS)), fr['grab'], fr['letgo']
        # toe-off: leg long, foot on its toes
        l1, l2 = (np.linalg.norm(rig.head[IX[a]] - rig.head[IX[b]]) * sc for a, b in (('shin.L', 'thigh.L'), ('foot.L', 'shin.L')))
        qf, _ = foot_quat(FT['L'], np.array([yF + np.radians(8)]), np.radians(np.array([62.0])), np.zeros(1))
        ank = plantL - qrot(qf, FT['L'].ball[None])[0]
        hipL = P[i0, IX['thigh.L']] - hb[i0]
        dxy = np.linalg.norm((at(rt, 0.0) + hipL - ank)[:2])
        zt = ank[2] + np.sqrt((0.985 * (l1 + l2))**2 - dxy**2) - hipL[2]
        p0, p1 = at(rt, 0.0, zt) + c[i0], at(R_MAKE, 0.0, top) + c[i1]
        dt = (i1 - i0) / FPS
        v0 = (p1 - p0) / dt + 0.5 * G * dt * UP
        tt = np.arange(0, ig - i0 + 1) / FPS
        Cf = p0 + v0 * tt[:, None] - 0.5 * G * UP * tt[:, None]**2
        vg = v0 - G * UP * tt[-1]
        pivot = at(RING * np.cos(PHI), 0.0, 3.05)
        L0 = 0.585 + 0.60 + 0.075 - c[il, 2] - 0.02
        Ch, vl = swing(Cf[-1], vg, pivot, F, L0, (il - ig) / FPS, stop=SWING)
        # landing: the pelvis comes down to landing height
        zl = 1.10
        cz = Ch[-1][2] - c[min(n - 1, il + 22), 2]
        fall = float((vl[2] + np.sqrt(vl[2]**2 + 2 * G * (cz - zl))) / G)
        nl = int(round(fall * FPS))
        fall = nl / FPS
        tt = np.arange(0, nl + 1) / FPS
        Cl = Ch[-1] + vl * tt[:, None] - 0.5 * G * UP * tt[:, None]**2
        fl = il + nl
        h = ha.copy()
        h[i0:ig + 1] = Cf - c[i0:ig + 1]
        h[ig:il + 1] = Ch[:il - ig + 1] - c[ig:il + 1]
        h[il:fl + 1] = Cl - c[il:fl + 1]
        h[i0:fl + 1] = np.concatenate([h[i0:i0 + 2], gauss(h[i0:fl + 1], 1.0)[2:-2], h[fl - 1:fl + 1]])
        # stance before the take-off: the hips sink over both feet (0.78 of standing), then one push of 0.16 s up to the speed of the flight
        vt = (h[i0 + 1] - h[i0]) * FPS
        ap, al, ax = fr['push'], fr['plant'], fr['low']
        va = (ha[a1 + 1] - ha[a1 - 1]) * FPS / 2
        Z = LOW * sc / SCALE
        rp, vp = rL + AHEAD, -min(3.2, 1.6 * (rad(ha[a1]) - rL - AHEAD) / (K['plant'] - t[a1]) + 0.6 * float(va @ e_))
        vp = float(np.clip(vp, -3.2, -2.0))
        rr = np.concatenate([herm(t[a1:al], t[a1], rad(ha[a1]), float(va @ e_), K['plant'], rp, vp), herm(t[al:i0], K['plant'], rp, vp, K['takeoff'], rt, float(vt @ e_))])
        ll = keys(t[a1:i0], [(t[a1], lat(ha[a1])), (K['plant'], 0.0), (K['takeoff'], float(lat(h[i0])))])
        z = np.concatenate([herm(t[a1:ap], t[a1], ha[a1, 2], va[2], K['push'], Z + 0.066, -0.95), herm(t[ap:al], K['push'], Z + 0.066, -0.95, K['plant'], Z + 0.028, -0.72),
                            herm(t[al:ax], K['plant'], Z + 0.028, -0.72, K['low'], Z, 0.0), herm(t[ax:i0], K['low'], Z, 0.0, K['takeoff'], h[i0, 2], vt[2])])
        h[a1:i0] = at(rr, ll, z)
        # landing: knees give, he stands up
        vh = (h[fl] - h[fl - 1]) * FPS
        cB = (h[fl] + (0.05 + 0.5 * SAVE) * F) * [1, 1, 0]                       # middle of the feet when he stands; one of them comes down SAVE behind its place
        b1, b2 = min(n - 2, fl + 14), min(n - 2, fl + 42)
        h[fl:b1] = herm(t[fl:b1], t[fl], h[fl], vh, t[b1], cB - (0.10 + 0.5 * SAVE) * F + 0.82 * UP, 0.25 * F)
        h[b1:] = herm(t[b1:], t[b1], cB - (0.10 + 0.5 * SAVE) * F + 0.82 * UP, 0.25 * F, t[b2], cB - 0.02 * F + 1.09 * UP, 0 * F)
        out = dict(h=h, fl=fl, cB=cB, v0=v0, vh=vh, Cf=Cf, vl=vl)
    h = out['h']
    fl = out['fl']
    tl = fl / FPS
    # ---- legs on the floor: solved to the planted feet
    half = np.stack([np.cos(turn) * v_[0] - np.sin(turn) * v_[1], np.sin(turn) * v_[0] + np.cos(turn) * v_[1]]) / 2
    land = {'L': out['cB'] + np.append(half, 0), 'R': out['cB'] - np.append(half, 0)}
    yawA = {s: float(foot_angles(FT[s], qa[fz:fz + 1, IX[f'foot.{s}']])[0][0]) + turn for s in 'LR'}
    P = fk(rig, qb, h, sc)
    con = np.zeros((n, 2), bool)
    con[:a0] = feet0[:a0, :, 3] > 0.5
    first = {'L': land['L'], 'R': land['R'] - SAVE * F}                           # one foot lands behind its place and saves the balance with a step
    s0, s1 = fl + 15, fl + 31
    where = {'L': np.broadcast_to(plantL, (n, 3)).copy(), 'R': np.broadcast_to(anchorR, (n, 3)).copy()}
    for s in 'LR':
        where[s][fl:] = first[s]
        where[s][s0:] = land[s]
    legs = {}
    for i, (s, g) in enumerate((('L', 1), ('R', -1))):
        th, sh, ft, to = (IX[f'{b}.{s}'] for b in ('thigh', 'shin', 'foot', 'toe'))
        Ft = FT[s]
        ya = yF + g * np.radians(8)
        fk_ank = P[:, ft].copy()
        qf_air = qb[:, ft].copy()
        tgt, qf, qt, on = fk_ank.copy(), qf_air.copy(), qb[:, to].copy(), np.zeros(n, bool)
        def stand(a, b, ball, yaw, pitch):
            q_, _ = foot_quat(Ft, np.full(b - a, yaw), np.radians(pitch), np.zeros(b - a))
            fl_, _ = foot_quat(Ft, np.full(b - a, yaw), np.zeros(b - a), np.zeros(b - a))
            qf[a:b], qt[a:b] = q_, fl_
            tgt[a:b] = ball * [1, 1, 0] - qrot(q_, np.broadcast_to(Ft.ball, (b - a, 3))) + UP * 0.0
            tgt[a:b, 2] = -qrot(q_, np.broadcast_to(Ft.ball, (b - a, 3)))[:, 2] + (Ft.ball[2] + rig.head[ft][2] * sc)
            on[a:b] = True
        def step(a, b, p0, v0, v1, lift=0.0):
            """the foot in the air from frame a (position, speed) to where it stands at frame b, turned in on the way"""
            m = f[a:b]
            tgt[a:b] = herm(t[a:b], t[a], p0, v0, t[b], tgt[b], v1) + UP * (lift * np.sin(np.pi * (m - a) / (b - a))**2)[:, None]
            q0 = qa[a, ft] if a == a0 else qf[a - 1]
            rel = rotvec(qmul(qf[b:b + 1], qconj(q0[None])))[0]
            qf[a:b] = qmul(expmap(smooth01((m - a) / (b - a))[:, None] * rel), np.broadcast_to(q0, (len(m), 4)))
            qt[a:b] = qf[a:b]
            on[a:b] = True
        speed0 = (Pa[a0, ft] - Pa[a0 - 1, ft]) * FPS
        if s == 'R':
            a, b = a1, fr['push']
            stand(a, b, anchorR, yF + g * np.radians(10), keys(t[a:b], [(t[a], 16.0), (t[a] + 0.035, 0.0), (t[b] - 0.035, 6.0), (t[b], 50.0)]))
            con[a:b, i] = True
            step(a0, a, Pa[a0, ft], speed0, np.array([0, 0, -1.6]) + 0.5 * F)
            st = b
        else:
            a, b = fr['plant'], fr['takeoff']
            stand(a, b, plantL, ya, keys(t[a:b], [(K['plant'], 0.0), (K['low'] + 0.055, 2.0), (K['takeoff'], 62.0)]))
            con[a:b, i] = True
            step(a0, a, Pa[a0, ft], speed0, np.array([0, 0, -1.2]) + 0.8 * F)
            st = b
        # the last part of the fall: the foot goes to where it will stand
        ta = max(fr['letgo'] + 4, fl - 16)
        stand(fl, n, land[s], yawA[s], keys(t[fl:n], [(t[fl], 26.0), (t[fl] + 0.085, 0.0), (t[n - 1] + 1, 0.0)]))
        con[fl:, i] = True
        if s == 'R' and s1 < n - 2:
            stand(fl, s0, first[s], yawA[s], keys(t[fl:s0], [(t[fl], 20.0), (t[fl] + 0.085, 0.0), (t[s0] - 0.06, 0.0), (t[s0], 34.0)]))
            con[s0:s1, i] = False
            step(s0, s1, tgt[s0 - 1], (tgt[s0 - 1] - tgt[s0 - 2]) * FPS, np.array([0, 0, -0.4]) + 0.2 * F, lift=0.05)
        r0_, r1_ = fk_ank[ta] - h[ta], tgt[fl] - h[fl]
        vr = (fk_ank[ta] - h[ta] - fk_ank[ta - 1] + h[ta - 1]) * FPS
        m = f[ta:fl]
        tgt[ta:fl] = h[ta:fl] + herm(t[ta:fl], t[ta], r0_, vr, t[fl], r1_, 0 * F)
        rel = rotvec(qmul(qf[fl:fl + 1], qconj(qf_air[ta:ta + 1])))[0]
        qf[ta:fl] = qmul(expmap(smooth01((m - ta) / (fl - ta))[:, None] * rel), np.broadcast_to(qf_air[ta], (len(m), 4)))
        qt[ta:fl] = qf[ta:fl]
        on[ta:fl] = True
        legs[s] = (th, sh, ft, to, tgt, qf, qt, on, st, ta)
    def solve_legs(q, hh, only=None):
        P_ = fk(rig, q, hh, sc)
        for s in 'LR':
            th, sh, ft, to, tgt, qf, qt, on, st, ta = legs[s]
            m = np.where(on if only is None else on & only)[0]
            if not len(m):
                continue
            yy = np.broadcast_to(qz(np.array(yF + np.pi / 2 + (0.12 if s == 'L' else -0.12))), (n, 4))
            q1, q2 = qmul(tilt(np.full(n, -30.0)), yy), qmul(tilt(np.full(n, 30.0)), yy)
            Q = q.copy()
            Q[m, th], Q[m, sh] = q1[m], q2[m]
            Pq = fk(rig, Q, hh, sc)
            (u1, u2), _, over = leg_ik(Q[m, th], Q[m, sh], P_[m, th], Pq[m, sh], Pq[m, ft], tgt[m], l1, l2, 0.997)
            q[m, th], q[m, sh], q[m, ft], q[m, to] = u1, u2, qf[m], qt[m]
        return q
    fkq = {s: qb[:, [IX[f'{b}.{s}'] for b in ('thigh', 'shin', 'foot', 'toe')]].copy() for s in 'LR'}
    qb = solve_legs(qb, h)
    for s in 'LR':                                   # from the push into the air without a jump of the joints
        st, ta = legs[s][8], legs[s][9]
        ks = [IX[f'{b}.{s}'] for b in ('thigh', 'shin', 'foot', 'toe')]
        q1, q2 = qb[st - 1][ks], qb[st - 2][ks]
        w = rotvec(qmul(q1, qconj(q2)))
        o0 = rotvec(qmul(qmul(expmap(w), q1), qconj(fkq[s][st])))
        v0_ = np.clip((w - rotvec(qmul(fkq[s][st + 1], qconj(fkq[s][st])))) * FPS, -9, 9)
        m = np.arange(st, ta)
        qb[np.ix_(m, ks)] = qmul(expmap(decay(o0, v0_, (m - st) / FPS, 0.075)), fkq[s][m])
    # ---- seams: from the running body into the dunk, and into the standing end of the file
    b = min(n - 6, fl + 38)
    qt_, ht_ = qa.copy(), ha.copy()
    src = fz + np.arange(n - b) * min(1.0, (flen - 1) / max(1, n - b - 1))        # a little slower when the file stands for a shorter time
    lo, mix = np.floor(src).astype(int), src - np.floor(src)
    hi = np.minimum(lo + 1, n - 1)
    rz = qz(np.full(n - b, turn))
    qt_[b:] = qmul(np.broadcast_to(rz[:, None], (n - b, qa.shape[1], 4)), np.stack([blend(qa[lo, j], qa[hi, j], mix) for j in range(qa.shape[1])], 1))
    d = ha[lo] * (1 - mix[:, None]) + ha[hi] * mix[:, None] - cA
    ht_[b:] = np.stack([np.cos(turn) * d[:, 0] - np.sin(turn) * d[:, 1], np.sin(turn) * d[:, 0] + np.cos(turn) * d[:, 1], d[:, 2]], 1) + out['cB']
    arms(rig, qb, h, sc, t, tm, tl, K, F, S, e_, A, pid, X0, Pa, qa, final=False)
    q, hh, _ = splice(qt_, ht_, np.zeros((n, 2, 2), bool), qb, h, np.zeros((n, 2, 2), bool), a0, b, half=0.075)
    for s in 'LR':                                   # planted feet stay planted through both seams
        ft, to = legs[s][2], legs[s][3]
        legs[s][5][b:], legs[s][6][b:] = q[b:, ft], q[b:, to]
        Ft = FT[s]
        legs[s][4][b:] = land[s] * [1, 1, 0] - qrot(q[b:, ft], np.broadcast_to(Ft.ball, (n - b, 3))) * [1, 1, 0] + UP * (ht_[b:, 2:3] * 0 + (fk(rig, qt_, ht_, sc)[b:, ft, 2:3]))
    touch = np.zeros(n, bool)
    touch[a0:fr['takeoff']] = True
    touch[fl - 2:] = True
    q = solve_legs(q, hh, touch)
    X, palm = arms(rig, q, hh, sc, t, tm, tl, K, F, S, e_, A, pid, X0, Pa, qa, final=True)
    # ---- write the player
    P = fk(rig, q, hh, sc)
    yaw = yaw_of(q[:, 0])
    fd = np.cos(yaw) * (P[:, IX['foot.L'], 0] - P[:, 0, 0]) + np.sin(yaw) * (P[:, IX['foot.L'], 1] - P[:, 0, 1])
    q[:a0], hh[:a0] = qa[:a0], ha[:a0]
    p.q, p.hips = qmul(q, np.broadcast_to(rig.R, q.shape)), hh
    ft_ = feet0.copy()
    ft_[a0:] = 0
    for i, s in enumerate('LR'):
        for m in f[a0:]:
            if con[m, i]:
                ft_[m, i] = [*where[s][m, :2], 0, 1]
    p.feet = ft_
    p.cloth = cloth(hh, yaw, (np.clip(fd / 0.45, -1, 1) + 1) / 4)
    p.morph = morphs(rig, q, p.morph_names)
    tags = []
    for i, v in (p.tags or [[0, 'run']]):
        if i < a0:
            tags.append([i, v])
    p.tags = tags + [[a0, 'dunk'], [fl, 'land'], [b, 'idle']]
    react = under_the_dunk(A, play, pid, tm)
    # ---- the ball after the hands
    ir = int(np.ceil(tm * FPS - 1e-6)) + 1            # first frame out of the hands: the one after the ring plane
    vr = (X[ir - 1] - X[ir - 2]) * FPS
    ball_after(A, pid, X, ir, vr, F, S, K, tm, palm, keep=bool(e.get('keep_catch')))
    return {'player': pid, 'ducks': react, 'make': round(tm, 3), 'takeoff': round(K['takeoff'], 3), 'grab': round(K['grab'], 3), 'letgo': round(K['letgo'], 3), 'land': round(tl, 3), 'v_up': round(float(out['v0'][2]), 2),
            'v_forward': round(float(-(out['v0'] @ e_)), 2), 'pelvis_make': round(float(hh[int(round(tm * FPS)), 2]), 3), 'pelvis_top': round(float(hh[:, 2].max()), 3), 'pelvis_stand': round(float(np.median(hh[-20:, 2])), 3),
            'landing_speed': round(float(-out['vh'][2]), 2), 'flight_s': round(tl - K['takeoff'], 2), 'path': [[round(i / FPS, 3), *np.round(hh[i, :2], 3).tolist()] for i in range(a0, n, 3)]}


def under_the_dunk(A, play, pid, tm, reach=2.3):
    """the defenders beside a dunk react: whoever stands turns away and ducks when the ball goes through, whoever jumped at it does so after his landing"""
    team = {x['id']: x['team'] for x in play['players']}
    m, out = int(round(tm * FPS)), []
    for k, p in A.players.items():
        v = p.hips[m, :2] - A.players[pid].hips[m, :2]
        if team[k] == team[pid] or np.linalg.norm(v) > reach:
            continue
        down = p.feet[:, :, 3].max(1) > 0.5
        air = next((f for f in range(m - 10, m + 12) if not down[f]), None)                    # a man in the air finishes his jump first
        f0 = m - 2 if air is None else next((f for f in range(max(air, m), A.n) if down[f]), A.n) + 5
        if f0 > A.n - 40:
            continue
        rig = Rig.get(p.rig)
        qc = qmul(p.q, np.broadcast_to(qconj(rig.R), p.q.shape))
        y = float(yaw_of(qc[f0:f0 + 1, IX['chest']])[0])
        jumped = f0 > m
        how = dict(deg=14.0, sink=0.03, turn=40.0, arm=0.0) if jumped else dict(deg=24.0, sink=0.10, turn=32.0)
        y += float(np.clip((np.arctan2(v[1], v[0]) - y + np.pi) % (2 * np.pi) - np.pi, -np.radians(how['turn']), np.radians(how['turn'])))       # where he looks once he has turned
        near = 'L' if (-v @ np.array([-np.sin(y), np.cos(y)])) > 0 else 'R'                  # the arm on the side of the dunk goes up
        qc, p.hips = impact.duck(rig, qc, p.hips, p.sc, f0, v, near, **how)
        p.q = qmul(qc, np.broadcast_to(rig.R, qc.shape))
        p.morph = morphs(rig, qc, p.morph_names)
        out.append([k, round(f0 / FPS, 2), 'after his jump' if jumped else 'standing'])
    return out


# (seconds to the make, (distance to the axis of the ring, height of the centre of the ball))
OVER = ((-0.21, (0.64, 2.98)), (-0.13, (0.49, 3.12)), (-0.09, (0.365, 3.177)), (-0.062, (0.24, 3.195)), (-0.036, (0.135, 3.178)), (-0.018, (0.080, 3.122)), (0.0, (0.060, 3.045)),
        (0.02, (0.045, 2.95)), (0.04, (0.02, 2.85)))


def arms(rig, q, h, sc, t, tm, tl, K, F, S, e_, A, pid, X0, Pa, qa, final):
    """ball path and both hands: on the ball, over the ring, on the iron, down for the landing. Writes into q; returns the ball and the palm targets"""
    n = len(t)
    a0 = int(round(K['start'] * FPS))
    k = lambda *g: keys(t, [(tm + a, b) for a, b in g])                         # noqa: E731
    # the ball in front of the body, then over the ring (above the iron until the event `t0`, 0.055 s before the make, on whatever frame that falls)
    rel = k((-0.86, (0.46, -0.02, 1.02)), (-0.765, (0.66, -0.03, 0.84)), (-0.63, (0.72, -0.02, 0.63)), (-0.54, (0.69, -0.01, 0.66)), (-0.46, (0.55, 0.0, 0.78)), (-0.385, (0.40, 0.0, 0.92)),
            (-0.30, (0.22, 0.0, 1.07)), (-0.21, (0.06, 0.0, 1.17)), (-0.13, (0.02, 0.0, 1.20)), (-0.05, (0.10, 0.0, 1.20)))
    body = h + rel[:, :1] * F + rel[:, 1:2] * S + rel[:, 2:3] * UP
    rg = k(*OVER)
    ring = RIM * [1, 1, 0] + rg[:, :1] * e_ + rg[:, 1:2] * UP
    w = smooth01((t - (tm - 0.20)) / 0.12)[:, None]
    X = body * (1 - w) + ring * w
    w = smooth01((t - K['start']) / 0.16)[:, None]
    X = (X0 + h - A.players[pid].hips) * (1 - w) + X * w             # leaves the ball path of the file within 0.16 s
    X[:a0] = X0[:a0]
    palms = {}
    for s, g in (('L', 1), ('R', -1)):
        Q, tgt, ks, mm = None, None, None, None
        for turn in ((None,) if EASE <= 0 else (None,) + ('ease',) * TURNS):
            Q, tgt, ks, mm = _side(rig, q, h, sc, t, tm, tl, K, F, S, e_, X, X0, Pa, qa, final, n, a0, k, s, g, Q if turn else None)
        q[np.ix_(mm, ks)] = Q[np.ix_(mm, ks)]
        palms[s] = tgt
    return X, palms


def _side(rig, q, h, sc, t, tm, tl, K, F, S, e_, X, X0, Pa, qa, final, n, a0, k, s, g, Q0):
    """one arm of the dunk; with Q0 (the arm of a first pass) the fingers turn in the plane of the palm towards that forearm while the ball is held (EASE)"""
    if True:
        fr = rig.fingers[s]
        ha_ = IX[f'hand.{s}']
        dv = lambda K_: np.stack([K_[:, 0], g * K_[:, 1], K_[:, 2]], 1) @ np.stack([F, S, UP])      # noqa: E731   (forward, out, up) -> world
        # contact: from the ball to the palm; fingers
        c = unit(dv(k((-0.65, (-0.40, 0.90, -0.15)), (-0.40, (-0.55, 0.78, -0.20)), (-0.21, (-0.66, 0.68, -0.30)), (-0.10, (-0.72, 0.62, -0.28)), (-0.05, (-0.74, 0.56, 0.02)), (0.0, (-0.66, 0.46, 0.46)))))
        d = unit(dv(k((-0.65, (0.72, -0.1, 0.65)), (-0.40, (0.42, -0.1, 0.88)), (-0.21, (0.12, -0.1, 1.0)), (-0.10, (0.25, -0.1, 0.95)), (-0.05, (0.62, -0.15, 0.68)), (0.0, (0.86, -0.15, 0.30)), (0.02, (0.92, -0.15, 0.0)))))
        W0 = np.array(fr['palm']) - np.array(fr['W'])
        pa = Pa[:, ha_] + qrot(qa[:, ha_], np.broadcast_to(W0 * sc, (n, 3)))
        ca = unit(pa - X0)
        fd = qrot(qa[:, ha_], np.broadcast_to(unit(REST[f'hand.{s}'][0]), (n, 3)))
        w = smooth01((t - K['start'] - 0.02) / 0.16)[:, None]
        far = np.linalg.norm(pa - X0, axis=1, keepdims=True)
        dist = HOLD * w + np.maximum(HOLD, np.where(far < 0.5, far, HOLD)) * (1 - w)
        c, d = unit(ca * (1 - w) + c * w), unit(fd * (1 - w) + d * w)
        dist = dist + k((-0.07, 0.0), (0.0, 0.021), (0.03, 0.021))[:, None]                          # through the ring: pushed by the fingers, the wrists stay over the iron
        if Q0 is not None:                     # wrist straight under a held ball: the palm stays where it is, the fingers follow the forearm
            P0 = fk(rig, Q0, h, sc)
            fa = unit(P0[:, IX[f'hand.{s}']] - P0[:, IX[f'forearm.{s}']])
            ir_ = int(np.ceil(tm * FPS - 1e-6))
            ew = EASE * smooth01((t - K['start'] - 0.02) / 0.16) * smooth01((ir_ / FPS + 0.10 - t) / 0.10)
            c = unit(c - (ew * (c * fa).sum(-1))[:, None] * fa)          # the palm goes round the ball to where the forearm lies along it
            cn = unit(c)
            fa = unit(fa - (fa * cn).sum(-1, keepdims=True) * cn)
            d = unit(d - (d * cn).sum(-1, keepdims=True) * cn)
            d = unit(d * (1 - ew[:, None]) + fa * ew[:, None])
        tgt, qh = X + c * dist, grip(rig, s, d, -c)
        w = smooth01((t - K['start'] + 1 / FPS) / 0.20)
        qh = blend(qa[:, ha_], qh, w)                             # out of the hand of the catch, no turn in one frame
        # the ring: over the iron, then hanging on it
        on = RIM * [1, 1, 0] + RING * np.cos(PHI) * e_ + g * RING * np.sin(PHI) * S + 3.05 * UP
        cp, sp = np.cos(PHI), np.sin(PHI)                                       # in to the axis of the ring from where this hand is: (forward, out)
        give = np.array([rim_shake(x, rim_events(K))[2] for x in t]) * (t < K['letgo'])            # the front of the ring gives under him
        # from flat over the iron to a hook: the finger roots carry him, wrist and forearm hang straight below them
        el = np.radians(k((0.02, 6.0), (0.060, 16.0), (0.13, 62.0), (0.40, 66.0)))
        ce, se = np.cos(el), np.sin(el)
        gd = unit(dv(np.stack([cp * ce, -sp * ce, se], 1)))
        gn = unit(dv(np.stack([cp * se, -sp * se, -ce], 1)))
        tube = on + 0.95 * give[:, None] * UP + 0.030 * smooth01((K['grab'] - t) / 0.03)[:, None] * UP
        grab = tube - sc * (SEAT[0] - 0.066) * gd - sc * (SEAT[1] + 0.004) * gn
        ir = int(np.ceil(tm * FPS - 1e-6))
        x = np.clip((t - ir / FPS) / (K['grab'] - ir / FPS), 0, 1)
        w, z = smooth01(x * 1.5)[:, None], smooth01((x - 0.25) / 0.75)[:, None]
        after = (tgt[ir] * (1 - w) + grab * w) * [1, 1, 0] + UP * (tgt[ir, 2] * (1 - z) + grab[:, 2:3] * z + 0.10 * x[:, None] * (1 - x[:, None]))      # outwards over the iron, then down on it
        tgt = np.where((np.arange(n) > ir)[:, None], after, tgt)
        w1 = smooth01(x)
        qg = grip(rig, s, gd, gn)
        qh = blend(qh, qg, w1)
        # after the ring: arms down and out for the balance of the landing
        dl = tl - tm
        P = fk(rig, q, h, sc)
        o = 0.05 if s == 'L' else -0.05                                                     # the arms do not do the same
        fre = k((0.35, (0.30, 0.38, 0.52)), (0.35 + 0.45 * (dl - 0.35), (0.28, 0.56 + o, 0.24)), (dl, (0.30 + o, 0.55, -0.08 + o)), (dl + 0.22, (0.36 + o, 0.42, -0.34 - o)), (dl + 0.60, (0.16, 0.36, -0.46)))
        free = P[:, IX['chest']] + dv(fre)
        fd_ = unit(dv(k((0.35, (0.4, 0.0, 0.8)), (0.52, (0.55, 0.35, 0.75)), (dl, (0.85, 0.30, 0.25)), (dl + 0.22, (0.85, 0.0, -0.45)), (dl + 0.60, (0.4, 0.0, -0.9)))))
        fn_ = unit(dv(k((0.35, (0.7, -0.2, -0.5)), (0.52, (0.7, -0.3, -0.5)), (dl, (0.25, -0.45, -0.85)), (dl + 0.60, (0.0, -0.95, -0.3)))))
        w = smooth01((t - K['letgo'] + (ONE if s == 'L' else 0.0)) / 0.20)                       # one hand after the other
        tgt = tgt * (1 - w[:, None]) + free * w[:, None]
        qh = blend(qh, grip(rig, s, fd_, fn_), w)
        # shoulders go up with the arms
        up = np.radians(22) * smooth01((t - (tm - 0.42)) / 0.24) * smooth01((K['letgo'] + 0.16 - t) / 0.16)
        dq = axang(np.broadcast_to(F * g, (n, 3)), up)
        m = np.arange(a0, n)
        if not final:
            q[m, IX[f'clavicle.{s}']] = qmul(dq, q[:, IX['chest']])[m]
            rest = qmul(axang(np.broadcast_to(S, (n, 3)), np.full(n, -np.radians(60))), q[:, IX['chest']])
            q[m, IX[f'upperarm.{s}']] = rest[m]
            q[m, IX[f'forearm.{s}']] = rest[m]
        hi = smooth01((t - (tm - 0.5)) / 0.25) * smooth01((tl - t) / 0.2)
        slam = smooth01((t - (tm - 0.11)) / 0.07) * smooth01((tm + 0.20 - t) / 0.10)      # elbows out while the forearms pass the iron
        pole = (g * S) * (0.75 - 0.15 * hi + 0.4 * slam)[:, None] + UP * (-0.65 * (1 - hi))[:, None] + F * (-0.15 + 0.85 * hi - 1.3 * slam)[:, None]
        ww = np.zeros(n)
        ww[a0:] = 1
        if final:                                    # the end of the file keeps its own arms
            ww = ww * smooth01((K['letgo'] + 0.05 - t) / 0.05)
        Q, _ = arm_ik(rig, q, h, sc, s, tgt, qh, ww, None, pole, 0.8 * ww * smooth01((t - K['start']) / 0.16))          # elbows leave the pose of the catch slowly
        ks = [IX[f'{b}.{s}'] for b in ('clavicle', 'upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb')]
        mm = np.where(ww > 0)[0]
        return Q, tgt, ks, mm


def longest(m, a):
    """start and length of the longest run of True in m from index a"""
    best, i = (a, 1), a
    while i < len(m):
        j = i
        while j < len(m) and m[j]:
            j += 1
        if j - i > best[1]:
            best = (i, j - i)
        i = j + 1
    return best


def blend(a, b, w):
    s = np.sign((a * b).sum(-1, keepdims=True))
    s = np.where(s == 0, 1, s)
    r = a * (1 - w[:, None]) + b * s * w[:, None]
    return r / np.linalg.norm(r, axis=-1, keepdims=True)


def rim_events(K):
    return [{'k': 'rim', 't': round(K['grab'], 4), 'v': 5.0}, {'k': 'hang', 't': round(K['grab'], 4), 't1': round(K['letgo'], 4), 'v': 0.03}]


def ball_after(A, pid, X, ir, vr, F, S, K, tm, palm, keep=False):
    """the ball falls through the net and bounces away; states, owner, touch and events of the file.
    keep (opt-in, play flag `keep_catch` on the dunk, ZB-01 1 Jan 2027): a catch that falls inside the first frames of the dunk (an
    alley-oop caught about 0.85 s before the make) keeps its labels: the ball still in the air stays `pass`, its first 0.15 s in the hands
    stay `reception` and the catch event stays, so the state machine has no pass -> controlled and handpose.catch_give sees the catch"""
    from gev2.ball import shot
    from gev2.ball import states as ST
    from gev2.ball.common import capsules
    n, b, end = A.n, A.ball, (A.n - 1) / FPS
    bodies = [(f'{k} {c[0]}', c[1], c[2], c[3]) for k in A.players for c in capsules(A, k) if not (k == pid and c[0][:4] in ('hand', 'fore'))]
    ta, xa, va, ev = shot.free_ball(X[ir - 1], vr, (ir - 1) / FPS, end + 0.02, bodies, FPS, 'make', centre=0.06)
    t = np.arange(n) / FPS
    m = np.arange(n) >= ir
    X[m] = np.stack([np.interp(t[m], ta, xa[:, c]) for c in range(3)], 1)
    a0 = int(round(K['start'] * FPS))
    st, ow, fl = (np.array(ST.expand(r, n), object) for r in (b.state_rle, b.holder_rle, b.flight_rle))
    st0, ow0, fl0 = st.copy(), ow.copy(), fl.copy()
    st[a0:ir], ow[a0:ir], fl[a0:ir] = 'controlled', pid, None
    st[ir:], ow[ir:], fl[ir:] = 'dead', None, None
    ex = (A.extra or {}).get('ball') or {}
    tc = np.array(ST.expand(ex.get('touch') or [[0, '']], n), object)
    tc0 = tc.copy()
    tc[a0:ir], tc[ir:] = 'LR', ''
    if keep:
        m = np.zeros(n, bool)
        m[a0:ir] = np.isin(st0[a0:ir], ('pass', 'reception'))
        st[m], ow[m], fl[m] = st0[m], ow0[m], fl0[m]
        air = m & (st0 == 'pass')
        tc[air] = tc0[air]
    # spin: the ball turns with the hands, keeps a slow forward roll after them
    q = b.spin.copy()
    om = np.zeros((n, 3))
    om[a0:ir] = S * (gauss(np.gradient(np.arctan2(((palm['L'] + palm['R']) / 2 - X)[:, 2], (((palm['L'] + palm['R']) / 2 - X) @ -F)))[:, None], 2.0) * FPS * 0.6)[a0:ir]
    om[ir:] = S * 2 * np.pi * 0.8
    for i in range(a0 + 1, n):
        q[i] = qmul(expmap(np.clip(om[i - 1], -14, 14) / FPS)[None], q[i - 1][None])[0]
        q[i] /= np.linalg.norm(q[i])
    b.pos, b.spin = X, q
    b.state_rle, b.holder_rle, b.flight_rle = rle(list(st)), rle(list(ow)), rle(list(fl))
    evs = [x for x in ex.get('events', []) if x['t'] < K['start'] or (keep and x['k'] == 'catch' and x['t'] < ir / FPS)]
    vm = (X[int(tm * FPS) + 1] - X[int(tm * FPS)]) * FPS
    evs += [{'k': 'make', 't': round(tm, 4), 'who': pid, 'v': np.round(vm, 2).tolist()}, {'k': 'release', 't': round(ir / FPS, 4), 'who': pid, 'what': 'dunk'}, *rim_events(K)]
    evs += [{'k': k if not k.startswith('body') else 'body', 't': round(float(x), 4), 'v': round(float(v), 2)} for x, k, v in ev]
    A.extra = {**(A.extra or {}), 'ball': {**ex, 'touch': rle(list(tc)), 'events': evs, 'retimed': [], 'net': {'t': round(tm, 4), 'v': np.round(vm, 2).tolist()}}}


# where the finisher and his helper run after the catch: (time, x, y) of the pelvis, measured from the dunk itself / beside his landing space
PATHS = {'gev2-spain-dunk': {'O5': [[4.62, 0.668, 3.435], [4.7, 0.581, 3.162], [4.8, 0.473, 2.877], [4.9, 0.39, 2.652], [5.0, 0.333, 2.495], [5.1, 0.286, 2.366], [5.2, 0.235, 2.226],
                                    [5.3, 0.198, 2.123], [5.4, 0.186, 2.088], [5.5, 0.167, 2.038], [5.6, 0.144, 1.974], [5.7, 0.129, 1.93], [5.8, 0.118, 1.898], [6.0, 0.112, 1.885],
                                    [6.2, 0.112, 1.885]],
                             'X3': [[5.02, 1.06, 2.345], [5.1, 0.995, 2.215], [5.2, 0.978, 2.115], [5.35, 0.975, 2.06], [5.8, 0.975, 2.04], [6.3, 0.985, 2.05]]}}


LAND = 6.2


def derive(src, dst):
    """the play with the dunk, from the play with the layup: same marks, tracks and events until the catch; the finisher runs the path of the
    dunk, his helpers land beside him, new marks for the finish"""
    plays = os.path.join(HERE, '..', '..', '..', 'template', 'tactical', 'plays')
    P = json.load(open(os.path.join(plays, src + '.json')))
    e = next(x for x in P['ball'] if x['type'] == 'layup')
    who, catch = e['player'], P['marks']['CATCH']
    make = round(catch + 0.908, 3)            # just before a frame: the ball is a few mm under the plane when the hands leave it
    P.update(id=dst, title='Spain pick and roll: the lob and the dunk')
    hold = next(x for x in P['ball'] if x['type'] == 'hold' and x['player'] == who and abs(x['to'] - e['t0']) < 1e-6)
    hold['to'] = round(make - 0.055, 3)
    e.update(t0=hold['to'], t1=make, dunk=True, hands=2, plan={'splice': -0.74})            # he lands from the catch 0.17 s after it, on the foot of the last push
    paths = PATHS[dst]
    for k, w in paths.items():
        if w:
            P['tracks'][k] = [x for x in P['tracks'][k] if x[0] < w[0][0] - 0.02] + w + ([[P['duration'], *w[-1][1:]]] if w[-1][0] < P['duration'] - 0.02 else [])
    m = P['marks']
    t = {k: make + v for k, v in {**T, **e['plan']}.items()}
    m.update({'roll.finish': round(t['plant'], 3), 'finish.takeoff': round(t['takeoff'], 3), 'finish.release': e['t0'], 'FINISH': e['t0'], 'finish.make': make, 'finish.hang': round(t['grab'], 3),
              'finish.letgo': round(t['letgo'], 3), 'finish.land': LAND, 'roll.end': LAND})
    P['marks'] = dict(sorted(m.items(), key=lambda x: x[1]))
    P['notes'] = [f'Generated by tools/gev2/motion/dunk.py --derive {src} {dst}: the layup of {who} becomes a two-hand dunk. finish.release = the ball starts to come down over the ring,',
                  'finish.make = ball centre in the ring plane (still in both hands), finish.hang / finish.letgo = hands on the ring, finish.land = both feet on the floor.']
    out = os.path.join(plays, dst + '.json')
    json.dump(P, open(out, 'w'), separators=(',', ':'))
    print('derived', out, 'make', make)


def two_hands(play):
    return next((e for e in play['ball'] if e['type'] == 'layup' and e.get('dunk') and e.get('hands') == 2), None)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--play')
    ap.add_argument('--anim')
    ap.add_argument('--out')
    ap.add_argument('--report')
    ap.add_argument('--derive', nargs=2, metavar=('FROM', 'TO'))
    a = ap.parse_args()
    if a.derive:
        return derive(*a.derive)
    play = json.load(open(a.play))
    A = Anim.load(a.anim)
    rep = dunk(A, play, two_hands(play))
    A.save(a.out or a.anim)
    if a.report:
        json.dump(rep, open(a.report, 'w'), indent=1)
    print('dunk', A.play, {k: v for k, v in rep.items() if k != 'path'})


if __name__ == '__main__':
    main()
