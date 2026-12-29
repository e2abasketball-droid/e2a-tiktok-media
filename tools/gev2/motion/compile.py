#!/usr/bin/env python3
"""E2A Graphics Engine V2, body engine M2: compile a play into e2a.anim/v1 with real basketball motion capture.

    python3 tools/gev2/motion/compile.py --play template/tactical/plays/X.json --base /tmp/gev2/anim/X.v33.anim.json \
            --out /tmp/gev2/anim/X.m2.anim.json [--report r.json] [--only O1,X1]
"""
import argparse
import json
import os
import sys
import time

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))]
from anim import Anim, BallAnim, PlayerAnim, Rig, rle  # noqa: E402
import behave as BH  # noqa: E402
import flight as FL  # noqa: E402
import ground as GR  # noqa: E402
import guard as GD  # noqa: E402
import plant as PL  # noqa: E402
import swingfold as SW  # noqa: E402
import screening as SC  # noqa: E402
from dunk import T as DUNK  # noqa: E402
from impact import plant_hit  # noqa: E402
from engine import IX, alive, athletic, fk, footlock, rot2, straighten, synth  # noqa: E402
from layers import arm_ik, arms_screen, calm_elbows, cloth, copy_arm, despike, fold, look_at, morphs, palm, smooth_arms, soften_arms, splice, v33_contacts  # noqa: E402
from library import BALL, DEF, FREE, HOLD, IDLE, LAYUP, SHOOT, Lib  # noqa: E402
from match import Matcher  # noqa: E402
from mx import gauss, qconj, qmul, qrot, qz, segdist, smooth01, wrap, yaw_of  # noqa: E402
from query import build_queries, changes  # noqa: E402
from track import load_play  # noqa: E402

FPS = 60
CHASE = os.environ.get('GEV2_CHASE', '0') == '1'      # V3 option, off by default (not shown to be better): a beaten defender loads and leans into his sprint (guard.chase_start)
STRIDE = int(os.environ.get('GEV2_STRIDE', '5'))      # V3: frames of the V3.3 landing that stay after a layup in stride; 0 = 14 frames as after a layup on the spot (both feet stay down, the hips sink)
PLANT = os.environ.get('GEV2_PLANT', '1') != '0'      # V3 default; GEV2_PLANT=0 = the legs of V2.1
SWING = os.environ.get('GEV2_SWING', '1') != '0'      # V3 round 2 default; GEV2_SWING=0 = no swing-leg fold (motion/swingfold.py)


def ramp(n, a, b, w=12):
    """1 inside [a, b], smooth ramps of w frames outside"""
    f = np.arange(n)
    return smooth01((f - (a - w)) / w) * smooth01(((b + w) - f) / w)


def ball_context(q, base, rig):
    """per player: V3.3 palms, palm-ball distances and the dribbling hand"""
    p = base.players[q.id]
    P = fk(rig, q.v33, p.hips, p.sc)
    pal = np.stack([palm(rig, q.v33, P, p.sc, s) for s in 'LR'], 1)
    d = np.linalg.norm(pal - base.ball.pos[:, None], axis=2)
    n = len(d)
    r = 20
    mn = np.stack([np.min(d[max(0, i - r):i + r + 1], 0) for i in range(n)])
    hand = np.where(mn[:, 0] < mn[:, 1] - 0.02, -1, 1)     # -1 left, +1 right
    q.P33, q.palm33, q.dist33, q.hand33 = P, pal, d, hand


def full_windows(q, base):
    """[from, to) frames in which the whole body comes from V3.3 (shots, layups, rebounds), with the reason"""
    out = []
    p = base.players[q.id]
    n = base.n
    for kind, t0, t1, _ in q.events:
        if kind in ('shot', 'layup', 'reb'):
            f0 = int(round(t0 * FPS))
            sup = p.feet[:, :, 3].max(1)
            # landing: first planted frame after the flight that follows the release
            air = np.where((sup[f0:] < 0.3) & (p.hips[f0:, 2] > p.hips[max(0, f0 - 40), 2] - 0.02))[0]
            f = f0 + (air[0] if len(air) else 0)
            while f < n - 1 and sup[f] < 0.6:
                f += 1
            a = f0 - 34
            for k2, tc, _, _ in q.events:
                if k2 == 'catch' and 0 <= t0 - tc < 1.0:
                    a = min(a, int(round((tc - 0.28) * FPS)))
            if kind == 'layup':              # the V3.3 run-up can miss a step (the hips sink to the floor): those frames stay with the mocap run
                low = np.where(p.hips[a:f0, 2] < 0.8 * np.median(p.hips[:, 2]))[0]
                a += int(low[-1]) + 3 if len(low) else 0
                a = min(a, f0 - 8)           # a run-up that sinks right before the take-off must still keep the take-off in its own window (E2AL-013 trapsoft)
            run = kind == 'layup' and STRIDE and q.speed[min(n - 1, f)] > 1.0           # a layup in stride (tactics/scenario.py, `rise`): the captured run takes over as soon as he is down
            out.append([max(0, a), min(n, f + (STRIDE if run else 14)), kind])
    return out


