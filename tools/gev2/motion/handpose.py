#!/usr/bin/env python3
"""Hands channel (CONTRACTS.md 1b): weights grip / open / flick / fist per hand, 0..1, from the possession states, the play and the movement.

    python3 tools/gev2/motion/handpose.py --play P.json --anim x.anim.json [--out y.anim.json]      (default: writes into the same file)

grip   fingers round the ball: hold, gather and catch 1.0; dribbling hand 0.75 on the ball. Between two touches it lives: flick 0.6 behind the push, loose (grip 0.2),
       open 0.4 to meet the ball, closing on it
open   flat hand: contest 1, defence 0.8, hands ready for a pass, guard arm and guide hand 0.6, both hands after a pass
flick  shooting hand after the release, half a second
fist   screener 0.8, sprint up to 0.7, hands on the ring after a two-hand dunk 0.75
Weights of one hand add up to 1 at most and change over about 0.1 s. A hand without a job is never still: open 0.55 to 0.8, grip 0 to 0.2, slowly.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, '..')), os.path.abspath(os.path.join(HERE, '..', '..'))]
from anim import Anim  # noqa: E402
from life import drift  # noqa: E402
from mx import gauss, smooth01  # noqa: E402
from plan import FPS, bump, contacts, plan_paths  # noqa: E402
from track import sample_track  # noqa: E402

KINDS = ('grip', 'open', 'flick', 'fist')
SMOOTH = 2.6          # frames (sigma): 10 to 90 % of a change in 0.11 s


def expand(r, n):
    out = np.empty(n, object)
    for k, (i, v) in enumerate(r):
        out[i:r[k + 1][0] if k + 1 < len(r) else n] = v
    return out


def hand_weights(A, play):
    """{player: {'grip.L': (n,), ...}}"""
    n = A.n
    owner = expand(A.ball.holder_rle, n)
    state = expand(A.ball.state_rle, n) if A.ball.state_rle else np.array(['controlled'] * n, object)
    touch = expand(((A.extra or {}).get('ball') or {}).get('touch') or [[0, 'LR']], n)
    T = np.minimum(np.arange(n) / FPS, play['duration'])
    tr = {p['id']: sample_track(play['tracks'][p['id']], T) for p in play['players']}
    _, react, _, sets = plan_paths(play, tr, n)
    acts = play.get('actions') or {}
    out = {}
    for pid, p in A.players.items():
        v = np.linalg.norm(np.gradient(gauss(p.hips[:, :2], 6), axis=0), axis=1) * FPS
        J = A.joints(pid)
        W = {s: {k: np.zeros(n) for k in KINDS} for s in 'LR'}

        def put(s, w, **kv):
            """a new intention replaces the older ones by its weight"""
            for k in KINDS:
                W[s][k] = W[s][k] * (1 - w) + kv.get(k, 0.0) * w
        run = smooth01((v - 3.6) / 1.6)
        for s in 'LR':
            put(s, np.ones(n), **({'open': 0.8} if p.team == 'X' else {}))
            put(s, run, fist=0.7)
            for a in acts.get(pid, []):
                if a['type'] == 'catchReady':
                    put(s, bump(n, a['from'] * FPS, a['to'] * FPS, 12, 6), open=0.65, grip=0.2)
            for a, b in sets.get(pid, []):
                put(s, bump(n, a, b - 6, 10, 10), fist=0.8)
        for e in play['ball']:
            k = e['type']
            if k == 'pass' and e['to'] == pid:                      # hands ready before the ball arrives
                f1 = e['t1'] * FPS
                for s in 'LR':
                    put(s, bump(n, f1 - 22, f1 - 3, 10, 6), open=0.7, grip=0.25)
        # ---- on the ball
        mine = owner == pid
        drib = np.array([str(x).startswith('dribble') for x in state]) & mine
        for s, o in (('L', 'R'), ('R', 'L')):
            on = mine & np.array([s in (t or '') for t in touch])
            hand = np.zeros(n)                                      # which hand dribbles: the last one that touched the ball
            last = 0
            for f in range(n):
                if drib[f] and on[f]:
                    last = 1 if not (o in (touch[f] or '')) else last
                elif drib[f] and mine[f] and (touch[f] or '') == o:
                    last = 0
                elif not drib[f]:
                    last = 0
                hand[f] = last
            w = gauss(hand[:, None], 1.5)[:, 0]
            put(s, np.clip(w, 0, 1), grip=0.5, open=0.25)
            put(s, np.clip(gauss((drib & ~(hand > 0)).astype(float)[:, None], 3)[:, 0], 0, 1), open=0.6)
            put(s, (on & drib).astype(float), grip=0.75, open=0.1)
            k = np.where(on & drib)[0]
            for a, b in zip(k[:-1], k[1:]):                         # one push and the next touch of the same hand: it goes after the ball, hangs loose, opens for it, closes on it
                if 6 < b - a <= 45:
                    put(s, bump(n, a + 1, a + 5, 2, 5), flick=0.62, grip=0.08)
                    put(s, bump(n, a + 11, b - 8, 5, 4), grip=0.20, open=0.04)
                    put(s, bump(n, b - 6, b + 1, 4, 5), grip=0.30, open=0.42)
            put(s, (on & ~drib).astype(float), grip=1.0)
        # ---- after the ball has gone, and against a shot
        for e in play['ball']:
            f0 = int(round(e.get('t0', 0) * FPS))
            if e['type'] == 'pass' and e['from'] == pid:
                for s in 'LR':
                    put(s, bump(n, f0 + 1, f0 + 22, 2, 14), open=1.0)
            elif e.get('dunk') and e.get('hands') == 2 and e['player'] == pid:      # two-hand dunk: off the ball onto the ring, then open for the landing
                h = next((x for x in (((A.extra or {}).get('ball') or {}).get('events') or []) if x['k'] == 'hang'), None)
                if h:
                    for s in 'LR':
                        put(s, bump(n, h['t'] * FPS, h['t1'] * FPS - 2, 3, 7), fist=0.75)
                        put(s, bump(n, h['t1'] * FPS + 8, h['t1'] * FPS + 40, 6, 20), open=0.5)
            elif e['type'] in ('shot', 'layup') and e['player'] == pid and f0 < n - 4:
                i = min(n - 1, f0 + 12)
                right = J['wrR'][i, 2] >= J['wrL'][i, 2]
                for s in 'LR':
                    if (s == 'R') == bool(right):
                        put(s, bump(n, f0 + 1, f0 + 32, 2, 16), **({'flick': 1.0} if e['type'] == 'shot' else {'flick': 0.45, 'open': 0.45}))
                    else:
                        put(s, bump(n, f0 + 1, f0 + 26, 2, 16), open=0.6)
        for r in react.get(pid, []):
            k = 1.0 if r['kind'] != 'active' else 0.95
            for s in 'LR':
                put(s, bump(n, r['f0'] - 16, r['f0'] + 24, 12, 20), open=k)
        W = {f'{k}.{s}': np.clip(gauss(W[s][k][:, None], SMOOTH)[:, 0], 0, 1) for s in 'LR' for k in KINDS}
        for s in 'LR':
            t = np.maximum(sum(W[f'{k}.{s}'] for k in KINDS), 1.0)
            for k in KINDS:
                W[f'{k}.{s}'] = W[f'{k}.{s}'] / t
        # no hand keeps one shape: a waiting one closes and opens a little, slowly, each in its own time (a contest and the ball are left alone)
        r = np.random.default_rng(5200 + sorted(A.players).index(pid))
        for s in 'LR':
            u, z = (0.5 + 0.5 * np.clip(drift(r, n, f), -1, 1) for f in (0.40, 0.33))
            o = W[f'open.{s}']
            job = smooth01((o - 0.80) / 0.10)
            job = np.max([job] + [np.concatenate([np.full(d, job[0]), job[:-d]]) for d in range(1, 13)] + [np.concatenate([job[d:], np.full(d, job[-1])]) for d in range(1, 13)], 0)
            W[f'open.{s}'] = o * (1 - 0.32 * u * (1 - np.clip(gauss(job[:, None], 6)[:, 0], 0, 1)))
            W[f'grip.{s}'] = W[f'grip.{s}'] + 0.20 * z * np.clip(1 - sum(W[f'{k}.{s}'] for k in KINDS), 0, 1)
        out[pid] = W
    return out


KEEP_SMOOTH = float(os.environ.get('GEV2_KEEP_SMOOTH', 3.0))   # frames (sigma) over which the ball of a high catch comes forward, 0 = round 1
CHIN_UP = 0.13          # m: centre of the ball over the base of the skull = the ball at the forehead, elbows out


def keep_high(A, play):
    """a big man who catches high near the ring does not bring the ball down between the defenders: from the catch of a lob to his finish the ball stays at the height of his
    forehead, in front of it; both hands go with it. Returns {player: [lowest ball over the base of the skull before, after]} in metres"""
    from gev2.ball.common import arm_ik, chest_frame, hands, refresh_arm_morphs
    n, X, out = A.n, A.ball.pos, {}
    owner = expand(A.ball.holder_rle, n)
    ev = play['ball']
    for i, e in enumerate(ev):
        fin = next((q for q in ev[i + 1:] if q['type'] != 'hold'), None)
        if e['type'] != 'pass' or not e.get('lob') or not fin or fin['type'] not in ('layup', 'shot') or fin['player'] != e['to'] or fin['t0'] - e['t1'] > 1.5:
            continue
        pid, k = e['to'], np.arange(n)
        m = (owner == pid) & (k >= e['t1'] * FPS - 1) & (k <= fin['t0'] * FPS + 1)
        if not m.any():
            continue
        J = A.joints(pid)
        head, fw = gauss(J['head'], 2), chest_frame(A, pid)[0]
        need = np.where(m, np.maximum(0, head[:, 2] + CHIN_UP - X[:, 2]), 0.0)
        if need.max() < 0.02:
            continue
        lift = need
        for _ in range(4):                                      # smooth in time and never less than what is needed
            lift = np.maximum(gauss(lift[:, None], 3.0)[:, 0], need)
        lift = gauss(lift[:, None], 1.5)[:, 0] * smooth01((k - e['t1'] * FPS) / 5) * smooth01((fin['t0'] * FPS - k) / 6)
        room = np.maximum(0, 0.32 - ((X - head) * fw).sum(1)) * smooth01(lift / 0.08)        # not in his face
        if KEEP_SMOOTH > 0:                                     # the step forward is as smooth as the lift (round 1: it came in within 2 frames, the ball jerked 6 -> 9 -> 5 m/s)
            room = gauss(room[:, None], KEEP_SMOOTH)[:, 0] * smooth01((k - e['t1'] * FPS + 1) / 4)       # never before the catch
        move = lift[:, None] * np.array([0, 0, 1.0]) + room[:, None] * fw
        on = np.abs(move).max(1) > 1e-4
        for s in 'LR':
            h = hands(A, pid)[s]
            arm_ik(A, pid, s, h.palm + move, h.n, on.astype(float), cw=np.zeros(n))
        low = float((X[:, 2] - head[:, 2])[m].min())
        A.ball.pos = X = X + move
        refresh_arm_morphs(A, pid)
        out[pid] = [round(low, 2), round(float((X[:, 2] - head[:, 2])[m].min()), 2)]
    return out


def palms_back(A):
    """the stages between the ball and this one (life in the trunk, bodies that make room) move an arm a few centimetres: palms that hold or touch the ball go back onto
    its surface. The hand keeps its angle, the correction fades out while the ball is away. Returns the largest move in metres"""
    from gev2.ball.common import HOLD, arm_ik, fill, hands, norm, refresh_arm_morphs, smooth_run
    n, X, worst = A.n, A.ball.pos, 0.0
    owner = expand(A.ball.holder_rle, n)
    touch = expand(((A.extra or {}).get('ball') or {}).get('touch') or [[0, '']], n)
    for pid in A.players:
        mine, moved = owner == pid, False
        if not mine.any():
            continue
        for s in 'LR':
            h = hands(A, pid)[s]
            v = h.palm - X
            L = np.linalg.norm(v, axis=1)
            on = mine & np.array([s in (t or '') for t in touch]) & (L < HOLD + 0.09)
            if not on.any():
                continue
            d = np.where(on[:, None], v / np.maximum(L, 1e-9)[:, None] * (HOLD - L)[:, None], 0.0)
            if np.abs(d).max() < 0.002:
                continue
            i = np.where(on)[0]
            for q in np.split(i, np.where(np.diff(i) > 1)[0] + 1):              # the way back is as smooth as the ball: no step inside a touch
                if len(q) > 6:
                    k = smooth_run(d[q], 1.5)
                    u = norm(h.palm[q] + k - X[q])
                    d[q] = X[q] + u * HOLD - h.palm[q]
            worst = max(worst, float(np.linalg.norm(d, axis=1).max()))
            d = fill(d, on, A.fps)
            arm_ik(A, pid, s, h.palm + d, h.n, (np.linalg.norm(d, axis=1) > 1e-5).astype(float), cw=np.zeros(n))
            moved = True
        if moved:
            refresh_arm_morphs(A, pid)
    return worst


GO_WITH = 0.6          # share of the speed of the arriving ball that the palms have at the meeting (they give; V2.1: none)
GIVE = 10              # frames before a catch in which the palms take the speed the ball will have in them (V2.1: 0, the hand met the ball with 4 to 6 m/s between them)
RIDE = int(os.environ.get('GEV2_RIDE', 6))
# a palm that the ball would reach before the catch whatever curve it takes: in the last RIDE (x1, 1.5, 2, 3) frames it goes to its place on the ball, straight or
# round the ball in the frame of the ball, the way with the smallest change of speed, never inside it (GEV2_RIDE=0 = round 1 / V2.1: it stayed and the ball went through it)


def catch_give(A, frames=GIVE):
    """a ball that is caught does not appear in the hands: over the last `frames` frames before the catch each palm that will touch it goes on a curve that
    ends where it meets the ball, moving with GO_WITH of the ball's speed (the hands give with it); a hand that the ball would reach
    earlier on that curve keeps its way.
    The palm never enters the ball on the way.
    Returns {'pid@frame': largest move in cm}"""
    from gev2.ball.common import HOLD, arm_ik, hands, hermite, refresh_arm_morphs
    n, X, f, out = A.n, A.ball.pos, A.fps, {}
    if frames <= 1:
        return out
    st, owner = expand(A.ball.state_rle, n), expand(A.ball.holder_rle, n)
    touch = expand(((A.extra or {}).get('ball') or {}).get('touch') or [[0, '']], n)
    for c in range(frames + 2, n - 2):
        if st[c] != 'reception' or st[c - 1] == 'reception' or owner[c] is None:
            continue
        pid, moved = owner[c], False
        for s in 'LR':
            if s not in (touch[c] or ''):
                continue
            h = hands(A, pid)[s]
            for go, fr in ((GO_WITH, frames), (0.8, frames), (1.0, frames), (1.0, int(1.6 * frames))):     # a palm that faces the coming ball goes back with it faster and longer
                k0 = c - fr
                q = np.arange(k0, c + 1)
                v0, v1 = h.palm[k0] - h.palm[k0 - 1], (X[c] - X[c - 1]) * go
                path = hermite(h.palm[k0], v0, h.palm[c], v1, float(fr), (q - k0).astype(float))      # the palm arrives going with the ball
                L = np.linalg.norm(path - X[q], axis=1)
                if not (L[:-1] < HOLD - 0.002).any():
                    break
            else:                                                     # the ball would reach this palm before the catch whatever it does
                if RIDE <= 1:                                         # V2.1 / round 1: the hand stays as it was (the ball goes through it)
                    out[f'{pid}.{s}@{c}'] = 'kept'
                    continue
                best = None                                           # the palm takes its place on the ball early and goes back with it (gives): in the frame of the
                for fr in (RIDE, int(1.5 * RIDE), 2 * RIDE, 3 * RIDE):  # ball, from where it is with its speed against the ball to its place, still against it; of a few
                    k0 = c - fr                                       # lengths the one whose palm changes its speed least from one frame to the next
                    if k0 < 2:
                        continue
                    qq = np.arange(k0, c + 1)
                    r0, r1 = h.palm[k0] - X[k0], h.palm[c] - X[c]
                    u0 = (h.palm[k0] - h.palm[k0 - 1]) - (X[k0] - X[k0 - 1])
                    tau = (qq - k0).astype(float)
                    rel = hermite(r0, u0, r1, np.zeros(3), float(fr), tau)
                    a0, a1 = np.linalg.norm(r0), np.linalg.norm(r1)       # or round the ball: the direction turns, the distance closes
                    om = np.arccos(np.clip(r0 @ r1 / max(a0 * a1, 1e-9), -1, 1))
                    uu = smooth01(tau / fr)[:, None]
                    dirs = (np.sin((1 - uu) * om) * r0 / a0 + np.sin(uu * om) * r1 / a1) / max(np.sin(om), 1e-6) if om > 1e-3 else np.broadcast_to(r1 / a1, (len(qq), 3))
                    rad = hermite(np.array([a0, 0, 0]), np.array([u0 @ r0 / a0, 0, 0]), np.array([a1, 0, 0]), np.zeros(3), float(fr), tau)[:, :1]
                    for rr in (rel, dirs * rad):
                        pp = X[qq] + rr
                        dd = pp - X[qq]
                        LL = np.linalg.norm(dd, axis=1)
                        pp = np.where((LL < HOLD)[:, None], X[qq] + dd / np.maximum(LL, 1e-9)[:, None] * HOLD, pp)
                        jerk = float(np.linalg.norm(np.diff(np.concatenate([h.palm[k0 - 2:k0], pp, h.palm[c + 1:c + 3]]), 2, axis=0), axis=1).max()) * f
                        if best is None or jerk < best[0]:
                            best = (jerk, qq, pp)
                if best is None:
                    out[f'{pid}.{s}@{c}'] = 'kept'
                    continue
                _, q, path = best
            d = path - X[q]
            L = np.linalg.norm(d, axis=1)
            path = np.where((L < HOLD)[:, None], X[q] + d / np.maximum(L, 1e-9)[:, None] * HOLD, path)       # never into the ball
            tgt = np.full((n, 3), np.nan)
            tgt[q] = path
            w = np.zeros(n)
            w[q] = 1.0
            arm_ik(A, pid, s, tgt, h.n, w, cw=np.zeros(n))
            out[f'{pid}.{s}@{c}'] = round(100 * float(np.linalg.norm(path - h.palm[q], axis=1).max()), 1)
            moved = True
        if moved:
            refresh_arm_morphs(A, pid)
    return out


ROLL_MAX = 10.0        # rad/s, the fastest turn the hands give a held ball (570 deg/s)
ROLL = 0.0             # share of the slide of the palms on a held ball that the ball takes up by turning with the hands; option (--roll 1): the slide goes down, but the ball
                       # visibly turns in the hands during a gather (up to ROLL_MAX); default off as in V2.1


def roll_with_hands(A, share=ROLL):
    """a held ball turns with the hands that hold it: in every frame of a hold (states controlled, reception) the ball gets the turn that takes up, in the least-squares
    sense, the tangential slide of the touching palms over its surface (ball speed + turn x contact = palm speed). The world spin of every other frame is kept;
    after a hold the orientation goes on from where the hands left it. Returns {'held_frames': n, 'slide_p95_before', 'slide_p95_after'} in m/s"""
    from gev2.ball.common import R, from_rotvec, hands, norm, qconj, qmul, rotvec
    n, X, f = A.n, A.ball.pos, A.fps
    if share <= 0:
        return {}
    st, owner = expand(A.ball.state_rle, n), expand(A.ball.holder_rle, n)
    touch = expand(((A.extra or {}).get('ball') or {}).get('touch') or [[0, '']], n)
    q_old = np.array(A.ball.spin, float)
    om_old = np.zeros((n, 3))
    om_old[1:] = rotvec(qmul(q_old[1:], qconj(q_old[:-1])))
    H = {}
    q_new = q_old.copy()
    before, after, held = [], [], 0
    for k in range(1, n):
        o = owner[k]
        on = [h for h in 'LR' if o is not None and st[k] in ('controlled', 'reception') and owner[k - 1] == o and h in (touch[k] or '') and h in (touch[k - 1] or '')]
        if not on:
            q_new[k] = qmul(from_rotvec(om_old[k][None])[0], q_new[k - 1])      # same world turn as before
            continue
        if o not in H:
            H[o] = hands(A, o)
        M, b, rows = 1e-4 * np.eye(3), np.zeros(3), []
        for h in on:
            P = H[o][h].palm
            c = norm(P[k] - X[k]) * R
            w = (P[k] - P[k - 1]) - (X[k] - X[k - 1])                   # what the surface under the palm must do in this frame (per frame)
            C = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]])       # C v = c x v; turn x c = -C turn
            M += C.T @ C
            b += -C.T @ w
            rows.append((c, w))
        tw = np.linalg.solve(M, b) * share
        tw = tw * min(1.0, ROLL_MAX / f / max(float(np.linalg.norm(tw)), 1e-12))     # a ball does not whirl in the hands: what is left slides
        for c, w in rows:
            before.append(np.linalg.norm(w - np.cross(om_old[k], c)) * f)
            after.append(np.linalg.norm(w - np.cross(tw, c)) * f)
        q_new[k] = qmul(from_rotvec(tw[None])[0], q_new[k - 1])
        held += 1
    if not held:
        return {}
    A.ball.spin = q_new / np.linalg.norm(q_new, axis=1, keepdims=True)
    return {'held_frames': held, 'slide_p95_before': round(float(np.percentile(before, 95)), 2), 'slide_p95_after': round(float(np.percentile(after, 95)), 2)}

FINGERS_OUT = float(os.environ.get('GEV2_FINGERS_OUT', 0.6))   # rad, the same for the fingers (0 = round 1)
THUMB_OUT = float(os.environ.get('GEV2_THUMB_OUT', 1.0))   # rad, the most a thumb opens to stay out of the ball (0 = round 1: the thumb that leads the hand to a rising
                                                            # dribble or a catch went 3 to 5 cm into the ball for a few frames)


def thumbs_out(A, most=THUMB_OUT, fingers=FINGERS_OUT):
    """a thumb tip (and, with `fingers` > 0, a finger tip or middle joint) inside the ball of its own player (held, dribbled, about to be touched) opens about
    its own bending axis just enough to lie on the surface: the smallest angle per frame, kept while needed and eased in and out over a few frames.
    Returns {'pid.side.digit': [deepest before, after] cm}"""
    from gev2.ball.common import R, from_rotvec
    from anim import Rig
    from engine import IX, fk
    from mx import qconj, qmul, qrot
    out = {}
    n, X = A.n, A.ball.pos
    owner = expand(A.ball.holder_rle, n)
    digits = [d for d in (('thumb', ('thumb',), (('thumb', 'TT'),), 'thumbAxis', most), ('fingers', ('fingers1', 'fingers2'), (('fingers1', 'M'), ('fingers2', 'T')), 'axis', fingers)) if d[4] > 0]
    for pid in sorted({o for o in owner if o}):
        p = A.players[pid]
        rig = Rig.get(p.rig)
        mine = owner == pid
        for s in 'LR':
            fg = rig.fingers[s]
            for name, bones, pts, axis, lim in digits:
                qc = qmul(p.q, np.broadcast_to(qconj(rig.R), p.q.shape))
                P = fk(rig, qc, p.hips, p.sc)
                j0 = IX[f'{bones[0]}.{s}']
                pivot = P[:, j0]
                arms = [qrot(qc[:, IX[f'{b}.{s}']], np.broadcast_to((np.array(fg[k]) - rig.head[IX[f'{b}.{s}']]) * p.sc, (n, 3))) + P[:, IX[f'{b}.{s}']] - pivot for b, k in pts]
                ax = qrot(qc[:, IX[f'hand.{s}']], np.broadcast_to(np.asarray(fg[axis], float), (n, 3)))
                depth = lambda th: np.min([np.linalg.norm(pivot + qrot(from_rotvec(-ax * th), v) - X, axis=1) for v in arms], 0) - R - 0.004  # noqa: E731
                d0 = depth(0.0)
                need = mine & (d0 < 0) & (np.linalg.norm(pivot - X, axis=1) < 0.3)
                if not need.any():
                    continue
                ang, left = np.zeros(n), need.copy()
                for th in np.linspace(0, lim, 21)[1:]:
                    ok = left & (depth(th) >= 0)
                    ang[ok] = th
                    left &= ~ok
                ang[left] = lim
                a = ang
                for _ in range(3):                                  # smooth in time, never less than needed
                    a = np.maximum(gauss(a[:, None], 1.5)[:, 0], ang)
                a = gauss(a[:, None], 1.0)[:, 0]
                a[a < 1e-3] = 0
                dq = from_rotvec(-ax * a[:, None])
                q = np.array(p.q)
                m = a > 0
                for b in bones:
                    j = IX[f'{b}.{s}']
                    q[m, j] = qmul(qmul(dq, qc[:, j])[m], rig.R[j][None])
                p.q = q
                after = np.min([np.linalg.norm(pivot + qrot(dq, v) - X, axis=1) for v in arms], 0) - R
                out[f'{pid}.{s}.{name}'] = [round(100 * float((d0 + 0.004)[mine].min()), 1), round(100 * float(after[mine].min()), 1)]
    return out

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--play', required=True)
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out')
    ap.add_argument('--roll', type=float, default=ROLL, help='share of the slide of the palms that a held ball takes up by turning with the hands (default %(default)s)')
    a = ap.parse_args()
    A = Anim.load(a.anim)
    with open(a.play) as f:
        play = json.load(f)
    high = keep_high(A, play)
    back = palms_back(A)
    give = catch_give(A)
    roll = roll_with_hands(A, a.roll)
    thumbs = thumbs_out(A)
    for pid, w in hand_weights(A, play).items():
        A.players[pid].hands = w
    A.save(a.out or a.anim)
    print('hands', A.play, '%d players' % len(A.players), 'palms back on the ball %.1f cm' % (100 * back), 'catch give %s' % give, 'roll %s' % roll, 'thumbs %s' % thumbs, *(['ball kept high', high] if high else []), '->', a.out or a.anim)


if __name__ == '__main__':
    main()
