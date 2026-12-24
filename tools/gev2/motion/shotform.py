#!/usr/bin/env python3
"""Shooting form: one hand shoots, the other one guides. Rewrites arms, wrists, the turn of the trunk and the ball in the hands of a jump shot.

    python3 tools/gev2/motion/shotform.py --play P.json --anim x.anim.json [--out y.anim.json] [--report r.json] [--style NAME]      (default: same file)

Stage of bodies.py right after ball/refit.py. The flight is authored: release point, release time and everything after it stay as they are, to the bit.
The eight phases (frames of 1/60 s before / after the release; the numbers of the form come from the captured shots 124_03 and 124_04 of the CMU library):
  preparation, stop, balance    the ball of the file in both palms, blended in from -34 on; feet and jump belong to the body engine
  elevation                     the ball goes to the set point of the style: elbow under it, wrist bent back 50 to 60 degrees, guide palm on its side
  extension                     elbow, then wrist: 8 to 11 frames instead of the 3 of a push, the ball reaches exactly the speed of its flight
  wrist release                 the guide hand has left 3 to 5 frames earlier and stays where it was; the wrist breaks within 0.12 s
  flight                        long arm at 60 degrees, loose hand, for 0.45 to 0.6 s
  landing                       guide hand down first, then the shooting hand
The trunk is turned up to 22 degrees away from the shooting side, so that this shoulder is ahead (captured: 21 to 38), the head stays on the ring.
Styles are chosen from the play (`form` in the shot event overrides them): `pocket` catch and shoot, `corner` three from the corner, `high` pull-up or big man.
"""
import argparse
import json
import os
import pathlib
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, '..')), os.path.abspath(os.path.join(HERE, '..', 'ball'))]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))      # tools/: `common` and `states` by their full names, the Lab has them too
from anim import Anim, Rig, qconj, qmul, qrot, rle  # noqa: E402
from gev2.ball.common import HOLD, R, RIM, refresh_arm_morphs, seg_dist  # noqa: E402
from behave import open_hand  # noqa: E402
from engine import IX, fk  # noqa: E402
from layers import arm_ik, mixc  # noqa: E402
from layers import palm as palm_of  # noqa: E402
from mx import align, between, gauss, qz, smooth01, unit, wrap, yaw_of  # noqa: E402
from retarget import REST  # noqa: E402

FPS, G = 60, 9.81
GUIDE_OUT = 0.15         # how far the elbow of the guide hand goes out to its side (pole of the arm; V2.1: 0.42, the forearm came in across the palm)
GUIDE_EASE = 0.7         # share by which the fingers of the guide hand turn (in the plane of its palm) towards its forearm (V2.1: 0, fingers fixed up and ahead)
EARLY, DOWN = (6, 38) if os.environ.get('GEV2_SETTLE', '1') != '0' else (0, 22)      # V3: the shooting arm starts down 0.1 s sooner and takes 0.63 s for it (V2.1: 70 cm in 0.2 s, it dropped)
UP = np.array([0.0, 0.0, 1.0])
ARMS = ('clavicle', 'upperarm', 'forearm', 'hand', 'fingers1', 'fingers2', 'thumb')
# set: ball centre from the shooting shoulder (towards the ring, up; metres at scale 1), push: frames of the extension, stop: frames the ball rests at the
# set point, back: how far the hand is bent back there (degrees from upright), leave: guide hand off, hold: follow-through, turn: heading of the chest
STYLES = {
    'pocket': dict(set=(0.20, 0.38), push=9, stop=0, back=68, leave=3, hold=38, turn=18, out=0.02),
    'corner': dict(set=(0.18, 0.43), push=10, stop=2, back=72, leave=4, hold=36, turn=22, out=0.03),
    'high': dict(set=(0.13, 0.51), push=8, stop=6, back=76, leave=4, hold=32, turn=14, out=0.04),
}


def style_of(play, e, P0):
    """catch and shoot, corner three, pull-up out of the dribble (or a big man)"""
    if e.get('form') in STYLES:
        return e['form']
    pid, t0 = e['player'], e['t0']
    before = [b for b in play['ball'] if b['type'] in ('pass', 'dribble', 'handoff') and b.get('t0', 0) < t0]
    last = max(before, key=lambda b: b['t0']) if before else None
    if last is None or last['type'] == 'dribble' or last.get('from') == pid or pid[-1] == '5':
        return 'high'
    return 'corner' if abs(P0[0]) > 6.0 and P0[1] < 3.2 else 'pocket'