def lift_catch(play, base, q, ball, high=1.30):
    """the V3.3 run-up to a layup can sink to the floor (full_windows) and takes the catch down to the knees: the ball (changed in place) is caught at the chest.
    Returns the frames of these catches"""
    z, out = base.players[q.id].hips[:, 2], []
    for a, b, kind in full_windows(q, base):
        for k, t0, t1, _ in q.events:
            f = int(round(t0 * FPS))
            if kind == 'layup' and k == 'catch' and a - 30 <= f < a + 3 and z[f] < 0.8 * np.median(z) and ball[f, 2] < high:
                g = f + int(np.argmax(ball[f:b, 2] >= high))
                r = next((int(round(e['t0'] * FPS)) for e in play['ball'] if e['type'] == 'pass' and e['to'] == q.id and abs(e['t1'] - t0) < 0.05), f - 12)
                up = np.zeros(len(ball))
                up[f:g] = high - ball[f:g, 2]
                up[r:f] = up[f] * np.linspace(0, 1, f - r, endpoint=False)
                ball[:, 2] += gauss(up[:, None], 1.5)[:, 0]
                out.append(f)
    return out


def under_lob(e, Q, base, n):
    """{defender: frame in which the ball is over him} for a lob: the nearest one to its way in the first 60 % of the flight, closer than 1.1 m"""
    f0, f1 = int(round(e['t0'] * FPS)), min(n - 1, int(round(e['t1'] * FPS)))
    a, b = Q[e['from']].root[f0], Q[e['to']].root[f1]
    k = np.arange(f0 + 4, f0 + int(0.6 * (f1 - f0)))
    way = a + (b - a) * ((k - f0) / (f1 - f0))[:, None]
    d = {i: np.linalg.norm(q.root[k] - way, axis=1) for i, q in Q.items() if q.team == 'X'}
    i = min(d, key=lambda x: d[x].min())
    return {i: int(k[d[i].argmin()])} if d[i].min() < 1.1 else {}


