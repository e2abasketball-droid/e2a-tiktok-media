#!/usr/bin/env python3
"""Ten players standing like a team photo that breathes: `gev2-lineup` (shoulder to shoulder) and `gev2-lineup-wedge` (captain in front); and media day:
`gev2-lineup-five`, one team from the shortest to the tallest, close together. There everybody looks into the camera of the group picture first (marks group, group.end);
from the mark `portrait` on everybody looks past HIS OWN camera (MEDIA: yaw, metres) and turns his head into it at `look.<player>`: one bake, a group picture and five portraits.

    python3 tools/gev2/motion/lineup.py [--formation row|wedge|five|all] [--out /tmp/gev2/anim] [--seconds 9] [--step 0.95]      bake (8 s), writes the plays too
    python3 tools/gev2/motion/lineup.py extract <folder with the BVH takes>       once, offline: standing.npz (the BVH never enters the repository)

Trunk, pelvis, neck and free arms are real people who stand and wait (CMU motion capture, five persons, every player another take, moment, speed or side).
On top: a stance (feet planted, weight on one leg, a slow change of weight), one arm pose per player (POSES, IK to the own body), breathing, and heads that
turn to the camera one after the other. The camera stands on the half-court side (+y): seen from there the row reads O1 .. O5, X5 .. X1 from left to right,
small outside and tall in the middle. O1 (captain) has the ball under his arm.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, '..'))]
from anim import BONES, ROOT, Anim, BallAnim, PlayerAnim, Rig, rle  # noqa: E402
from engine import IX, Foot, fk, foot_quat, leg_ik  # noqa: E402
from layers import arm_ik, cloth, look_at, morphs  # noqa: E402
from library import repair  # noqa: E402
from mx import align, axang, expmap, gauss, qconj, qmul, qnorm, qrot, qz, rotvec, smooth01, unit, wrap, yaw_of  # noqa: E402
from retarget import REST, retarget  # noqa: E402

FPS = 60
DATA = os.path.join(ROOT, 'template', 'public', 'gev2', 'motion', 'standing.npz')
PLAYS = os.path.join(ROOT, 'template', 'tactical', 'plays')
TAKES = {'111_28': (5.4, 15.8), '113_21': (0.1, 11.3), '77_02': (0.1, 7.7), '82_08': (0.1, 8.1), '137_41': (4.0, 16.0)}      # both feet stay where they are
HEIGHT = {'1': 1.88, '2': 1.96, '3': 2.02, '4': 2.07, '5': 2.13}       # the five bodies (ATHLETES_V2.md)
BALL_R = 0.121

# who stands how: take, start in it (s), speed, mirrored, arm pose, share of the weight shift (+ = on his left leg first), seconds of the change of weight,
# half width of the stance (m at 2.10 m), toes out (deg), body turned (deg, + = to his left), the head turns to the camera at (s), where it looks before (deg, + = his left)
CAST = {
    'O1': ('82_08', 0.2, 0.84, False, 'ball', 0.6, None, 0.165, 11, 7, 0.9, 24),
    'O2': ('113_21', 0.1, 0.86, False, 'hang', -0.7, 5.2, 0.150, 12, 5, 2.2, -34),
    'O3': ('111_28', 0.2, 0.90, False, 'folded', 0.5, 7.0, 0.185, 13, 4, 1.6, 30),
    'O4': ('77_02', 0.1, 0.82, False, 'front', 0.8, 6.1, 0.170, 10, 2, 3.0, 26),
    'O5': ('137_41', 0.2, 0.88, False, 'hips', 0.45, 5.7, 0.200, 14, 0, 2.6, -22),
    'X5': ('111_28', 2.6, 0.85, True, 'behind', -0.45, 6.3, 0.190, 12, 0, 3.3, 28),
    'X4': ('113_21', 3.4, 0.84, True, 'folded', -0.6, 4.6, 0.175, 12, -2, 1.9, -30),
    'X3': ('82_08', 0.6, 0.80, True, 'hang', 0.9, 6.8, 0.150, 9, -4, 2.8, 22),
    'X2': ('137_41', 3.4, 0.92, True, 'hip', -0.8, 7.4, 0.165, 13, -5, 1.3, -26),
    'X1': ('77_02', 0.4, 0.78, True, 'hang', 0.4, 3.9, 0.155, 11, -7, 2.4, 32),
}
# media day: place (x, + = left in the picture; y in front of 6.4), body turned, first look at (s) of the group picture, yaw of his own camera (deg), where he looks before (deg, + = his left)
MEDIA = {'O1': (1.08, 0.0, 12, 0.45, 22, -34), 'O2': (0.53, -0.30, 5, 0.85, -20, 36), 'O3': (0.04, 0.06, 0, 0.65, 16, -36), 'O4': (-0.45, -0.30, -4, 1.10, -22, 30), 'O5': (-1.13, 0.02, -10, 0.95, 18, -32)}
MEDIA_CAM, MEDIA_GROUP, MEDIA_T = (4.9, 1.30), (0.0, 6.6, 1.25), (3.0, 4.4)            # portrait camera: metres, height; group camera: x, metres, height; end of the group picture, heads turn to the own camera
ROLES = {'1': 'Point guard', '2': 'Shooting guard', '3': 'Small forward', '4': 'Power forward', '5': 'Center'}
FRONT = 6.4            # y of the front man: the basket stands behind the group


def formation(kind, step=0.95):
    """{player: (x, y)}; +x is on the left of the picture"""
    ids = ['O1', 'O2', 'O3', 'O4', 'O5', 'X5', 'X4', 'X3', 'X2', 'X1']
    if kind == 'row':
        return {k: (step * (4.5 - i), FRONT) for i, k in enumerate(ids)}
    if kind == 'five':
        return {k: (m[0], FRONT + m[1]) for k, m in MEDIA.items()}
    # wedge: the captain in front, his team on one wing, the other team on the other one, every man half a shoulder behind and beside the man before him
    w, d = np.cumsum(0.46 + 0.03 * np.arange(5)), 0.72                    # wider steps at the back: perspective takes them away again
    out = {'O1': (0.29, FRONT + 0.5)}
    for i, k in enumerate(ids[1:5]):
        out[k] = (0.29 + w[i], FRONT + 0.5 - d * (i + 1))
    for i, k in enumerate(ids[9:4:-1]):
        out[k] = (0.29 - w[i], FRONT + 0.5 - d * (i + 0.75))
    return out


def extract(folder, out=DATA):
    """the standing passages of the takes, on the E2A rig at 30 fps, heading and place removed"""
    names, start, Q, H = [], [0], [], []
    for c, (a, b) in TAKES.items():
        m = retarget(os.path.join(folder, c + '.bvh'))
        q, _ = repair(m['q'])
        s = slice(int(a * FPS), int(b * FPS))
        q, h = q[s], m['hips'][s]
        y = float(np.median(np.unwrap(yaw_of(q[:, 0]))))
        q = qmul(np.broadcast_to(qz(-y - np.pi / 2), q.shape), q)                          # faces -y as the rest pose
        h = qrot(np.broadcast_to(qz(-y - np.pi / 2), (len(h), 4)), h - np.append(h[:, :2].mean(0), 0))
        q = gaussq(q, 1.2)[::2]
        names.append(c); Q.append(q[:, :21]); H.append(gauss(h, 1.2)[::2]); start.append(start[-1] + len(q))
    np.savez_compressed(out, names=np.array(names), start=np.array(start), q=np.round(np.concatenate(Q) * 32767).astype(np.int16), hips=np.concatenate(H).astype(np.float32), fps=30)
    print(out, '%d takes, %.1f s, %.2f MB' % (len(names), start[-1] / 30, os.path.getsize(out) / 1e6))


def cont(q):
    """no sign flips along the time axis"""
    s = np.where((q[1:] * q[:-1]).sum(-1) < 0, -1.0, 1.0)
    return q * np.concatenate([np.ones((1,) + s.shape[1:]), np.cumprod(s, 0)])[..., None]


def gaussq(q, sig):
    return qnorm(gauss(cont(q), sig))


def take(name, t0, rate, mirrored, n):
    """rotation changes (n, 27, 4) facing -y and pelvis (n, 3) in rig units of one standing passage; a take that ends is played back again (it is slow)"""
    z = np.load(DATA)
    i = [str(x) for x in z['names']].index(name)
    a, b = z['start'][i], z['start'][i + 1]
    q, h, fps = z['q'][a:b].astype(float) / 32767, z['hips'][a:b].astype(float), int(z['fps'])
    x = (t0 + np.arange(n) / FPS * rate) * fps
    top = b - a - 1.001
    x = top - np.abs(x % (2 * top) - top)                                                     # back and forth
    x = gauss(x[:, None], 9)[:, 0].clip(0, top)
    k = x.astype(int)
    u = (x - k)[:, None]
    q = cont(q)
    q = qnorm(q[k] * (1 - u[..., None]) + q[k + 1] * u[..., None])
    h = h[k] * (1 - u) + h[k + 1] * u
    full = np.zeros((n, len(BONES), 4)); full[..., 3] = 1
    full[:, :21] = q
    if mirrored:
        from retarget import SWAP
        full = (full * np.array([1.0, -1.0, -1.0, 1.0]))[:, SWAP]
        h = h * [-1.0, 1, 1]
    return full, h


UP = [i for i, b in enumerate(BONES) if b.split('.')[0] in ('chest', 'neck', 'head', 'clavicle', 'upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb')]
ARM = {s: [IX[f'{b}.{s}'] for b in ('clavicle', 'upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb')] for s in 'LR'}


def turn(q, idx, r):
    q[:, idx] = qmul(r[:, None], q[:, idx])


def stand(rig, sc, q, h, face, xy, shift, change, half, out, seed):
    """pelvis, trunk and legs: planted feet, weight on one leg, breathing. Returns rotations, pelvis, feet track, breath (n,)"""
    n = len(q)
    r = np.random.default_rng(4100 + seed)
    t = np.arange(n) / FPS
    # weight: on one leg, and to the other one if `change` is given
    w = np.full(n, float(shift))
    if change:
        w = shift * (1 - 1.75 * smooth01((t - change) / 1.6))
    w = w + 0.16 * np.sin(2 * np.pi * (0.085 + 0.03 * r.random()) * t + 6.28 * r.random())
    # a very calm take moves a little more (its own movement, larger: up to 2.2 times)
    for b in (IX['spine'], IX['chest'], IX['neck'], IX['head']):
        m = qnorm(cont(q[:, b]).mean(0))
        d = rotvec(qmul(q[:, b], np.broadcast_to(qconj(m), (n, 4))))
        k = np.clip(np.radians(1.5) / max(d.std(0).max(), 1e-4), 1, 2.2)
        q[:, b] = qmul(expmap(d * k), np.broadcast_to(m, (n, 4)))
    # proud: the mean of the captured trunk comes upright, its movement stays
    c = IX['chest']
    up = qrot(q[:, c], np.broadcast_to([0, 0, 1.0], (n, 3))).mean(0)
    lean, roll = np.arctan2(-up[1], up[2]), np.arctan2(up[0], up[2])                     # + = forward, + = to his left
    turn(q, [IX['hips']], axang(np.array([1.0, 0, 0]), np.full(n, -0.35 * lean)))
    turn(q, [IX['spine']], axang(np.array([1.0, 0, 0]), np.full(n, -0.7 * (lean - np.radians(0.5)))))
    turn(q, UP, qmul(axang(np.array([0, 1.0, 0]), np.full(n, -0.8 * roll)), axang(np.array([1.0, 0, 0]), np.full(n, -(lean + np.radians(1.5))))))
    # hip out over the standing leg, shoulders level against it
    tilt = np.radians(4.2) * np.clip(w, -1, 1)
    turn(q, [IX['hips']], axang(np.array([0, 1.0, 0]), tilt))
    turn(q, [IX['spine']], axang(np.array([0, 1.0, 0]), 0.2 * tilt))
    turn(q, UP, axang(np.array([0, 1.0, 0]), -0.35 * tilt))
    breath = np.sin(2 * np.pi * (0.235 + 0.05 * r.random()) * t + 6.28 * r.random() + 0.5 * np.sin(2 * np.pi * 0.07 * t))
    turn(q, UP, axang(np.array([1.0, 0, 0]), -np.radians(1.5) * breath))
    for s, sg in (('L', 1), ('R', -1)):
        turn(q, ARM[s], axang(np.array([0, 1.0, 0]), -sg * np.radians(2.2) * (0.5 + 0.5 * breath)))
    R = qz(np.full(n, face + np.pi / 2))
    q[:] = qmul(R[:, None], q)
    fw, lf = np.array([np.cos(face), np.sin(face)]), np.array([-np.sin(face), np.cos(face)])
    sway = gauss(h[:, :2] - h[:, :2].mean(0), 3)
    sway = np.clip(sway * np.clip(0.014 / max(sway.std(0).max(), 1e-4), 1, 3), -0.05, 0.05)
    hips = np.zeros((n, 3))
    hips[:, :2] = np.asarray(xy) + sc * (qrot(R, np.append(sway, np.zeros((n, 1)), 1))[:, :2] + 0.062 * w[:, None] * lf)
    # feet: the free leg a little in front and turned out more
    legs, feet = {}, np.zeros((n, 2, 4))
    side = np.append(lf, 0)
    for i, (s, sg) in enumerate((('L', 1), ('R', -1))):
        F = Foot(rig, s, sc)
        free = float(np.clip(-sg * shift, 0, 1))
        yaw = face + sg * np.radians(out + 9 * free + r.uniform(-2, 2))
        ball = np.asarray(xy) + sc * (sg * half * lf + (0.075 + 0.085 * free + r.uniform(-0.012, 0.012)) * fw)
        Q, _ = foot_quat(F, np.full(n, yaw), np.zeros(n), np.zeros(n))
        ank = np.append(ball, 0) - qrot(Q, np.broadcast_to(F.ball, (n, 3)))
        feet[:, i, :2], feet[:, i, 3] = ball, 1.0
        legs[s] = (Q, ank, yaw, sg)
    # the pelvis is as high as the standing leg allows, the other knee gives
    l = {s: [np.linalg.norm(rig.head[rig.index[f'{b}.{s}']] - rig.head[rig.index[f'{a}.{s}']]) * sc for a, b in (('thigh', 'shin'), ('shin', 'foot'))] for s in 'LR'}
    tops = []
    for s, (Q, ank, yaw, sg) in legs.items():
        hip = hips + qrot(q[:, 0], np.broadcast_to((rig.head[rig.index[f'thigh.{s}']] - rig.head[0]) * sc, (n, 3)))
        d = np.linalg.norm(hip[:, :2] - ank[:, :2], axis=1)
        tops.append(ank[:, 2] + np.sqrt((sum(l[s]) * 0.992) ** 2 - d ** 2) - hip[:, 2])
    hips[:, 2] = gauss(np.minimum(*tops)[:, None], 6)[:, 0] - 0.004 * sc + 0.002 * sc * breath
    for s, (Q, ank, yaw, sg) in legs.items():
        T, S, B, K = (IX[f'{b}.{s}'] for b in ('thigh', 'shin', 'foot', 'toe'))
        kn = 0.5 * (yaw + face)                                                                   # the knee looks where the toes look
        ax = np.broadcast_to([-np.sin(kn), np.cos(kn), 0.0], (n, 3))
        lq = np.broadcast_to(qz(np.array(kn + np.pi / 2)), (n, 4))
        q[:, T], q[:, S] = qmul(axang(ax, np.full(n, -np.radians(14))), lq), qmul(axang(ax, np.full(n, np.radians(14))), lq)
        P = fk(rig, q, hips, sc)
        (q[:, T], q[:, S]), _, _ = leg_ik(q[:, T], q[:, S], P[:, T], P[:, S], P[:, B], ank, l[s][0], l[s][1], 0.9995)
        q[:, B] = q[:, K] = Q
    return q, hips, feet, breath


# ------------------------------------------------------------------------------------------------ arms: poses in the frame of a bone, rest-pose metres of
# the left side (x = to his left, -y = forward), mirrored for the right one: bone, palm point, fingers, palm normal, elbow direction
HANDS = {
    'hip': ('hips', (0.198, -0.040, 1.312), (-0.05, -0.80, -0.60), (-0.93, 0.02, -0.36), (0.92, 0.45, -0.10)),
    'foldU': ('chest', (-0.105, -0.262, 1.482), (-0.93, 0.12, 0.30), (0.10, 0.96, -0.10), (0.45, 0.10, -0.90)),
    'foldO': ('chest', (-0.120, -0.315, 1.505), (-0.94, 0.14, 0.24), (0.12, 0.97, -0.05), (0.50, 0.05, -0.90)),
    'frontU': ('hips', (0.030, -0.232, 1.120), (-0.62, -0.12, -0.78), (-0.10, 0.98, -0.05), (0.90, 0.25, -0.35)),
    'frontO': ('hips', (0.010, -0.275, 1.150), (-0.80, -0.05, -0.60), (-0.15, 0.97, -0.20), (0.90, 0.25, -0.35)),
    'behind': ('hips', (0.020, 0.165, 1.175), (-0.70, 0.15, -0.70), (0.20, -0.95, 0.10), (0.80, 0.55, -0.20)),
}


def hand_at(rig, sc, q, hips, s, key, curl=(0.30, 0.55), dz=0.0):
    """arm of side s to the pose `key`"""
    n = len(q)
    bone, p, fing, pn, pole = HANDS[key]
    m = np.array([1.0 if s == 'L' else -1.0, 1, 1])
    B = IX[bone]
    P = fk(rig, q, hips, sc)
    at = lambda v: qrot(q[:, B], np.broadcast_to(np.asarray(v, float) * m, (n, 3)))               # noqa: E731
    fing, pn = unit(np.array(fing)), np.array(pn)
    pn = unit(pn - (pn @ fing) * fing)
    qh = align(np.broadcast_to(REST[f'hand.{s}'][0], (n, 3)), np.broadcast_to(REST[f'hand.{s}'][1], (n, 3)), at(fing), at(pn))
    tgt = P[:, B] + qrot(q[:, B], np.broadcast_to(((np.array(p) + [0, 0, dz]) * m - rig.head[B]) * sc, (n, 3)))
    return arm_ik(rig, q, hips, sc, s, tgt, qh, np.ones(n), curled(rig, s, qh, curl), at(pole), np.ones(n))[0]


def curled(rig, s, qh, curl):
    fg = rig.fingers[s]
    ax, ta = np.array(fg['axis']), np.array(fg['thumbAxis'])
    r = lambda a, x: qmul(qh, np.broadcast_to(axang(a, np.array(x)), qh.shape))                   # noqa: E731
    return {'fingers1': r(ax, curl[0]), 'fingers2': r(ax, curl[1]), 'thumb': r(ta, 0.15)}


def level_head(q, keep=0.2):
    """a head that turns stays level: `keep` of the captured tilt to a shoulder is left"""
    for b, k in (('neck', 0.5), ('head', 1.0)):
        i = IX[b]
        n = len(q)
        f = qrot(q[:, i], np.broadcast_to([0, -1.0, 0], (n, 3)))
        roll = np.arcsin(np.clip(qrot(q[:, i], np.broadcast_to([1.0, 0, 0], (n, 3)))[:, 2], -1, 1))
        q[:, i] = qmul(axang(f, gauss((-(1 - keep) * k * roll)[:, None], 4)[:, 0]), q[:, i])
    return q


def ball_arm(rig, sc, q, hips, s):
    """ball between hip and forearm: it leans on the waist, the hand holds it from outside and below"""
    n = len(q)
    m = np.array([1.0 if s == 'L' else -1.0, 1, 1])
    rb = BALL_R / sc
    c = np.array([0.176 + rb, -0.045, 1.352])
    u = unit(np.array([0.50, -0.62, -0.60]))
    palm = c + u * (BALL_R + 0.012) / sc
    fing = np.array([-0.10, -0.62, 0.55])
    fing = unit(fing - (fing @ u) * u)
    P = fk(rig, q, hips, sc)
    at = lambda v: qrot(q[:, 0], np.broadcast_to(np.asarray(v, float) * m, (n, 3)))               # noqa: E731
    qh = align(np.broadcast_to(REST[f'hand.{s}'][0], (n, 3)), np.broadcast_to(REST[f'hand.{s}'][1], (n, 3)), at(fing), at(-u))
    pos = lambda p: P[:, 0] + qrot(q[:, 0], np.broadcast_to((p * m - rig.head[0]) * sc, (n, 3)))  # noqa: E731
    q = arm_ik(rig, q, hips, sc, s, pos(palm), qh, np.ones(n), curled(rig, s, qh, (0.35, 0.7)), at([0.95, 0.42, 0.10]), np.ones(n))[0]
    # the ball sits exactly in the hand
    P = fk(rig, q, hips, sc)
    fr = rig.fingers[s]
    H = IX[f'hand.{s}']
    ball = P[:, H] + qrot(q[:, H], np.broadcast_to((np.array(fr['palm']) - np.array(fr['W'])) * sc, (n, 3))) + (BALL_R + 0.012) * qrot(q[:, H], np.broadcast_to(unit(np.array(fr['palmN'])), (n, 3)))
    return q, ball, q[:, 0].copy()


def player(pid, sc, rig, q, hips, feet, hands):
    names = ['knee.L', 'elbow.L', 'knee.R', 'elbow.R', 'hip.L', 'hip.R', 'trunk', 'shoulder.L', 'shoulder.R']
    return PlayerAnim(pid[0], 'e2a-off-v32' if pid[0] == 'O' else 'e2a-def-v32', sc, qmul(q, np.broadcast_to(rig.R, q.shape)), hips, feet, cloth(hips, yaw_of(q[:, 0]), np.full(len(q), 0.25)), morphs(rig, q, names), names,
                      'standing-mocap', [[0, 'idle']], hands)


def media_look(pid, t, face, hips, head):
    """media day: vectors from the head to what he looks at: away, camera of the group, away, his own camera (half a second for a turn: it lands on the beat)"""
    _, _, _, first, yaw, before = MEDIA[pid]
    x, y = hips[:, 0].mean(), hips[:, 1].mean()
    end, turn = MEDIA_T
    own = np.array([x - MEDIA_CAM[0] * np.sin(np.radians(yaw)), y + MEDIA_CAM[0] * np.cos(np.radians(yaw)), MEDIA_CAM[1]])
    group = np.array([MEDIA_GROUP[0], FRONT + MEDIA_GROUP[1], MEDIA_GROUP[2]])
    away = face + np.radians(CAST[pid][11] * 0.8)                              # first direction
    own_yaw = np.arctan2(own[1] - y, own[0] - x)
    away2 = own_yaw + np.radians(before)
    part = smooth01((t - end) / 0.7)
    base = away + wrap(away2 - away) * part
    g, o = group - head, own - head
    w1, w2 = smooth01((t - first) / 0.6) * (1 - part), smooth01((t - turn) / 0.5)
    a = base + wrap(np.arctan2(g[:, 1], g[:, 0]) - base) * w1 + wrap(np.arctan2(o[:, 1], o[:, 0]) - base) * w2
    low = lambda d: d[:, 2] / np.linalg.norm(d[:, :2], axis=1)                 # noqa: E731
    z = 0.02 * (1 - w1 - w2) + low(g) * w1 + low(o) * w2
    return 6 * np.stack([np.cos(a), np.sin(a), z], 1)


def bake(kind, seconds=9.0, step=0.95):
    n = int(round(seconds * FPS)) + 1
    t = np.arange(n) / FPS
    spots = formation(kind, step)
    A, ball, spin = {}, None, None
    cx, cy = np.mean([p[0] for p in spots.values()]), max(p[1] for p in spots.values())
    for i, (pid, (clip, t0, rate, mir, pose, shift, change, half, out, turned, look, before)) in enumerate(CAST.items()):
        if pid not in spots:
            continue
        if kind == 'five':
            turned = MEDIA[pid][2]
        sc = HEIGHT[pid[1]] / 2.10
        rig = Rig.get('e2a-off-v32' if pid[0] == 'O' else 'e2a-def-v32')
        q, h = take(clip, t0, rate, mir, n)
        face = np.pi / 2 + np.radians(turned)                 # to the half-court line
        q, hips, feet, breath = stand(rig, sc, q, h, face, spots[pid], shift, change, half, out, i)
        hands = {f'{k}.{s}': np.zeros(n) for k in ('grip', 'open', 'flick', 'fist') for s in 'LR'}
        if pose == 'hips':
            for s in 'LR':
                q = hand_at(rig, sc, q, hips, s, 'hip')
        elif pose == 'hip':
            s = 'L' if shift > 0 else 'R'
            q = hand_at(rig, sc, q, hips, s, 'hip')
            o = 'R' if s == 'L' else 'L'                                                          # the captured arm hangs wide: closer to the body
            turn(q, ARM[o], axang(np.array([np.cos(face), np.sin(face), 0]), np.full(n, (-1 if o == 'L' else 1) * np.radians(11))))
        elif pose in ('folded', 'front', 'behind'):
            a, b = {'folded': ('foldU', 'foldO'), 'front': ('frontU', 'frontO'), 'behind': ('behind', 'behind')}[pose]
            f = 'LR' if i % 2 else 'RL'
            q = hand_at(rig, sc, q, hips, f[0], a)
            q = hand_at(rig, sc, q, hips, f[1], b, dz=0.045 if pose == 'behind' else 0.0)
        elif pose == 'ball':
            q, ball, spin = ball_arm(rig, sc, q, hips, 'R')
            hands['grip.R'][:] = 1
        # head: first where he was looking, then to the camera
        P = fk(rig, q, hips, sc)
        w = smooth01((t - look) / 1.15)
        a = face + np.radians(before)
        far = hips + np.stack([6 * np.cos(np.full(n, a)), 6 * np.sin(np.full(n, a)), np.full(n, 0.25)], 1)
        cam = np.array([0.7 * hips[:, 0].mean() + 0.3 * cx, cy + 6.5, 1.58])
        if kind == 'five':
            q = level_head(look_at(q, hips, P, P[:, IX['head']] + media_look(pid, t, face, hips, P[:, IX['head']]), w=0.98 * np.ones(n)))
            A[pid] = player(pid, sc, rig, q, hips, feet, hands)
            continue
        d1, d2 = far - P[:, IX['head']], cam - P[:, IX['head']]
        y1, y2 = np.arctan2(d1[:, 1], d1[:, 0]), np.arctan2(d2[:, 1], d2[:, 0])
        yy = y1 + wrap(y2 - y1) * w
        tgt = P[:, IX['head']] + np.stack([6 * np.cos(yy), 6 * np.sin(yy), (-0.45 * (1 - w) + 0.02 * w) * 1.0], 1)
        q = level_head(look_at(q, hips, P, tgt, w=0.88 * np.ones(n)))
        A[pid] = player(pid, sc, rig, q, hips, feet, hands)
    pid = f'gev2-lineup{"" if kind == "row" else "-" + kind}'
    an = Anim(pid, FPS, seconds, A, BallAnim(ball, [[0, 'O1']], [[0, None]], [[0, 'controlled']], spin), 'm2+lineup', extra={'ball': {'version': 2, 'touch': [[0, 'R']], 'events': [], 'retimed': [], 'net': {'t': [], 'v': []}}})
    return an, play(pid, kind, seconds, spots)


def play(pid, kind, seconds, spots):
    ids = [k for k in ('O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5') if k in spots]
    marks = {'start': 0.0, **{f'look.{k}': CAST[k][10] for k in ids}, 'all.look': round(max(c[10] for c in CAST.values()) + 1.15, 2), 'end': seconds}
    if kind == 'five':
        marks = {'start': 0.0, 'group': round(max(m[3] for m in MEDIA.values()) + 0.6, 2), 'group.end': MEDIA_T[0], 'portrait': round(MEDIA_T[1] - 0.1, 2), **{f'look.{k}': MEDIA_T[1] for k in ids}, 'end': seconds}
    return {'id': pid, 'title': 'Line-up: ' + {'row': 'ten players, shoulder to shoulder', 'wedge': 'ten players, captain in front', 'five': 'media day, five players by height'}[kind], 'duration': seconds, 'concept': 'line-up',
            'source': 'E2A Graphics Engine V2, tools/gev2/motion/lineup.py; standing motion capture, no tactics.', 'courtLook': {'matte': 1.0, 'logoFlip': True, 'paint': 'rgba(11,28,61,0.45)'},
            'players': [{'id': k, 'team': k[0], 'role': ROLES[k[1]] + (', captain' if k == 'O1' else '')} for k in ids],
            'tracks': {k: [[0.0, round(spots[k][0], 3), round(spots[k][1], 3)]] for k in ids}, 'ball': [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': seconds}],
            'actions': {}, 'claims': [], 'screens': [], 'marks': marks, 'coords': {'coach_to_engine': 'x = -sx, y = y', 'basket': [0, 1.575]},
            'gev2': {'scenario': 'lineup', 'formation': kind, 'camera': {'shot': 'from the front, chest height, basket behind them', 'focus': 'O1'}, 'heights_m': {k: HEIGHT[k[1]] for k in ids}, 'poses': {k: CAST[k][4] for k in ids}, **({'media': {'yaw': {k: MEDIA[k][4] for k in ids}, 'dist': MEDIA_CAM[0], 'height': MEDIA_CAM[1], 'group': MEDIA_GROUP}} if kind == 'five' else {})},
            'notes': ['Generated by tools/gev2/motion/lineup.py. Nobody moves from his spot; marks look.<player> = his head starts to turn to the camera.']}


def main():
    if sys.argv[1:2] == ['extract']:
        return extract(sys.argv[2])
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--formation', choices=['row', 'wedge', 'five', 'both', 'all'], default='all')
    ap.add_argument('--out', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--plays', default=PLAYS)
    ap.add_argument('--seconds', type=float, default=9.0)
    ap.add_argument('--step', type=float, default=0.95, help='metres between two players of the row')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for kind in {'both': ('row', 'wedge'), 'all': ('row', 'wedge', 'five')}.get(a.formation, (a.formation,)):
        an, pl = bake(kind, a.seconds, a.step)
        f = os.path.join(a.out, pl['id'] + '.anim.json')
        an.save(f + '.tmp')
        os.replace(f + '.tmp', f)
        with open(os.path.join(a.plays, pl['id'] + '.json'), 'w') as fo:
            json.dump(pl, fo)
        print(f, '%d frames, %.1f MB' % (an.n, os.path.getsize(f) / 1e6))


if __name__ == '__main__':
    main()