def hermite(p0, v0, p1, v1, T, u):
    u = np.clip(u, 0, 1)[:, None]
    return (2 * u**3 - 3 * u**2 + 1) * p0 + (u**3 - 2 * u**2 + u) * T * v0 + (3 * u**2 - 2 * u**3) * p1 + (u**3 - u**2) * T * v1


def keys(f, k, v, s=1.0):
    """smooth track through a few keys"""
    return gauss(np.interp(f, k, v)[:, None], s)[:, 0]


def turn_dir(a, b, w):
    """direction from a (w = 0) to b (w = 1) on the sphere"""
    c = np.clip((a * b).sum(-1), -1, 1)
    o = np.maximum(np.arccos(c), 1e-4)
    w = np.asarray(w, float)
    return unit(a * (np.sin((1 - w) * o) / np.sin(o))[:, None] + b * (np.sin(w * o) / np.sin(o))[:, None])


def shape(A, play, e, style=None):
    """one jump shot of the file, in place. Returns the figures of the report"""
    pid, n, f = e['player'], A.n, np.arange(A.n)
    ev = [x for x in A.extra['ball']['events'] if x['k'] == 'release' and x['who'] == pid and x.get('what') == 'shot']
    if not ev:
        return None
    ev = min(ev, key=lambda x: abs(x['t'] - e['t0']))
    t0, P0 = float(ev['t']), np.asarray(ev['p'], float) if ev.get('p') is not None else None
    fr = next(i for i, s in A.ball.state_rle if s == 'shot' and i >= t0 * FPS - 1.5)          # first frame of the flight
    X = A.ball.pos
    tb, ta = fr / FPS, (fr + 1) / FPS                                                          # speed and place of the release, from the flight itself
    v = (X[fr + 1] - X[fr]) / (ta - tb) + 0.5 * G * (ta - tb) * UP
    p0 = X[fr] - v * (tb - t0) - 0.5 * G * (tb - t0) ** 2 * UP
    v0 = v + G * (tb - t0) * UP
    P0 = p0 if P0 is None else P0
    name = style or style_of(play, e, P0)
    S = STYLES[name]
    p = A.players[pid]
    rig, sc = Rig.get(p.rig), p.sc
    qc = qmul(p.q, np.broadcast_to(qconj(rig.R), p.q.shape))
    hips = p.hips
    own = fr
    for i, s in reversed(A.ball.state_rle):                                                    # the first frame of the ball in his hands: a pass or a bounce in the air is not ours
        if i < fr:
            if s not in ('reception', 'controlled'):
                break
            own = i
    if fr - own < 8:                                                                           # a tip has no shot form
        return None
    a = max(0, fr - 34, own)
    T = fr - a
    push, stop = min(S['push'], max(6, int(0.36 * T))), min(S['stop'], max(0, T - 28))         # a quick catch and shoot has no time to wait at the set point
    d = unit((RIM - P0) * [1, 1, 0])
    P = fk(rig, qc, hips, sc)
    side = min('RL', key=lambda s: np.linalg.norm(palm_of(rig, qc, P, sc, s)[fr - 3:fr] - X[fr - 3:fr], axis=1).mean() - (0.03 if s == 'R' else 0))
    off, sg = ('L', 1.0) if side == 'R' else ('R', -1.0)
    lat = np.array([d[1], -d[0], 0.0]) * sg                                                    # towards the shooting side
    # ---- trunk: the shooting shoulder comes forward, the head keeps the ring
    yaw = np.degrees(wrap(yaw_of(qc[:, IX['chest']]) - np.arctan2(d[1], d[0]))) * sg
    add = np.clip(S['turn'] - yaw[max(0, fr - 8):fr + 4].mean(), 0, 22)
    w = smooth01((f - a - 4) / max(8, T - 14)) * smooth01((fr + 36 - f) / 24)
    ang = np.radians(add) * sg * w
    for b, k in (('spine', 0.4), ('chest', 1.0), ('neck', 0.45)):
        qc[:, IX[b]] = qmul(qz(k * ang), qc[:, IX[b]])
    for s in 'LR':
        for b in ARMS:
            qc[:, IX[f'{b}.{s}']] = qmul(qz(ang), qc[:, IX[f'{b}.{s}']])
    P = fk(rig, qc, hips, sc)
    # ---- eyes on the ring from the catch on: the head goes first, the neck takes half of it
    look = RIM - P[:, IX['head']]
    turn = np.clip(wrap(np.arctan2(look[:, 1], look[:, 0]) - yaw_of(qc[:, IX['head']])), -0.6, 0.6) * smooth01((f - a) / max(10, T - push - 10)) * smooth01((fr + 24 - f) / 18)
    for b, k in (('neck', 0.5), ('head', 1.0)):
        qc[:, IX[b]] = qmul(qz(k * turn), qc[:, IX[b]])
    P = fk(rig, qc, hips, sc)
    sh, so = P[:, IX[f'upperarm.{side}']], P[:, IX[f'upperarm.{off}']]
    # ---- the ball in the hands: file -> set point over the shoulder -> extension that ends with the place and the speed of the flight
    sh_ = gauss(sh, 1.5)
    xl = (P0 - sh_[fr - 1]) @ lat                                                              # the ball stays in the vertical plane of its flight
    setp = sh_ + S['set'][0] * sc * d + S['set'][1] * sc * UP + (xl - S['out']) * lat
    w = smooth01((f - a - 2) / max(6, T - 2 - push - stop))[:, None]
    B = X * (1 - w) + setp * w
    i0 = fr - push
    rest = B[i0]
    vb = (B[i0 + 1] - B[i0 - 1]) * FPS / 2
    t1 = t0 - i0 / FPS
    # no backswing: the end speed may ask for more room than there is, then the start gives
    B[i0:fr] = hermite(rest, vb * 0.8, P0, v0, t1, (f[i0:fr] - i0) / FPS / t1)
    for _ in range(3):                                                                         # on its way up the ball passes in front of the face, never through it
        h0 = P[:, IX['head']]
        gap, q = seg_dist(B, h0 + 0.45 * (h0 - P[:, IX['neck']]), h0 + 0.9 * (h0 - P[:, IX['neck']]))
        need = np.maximum(0, 0.115 * sc + R + 0.02 - gap) * ((f >= a) & (f < fr - 2))
        if need.max() < 0.002:
            break
        B = B + gauss(unit(unit(B - q) + 0.8 * d) * need[:, None] * 1.6, 3.0) * smooth01((fr - 1 - f) / 5)[:, None]
    X = np.where((f < fr)[:, None] & (f >= a)[:, None], B, X)
    # ---- shooting hand: an angle in the vertical plane of the shot, 0 = upright palm to the ring, negative = bent back under the ball
    k = f - (t0 * FPS)
    back = float(S['back'])
    phi = np.radians(keys(k, [-40, -push - 3, -4, -2, 0, 2, 4, 6, 9, 14, 24, 40, 60], [-20, -back, -back, -back + 8, -36, 6, 50, 78, 90, 86, 78, 66, 40], 0.8))[:, None]
    ax, nn = np.cos(phi) * UP + np.sin(phi) * d, -np.sin(phi) * UP + np.cos(phi) * d
    r0 = REST[f'hand.{side}']
    qh1 = align(np.broadcast_to(r0[0], (n, 3)), np.broadcast_to(r0[1], (n, 3)), ax + 0.10 * lat * -1, nn)
    grip = (np.array(rig.fingers[side]['palm']) - np.array(rig.fingers[side]['W'])) * sc
    inb = smooth01((f - a) / min(22, max(10, T - push + 2)))                                                               # 0 = the hand of the file, 1 = this form
    cur = palm_of(rig, qc, P, sc, side)
    c0, D = unit(cur - A.ball.pos), np.linalg.norm(cur - A.ball.pos, axis=1)
    c1 = -nn
    hand = X + turn_dir(c0, c1, inb) * (D * (1 - inb) + HOLD * inb)[:, None]
    qh = mixc(qc[:, IX[f'hand.{side}']], qh1, inb)
    L = (np.linalg.norm(rig.head[IX[f'forearm.{side}']] - rig.head[IX[f'upperarm.{side}']]) + np.linalg.norm(rig.head[IX[f'hand.{side}']] - rig.head[IX[f'forearm.{side}']])) * sc
    # after the release the wrist goes on with its own speed until the arm is long (critically damped), 60 degrees up
    wr = hand - qrot(qh, np.broadcast_to(grip, (n, 3))) - sh
    q0, u0 = wr[fr - 1], (wr[fr - 1] - wr[fr - 2]) * FPS
    end = 1.025 * L * unit(0.50 * d + 0.86 * UP - 0.06 * lat)
    om, tt = 26.0, np.maximum(0, f - (fr - 1))[:, None] / FPS
    long = end + ((q0 - end) + (u0 + om * (q0 - end)) * tt) * np.exp(-om * tt)
    long = long * np.minimum(1, 1.03 * L / np.maximum(np.linalg.norm(long, axis=1), 1e-6))[:, None]
    sink = smooth01((f - fr - 14) / max(8, S['hold'] - 4))[:, None]                            # the arm gives a little while he lands
    long = long * (1 - 0.05 * sink) + (0.05 * d - 0.05 * UP) * sink * L
    hand = np.where((f >= fr)[:, None], sh + long + qrot(qh1, np.broadcast_to(grip, (n, 3))), hand)
    on = np.where(f < a, 0, np.where(f < fr, 1.0, smooth01((fr + S['hold'] - EARLY + DOWN - f) / DOWN)))
    curl = keys(k, [-40, -4, 0, 3, 8, 20], [0.30, 0.30, 0.12, 0.10, 0.30, 0.36])
    # ---- guide hand: on the side of the ball, off it a few frames before the release, stays there while the other arm goes on
    fg = f - (fr - S['leave'])
    g1 = unit(0.10 * d - 0.97 * lat + 0.06 * UP)
    r0 = REST[f'hand.{off}']
    qg1 = align(np.broadcast_to(r0[1], (n, 3)), np.broadcast_to(r0[0], (n, 3)), np.broadcast_to(-g1, (n, 3)), np.broadcast_to(0.93 * UP + 0.22 * d, (n, 3)))
    ggrip = (np.array(rig.fingers[off]['palm']) - np.array(rig.fingers[off]['W'])) * sc
    cur = palm_of(rig, qc, P, sc, off)
    c0, D = unit(cur - A.ball.pos), np.linalg.norm(cur - A.ball.pos, axis=1)
    guide = X + turn_dir(c0, np.broadcast_to(g1, (n, 3)), inb) * (D * (1 - inb) + HOLD * inb)[:, None]
    fl = fr - S['leave']
    q0, u0 = guide[fl] - so[fl], ((guide[fl] - so[fl]) - (guide[fl - 1] - so[fl - 1])) * FPS
    end = q0 - 0.12 * sc * UP - 0.11 * lat - 0.03 * d
    om, tt = 16.0, np.maximum(0, f - fl)[:, None] / FPS
    stay = end + ((q0 - end) + (0.7 * u0 + om * (q0 - end)) * tt) * np.exp(-om * tt)
    guide = np.where((f > fl)[:, None], so + stay, guide)
    qg = mixc(qc[:, IX[f'hand.{off}']], qg1, inb)
    ong = np.where(f < a, 0, np.where(f < fr + 10, 1.0, smooth01((fr + 40 - f) / 30)))
    # ---- arms: elbows in front of the shoulders, the one of the shooting hand under the ball, the other one a little out
    q_in = qc
    for s, tgt, q, o, pole, c in ((side, hand, qh, on, 0.90 * d + float(np.clip(0.10 + 2.2 * (xl + 0.06), -0.40, 0.10)) * lat - 0.42 * UP, curl), (off, guide, qg, ong, 0.80 * d - GUIDE_OUT * lat - 0.42 * UP, keys(k, [-40, -5, 4, 30], [0.28, 0.24, 0.12, 0.25]))):
        for turn in range(1 + (3 if s == off and GUIDE_EASE > 0 else 0)):
            if turn:                                   # guide wrist straight: the palm stays on the side of the ball, the fingers follow the forearm of the last pass
                Pg = fk(rig, qc, hips, sc)
                fa = unit(Pg[:, IX[f'hand.{off}']] - Pg[:, IX[f'forearm.{off}']])
                fa = unit(fa - (fa @ g1)[:, None] * g1)
                tip = unit(np.broadcast_to(0.93 * UP + 0.22 * d, (n, 3)) * (1 - GUIDE_EASE) + fa * GUIDE_EASE)
                q = mixc(q_in[:, IX[f'hand.{off}']], align(np.broadcast_to(r0[1], (n, 3)), np.broadcast_to(r0[0], (n, 3)), np.broadcast_to(-g1, (n, 3)), tip), inb)
                qc = qc_side
            qc_side = qc
            fing = {b: np.where((o > 0)[:, None], x, qc[:, IX[f'{b}.{s}']]) for b, x in fingers(rig, s, q, c).items()}
            qc = arm_ik(rig, qc, hips, sc, s, tgt, q, o, fing, np.broadcast_to(pole, (n, 3)), o * np.where(f < fr, inb, 1.0))[0]
    b1 = min(n, fr + max(S['hold'] - EARLY + DOWN + 1, 41))                                                  # legs, hips and every other frame stay as they were, to the bit
    up = [IX[b] for b in ('spine', 'chest', 'neck', 'head')] + [IX[f'{b}.{s}'] for b in ARMS for s in 'LR']
    q = np.array(p.q)
    q[a:b1, up] = qmul(qc, np.broadcast_to(rig.R, qc.shape))[a:b1, up]
    p.q = q
    A.ball.pos = X
    # who touches the ball: only the shooting hand once the guide hand is off
    touch = _expand(A.extra['ball']['touch'], n)
    touch[fl + 1:fr] = side
    A.extra['ball']['touch'] = rle(list(touch))
    refresh_arm_morphs(A, pid)
    return {'who': pid, 'style': name, 'hand': side, 't': round(t0, 3), 'turn': round(float(add), 1)}