def compile_play(play, base, lib, only=None, verbose=True):
    n = base.n
    M = Matcher(lib)
    Q, T, tr = build_queries(play, base)
    rep = {'play': play['id'], 'players': {}}
    out_players = {}
    ball = base.ball.pos.copy()
    sunk = {}
    for pid, q in Q.items():
        sunk[pid] = lift_catch(play, base, q, ball)
    ball_w = np.zeros((n, 3))
    M2 = {}
    for i, (pid, q) in enumerate(Q.items()):
        rig = Rig.get(base.players[pid].rig)
        ball_context(q, base, rig)
        q.v33 = smooth_arms(q.v33)
        hand = np.where(q.dribble, q.hand33, 0)
        slow_d = q.dribble & (q.speed < 0.8)
        lead = int(np.sign(q.hand33[slow_d].sum())) if slow_d.any() else 0 if q.has_ball.any() else 1 if np.median(q.root[:, 0]) < 0 else -1
        S, path, jumps, cost = M.solve(q, n, hand=hand, seed=i, lead=lead, team=q.team)
        M.claim(S, path, q.team)
        if only and pid not in only:
            continue
        qc, hips, con, dbg = synth(lib, q, S, path, jumps, n)
        tags = [tagname(lib, int(round(x)), q, f) for f, x in enumerate(dbg['idx'])]
        struck = [(k, c) for k in Q for s, c in Q[k].hits if s == pid]                     # defenders who run into this man, and when
        for a, b in q.sets:
            aim = next((float(np.arctan2(*(Q[k].root[max(0, c - 8)] - q.root[c])[::-1])) for k, c in struck if a - 20 <= c <= b + 30), None)
            qc, hips, con = BH.hold_screen(rig, q.sc, qc, hips, con, q.root, a, b, q.touched, aim=aim, base=None if aim is None else lambda q_, h_: SC.wide_base(rig, q_, h_, q.sc))
        if q.sets:
            hips = BH.soft_stop(hips)
        # ---- athletic posture: handlers low, screeners wide and low, shot-ready spacers slightly bent
        slow = 1 - smooth01((q.speed - 0.6) / 1.4)
        scr0 = (q.screen & (q.speed < 1.0)).astype(float)
        free0 = (~q.over & ~q.has_ball & (q.team == 'O')).astype(float)
        sm = lambda x: gauss(np.asarray(x, float)[:, None], 11)[:, 0]
        drop = sm(q.dribble * slow * 0.085 + q.holdb * slow * 0.04 + np.where(q.dribble | q.holdb, 0, np.maximum(scr0 * 0.075, free0 * slow * 0.03)))
        lean = sm(q.dribble * slow * 0.16 + q.holdb * slow * 0.06 + np.where(q.dribble | q.holdb, 0, np.maximum(scr0 * 0.05, free0 * slow * 0.05)))
        qc, hips = athletic(rig, qc, hips, q.sc, drop, lean)
        probe = sm(q.dribble * (1 - smooth01((q.speed - 1.2) / 1.7)))            # the handler waits, probes or walks the ball
        if probe.max() > 0.05:
            qc, hips = BH.dribble_stance(rig, qc, hips, q.sc, probe, base.ball.pos[:, 2])
        if scr0.max() > 0:                          # a set screener sits: knees bent, ready for the hit
            ws = sm(scr0)
            qc, hips = athletic(rig, qc, hips, 1.0, np.maximum(0, hips[:, 2] - 0.872 * rig.head[0][2] * q.sc) * ws, np.radians(5) * ws)
            if struck:                              # chest over the knees: the chest takes the hit, not the knees
                qc = SC.chest_over_knees(rig, qc, hips, q.sc, ws)
        qc = straighten(qc, np.radians(27) + np.radians(14) * smooth01((q.speed - 1.0) / 2.5) + np.radians(6) * q.dribble)
        hands_off = GD.busy(q, n)                    # screens and jumps have their own posture and hands
        qc = GD.open_up(rig, qc, hips, q, base.ball.pos, hands_off)
        qc, hips = GD.posture(rig, qc, hips, q, hands_off)
        if q.team == 'X':
            qc, hips, con = GD.chop_steps(rig, qc, hips, con, q)
        at_ball = np.zeros(n)                        # catches, passes and shots have their own arms
        for kind, t0, _, _ in q.events:
            at_ball = np.maximum(at_ball, BH.bump(n, t0 * FPS - 34, t0 * FPS + 14, 18, 22))
        qc, hips, waits = GD.wait_body(rig, qc, hips, q, np.maximum(np.maximum(sm(scr0), at_ball), hands_off))
        qc, hips = GD.lean_into(rig, qc, hips, q, np.maximum(hands_off, at_ball))
        if CHASE:
            qc, hips = GD.chase_start(rig, qc, hips, q, np.maximum(hands_off, at_ball))
        gate = np.ones(n)
        for kind, t0, _, _ in q.events:
            gate = gate * smooth01((np.abs(np.arange(n) - t0 * FPS) - 6) / 30)
        qc, hips = alive(qc, hips, q.speed, q.sc, i, gate)
        # ---- whole-body V3.3 windows
        p33 = base.players[pid]
        c33 = v33_contacts(rig, q.v33, p33.hips, p33.sc, p33.feet)
        W = full_windows(q, base)
        wide = np.zeros(n)
        h33, q.fall = p33.hips, []
        for kind, t0, _, _ in q.events:              # after the release of a layup he falls with gravity, not in jerks
            if FL.FALL and kind == 'layup' and not any(e.get('dunk') and e.get('player') == pid for e in play['ball']):
                h33, was = FL.free_fall(h33, p33.feet, int(round(t0 * FPS)))
                q.fall += [was] if was else []
        for a, b, kind in W:
            qc, hips, con = splice(qc, hips, con, q.v33, h33, c33, a, b)
            tags[a:b] = [f'v33:{kind}'] * (b - a)
            if kind in ('layup', 'shot'):
                f0 = min(n - 1, int(round(next((t0 for k, t0, _, _ in q.events if k == kind and a <= t0 * FPS < b), (a + b) / 2 / FPS) * FPS)))
            if kind == 'shot':                      # a jump shot goes off both feet
                for s in 'LR':
                    con = BH.takeoff_foot(rig, qc, hips, con, q.sc, s, f0)
                wide = np.maximum(wide, BH.shot_base(rig, qc, hips, con, q.sc, f0))
            if kind == 'layup':
                knee = 'R' if q.dist33[f0 - 1, 1] <= q.dist33[f0 - 1, 0] + 0.03 else 'L'
                con = BH.takeoff_foot(rig, qc, hips, con, q.sc, 'L' if knee == 'R' else 'R', f0)
                qc = BH.drive_knee(rig, qc, hips, con, q.sc, knee, f0)
        lobs = [int(round(e['t1'] * FPS)) for e in play['ball'] if e['type'] == 'pass' and e.get('lob') and e['to'] == pid]
        for f1 in lobs:
            dunk = [int(round((e['t1'] + (e.get('plan') or {}).get('splice', DUNK['splice'])) * FPS)) for e in play['ball'] if e.get('dunk') and e.get('hands') == 2 and e['player'] == pid]
            qc, hips, con = BH.tall(qc, hips, con, q.sc, f1, land=dunk[0] if dunk else None)                       # the dunk starts from the foot he lands on
            qc = straighten(qc, np.radians(80) - np.radians(76) * BH.bump(n, f1 - 4, f1 + 2, 16, 14), 0.8)
        # ---- reactions to a shot: vertical jumps (whole body), a tall trunk for the high hand of a close-out
        for r in q.react:
            if r['kind'] == 'jump':
                d = Q[r['shooter']].root - q.root
                qc, hips, con, r['window'] = BH.jump_body(rig, q.sc, qc, hips, con, q.root, np.arctan2(d[:, 1], d[:, 0]), r['f0'])
                if r['window']:
                    tags[r['window'][0]:r['window'][1]] = ['contest:jump'] * (r['window'][1] - r['window'][0])
                else:
                    r['kind'] = 'closeout'
            if r['kind'] == 'closeout':
                w = BH.bump(n, r['f0'] - 8, r['f0'] + 20, 22, 30)
                qc = straighten(qc, np.radians(80) - np.radians(74) * w, 0.9)
                hips[:, 2] += w * 0.8 * np.maximum(0, 1.10 * q.sc - hips[:, 2])
        for k, c in struck:                         # the screener takes the hit
            qc, hips = SC.take_hit(qc, hips, q.sc, q.root[c] - Q[k].root[c], c)
        for scr, c in q.hits:
            qc, hips = BH.screen_trunk(qc, hips, q.sc, q.root, Q[scr].root, c)
        # ---- the pelvis is exactly where the authored event needs it at every pass and catch
        ev = [int(round(t0 * FPS)) for kind, t0, _, _ in q.events if kind in ('pass', 'catch') and 0 <= round(t0 * FPS) < n]
        ev = sorted({f for f in ev if not any(a <= f < b for a, b, _ in W)})
        if ev:
            wk = np.stack([smooth01(1 - np.abs(np.arange(n) - f) / 32) for f in ev], 1)
            wk = wk / np.maximum(wk.sum(1, keepdims=True), 1)
            hips = hips.copy()
            hips[:, :2] += wk @ np.stack([p33.hips[f, :2] - hips[f, :2] for f in ev])
        for kind, t0, _, style in q.events:
            if kind == 'pass' and style != 'handoff' and not any(a <= t0 * FPS < b for a, b, _ in W):
                to = Q[q.passes[round(t0, 3)]]
                sink = 0.075 * smooth01((float(q.speed[max(0, min(n - 1, int(round(t0 * FPS)) - 8))]) - 1.4) / 1.0) * BH.bump(n, t0 * FPS - 8, t0 * FPS + 4, 16, 18)
                qc, hips = athletic(rig, qc, hips, q.sc, sink, 0.8 * sink)               # he sits into the stop: only a bent leg reaches the floor before and behind him
                qc, hips, con = BH.pass_body(rig, qc, hips, con, q.sc, int(round(t0 * FPS)), to.root[min(n - 1, int(round(t0 * FPS)) + 24)])
        held = [(int(round(t[0] * FPS)), int(round(t[1] * FPS))) for t in q.held]
        still = [(a + 9, max([b - 6] + [c + SC.HOLD for _, c in struck if a <= c <= b + 6])) for a, b in q.sets]
        if pivot_on(play):                           # a standing holder keeps his pivot foot down from the catch to the pass (opt-in, PIVOT_LOCK)
            piv = pivot_windows(q, con, n)
            for a, b, i in piv:
                if i == 2:                           # HOLD FEET (opt-in GEV2_HOLD_FEET=both, E2AL-010 V10): no step at all with the ball in the hands
                    con[a:b, :] = True
                else:
                    con[a:b, i] = True
            still = still + [(a, b) for a, b, _ in piv]
            rep.setdefault('pivot_lock', {})[pid] = [[round(a / FPS, 2), round(b / FPS, 2), 'LRB'[i]] for a, b, i in piv]
        soft = np.zeros((n, 2), int)
        lock = lambda x, y, c=None: footlock(rig, x, y, con if c is None else c, q.sc, widen=np.maximum(np.maximum(np.maximum(sm(scr0), probe), wide), 0.55 * waits), held=held, return_dbg=True, still=still, stride=GD.stride(q, hands_off), soft=soft)      # noqa: E731
        meets = [SC.Meet(rig, qc, hips, q.sc, pid, M2[scr], c) for scr, c in q.hits if scr in M2]          # the screener is finished: the skins of the two meet
        for m in meets:
            for _ in range(4):
                m.solve(*m.apply(qc, hips))
            for k in range(3):                      # the feet are planned again on the new way, that moves the legs: look again
                m.solve(*lock(*m.apply(qc, hips))[:2], gain=0.8)
            qc, hips = m.apply(qc, hips)
        planned = [(a, b) for a, b, _ in W] + [r['window'] for r in q.react if r['kind'] == 'jump'] + [BH.lob_flight(f1, n, land=(dunk or [None])[0]) for f1 in lobs]
        con, hips, q.steps = GR.ground(rig, qc, hips, con, q.sc, q.speed, lock, soft, planned)
        qc, hips, feet, over = lock(qc, hips)
        qc = BH.clear_legs(rig, qc, hips, q.sc, feet)
        for scr, c in q.hits:
            if scr in M2:
                qc = SC.step_round(rig, qc, hips, q.sc, feet, M2[scr], c)
        for kind, t0, _, style in q.events:           # nobody lets a pass go while he hangs in the air
            f0 = int(round(t0 * FPS))
            if kind == 'pass' and style != 'handoff' and 8 < f0 < n - 24 and not any(a <= f0 < b for a, b, _ in W):
                qc = plant_hit(rig, qc, hips, q.sc, feet, f0 - 6, 12, longest=1)
        qc, q.eased = GR.ease_swings(rig, qc, hips, q.sc, feet, planned)
        if q.steps or q.eased:
            qc = BH.clear_legs(rig, qc, hips, q.sc, feet)
        # ---- arms
        full = np.zeros(n)
        for a, b, _ in W:
            full = np.maximum(full, ramp(n, a, b, 6))
        wa = np.zeros((n, 2))
        for kind, t0, t1, style in q.events:
            f0 = int(round(t0 * FPS))
            if kind == 'pass':
                wa = np.maximum(wa, ramp(n, f0 - 20, f0 + 16, 12)[:, None])
            elif kind == 'catch' and f0 not in sunk[pid]:
                wa = np.maximum(wa, ramp(n, f0 - 20, f0 + 6, 14)[:, None])
        two = q.holdb & (q.dist33.max(1) < 0.35)
        wa = np.maximum(wa, gauss(np.repeat(two[:, None].astype(float), 2, 1), 4))
        wa = np.maximum(wa, gauss(np.repeat(q.contest[:, None].astype(float), 2, 1), 5))
        for k, sgn in ((0, -1), (1, 1)):
            wa[:, k] = np.maximum(wa[:, k], gauss((q.dribble & (q.hand33 == sgn)).astype(float)[:, None], 4)[:, 0])
        wa = np.clip(np.maximum(wa, full[:, None]), 0, 1)
        for k, s in enumerate('LR'):
            qc = copy_arm(qc, q.v33, s, wa[:, k])
        for kind, t0, t1, style in q.events:           # hands ready before the pass; the V3.3 catch arms, which start low, take over 0.1 s before the ball
            if kind == 'catch' and style != 'handoff':
                frm = next((k for k in Q if q.id != k and round(t1, 3) in Q[k].passes), None)
                if frm and not any(a <= t0 * FPS - 30 < b for a, b, _ in W):
                    free = 1 - gauss(q.has_ball.astype(float)[:, None], 4)[:, 0]
                    if free[max(0, int(t0 * FPS) - 50):max(1, int(t0 * FPS) - 8)].min(initial=1) > 0.95:
                        qc = BH.ready_hands(rig, qc, hips, q.sc, int(round(t0 * FPS)), np.concatenate([Q[frm].root, np.full((n, 1), 1.4)], 1),
                                            2 if int(round(t0 * FPS)) in sunk[pid] else -14)
        scr = gauss((q.screen & (q.speed < 1.2) & ~q.has_ball).astype(float)[:, None], 7)[:, 0] * (1 - wa.max(1))
        qc = arms_screen(rig, qc, hips, q.sc, scr, tight=bool(struck))
        set_w = scr
        for scr, c in q.hits:
            qc = SC.bar_arm(rig, qc, hips, q.sc, q.root, M2[scr], c) if scr in M2 else BH.screen_arms(rig, qc, hips, q.sc, q.root, c)
        no = np.maximum(np.maximum(hands_off, wa.max(1)), at_ball)
        qc = GD.run_arms(rig, qc, hips, q, np.maximum(no, gauss(q.has_ball.astype(float)[:, None], 6)[:, 0]))
        qc = GD.arms(rig, qc, hips, q, base.ball.pos, np.maximum(hands_off, wa.max(1)))
        qc = GD.wait_arms(rig, qc, hips, q, base.ball.pos, waits * (1 - np.maximum(no, set_w)))
        for m in meets:
            qc = m.ease(qc, hips)
        q.met = [m.report(qc, hips) for m in meets]
        for r in q.react:
            qc = BH.contest_arms(rig, qc, hips, q.sc, r, base.ball.pos, Q[r['shooter']].root)
        if q.dribble.any():
            foe = np.min([np.linalg.norm(Q[k].root - q.root, axis=1) for k in Q if Q[k].team != q.team], axis=0)
            g = (1 - smooth01((q.speed - 2.0) / 1.6)) * (1 - 0.6 * smooth01((foe - 2.0) / 1.8))
            qc = BH.guard_arm(rig, qc, hips, q.sc, np.stack([gauss((q.dribble * (q.hand33 == sgn) * g)[:, None], 6)[:, 0] for sgn in (1, -1)], 1) * (1 - wa) * 0.9)
        # ---- ball moves with the body in the middle of a possession, exact at the events
        hold = q.has_ball
        if hold.any():
            wb = hold.astype(float)
            f = np.arange(n)
            for kind, t0, t1, style in q.events:
                f0 = t0 * FPS
                wb = wb * smooth01((np.abs(f - f0) - 3) / 24)
            for a, b, _ in W:
                wb = wb * (1 - ramp(n, a, b, 20))
            P = fk(rig, qc, hips, q.sc)
            r33 = gauss(q.P33[:, 0], 5); r2 = gauss(P[:, 0], 5)
            c33_, c2 = q.P33[:, IX['chest']], P[:, IX['chest']]
            dy = wrap(gauss(np.unwrap(yaw_of(qc[:, 2]))[:, None], 6)[:, 0] - gauss(q.v33chest[:, None], 6)[:, 0])
            th = dy * wb * np.where(q.dribble, 0.7, 1.0)
            rel = ball - r33
            # a probing handler keeps the ball beside his hip (front pocket): the part in front of him shrinks, a change of hands stays in front
            cyb = gauss(np.unwrap(yaw_of(qc[:, 0]))[:, None], 6)[:, 0]
            loc = rot2(-cyb, rot2(th, rel[:, :2]))
            near = probe * wb * smooth01((np.abs(loc[:, 1]) - 0.08) / 0.22)
            loc = np.stack([loc[:, 0] - near * np.maximum(0, loc[:, 0] - 0.17 * q.sc), loc[:, 1] * (1 - near * np.clip(1 - 0.42 * q.sc / np.maximum(np.abs(loc[:, 1]), 1e-3), 0, 0.4))], 1)
            pull = gauss(rot2(cyb, loc) - rot2(th, rel[:, :2]), 4)
            nb = np.concatenate([r33[:, :2] + wb[:, None] * (r2 - r33)[:, :2] + rot2(th, rel[:, :2]) + pull, ball[:, 2:3]], 1)
            leg = np.min([segdist(nb, nb + 1e-4, P[:, IX[f'{u}.{s}']], P[:, IX[f'{v}.{s}']]) - 0.121 - r * q.sc
                          for s in 'LR' for u, v, r in (('thigh', 'shin', 0.085), ('shin', 'foot', 0.058))], 0)
            nb[:, :2] -= pull * gauss(BH.dilate(smooth01((-0.02 - leg) / 0.05) * q.dribble, 8)[:, None], 6)      # not where his own leg passes
            nb[:, 2] += gauss((wb * (~q.dribble) * (c2 - c33_)[:, 2])[:, None], 4)[:, 0]
            # a lower body dribbles lower (the floor contact stays): scale the height over the ball radius
            kz = np.clip(1 + 0.9 * (r2[:, 2] - r33[:, 2]) / np.maximum(r33[:, 2] - 0.1, 0.4), 0.62, 1.12)
            wz = gauss((wb * q.dribble)[:, None], 5)[:, 0]
            nb[:, 2] = 0.121 + (nb[:, 2] - 0.121) * (1 + (kz - 1) * wz)
            new = np.where(hold[:, None], nb, ball)
            pal = np.stack([new + _rz(th, q.palm33[:, k] - base.ball.pos) for k in range(2)], 1)
            WI = []
            for k, sgn in ((0, -1), (1, 1)):
                near = 1 - smooth01((q.dist33[:, k] - 0.20) / 0.14)
                wi = np.maximum(near * hold, (q.dribble & (q.hand33 == sgn) & hold).astype(float))
                # full weight during every contact, smooth ramps around it
                wi = np.max(np.stack([np.roll(np.pad(wi, 6, 'edge'), j)[6:-6] for j in range(-6, 7)]), 0)
                WI.append(np.clip(gauss(wi[:, None], 2.2)[:, 0], 0, 1))
            # a ball lifted past the shoulders travels in front of them: ball and hands go forward together until no elbow is over-folded
            P = fk(rig, qc, hips, q.sc)
            cy = gauss(np.unwrap(yaw_of(qc[:, IX['chest']]))[:, None], 4)[:, 0]
            fwd = np.stack([np.cos(cy), np.sin(cy), np.zeros(n)], -1)
            sh = np.zeros(n)
            for k, s in enumerate('LR'):
                lo = 0.030 + fold(*[np.linalg.norm(rig.head[IX[f'{a}.{s}']] - rig.head[IX[f'{b}.{s}']]) * q.sc for a, b in (('forearm', 'upperarm'), ('hand', 'forearm'))])
                fr = rig.fingers[s]
                d = pal[:, k] - qrot(qmul(qz(th), q.v33[:, IX[f'hand.{s}']]), np.broadcast_to((np.array(fr['palm']) - np.array(fr['W'])) * q.sc, (n, 3))) - P[:, IX[f'upperarm.{s}']]
                a = (d * fwd).sum(-1)
                x = np.sqrt(np.maximum(lo * lo - (d * d).sum(-1) + a * a, 0)) - a
                sh = np.maximum(sh, np.where((np.linalg.norm(d, axis=1) < lo) & (WI[k] > 0.3), np.maximum(x, 0), 0))
            if sh.max() > 0:
                sh = np.max(np.stack([np.roll(np.pad(sh, 5), j)[5:-5] for j in range(-5, 6)]), 0)
                sh = np.clip(gauss(sh[:, None], 3.0)[:, 0], 0, 0.22)
                for a, b, _ in W:
                    sh = sh * (1 - ramp(n, a, b, 8))
                for kind, t0, t1, style in q.events:
                    sh = sh * smooth01((np.abs(np.arange(n) - t0 * FPS) - 1) / 6)
                new = new + np.where(hold[:, None], fwd * sh[:, None], 0)
                pal = pal + (fwd * sh[:, None])[:, None]
            for k, s in enumerate('LR'):
                sgn = -1 if k == 0 else 1
                wi = WI[k]
                qh = qmul(qz(th), q.v33[:, IX[f'hand.{s}']])
                fing = {b: qmul(qz(th), q.v33[:, IX[f'{b}.{s}']]) for b in ('fingers1', 'fingers2', 'thumb')}
                # dribbling elbow: behind and slightly outside the shoulder-wrist line, never a raised wing
                cyw = yaw_of(qc[:, 2])
                fw = np.stack([np.cos(cyw), np.sin(cyw), np.zeros(n)], -1)
                outw = np.stack([-np.sin(cyw), np.cos(cyw), np.zeros(n)], -1) * (1 if k == 0 else -1)
                pole = -0.85 * fw + 0.42 * outw + np.array([0, 0, -0.35])
                wp = 0.8 * gauss((q.dribble & (q.hand33 == sgn)).astype(float)[:, None], 6)[:, 0]
                qc, ov = arm_ik(rig, qc, hips, q.sc, s, pal[:, k], qh, wi, fing, pole, wp)
                q.arm_over = np.maximum(getattr(q, 'arm_over', np.zeros(n)), ov)
            qc = despike(calm_elbows(rig, qc, hips, q.sc))
            # a hand that cannot reach (or an elbow at its limit) keeps the ball: the ball follows it, never the other way round
            P = fk(rig, qc, hips, q.sc)
            miss, wm = np.zeros((n, 3)), np.zeros(n)
            for k, s in enumerate('LR'):
                act = palm(rig, qc, P, q.sc, s)
                sgn = -1 if k == 0 else 1
                wk = np.maximum(1 - smooth01((q.dist33[:, k] - 0.17) / 0.12), (q.dribble & (q.hand33 == sgn)).astype(float)) * hold
                miss += (act - pal[:, k]) * wk[:, None]; wm += wk
            miss /= np.maximum(wm, 1)[:, None]
            miss[:, 2] *= smooth01((new[:, 2] - 0.15) / 0.35)
            new = new + np.where(hold[:, None], gauss(miss, 1.2), 0)
            ball = np.where(hold[:, None], new, ball)
        else:
            qc = despike(calm_elbows(rig, qc, hips, q.sc))
            WI = [np.zeros(n), np.zeros(n)]
        for f1 in lobs:
            qc, ball, wl = BH.lob_catch(rig, qc, hips, q.sc, ball, f1)
            WI = [np.maximum(x, wl) for x in WI]
        for e in play['ball']:                      # the passer of a lob
            if e['type'] == 'pass' and e.get('lob') and e['from'] == pid:
                qc, ball = BH.lob_release(rig, qc, hips, q.sc, ball, int(round(e['t0'] * FPS)))
        for e in play['ball']:                      # a defender whom a lob passes in its first half sends a hand up
            if e['type'] == 'pass' and e.get('lob') and q.team == 'X' and pid in under_lob(e, Q, base, n):
                a = under_lob(e, Q, base, n)[pid]
                qc = BH.wave(rig, qc, hips, q.sc, base.ball.pos, a - 5, a + 7)
        for kind, t0, t1, style in q.events:
            f0 = int(round(t0 * FPS))
            to = Q.get(q.passes.get(round(t0, 3))) if kind == 'pass' else None
            if to is not None and style != 'handoff' and f0 < n - 12:
                qc = BH.pass_follow(rig, qc, hips, q.sc, f0, np.concatenate([to.root, np.full((n, 1), 1.4)], 1), style in ('overhead', 'lob', 'skip'))
            if kind in ('shot', 'layup') and f0 < n - 8:
                side = 'R' if q.dist33[f0 - 1, 1] <= q.dist33[f0 - 1, 0] + 0.03 else 'L'
                if kind == 'layup':
                    qc, ball = BH.lay_hand(rig, qc, hips, q.sc, ball, side, f0, np.array([0, 1.575, 3.05]))
                qc = BH.follow_through(rig, qc, hips, q.sc, kind, f0 + 1, np.array([0, 1.575, 3.05]), side)
        qc = soften_arms(qc, np.stack(WI, 1))
        q.wa = wa
        M2[pid] = dict(q=q, qc=qc, hips=hips, feet=feet, over=over, tags=tags, W=W, rig=rig, dbg=dbg, jumps=S[np.where(jumps)[0]], cost=cost, con=con, path=path)
    # ---- head look (needs the final ball), export
    for pid, m in M2.items():
        q, rig, qc, hips = m['q'], m['rig'], m['qc'], m['hips']
        P = fk(rig, qc, hips, q.sc)
        tgt, w = BH.eyes(q, Q, ball, n, seed=list(M2).index(pid))
        fullw = np.zeros(n)
        for a, b, _ in m['W']:
            fullw = np.maximum(fullw, ramp(n, a, b, 10))
        qc = look_at(qc, hips, P, tgt, w=0.85 * gauss((w * (1 - 0.6 * fullw))[:, None], 5)[:, 0])
        if PLANT:                                   # V3: planted feet that do not travel, no hop at walking speed (motion/plant.py, legs only)
            skip = np.zeros(n, bool)
            for a, b in [tuple(r['window']) for r in q.react if r.get('window')]:          # a jump to contest; shots and layups are kept: a real jump is higher than a hop
                skip[max(0, a - 6):b + 6] = True
            qc, m['plant'] = PL.run(rig, qc, hips, q.sc, skip=skip, feet=m['feet'])
            if SWING:                               # V3 round 2: after toe-off the knee folds and the thigh comes through (feet in the air only; motion/swingfold.py)
                sk = skip.copy()
                for a, b, _ in m['W']:              # shots, layups, dunks keep their planned legs
                    sk[max(0, a - 6):b + 6] = True
                qc, sw = SW.run(rig, qc, hips, q.sc, skip=sk)
                if sw:
                    m['plant'] = {**(m['plant'] or {}), 'swing': [[x[0], float(x[1]), float(x[2]), float(x[3]), float(x[4])] for x in sw]}
        m['qc'] = qc
        names = base.players[pid].morph_names
        yaw = yaw_of(qc[:, 0])
        fd = np.stack([(np.cos(yaw) * (P[:, IX['foot.L'], 0] - P[:, 0, 0]) + np.sin(yaw) * (P[:, IX['foot.L'], 1] - P[:, 0, 1]))]).T[:, 0]
        ph = (np.clip(fd / 0.45, -1, 1) + 1) / 4
        qw = qmul(qc, np.broadcast_to(rig.R, qc.shape))
        out_players[pid] = PlayerAnim(q.team, base.players[pid].rig, q.sc, qw, hips, m['feet'], cloth(hips, yaw, ph), morphs(rig, qc, names), names, 'm2-mocap', rle(m['tags']))
        err = np.linalg.norm(gauss(hips[:, :2], 10) - gauss(q.root, 10), axis=1)
        moved = np.linalg.norm(q.root - q.root0, axis=1)
        rep['players'][pid] = {'path_err_med': round(float(np.median(err)), 3), 'path_err_max': round(float(err.max()), 3), 'moved_max': round(float(moved.max()), 3), 'met': getattr(q, 'met', []), 'steps': getattr(q, 'steps', []), 'fall': getattr(q, 'fall', []), 'eased': getattr(q, 'eased', []), 'reactions': [{k: v for k, v in r.items()} for r in q.react], 'jumps': [round(float(x) / FPS, 2) for x in m['jumps']],
                               'leg_over_max': round(float(m['over'].max()), 3), 'plant': m.get('plant'), 'arm_over_max': round(float(getattr(q, 'arm_over', np.zeros(1)).max()), 3),
                               'v33_windows': [[round(a / FPS, 2), round(b / FPS, 2), k] for a, b, k in m['W']], 'cost': round(m['cost'], 1), 'segments': segments(lib, m), 'tags': m['tags'] and rle(m['tags'])}
    order = [p for p in base.players if p in out_players]
    A = Anim(base.play, base.fps, base.duration, {p: out_players[p] for p in order}, BallAnim(ball, base.ball.holder_rle, base.ball.flight_rle, base.ball.state_rle, base.ball.spin), 'm2', base.bones)
    return A, rep


