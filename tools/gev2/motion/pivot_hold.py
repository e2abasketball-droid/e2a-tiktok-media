#!/usr/bin/env python3
"""E2A Graphics Engine V3 (opt-in, ZB-10 Weakside Dump-Off, 1 Jan 2027): a standing holder keeps his PIVOT FOOT on the floor.

    python3 tools/gev2/motion/pivot_hold.py in.anim.json play.json out.anim.json --who O5 [--min 0.6]

Why: a man who catches standing and holds the ball longer than about half a second gets the captured idle of the 'triple' clips, whose feet take
small steps. Both feet step, so the pivot foot lifts and lands again somewhere else: a travel (FIBA 25.2.1, tools/lab/ball/fiba_travel.py). A post who
holds 1.4 s while the help comes across (ZB-10) needs a legal pivot: one foot stays, the other one may step.
What: for every hold of the named players that starts with a catch and lasts at least --min seconds, the foot that stands at the catch and lifts last
(the pivot foot, as fiba_travel.py names it) keeps the ball of the foot where it stands at the catch until the ball leaves his hands and turns on it
with the pelvis (two-bone leg IK as motion/plant.py Leg.hold; the foot keeps its angle to the pelvis, so the knee does not twist; it goes back to its
own path in a few frames after the release). The free foot keeps its steps. Legs only: trunk,
arms, hands and ball are not moved, so the hand and ball judges see the same upper body. The support track of the file (feet) marks the foot down.
Nothing else in the file changes; no player is touched unless he is named.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, '..'))]
from anim import Anim, Rig, qconj, qmul  # noqa: E402
from engine import IX, leg_ik, nlerp  # noqa: E402
from mx import qrot, qz, smooth01, wrap, yaw_of  # noqa: E402
from plant import REACH, Leg, points  # noqa: E402


def pivot(rig, qc, hips, sc, i, s0, s1, after=8):
    """qc with foot i on the floor at frames [s0, s1) where its ball stands at s0, TURNING ON ITS BALL with the pelvis (a real pivot: the heel swings
    round, the ball stays; the foot keeps the angle to the pelvis it had at the catch, so the knee never twists). plant.py Leg.hold would keep the
    foot's heading of the catch: fine for a man who does not turn, a broken knee for a post who turns to the middle. After the release the foot goes
    back to its own path in `after` frames. Returns qc, the greatest leg stretch 0..1 and the greatest foot-to-pelvis twist change (degrees)"""
    L = Leg(rig, qc, hips, sc, i)
    n = len(qc)
    f = np.arange(s0, min(n, s1 + after))
    w = np.where(f < s1, 1.0, smooth01(((s1 - 1 + after) - f) / max(after, 1)))
    wz = np.where(f < s1, 1.0, smooth01(((s1 - 1 + (after + 1) // 2) - f) / max((after + 1) // 2, 1)))
    yh = np.unwrap(yaw_of(qc[:, IX['hips']]))
    turn = yh[f] - yh[s0]                                                                      # how far the pelvis has turned since the catch
    low = float(min(L.ball[s0, 2], L.heel[s0, 2]))
    goal = L.ball[s0] - [0, 0, max(low, 0.0)]
    ball = L.ball[f].copy()
    e1 = goal - L.ball[min(n, s1) - 1]
    side = np.where((f >= s1)[:, None], e1, goal - ball)
    ball += side * np.stack([w, w, wz], -1)
    q, t = (nlerp(qc[f, b], qmul(qz(turn), np.broadcast_to(qc[s0, b], (len(f), 4))), w[:, None]) for b in (L.ft, L.to))
    under = np.minimum(np.minimum(ball[:, 2], (ball + qrot(q, np.broadcast_to(L.F.heel - L.F.ball, ball.shape)))[:, 2]), 0)
    ball[:, 2] -= under
    ankle, hip = ball - qrot(q, np.broadcast_to(L.F.ball, ball.shape)), L.P[f, L.th]
    (qt, qs), _, _ = leg_ik(qc[f, L.th], qc[f, L.sh], hip, L.P[f, L.sh], L.P[f, L.ft], ankle, L.l1, L.l2, 0.998)
    qc = qc.copy()
    qc[f, L.th], qc[f, L.sh], qc[f, L.ft], qc[f, L.to] = qt, qs, q, t
    tw = np.degrees(wrap(yaw_of(qc[f, L.ft]) - yh[f]))
    return qc, float((np.linalg.norm(ankle - hip, axis=1) / (L.l1 + L.l2)).max()), float(np.abs(tw - tw[0]).max())


def holds(play, who, least):
    """[(player, t_catch, t_release)] of the holds of `who` that start with a catch (the event before is a pass to him) and end with a pass or a shot"""
    B = play.get('ball', [])
    out = []
    for k, e in enumerate(B):
        if e.get('type') != 'hold' or e.get('player') not in who or e.get('dribble'):
            continue
        prev = B[k - 1] if k else None
        if not (prev and prev.get('type') == 'pass' and prev.get('to') == e['player']):
            continue
        if e['to'] - e['from'] >= least:
            out.append((e['player'], float(e['from']), float(e['to'])))
    return out


def pivot_of(feet, s0, s1):
    """the foot that stands at the catch and lifts last (None if neither stands)"""
    down = [bool(feet[s0, i, 3] >= 0.5) for i in (0, 1)]
    if down.count(True) == 1:
        return down.index(True)
    if not any(down):
        return None
    first = [next((f for f in range(s0, s1) if feet[f, i, 3] < 0.5), s1) for i in (0, 1)]
    return 0 if first[0] > first[1] else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src')
    ap.add_argument('play')
    ap.add_argument('dst')
    ap.add_argument('--who', required=True, help='comma list of players whose long standing holds get a pivot foot')
    ap.add_argument('--min', type=float, default=0.6, help='shortest hold (s) that is repaired')
    ap.add_argument('--after', type=int, default=8, help='frames after the release in which the foot goes back to its own path')
    a = ap.parse_args()
    A = Anim.load(a.src)
    play = json.load(open(a.play))
    fps, rep = A.fps, []
    for pid, t0, t1 in holds(play, set(a.who.split(',')), a.min):
        p = A.players[pid]
        rig = Rig.get(p.rig)
        R = np.broadcast_to(rig.R, p.q.shape)
        qc = qmul(p.q, qconj(R))
        s0, s1 = int(round(t0 * fps)), min(len(qc), int(round(t1 * fps)) + 1)
        i = pivot_of(p.feet, s0, s1)
        if i is None:
            rep.append((pid, t0, t1, 'no foot on the floor at the catch: left alone'))
            continue
        # both feet stand at a standing catch: either may be the pivot (FIBA 25.2.1.1); the one that lifts last first, the other one if that leg
        # would have to lock or twist (the free foot is then the one that steps)
        tries = [i] + ([1 - i] if p.feet[s0, 1 - i, 3] >= 0.5 else [])
        best = None
        for j in tries:
            qc2, reach, twist = pivot(rig, qc, p.hips, p.sc, j, s0, s1, a.after)
            if reach <= REACH and twist <= 25:
                best = (j, qc2, reach, twist)
                break
            rep.append((pid, t0, t1, f'pivot foot {"LR"[j]} would need a locked knee ({reach:.3f}) or a twisted one ({twist:.0f} deg)'))
        if best is None:
            rep.append((pid, t0, t1, 'left alone'))
            continue
        i, qc2, reach, twist = best
        _, _, _, Bp = points(rig, qc2, p.hips, p.sc)
        p.feet[s0:s1, i, :2] = Bp[s0, i, :2]
        p.feet[s0:s1, i, 3] = 1.0
        p.q = qmul(qc2, R)
        rep.append((pid, t0, t1, f'pivot foot {"LR"[i]} turns on its ball at ({Bp[s0, i, 0]:+.2f}, {Bp[s0, i, 1]:.2f}) until the release, leg stretch {reach:.3f}, knee twist change {twist:.1f} deg'))
    A.save(a.dst)
    for r in rep:
        print('pivot_hold', *r)
    if not rep:
        print('pivot_hold: no long standing hold of', a.who)


if __name__ == '__main__':
    main()