def fingers(rig, s, qh, curl):
    """finger bones of a hand with a curl per frame"""
    out = {}
    for v in np.unique(np.round(curl, 2)):
        m = np.round(curl, 2) == v
        for b, x in open_hand(rig, s, qh[m], float(v)).items():
            out.setdefault(b, np.zeros((len(qh), 4)))[m] = x
    return out


def _expand(r, n):
    out = np.empty(n, object)
    for k, (i, v) in enumerate(r):
        out[i:r[k + 1][0] if k + 1 < len(r) else n] = v
    return out


LAYUP_RELAX = float(os.environ.get('GEV2_LAYUP_RELAX', 0.7))   # share by which the free hand of a layup (the one that left the ball before the release) straightens its wrist (V2.1 / round 1: 0, the hand
                       # stood bent back 70 to 80 degrees like a stop sign for half a second)


def layup_relax(A, play, e, share=LAYUP_RELAX):
    """the hand that leaves the ball before a layup (not a dunk) goes up with a loose wrist: the hand turns towards the rotation of its forearm, fingers with it.
    Only the hand and its fingers change, so the palm moves a few centimetres at most and never while it is near the ball. Returns the figures of the report"""
    if share <= 0 or e.get('dunk'):
        return None
    from gev2.ball.common import hands
    pid, n, f = e['player'], A.n, np.arange(A.n)
    fr = next((i for i, s in A.ball.state_rle if s == 'shot' and i >= e['t0'] * FPS - 3), None)
    if fr is None or fr < 20:
        return None
    touch = _expand(A.extra['ball']['touch'], n)
    side = touch[fr - 1] or ''
    if len(side) != 1:
        return None
    off = 'L' if side == 'R' else 'R'
    k = fr - 1
    while k > fr - 60 and off not in (touch[k] or ''):
        k -= 1
    if k <= fr - 60:
        return None
    leave = k + 1
    p = A.players[pid]
    rig = Rig.get(p.rig)
    H = hands(A, pid)[off]
    gap = np.linalg.norm(H.palm - A.ball.pos, axis=1) - R
    w = smooth01((f - leave) / 8.0) * smooth01((fr + 42 - f) / 15.0) * smooth01((gap - 0.03) / 0.08) * share
    w = np.where((f >= leave) & (f < fr + 42), w, 0.0)
    if w.max() < 1e-3:
        return None
    qc = qmul(p.q, np.broadcast_to(qconj(rig.R), p.q.shape))
    fdir = unit(H.wr - H.el)                                                                   # the forearm
    ang = lambda: np.degrees(np.arccos(np.clip((H.ax * fdir).sum(1), -1, 1)))  # noqa: E731
    sel = slice(leave, min(n, fr + 30))
    before = float(ang()[sel].max())
    dq = between(H.ax, unit(H.ax * (1 - w[:, None]) + fdir * w[:, None]))                    # a swing only: the fingers turn towards the forearm, no twist
    for b in ('hand', 'fingers1', 'fingers2', 'thumb'):
        j = IX[f'{b}.{off}']
        qc[:, j] = qmul(dq, qc[:, j])
    H.ax = qrot(dq, H.ax)
    after = float(ang()[sel].max())
    q = np.array(p.q)
    m = w > 1e-4
    q[m] = qmul(qc, np.broadcast_to(rig.R, qc.shape))[m]
    p.q = q
    refresh_arm_morphs(A, pid)
    return {'who': pid, 'free_hand': off, 'from': round(leave / FPS, 3), 'wrist_max': [round(before, 1), round(after, 1)]}