def pivot_on(play):
    """PIVOT LOCK opt-in: the play says "pivotLock": true, or GEV2_PIVOT_LOCK=1 (the Learn bridge sets it for its plays)"""
    return bool(play.get('pivotLock')) or os.environ.get('GEV2_PIVOT_LOCK') == '1'


def pivot_windows(q, con, n, settle=0.20, before=0.0, drift=0.25, slow=0.6):
    """[(from, to, foot)] frames in which a holder who stands (no dribble, his authored path moves less than `drift` m and slower than
    `slow` m/s) keeps one foot down: from `settle` s after the hold starts (two steps of a catch on the run are legal) to `before` s
    before it ends (the passer's step lands after the release, behave.pass_body). The pivot foot is the one already down there that stays
    down longest in the captured motion (the other foot may still step: that is legal)."""
    out = []
    hb = np.asarray(q.holdb, bool)[:n] & ~np.asarray(q.dribble, bool)[:n]
    d = np.diff(np.concatenate([[0], hb.astype(int), [0]]))
    for a0, b0 in zip(np.where(d == 1)[0], np.where(d == -1)[0]):
        run = float(q.speed[min(a0, n - 1)]) > slow             # caught on the run: the gather steps come first
        a, b = int(a0 + (round(settle * FPS) if run else 0)), int(b0 - round(before * FPS))
        both = os.environ.get('GEV2_HOLD_FEET') == 'both'
        if both:                                     # the window starts when the AUTHORED path has stopped (a pick-up of the dribble at speed,
            a = max(a, int(a0 + round(0.6 * FPS)) if run else a)    # a catch on the run: two legal gather steps, at most 0.6 s)
            v0 = np.r_[np.linalg.norm(np.diff(q.root0[:n, :2], axis=0), axis=1) * FPS, 0.0]     # q.speed carries the captured life too
            while a < b and float(v0[a]) > slow:
                a += 1
        if b - a < 12:
            continue
        r = q.root0[a:b, :2]                         # the authored place: guard.paths may add life on top
        if np.linalg.norm(r.max(0) - r.min(0)) > drift or float(np.median((v0 if both else q.speed)[a:b])) > slow:
            if os.environ.get('GEV2_PIVOT_DEBUG'):
                print('pivot skip', a0, b0, a, b, np.linalg.norm(r.max(0) - r.min(0)), float(np.median(q.speed[a:b])))
            continue
        down = con[a:b].any(2)                       # (len, 2)
        if os.environ.get('GEV2_PIVOT_DEBUG'):
            print('pivot win', a, b, down[:3].tolist(), down.mean(0))
        keep = []
        for i in range(2):
            k = np.where(~down[:, i])[0]
            keep.append((down[0, i], len(down) if not len(k) else int(k[0])))
        i = 2 if os.environ.get('GEV2_HOLD_FEET') == 'both' else max((0, 1), key=lambda j: keep[j])
        out.append((a, b, i))
    return out


