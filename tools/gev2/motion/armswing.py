#!/usr/bin/env python3
"""E2A Graphics Engine V3: arms that swing against the legs in runs and cuts (owner, section 16 "brazos", "movimiento secundario").

    python3 tools/gev2/motion/armswing.py in.anim.json out.anim.json [--play plays/x.json] [--gain 1.0]

A running man swings the left arm forward while the right leg is in front. V2.1 runners keep their arms almost still or swing them with
the legs (slide.py arm_phase near 0 for the handler, 0.37 for the corner cutter of gev2-z212-cut). This pass turns the upper-arm subtree
(upper arm, forearm, hand, fingers: world rotations, so the whole arm turns about the shoulder) in the plane of running, so that the
forward angle of each upper arm = its own slow part (kept) + a swing in opposition to the legs, amplitude by speed (walk ~14 deg,
sprint ~36 deg each way). The elbow of a runner faster than 3 m/s is bent towards 85 deg if it hangs straighter.

Never moved: an arm of the ball holder, a passer or a catcher (from 0.45 s before to 0.25 s after the ball event), an arm whose palm comes
closer than 0.7 m to the ball within 0.2 s, a screener during his screen (+-0.3 s), shots / layups / contests / catchReady windows,
sliding, back-pedalling or defensive-stance frames (the hips must face the way he runs). Legs, trunk, head and the ball are not moved.
In bodies.py it is an OPTION: GEV2_ARMSWING=1 turns it on (off by default, V2.1/int2 bodies unchanged); GEV2_HEADLEVEL=0 = arms only.
Run by hand, GEV2_ARMSWING=0 copies the file unchanged. --gain / --elbow-v: stronger swing / bent elbows from a lower speed (tried, see the log).
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, '..'))]
from anim import Anim, Rig  # noqa: E402
from mx import axang, expmap, gauss, qconj, qmul, rotvec, unit, yaw_of  # noqa: E402

RUN_TAGS = ('walk', 'jog', 'run', 'sprint')
HEAD = os.environ.get('GEV2_HEADLEVEL', '1') != '0'      # GEV2_HEADLEVEL=0: arms only
V_MIN, V_FULL = 1.3, 4.5          # m/s: no swing below V_MIN; full amplitude at V_FULL
AMP_LO, AMP_HI = 14.0, 36.0       # degrees each way at V_MIN / V_FULL
ELBOW_BEND, ELBOW_V = 85.0, 3.0   # a runner faster than ELBOW_V: elbow bent to at least ELBOW_BEND degrees
HEAD_SIG, HEAD_MAX = 0.25, 10.0   # head level: stride wobble of the head (faster than HEAD_SIG s) taken out, at most HEAD_MAX deg
RAMP = 8                          # frames of fade in / out
HP_SIG = 0.28                     # s: slow part kept (as slide.py)
FREE_GAIN, FREE_FWD = 0.6, 25.0  # free arm of a dribbler: share of the swing, most forward angle (deg) it is brought to
NEAR, NEAR_FREE = 0.7, 0.35       # palm-ball distance below which an arm is never moved (free arm of a dribbler: closer)
HANG, MAX_TURN = 0.6, 35.0        # elbow at least 0.6 upper-arm lengths below the shoulder; largest added turn (deg)


def windows_from_play(play, fps, n):
    """per player: (n,) bool frames where his arms are busy (ball, screen, contest, catch, shot); per player and side not needed"""
    busy = {}

    def mark(pid, t0, t1):
        if pid is None:
            return
        b = busy.setdefault(pid, np.zeros(n, bool))
        b[max(0, int(t0 * fps)):min(n, int(np.ceil(t1 * fps)) + 1)] = True

    if not play:
        return busy
    for e in play.get('ball', []):
        t = e.get('type')
        if t == 'hold' and e.get('dribble'):         # a dribbler: only his free arm may swing (the ball arm is kept by the palm-ball test)
            mark(e.get('player'), e['from'] - 0.45, e['from'] + 0.25)
            mark(e.get('player'), e['to'] - 0.45, e['to'] + 0.25)
        elif t == 'hold':
            mark(e.get('player'), e['from'] - 0.45, e['to'] + 0.25)
        elif t == 'pass':
            mark(e.get('from'), e['t0'] - 0.45, e['t0'] + 0.25)
            mark(e.get('to'), e['t1'] - 0.6, e['t1'] + 0.25)
        elif t in ('layup', 'shot', 'dunk', 'jumper', 'float', 'tip'):
            mark(e.get('player'), e.get('t0', 0) - 0.5, e.get('t1', e.get('t0', 0)) + 0.5)
        else:
            for k in ('player', 'from', 'to'):
                if isinstance(e.get(k), str):
                    mark(e[k], e.get('t0', e.get('from', 0)) if isinstance(e.get('t0', 0), (int, float)) else 0, e.get('t1', e.get('to', 0)) if isinstance(e.get('t1', 0), (int, float)) else 0)
    for pid, acts in play.get('actions', {}).items():
        for a in acts:
            if a.get('type') in ('screen', 'bump', 'contest', 'catchReady', 'shot', 'box', 'deny', 'post', 'trap'):
                mark(pid, a['from'] - 0.3, a['to'] + 0.3)
    return busy


def tag_mask(p, n, ok=RUN_TAGS):
    m = np.zeros(n, bool)
    t = p.tags.get('act') if isinstance(p.tags, dict) else p.tags
    if not t:
        return m
    for i, (f, name) in enumerate(t):
        f1 = t[i + 1][0] if i + 1 < len(t) else n
        if name in ok:
            m[f:f1] = True
    return m


def subtree(rig, bone):
    i0 = rig.index[bone]
    out = [i0]
    for i in rig.order:
        if rig.parent[i] in out and i not in out:
            out.append(i)
    return out


def fade(mask, r=RAMP):
    """0..1 weight: 1 inside runs of mask (shortened by r at each end), smooth ramps, runs shorter than 2r+4 frames dropped"""
    w = np.zeros(len(mask))
    d = np.diff(np.concatenate([[0], mask.astype(int), [0]]))
    for a, b in zip(np.where(d == 1)[0], np.where(d == -1)[0]):
        if b - a < 2 * r + 4:
            continue
        x = np.arange(a, b)
        u = np.minimum((x - a) / r, (b - 1 - x) / r).clip(0, 1)
        w[a:b] = np.maximum(w[a:b], 0.5 - 0.5 * np.cos(np.pi * u))
    return w


def run(A, play=None, gain=1.0, report=None, elbow_v=None):
    elbow_v = ELBOW_V if elbow_v is None else elbow_v
    n, fps = A.n, A.fps
    busy = windows_from_play(play, fps, n)
    ball = A.ball.pos
    rep = {}
    for pid, p in A.players.items():
        rig = Rig.get(p.rig)
        J = A.joints(pid)
        I = rig.index
        h = p.hips
        root = gauss(h[:, :2], fps * 0.12)
        v = np.gradient(root, axis=0) * fps
        sp = np.linalg.norm(v, axis=1)
        qc = qmul(p.q, qconj(np.broadcast_to(rig.R, p.q.shape)))
        py = np.unwrap(yaw_of(qc[:, I['hips']]))
        hd = gauss(py[:, None], fps * .1)[:, 0]
        fwd2 = np.stack([np.cos(hd), np.sin(hd)], -1)
        face = (fwd2 * v).sum(-1) / np.maximum(sp, 1e-6)
        ok = (sp > V_MIN) & (face > 0.6) & tag_mask(p, n)
        if pid in busy:
            ok &= ~busy[pid]
        hold = np.array([A.ball.holder(f) == pid for f in range(n)])
        drib = tag_mask(p, n, ('dribble',)) | tag_mask(p, n, RUN_TAGS)
        free = hold & drib                           # dribbling on the move: free arm only, at FREE_GAIN, never forward of FREE_FWD
        ok &= ~(np.convolve((hold & ~free).astype(float), np.ones(int(0.5 * fps)), 'same') > 0)
        ok |= free & (sp > V_MIN) & (face > 0.6) & ~busy.get(pid, np.zeros(n, bool))
        if not ok.any():
            continue
        if HEAD:                                     # the head stays level in a run: its stride wobble is removed (slow turns, looks at the ball, kept)
            hm = (sp > V_MIN) & (face > 0.6) & (tag_mask(p, n) | free) & ~busy.get(pid, np.zeros(n, bool))
            wh = fade(hm)
            if wh.max() > 0.05:
                ih = I['head']
                qh = p.q[:, ih].copy()
                qh = np.where(((qh * qh[:1]).sum(-1) < 0)[:, None], -qh, qh)
                for f in range(1, n):                # one hemisphere, frame to frame
                    if (qh[f] * qh[f - 1]).sum() < 0:
                        qh[f] = -qh[f]
                qs = gauss(qh, fps * HEAD_SIG)
                qs /= np.linalg.norm(qs, axis=1, keepdims=True)
                rv = rotvec(qmul(qs, qconj(qh)))
                a = np.linalg.norm(rv, axis=1)
                rv *= (np.minimum(a, np.radians(HEAD_MAX)) / np.maximum(a, 1e-9))[:, None]
                rv *= wh[:, None]
                mh = np.linalg.norm(rv, axis=1) > 1e-4
                p.q[mh, ih] = qmul(expmap(rv[mh]), p.q[mh, ih])
                rep.setdefault(pid, []).append(('head', round(float(np.degrees(np.linalg.norm(rv, axis=1)).max()), 1)))
        # leg phase as slide.py: forward offset of the left ankle minus the right one, slow part removed
        hp = lambda x: x - gauss(x[:, None], fps * HP_SIG)[:, 0]
        fore = lambda a, b: ((J[a] - J[b])[:, :2] * fwd2).sum(-1)
        leg = hp(fore('anL', 'hipL') - fore('anR', 'hipR'))
        lp = gauss(np.abs(leg)[:, None], fps * 0.2)[:, 0]
        legn = np.clip(leg / np.maximum(lp * 1.4, 0.08), -1, 1)       # ~ -1..1 over a stride
        amp = np.interp(sp, [V_MIN, V_FULL], [AMP_LO, AMP_HI]) * gain
        fw3 = np.concatenate([fwd2, np.zeros((n, 1))], 1)
        up = np.broadcast_to([0, 0, 1.0], (n, 3))
        axis = unit(np.cross(-up, fw3))              # a positive turn about it brings a hanging arm forward
        moved = []
        for s, sign in (('L', -1.0), ('R', 1.0)):    # left arm forward when the right leg is in front (legn < 0)
            arm_ok = ok.copy()
            o = 'R' if s == 'L' else 'L'
            dist = np.linalg.norm(J['palm' + s] - ball, axis=1)
            other = np.linalg.norm(J['palm' + o] - ball, axis=1)
            ball_arm = gauss((dist - other)[:, None], fps * 0.25)[:, 0] < 0.15      # the dribbling arm (or both, when unclear)
            arm_ok &= ~(free & ball_arm)
            near = dist < np.where(free & ~ball_arm, NEAR_FREE, NEAR)
            if near.any():
                arm_ok &= ~(np.convolve(near.astype(float), np.ones(int(0.4 * fps) | 1), 'same') > 0)
            ua = J['el' + s] - J['sh' + s]
            ul = np.linalg.norm(ua, axis=1)
            arm_ok &= -ua[:, 2] > HANG * ul              # only a hanging arm swings (not one held out to the side or up)
            w = fade(arm_ok)
            if w.max() < 0.05:
                continue
            angd = np.degrees(np.arcsin(np.clip((ua * fw3).sum(-1) / ul, -1, 1)))
            g = np.where(free, FREE_GAIN, 1.0)
            target = gauss(angd[:, None], fps * HP_SIG)[:, 0] + sign * amp * g * legn
            target = np.where(free, np.minimum(target, np.maximum(angd, FREE_FWD)), target)   # the guard arm does not reach out at the defender
            d = gauss(((target - angd) * w)[:, None], 1.5)[:, 0]
            d = np.clip(d, -MAX_TURN, MAX_TURN)
            m = np.abs(d) > 0.05
            if not m.any():
                continue
            R = axang(axis[m], np.radians(d[m]))
            for b in subtree(rig, f'upperarm.{s}'):
                p.q[m, b] = qmul(R, p.q[m, b])
            # elbow of a fast runner: bend towards ELBOW_BEND (forearm subtree about the elbow hinge = normal of upper arm and forearm)
            J2 = A.joints(pid)
            ua, fo = J2['el' + s] - J2['sh' + s], J2['wr' + s] - J2['el' + s]
            bend = np.degrees(np.arccos(np.clip((unit(ua) * unit(fo)).sum(-1), -1, 1)))
            we = w * np.clip((sp - elbow_v + 0.5) / 1.0, 0, 1)
            add = gauss((np.clip(ELBOW_BEND - bend, 0, 40) * we)[:, None], 1.5)[:, 0]
            me = add > 0.05
            if me.any():
                hinge = unit(np.cross(ua, fo))
                # a nearly straight arm has no hinge: use the swing axis (the forearm comes forward and up)
                weak = np.linalg.norm(np.cross(unit(ua), unit(fo)), axis=1) < 0.15
                hinge = np.where(weak[:, None], axis, hinge)
                R2 = axang(hinge[me], np.radians(add[me]))
                for b in subtree(rig, f'forearm.{s}'):
                    p.q[me, b] = qmul(R2, p.q[me, b])
            moved.append((s, round(float(np.abs(d).max()), 1), round(float(add.max()), 1), round(float(w.sum() / fps), 2)))
        if moved:
            rep.setdefault(pid, []).extend(moved)
    return rep


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src')
    ap.add_argument('dst')
    ap.add_argument('--play')
    ap.add_argument('--gain', type=float, default=1.0)
    ap.add_argument('--elbow-v', type=float, default=ELBOW_V, help='runners faster than this (m/s) get the bent elbow')
    a = ap.parse_args()
    A = Anim.load(a.src)
    if os.environ.get('GEV2_ARMSWING', '1') != '0':
        play = json.load(open(a.play)) if a.play else None
        rep = run(A, play, a.gain, elbow_v=a.elbow_v)
        if rep:
            print('armswing', rep)
    A.save(a.dst)


if __name__ == '__main__':
    main()