LAYUP_WRIST = float(os.environ.get('GEV2_LAYUP_WRIST', 0))   # degrees: the most the shooting wrist of a layup is bent back in its last 0.4 s; the hand turns its fingers
                                                             # towards the forearm and the palm goes round the ball with it (0 = off, V2.1 / round 1: 59 to 61)


def layup_hand(A, play, e, target=LAYUP_WRIST):
    """the shooting hand of a layup (not a dunk) carries the ball up with a less bent wrist: per frame the hand turns about (fingers x forearm) by what is over
    `target`, the palm stays on the ball on the side its new normal says, the arm follows (IK, two passes). Returns the figures of the report"""
    if target <= 0 or e.get('dunk'):
        return None
    from gev2.ball.common import hands
    from mx import expmap
    pid, n, f = e['player'], A.n, np.arange(A.n)
    fr = next((i for i, s in A.ball.state_rle if s == 'shot' and i >= e['t0'] * FPS - 3), None)
    if fr is None or fr < 30:
        return None
    touch = _expand(A.extra['ball']['touch'], n)
    side = touch[fr - 1] or ''
    if len(side) != 1:
        return None
    p = A.players[pid]
    rig = Rig.get(p.rig)
    a0 = fr - 24
    w = np.where((f >= a0) & (f < fr + 10), smooth01((f - a0) / 10.0) * smooth01((fr + 10 - f) / 10.0), 0.0)      # out within 10 frames after the release
    ang = lambda H: np.degrees(np.arccos(np.clip((H.ax * unit(H.wr - H.el)).sum(1), -1, 1)))  # noqa: E731
    before = float(ang(hands(A, pid)[side])[fr - 15:fr].max())
    X = A.ball.pos
    for _ in range(2):
        H = hands(A, pid)[side]
        fdir = unit(H.wr - H.el)
        red = np.radians(np.maximum(0, ang(H) - target)) * w
        k = unit(np.cross(H.ax, fdir))
        dq = expmap(k * red[:, None])
        qc = qmul(p.q, np.broadcast_to(qconj(rig.R), p.q.shape))
        qh = qmul(dq, qc[:, IX[f'hand.{side}']])
        tgt = np.where((f < fr)[:, None], X - qrot(dq, H.n) * HOLD, H.palm)                    # after the release the palm keeps its way
        qc = arm_ik(rig, qc, p.hips, p.sc, side, tgt, qh, w)[0]
        q = np.array(p.q)
        m = w > 1e-4
        q[m] = qmul(qc, np.broadcast_to(rig.R, qc.shape))[m]
        p.q = q
    after = float(ang(hands(A, pid)[side])[fr - 15:fr].max())
    refresh_arm_morphs(A, pid)
    return {'who': pid, 'shooting_hand': side, 'wrist_max_last_quarter_s': [round(before, 1), round(after, 1)]}


def shotform(A, play, style=None):
    out = [x for x in (shape(A, play, e, style) for e in play['ball'] if e['type'] == 'shot') if x]
    return out + [x for e in play['ball'] if e['type'] == 'layup' for x in (layup_hand(A, play, e), layup_relax(A, play, e)) if x]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--play', required=True)
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out')
    ap.add_argument('--report')
    ap.add_argument('--style', choices=list(STYLES))
    a = ap.parse_args()
    A = Anim.load(a.anim)
    with open(a.play) as f:
        rep = shotform(A, json.load(f), a.style)
    A.save(a.out or a.anim)
    if a.report:
        with open(a.report, 'w') as f:
            json.dump(rep, f, indent=1)
    print('shotform', A.play, rep or 'no jump shot', '->', a.out or a.anim)


if __name__ == '__main__':
    main()