def segments(L, m):
    """[start s, clip, clip frame in, clip frame out] of every contiguous piece of mocap"""
    idx, seg = m['dbg']['idx'], m['dbg']['seg']
    out = []
    for k in np.unique(seg):
        f = np.where(seg == k)[0]
        a, b = int(round(idx[f[0]])), int(round(idx[f[-1]]))
        out.append([round(float(f[0]) / FPS, 2), L.names[L.clip[a]], int(a - L.first[a]), int(b - L.first[a])])
    return out


def _rz(th, v):
    return np.concatenate([rot2(th, v[:, :2]), v[:, 2:3]], 1)


def tagname(L, d, q, f):
    t = L.tag[d]
    sp = L.speed[d]
    if t & DEF:
        v = L.v[d]
        if sp < 0.5:
            return 'defstance'
        a = np.degrees(np.arctan2(v[1], v[0]))   # the heading frame has forward = +x, left = +y
        return 'slide:L' if 45 < a < 150 else 'slide:R' if -150 < a < -45 else 'backpedal' if abs(a) >= 150 else 'defrun'
    if t & BALL:
        return 'dribble' if sp > 0.5 else 'dribble:stand'
    if t & HOLD:
        return 'triple' if sp < 0.6 else 'pivot'
    if sp < 0.25:
        return 'idle'
    a = abs(np.degrees(np.arctan2(L.v[d][1], L.v[d][0])))
    if a > 130:
        return 'backpedal'
    if a > 55:
        return 'sidestep'
    return 'walk' if sp < 1.9 else 'jog' if sp < 3.6 else 'run' if sp < 5.2 else 'sprint'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--play', required=True)
    ap.add_argument('--base', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--report')
    ap.add_argument('--only')
    a = ap.parse_args()
    t0 = time.time()
    lib = Lib()
    play, base = load_play(a.play), Anim.load(a.base)
    A, rep = compile_play(play, base, lib, a.only.split(',') if a.only else None)
    A.save(a.out)
    rep['seconds'] = round(time.time() - t0, 1)
    if a.report:
        json.dump(rep, open(a.report, 'w'), indent=1, default=lambda x: x.item() if hasattr(x, 'item') else str(x))
    print(f"m2 {A.play}: {A.n} frames, {len(A.players)} players, {rep['seconds']} s -> {a.out} ({os.path.getsize(a.out) / 1e6:.1f} MB)")
    for k, r in rep['players'].items():
        print('  ', k, {x: r[x] for x in ('path_err_med', 'path_err_max', 'leg_over_max', 'arm_over_max', 'cost')}, 'jumps', len(r['jumps']), 'v33', r['v33_windows'])


if __name__ == '__main__':
    main()
