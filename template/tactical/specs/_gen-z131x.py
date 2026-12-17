#!/usr/bin/env python3
"""E2A BASKETBALL - THE 1-3-1 ZONE EXPLAINED (owner brief 2026-12-08 23:17Z). Canonical play generator (z131x).

Reconstruction of the CHOREOGRAPHY of the owner's reference (third-party 3D explainer, 72.1 s, 576x1024, analysed only,
never reused: no frame, graphic, text, voice or branding). Read on key frames (1 fps contact sheets + stills at 27, 30, 33,
36.5, 44, 50, 52-58 s); full registry in tactical/episodes/z131x/docs/REFERENCE_ANALYSIS.md.

Diagram coordinates (as the reference is seen: basket at the TOP): x lateral, NEGATIVE = picture LEFT, y = m from the
baseline, rim (0, 1.575), FIBA court. The engine (orbit yaw 0) draws +x on the LEFT, so x is flipped ONCE at the end.

Identities (validated on the reference stills; the reference jersey numbers are NOT reused on our models):
  O1 top ball handler   O2 right wing (receives, sideline trap)   O3 right corner (corner trap; ref blue #3 = baseline
  finisher)   O4 left corner (opposite-corner three)   O5 left wing (ref blue #5 = Flash Middle cutter)
  X1 CHASER   X2 LEFT WING   X3 MIDDLE   X4 RIGHT WING   X5 TAIL   (roles constant through the whole reel)

Plays:
  z131x-form    the 1-3-1 with life (small on-ball shuffles, weight shifts), ball at the top (hook + role-by-role)
  z131x-traps   O1 -> O2: CHASER + RIGHT WING sideline trap; O2 -> O3: TAIL + RIGHT WING corner trap, the other three
                deny the escape passes. Exposes ZONE_131_SIDELINE_TRAP_STATE (marks.trapState).
  z131x-corner  from ZONE_131_SIDELINE_TRAP_STATE: O5 flashes middle, O2 hits him early; the TAIL stays home (O3 behind
                him) -> kick to O4, opposite corner three (tail closes out late).
  z131x-tail    identical to z131x-corner up to marks.decide (FLASH_MIDDLE_CATCH_STATE); the TAIL flies to the corner
                (O5's look) -> O3 baseline cut behind him, bounce pass, layup (no dunk: no validated dunk animation).

  python3 tactical/specs/_gen-z131x.py [--timing T.json]
"""
import argparse, copy, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
PLAYS = os.path.join(HERE, '..', 'plays')
OUTD = os.path.join(HERE, '..', 'episodes', 'z131x')
G, HJ = 9.81, 0.42
AIR_UP = math.sqrt(2 * HJ / G)
r3 = lambda x: round(x, 3)
RIM = (0.0, 1.575)
OFF = ['O1', 'O2', 'O3', 'O4', 'O5']
DEF = ['X1', 'X2', 'X3', 'X4', 'X5']
IDS = OFF + DEF
ROLE = {'X1': 'CHASER', 'X2': 'LEFT WING', 'X3': 'MIDDLE', 'X4': 'RIGHT WING', 'X5': 'TAIL'}


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def run(pts, t0, v=4.5, acc=6.0, dec=7.0, step=0.1, v0=0.0, v1=0.0):
    """time a polyline by arc length with a trapezoid speed profile (accelerate, cruise, brake)"""
    seg = [dist(a, b) for a, b in zip(pts, pts[1:])]
    L = sum(seg)
    da = max(0.0, (v * v - v0 * v0) / (2 * acc)); dd = max(0.0, (v * v - v1 * v1) / (2 * dec))
    if da + dd > L:
        v = math.sqrt(max(0.01, (2 * acc * dec * L + dec * v0 * v0 + acc * v1 * v1) / (acc + dec)))
        da = (v * v - v0 * v0) / (2 * acc); dd = (v * v - v1 * v1) / (2 * dec)
    ta, td = (v - v0) / acc, (v - v1) / dec
    tc = max(0.0, (L - da - dd) / v)
    T = ta + tc + td

    def s_at(t):
        if t <= ta:
            return v0 * t + 0.5 * acc * t * t
        if t <= ta + tc:
            return da + v * (t - ta)
        x = t - ta - tc
        return da + v * tc + v * x - 0.5 * dec * x * x

    def p_at(s):
        for (a, b), l in zip(zip(pts, pts[1:]), seg):
            if s <= l + 1e-9:
                f = s / max(l, 1e-9)
                return (a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]))
            s -= l
        return pts[-1]
    n = max(2, int(math.ceil(T / step)))
    return [[r3(t0 + T * i / n), *[r3(c) for c in p_at(min(L, s_at(T * i / n)))]] for i in range(n + 1)], r3(t0 + T)


def smooth(pts, k=2):
    for _ in range(k):
        out = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            out += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        out.append(pts[-1]); pts = out
    return pts


def at(w, t):
    if t <= w[0][0]:
        return tuple(w[0][1:3])
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return (a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2]))
    return tuple(w[-1][1:3])


def last(w):
    return tuple(w[-1][1:3])


def go(tr, k, pts, t0, **kw):
    """append a move that starts at play time t0 from the player's last position (holds until t0)"""
    p0 = last(tr[k])
    if t0 > tr[k][-1][0] + 1e-6:
        tr[k].append([r3(t0), *p0])
    seg, t1 = run([p0] + list(pts), t0, **kw)
    tr[k] += seg[1:]
    return t1


def finish(tr, DUR):
    for k in IDS:
        w = sorted([x for x in tr[k] if x[0] <= DUR + 1e-6], key=lambda x: x[0])
        ded = [w[0]]
        for x in w[1:]:
            if x[0] - ded[-1][0] > 1e-3:
                ded.append(x)
            else:
                ded[-1] = x
        if ded[-1][0] < DUR:
            ded.append([r3(DUR), ded[-1][1], ded[-1][2]])
        tr[k] = [list(x) for x in ded]


# ------------------------------------------------------------------ reference spots (diagram coords, see header)
S0 = {'O1': (0.0, 9.3), 'O2': (5.45, 6.9), 'O3': (6.8, 1.25), 'O4': (-6.8, 1.25), 'O5': (-5.45, 6.9),
      'X1': (0.0, 7.75),          # CHASER: top of the zone, just inside the arc (ref: above the FT circle)
      'X2': (-3.85, 5.55),        # LEFT WING: FT-line extended, left
      'X3': (0.0, 5.25),          # MIDDLE: on the FT line ("anchored at the free-throw line")
      'X4': (3.85, 5.55),         # RIGHT WING
      'X5': (0.0, 2.1)}           # TAIL: in front of the rim, "alone on the baseline"
# sideline trap (ref 27.5-31.5 s): CHASER takes the top/middle side, RIGHT WING the baseline side; O2 pinned to the sideline
O2_CATCH = (5.6, 7.05)
TRAP1 = {'X1': (4.75, 7.7), 'X4': (5.75, 6.12),
         'X3': (2.35, 5.05),      # MIDDLE: ball-side high post (takes away the pass inside / to the elbow)
         'X2': (-1.35, 3.45),     # LEFT WING drops to the weak-side lane (protects the rim, gives up the far wing)
         'X5': (2.75, 1.95)}      # TAIL: ball-side block, ready for the corner
# corner trap (ref 32-37.5 s): TAIL + RIGHT WING trap O3; the other three deny the escape passes
TRAP2 = {'X5': (5.85, 0.75), 'X4': (6.35, 2.25),
         'X1': (5.05, 4.55),      # CHASER: drops into the pass back to the wing
         'X3': (2.85, 5.15),      # MIDDLE: in the corner -> top / high-post diagonal
         'X2': (0.55, 2.05)}      # LEFT WING: rim + baseline skip side
O1_T2 = (-0.4, 9.15)
FLASH = (-0.45, 6.0)              # O5's catch spot: middle of the zone, just above the FT line (ref ~52 s)
DEFAULT = {'form': 22.0, 'base': 1.2, 'hold1': 2.2, 'hold2': 2.6, 'flashGo': 0.55, 'decideHold': 0.35}


def form_play(T):
    """the 1-3-1 with life: O1 probes with small dribbles, the CHASER mirrors, the others breathe (no new action)"""
    tr = {k: [[0.0, *S0[k]]] for k in IDS}
    DUR = T['form']
    t, side = 1.0, 1
    while t + 1.6 < DUR - 0.6:
        tgt = (0.55 * side, 9.25)
        go(tr, 'O1', [tgt], t, v=1.4, acc=2.5, dec=2.5)
        go(tr, 'X1', [(0.42 * side, 7.7)], r3(t + 0.18), v=1.3, acc=3.0, dec=3.0)
        go(tr, 'X3', [(0.12 * side, 5.22)], r3(t + 0.3), v=0.6, acc=2.0, dec=2.0)
        go(tr, 'X2', [(-3.85 + 0.15 * side, 5.55)], r3(t + 0.35), v=0.6, acc=2.0, dec=2.0)
        go(tr, 'X4', [(3.85 + 0.15 * side, 5.55)], r3(t + 0.35), v=0.6, acc=2.0, dec=2.0)
        go(tr, 'X5', [(0.1 * side, 2.12)], r3(t + 0.4), v=0.5, acc=2.0, dec=2.0)
        t += 3.1; side = -side
    for k, p in (('O1', S0['O1']), ('X1', S0['X1']), ('X3', S0['X3']), ('X2', S0['X2']), ('X4', S0['X4']), ('X5', S0['X5'])):
        go(tr, k, [p], max(tr[k][-1][0] + 0.05, DUR - 1.4), v=1.2, acc=2.5, dec=2.5)
    finish(tr, DUR)
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': DUR, 'dribble': True}]
    act = {k: [{'type': 'face', 'from': 0.0, 'to': DUR, 'face': 'ball'}] for k in OFF}
    for k in DEF:
        act[k] = [{'type': 'stance', 'from': 0.0, 'to': DUR, 'face': 'ball'}]
    return tr, ball, act, {'start': 0.0, 'end': DUR}


def traps_play(T):
    tr = {k: [[0.0, *S0[k]]] for k in IDS}
    M = {}
    M['pass1'] = T['base']
    M['catch1'] = r3(M['pass1'] + 0.72)
    # O2 meets the pass with a short step up the wing (catch facing the ball)
    go(tr, 'O2', [O2_CATCH], r3(M['pass1'] - 0.25), v=2.2, acc=5.0, dec=5.0)
    # defence on the release (the chaser leaves on the flight: the trap must arrive as the ball does)
    M['x1go'] = r3(M['pass1'] + 0.08)
    M['x1set'] = go(tr, 'X1', smooth([(1.6, 7.95), (3.4, 7.95), TRAP1['X1']], 1), M['x1go'], v=5.6, acc=7.0, dec=7.5)
    M['x4set'] = go(tr, 'X4', smooth([(4.6, 5.65), TRAP1['X4']], 1), r3(M['pass1'] + 0.14), v=3.6, acc=6.0, dec=7.0)
    go(tr, 'X3', [TRAP1['X3']], r3(M['pass1'] + 0.22), v=2.6, acc=4.5, dec=4.5)
    go(tr, 'X2', smooth([(-2.9, 4.8), TRAP1['X2']], 1), r3(M['pass1'] + 0.28), v=3.6, acc=5.0, dec=5.0)
    go(tr, 'X5', [TRAP1['X5']], r3(M['pass1'] + 0.3), v=3.2, acc=5.0, dec=5.0)
    go(tr, 'O1', [O1_T2], r3(M['catch1'] + 0.3), v=1.2, acc=2.5, dec=2.5)
    go(tr, 'O5', [(-5.5, 7.0)], r3(M['catch1'] + 0.2), v=0.8, acc=2.0, dec=2.0)
    M['trap1'] = r3(max(M['x1set'], M['x4set']))
    M['pass2'] = r3(M['trap1'] + T['hold1'])
    M['trapState'] = r3(M['pass2'] - 0.1)                 # ZONE_131_SIDELINE_TRAP_STATE
    M['catch2'] = r3(M['pass2'] + 0.85)
    # corner trap: TAIL sprints (hips open, run - not a slide) and brakes; RIGHT WING follows the ball down the sideline
    M['x5go'] = r3(M['pass2'] + 0.06)
    M['x5set'] = go(tr, 'X5', smooth([(3.9, 1.55), (5.1, 0.95), TRAP2['X5']], 1), M['x5go'], v=5.8, acc=7.5, dec=7.5)
    M['x4set2'] = go(tr, 'X4', smooth([(6.0, 4.6), (6.25, 3.2), TRAP2['X4']], 1), r3(M['pass2'] + 0.12), v=5.2, acc=7.0, dec=7.0)
    M['x1rel'] = r3(M['pass2'] + 0.22)
    go(tr, 'X1', smooth([(4.95, 6.6), TRAP2['X1']], 1), M['x1rel'], v=4.0, acc=6.0, dec=6.0)
    go(tr, 'X3', [TRAP2['X3']], r3(M['pass2'] + 0.3), v=1.6, acc=4.0, dec=4.0)
    go(tr, 'X2', smooth([(-0.4, 2.6), TRAP2['X2']], 1), r3(M['pass2'] + 0.3), v=3.4, acc=5.0, dec=5.0)
    go(tr, 'O2', [(5.95, 6.55)], r3(M['catch2'] + 0.25), v=1.4, acc=3.0, dec=3.0)
    M['trap2'] = r3(max(M['x5set'], M['x4set2']))
    M['lanes'] = r3(M['trap2'] + 0.15)
    DUR = r3(M['trap2'] + T['hold2'])
    finish(tr, DUR)
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': M['pass1'], 'dribble': True},
            {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': M['pass1'], 't1': M['catch1'], 'style': 'chest', 'eyes': 0.4, 'ballistic': True},
            {'type': 'hold', 'player': 'O2', 'from': M['catch1'], 'to': M['pass2']},
            {'type': 'pass', 'from': 'O2', 'to': 'O3', 't0': M['pass2'], 't1': M['catch2'], 'style': 'overhead', 'arc': 3.3, 'eyes': 0.3},
            {'type': 'hold', 'player': 'O3', 'from': M['catch2'], 'to': DUR}]
    act = {
        'O1': [{'type': 'face', 'from': 0.0, 'to': DUR, 'face': 'ball'}],
        'O2': [{'type': 'catchReady', 'from': r3(M['catch1'] - 0.45), 'to': r3(M['catch1'] + 0.02), 'face': 'O1'},
               {'type': 'face', 'from': r3(M['catch1'] + 0.05), 'to': r3(M['pass2'] - 0.3), 'face': 'X1'},
               {'type': 'face', 'from': r3(M['pass2'] - 0.25), 'to': DUR, 'face': 'ball'}],
        'O3': [{'type': 'face', 'from': 0.0, 'to': r3(M['catch2'] - 0.45), 'face': 'ball'},
               {'type': 'catchReady', 'from': r3(M['catch2'] - 0.45), 'to': r3(M['catch2'] + 0.02), 'face': 'O2'},
               {'type': 'face', 'from': r3(M['catch2'] + 0.05), 'to': DUR, 'face': 'X5'}],
        'O4': [{'type': 'face', 'from': 0.0, 'to': DUR, 'face': 'ball'}],
        'O5': [{'type': 'face', 'from': 0.0, 'to': DUR, 'face': 'ball'}],
        'X1': [{'type': 'stance', 'from': 0.0, 'to': r3(M['x1set'] - 0.25), 'face': 'ball'},
               {'type': 'trap', 'from': r3(M['x1set'] - 0.2), 'to': r3(M['x1rel'] - 0.05), 'face': 'O2'},
               {'type': 'stance', 'from': M['x1rel'], 'to': DUR, 'face': 'ball'}],
        'X4': [{'type': 'stance', 'from': 0.0, 'to': r3(M['x4set'] - 0.2), 'face': 'ball'},
               {'type': 'trap', 'from': r3(M['x4set'] - 0.15), 'to': r3(M['pass2'] + 0.1), 'face': 'O2'},
               {'type': 'stance', 'from': r3(M['pass2'] + 0.15), 'to': r3(M['x4set2'] - 0.2), 'face': 'ball'},
               {'type': 'trap', 'from': r3(M['x4set2'] - 0.15), 'to': DUR, 'face': 'O3'}],
        'X5': [{'type': 'stance', 'from': 0.0, 'to': r3(M['x5set'] - 0.25), 'face': 'ball'},
               {'type': 'trap', 'from': r3(M['x5set'] - 0.2), 'to': DUR, 'face': 'O3'}],
        'X3': [{'type': 'stance', 'from': 0.0, 'to': DUR, 'face': 'ball'}],
        'X2': [{'type': 'stance', 'from': 0.0, 'to': r3(M['pass2'] + 0.3), 'face': 'ball'},
               {'type': 'help', 'from': r3(M['pass2'] + 0.35), 'to': DUR, 'face': 'ball'}],
    }
    M.update({'start': 0.0, 'end': DUR})
    return tr, ball, act, M


def trap_state(tr_traps, M):
    t = M['trapState']
    return {k: [r3(c) for c in at(tr_traps[k], t)] for k in IDS}, t


def branch(kind, S, T):
    """kind 'corner' | 'tail'; S = ZONE_131_SIDELINE_TRAP_STATE positions (diagram coords)"""
    tr = {k: [[0.0, *S[k]]] for k in IDS}
    M = {}
    M['flashGo'] = T['flashGo']
    O5P = smooth([tuple(S['O5']), (-4.2, 6.75), (-2.4, 6.35), FLASH], 2)
    M['o5in'] = go(tr, 'O5', O5P[1:], M['flashGo'], v=4.8, acc=6.5, dec=6.5)
    M['pass'] = r3(M['o5in'] - 0.62)                    # early: the ball leaves before the cutter arrives ("hit him early")
    M['catch'] = r3(M['pass'] + 0.8)
    # MIDDLE reacts to the cut (late: he was taking away the ball-side high post)
    go(tr, 'X3', smooth([(1.6, 5.35), (1.05, 5.42)], 1), r3(M['flashGo'] + 0.45), v=3.2, acc=6.0, dec=6.0)
    # the trap releases on the pass and recovers to the middle
    go(tr, 'X1', smooth([(4.1, 7.6), (2.7, 7.25)], 1), r3(M['pass'] + 0.18), v=4.2, acc=6.0, dec=6.0)
    go(tr, 'X4', smooth([(5.2, 5.6), (4.25, 4.6)], 1), r3(M['pass'] + 0.22), v=3.8, acc=6.0, dec=6.0)
    # LEFT WING steps up from the lane to stop the catch from turning into a drive
    go(tr, 'X2', smooth([(-1.25, 4.0), (-1.05, 4.75)], 1), r3(M['pass'] + 0.15), v=3.0, acc=6.0, dec=6.5)
    # TAIL slides to the middle of the lane (ball moved to the middle)
    go(tr, 'X5', [(1.25, 2.1)], r3(M['pass'] + 0.2), v=3.0, acc=5.0, dec=5.0)
    M['decide'] = r3(M['catch'] + T['decideHold'])     # FLASH_MIDDLE_CATCH_STATE (common to both reads)
    D = M['decide']
    ball = [{'type': 'hold', 'player': 'O2', 'from': 0.0, 'to': M['pass']},
            {'type': 'pass', 'from': 'O2', 'to': 'O5', 't0': M['pass'], 't1': M['catch'], 'style': 'overhead', 'arc': 3.2, 'eyes': 0.35, 'lead': True},
            {'type': 'hold', 'player': 'O5', 'from': M['catch'], 'to': None}]
    act = {'O1': [{'type': 'face', 'from': 0.0, 'to': 40.0, 'face': 'ball'}],
           'O2': [{'type': 'face', 'from': 0.0, 'to': r3(M['pass'] - 0.35), 'face': 'X1'},
                  {'type': 'face', 'from': r3(M['pass'] - 0.3), 'to': 40.0, 'face': 'ball'}],
           'O5': [{'type': 'catchReady', 'from': r3(M['catch'] - 0.5), 'to': r3(M['catch'] + 0.02), 'face': 'O2'},
                  {'type': 'face', 'from': r3(M['catch'] + 0.05), 'to': r3(D + 0.05), 'face': 'rim'}],
           'X1': [{'type': 'trap', 'from': 0.0, 'to': r3(M['pass'] + 0.12), 'face': 'O2'}, {'type': 'stance', 'from': r3(M['pass'] + 0.18), 'to': 40.0, 'face': 'ball'}],
           'X4': [{'type': 'trap', 'from': 0.0, 'to': r3(M['pass'] + 0.15), 'face': 'O2'}, {'type': 'stance', 'from': r3(M['pass'] + 0.2), 'to': 40.0, 'face': 'ball'}],
           'X3': [{'type': 'stance', 'from': 0.0, 'to': 40.0, 'face': 'ball'}],
           'X2': [{'type': 'help', 'from': 0.0, 'to': r3(M['pass'] + 0.1), 'face': 'ball'}, {'type': 'stance', 'from': r3(M['pass'] + 0.15), 'to': 40.0, 'face': 'O5'}],
           'X5': [{'type': 'stance', 'from': 0.0, 'to': 40.0, 'face': 'ball'}],
           'O3': [{'type': 'face', 'from': 0.0, 'to': 40.0, 'face': 'ball'}],
           'O4': [{'type': 'face', 'from': 0.0, 'to': 40.0, 'face': 'ball'}]}
    common = (copy.deepcopy(tr), dict(M))
    if kind == 'corner':
        # READ 1: the TAIL stays home (O3 is behind him) -> nobody can reach the far corner in time: kick, three
        M['pass2'] = r3(D + 0.2)
        M['catch2'] = r3(M['pass2'] + 0.92)
        go(tr, 'X5', smooth([(0.2, 2.0), (-2.5, 1.7), (-5.15, 1.55)], 1), r3(M['pass2'] + 0.12), v=5.8, acc=7.5, dec=7.0)
        go(tr, 'X2', [(-1.6, 4.35)], r3(M['pass2'] + 0.25), v=2.0, acc=4.0, dec=4.0)
        go(tr, 'O4', [(-6.82, 1.3)], r3(M['catch2'] - 0.3), v=0.6, acc=3.0, dec=3.0)
        M['release'] = r3(M['catch2'] + 0.62)
        M['make'] = r3(M['release'] + 1.08)
        DUR = r3(M['make'] + 1.5)
        ball[-1]['to'] = M['pass2']
        ball += [{'type': 'pass', 'from': 'O5', 'to': 'O4', 't0': M['pass2'], 't1': M['catch2'], 'style': 'chest', 'eyes': 0.35, 'ballistic': True},
                 {'type': 'hold', 'player': 'O4', 'from': M['catch2'], 'to': M['release']},
                 {'type': 'shot', 'player': 'O4', 't0': M['release'], 't1': M['make'], 'make': True, 'three': True}]
        act['O5'].append({'type': 'face', 'from': r3(D + 0.08), 'to': 40.0, 'face': 'O4'})
        act['O4'] = [{'type': 'face', 'from': 0.0, 'to': r3(M['catch2'] - 0.5), 'face': 'ball'},
                     {'type': 'catchReady', 'from': r3(M['catch2'] - 0.5), 'to': r3(M['catch2'] + 0.02), 'face': 'O5'},
                     {'type': 'face', 'from': r3(M['catch2'] + 0.06), 'to': M['make'], 'face': 'rim'},
                     {'type': 'celebrate', 'from': r3(M['make'] + 0.3), 'to': r3(M['make'] + 0.95)}]
        act['X5'] = [{'type': 'stance', 'from': 0.0, 'to': r3(M['pass2'] + 0.1), 'face': 'ball'},
                     {'type': 'closeout', 'from': r3(M['pass2'] + 0.15), 'to': r3(M['release'] - 0.05), 'face': 'O4'},
                     {'type': 'contest', 'from': r3(M['release'] - 0.03), 'to': M['make'], 'face': 'O4'}]
        title = '1-3-1 explained - READ 1: tail stays home -> opposite corner three'
    else:
        # READ 2: O5 looks at the far corner, the TAIL flies out to it -> O3 cuts along the baseline behind him -> layup
        M['x5go'] = r3(D + 0.02)
        go(tr, 'X5', smooth([(0.1, 1.95), (-2.0, 1.75), (-3.85, 1.65)], 1), M['x5go'], v=4.8, acc=7.0, dec=7.0)
        CUT = smooth([tuple(S['O3']), (5.4, 0.95), (3.6, 0.95), (1.85, 1.15)], 1)
        _, dcut = run(CUT, 0.0, v=5.4, acc=7.0, dec=5.5)
        M['pass2'] = r3(D + 1.2)
        M['catch2'] = r3(M['pass2'] + 0.6)
        M['cut'] = r3(M['catch2'] + 0.06 - dcut)
        assert M['cut'] >= D - 0.4, ('cut starts too early', M['cut'], D)
        go(tr, 'O3', CUT[1:], M['cut'], v=5.4, acc=7.0, dec=5.5)
        GA = r3(M['catch2'] + 0.3); TK = r3(GA + 0.34); REL = r3(TK + AIR_UP - 0.035); MAKE = r3(REL + 0.4); LAND = r3(TK + 2 * AIR_UP)
        tr['O3'] += [[GA, 1.3, 1.25], [TK, 0.85, 1.3], [r3(TK + AIR_UP), 0.5, 1.38], [LAND, 0.35, 1.45], [r3(LAND + 0.5), 0.4, 1.5]]
        # TAIL sees the cut too late and turns back; RIGHT WING (still recovering from the trap) can't get there
        go(tr, 'X5', smooth([(-2.6, 1.75), (-1.2, 1.7)], 1), r3(M['pass2'] + 0.2), v=4.6, acc=7.0, dec=7.0)
        go(tr, 'X4', smooth([(3.9, 3.6), (3.05, 2.6)], 1), r3(M['pass2'] - 0.05), v=4.2, acc=6.0, dec=6.0)
        DUR = r3(MAKE + 1.5)
        M.update({'gather': GA, 'takeoff': TK, 'release': REL, 'make': MAKE})
        ball[-1]['to'] = M['pass2']
        ball += [{'type': 'pass', 'from': 'O5', 'to': 'O3', 't0': M['pass2'], 't1': M['catch2'], 'style': 'bounce', 'eyes': 0.3, 'ballistic': True, 'lead': True},
                 {'type': 'hold', 'player': 'O3', 'from': M['catch2'], 'to': REL},
                 {'type': 'layup', 'player': 'O3', 't0': REL, 't1': MAKE, 'make': True, 'hand': 0, 'H': HJ}]
        act['O5'] += [{'type': 'face', 'from': r3(D + 0.08), 'to': r3(M['pass2'] - 0.3), 'face': 'O4'},
                      {'type': 'face', 'from': r3(M['pass2'] - 0.25), 'to': 40.0, 'face': 'O3'}]
        act['O3'] = [{'type': 'face', 'from': 0.0, 'to': r3(M['catch2'] - 0.45), 'face': 'ball'},
                     {'type': 'catchReady', 'from': r3(M['catch2'] - 0.45), 'to': r3(M['catch2'] + 0.02), 'face': 'O5'},
                     {'type': 'face', 'from': r3(M['catch2'] + 0.03), 'to': r3(MAKE + 0.4), 'face': 'rim'},
                     {'type': 'celebrate', 'from': r3(MAKE + 0.55), 'to': r3(MAKE + 1.2)}]
        act['X5'] = [{'type': 'stance', 'from': 0.0, 'to': M['x5go'], 'face': 'ball'},
                     {'type': 'closeout', 'from': r3(M['x5go'] + 0.05), 'to': r3(M['pass2'] + 0.15), 'face': 'O4'},
                     {'type': 'stance', 'from': r3(M['pass2'] + 0.2), 'to': 40.0, 'face': 'O3'}]
        title = '1-3-1 explained - READ 2: tail flies to the corner -> baseline cut behind the tail, layup'
    finish(tr, DUR)
    for k in act:
        for x in act[k]:
            x['to'] = min(x['to'], DUR)
    M.update({'start': 0.0, 'end': DUR})
    return tr, ball, act, M, title, common


BASE = {'turnSteps': True, 'turnStepsThr': 0.3, 'turnStepsAccel': 1.2, 'courtLook': {'matte': 1.0}, 'squareUp': True, 'catchV2': 2,
        'handBallClear': True, 'v33': 'compile', 'realism': 3, 'v4': True, 'motionTune': {'capLeg': 0.93}, 'kitSet': 'iqfull',
        'garment': 'straps', 'v33look': 2, 'v33shotRecover': 'relaxed', 'v33arms2': True, 'calmArms': True, 'noCeiling': True,
        'screens': [], 'concept': 'zone-defense-131',
        'zone': {'type': '1-3-1', 'side': 'defence', 'roles': ROLE},
        'source': "Choreography reconstructed from the owner's third-party reference (analysed only, never reused); E2A FIBA court."}
PLAYERS = [('O1', 'O', 'Top ball handler'), ('O2', 'O', 'Right wing'), ('O3', 'O', 'Right corner (baseline finisher)'),
           ('O4', 'O', 'Left corner (opposite-corner shooter)'), ('O5', 'O', 'Left wing (Flash Middle cutter)')] + \
          [(x, 'X', f'1-3-1 {ROLE[x]}') for x in DEF]


def emit(pid, title, tr, ball, act, M, extra=None):
    p = {'id': pid, 'title': title, 'duration': M['end'], **BASE,
         'players': [{'id': i, 'team': t, 'role': r} for i, t, r in PLAYERS],
         'tracks': copy.deepcopy(tr), 'ball': ball, 'actions': act, 'marks': {k: r3(v) for k, v in M.items()}, 'claims': [],
         'notes': ['Generated by tactical/specs/_gen-z131x.py; diagram coords flipped once (yaw 0 draws +x on the LEFT).'], **(extra or {})}
    for w in p['tracks'].values():
        for k in w:
            k[1] = r3(-k[1])
    json.dump(p, open(os.path.join(PLAYS, pid + '.json'), 'w'), indent=1, ensure_ascii=False)
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--timing', help='JSON overriding DEFAULT keys (form, base, hold1, hold2, flashGo, decideHold)')
    a = ap.parse_args()
    T = dict(DEFAULT)
    if a.timing:
        T.update(json.load(open(a.timing)))
    os.makedirs(OUTD, exist_ok=True)
    tr, ball, act, M = form_play(T)
    emit('z131x-form', '1-3-1 explained - the formation (life, no action)', tr, ball, act, M)
    trT, ballT, actT, MT = traps_play(T)
    emit('z131x-traps', '1-3-1 explained - sideline trap -> corner trap', trT, ballT, actT, MT)
    S, ts = trap_state(trT, MT)
    out = {}
    for kind in ('corner', 'tail'):
        tr, ball, act, M, title, common = branch(kind, S, T)
        out[kind] = (tr, M, common)
        emit('z131x-' + kind, title, tr, ball, act, M)
    # both reads identical up to decide
    tc, Mc, _ = out['corner']; tt, Mt, _ = out['tail']
    D = Mc['decide']
    assert Mc['decide'] == Mt['decide']
    for k in IDS:
        for t in [i * 0.05 for i in range(int(D / 0.05) + 1)]:
            pa, pb = at(tc[k], t), at(tt[k], t)
            assert dist(pa, pb) < 1e-3, ('reads differ before decide', k, t, pa, pb)
    fl = lambda P: {k: [r3(-v[0]), v[1]] for k, v in P.items()}
    json.dump({'id': 'ZONE_131_SIDELINE_TRAP_STATE', 'source_play': 'z131x-traps', 't': ts,
               'engine_frame': 'x flipped (yaw 0: +x drawn on the LEFT), y = m from the baseline',
               'positions': fl(S), 'ball': 'O2 (held, trapped)', 'trap': {'ball': 'O2', 'defenders': ['X1', 'X4']},
               'responsibilities': {'X1': 'CHASER: trap, top side', 'X4': 'RIGHT WING: trap, baseline side', 'X3': 'MIDDLE: ball-side high post',
                                    'X2': 'LEFT WING: weak-side lane', 'X5': 'TAIL: ball-side block'},
               'branches_start_here': ['z131x-corner', 'z131x-tail'],
               'note': 'Orientations/velocities: every player is set (zero velocity) at this instant; facing per play actions.'},
              open(os.path.join(OUTD, 'ZONE_131_SIDELINE_TRAP_STATE.json'), 'w'), indent=1)
    json.dump({'id': 'FLASH_MIDDLE_CATCH_STATE', 't': D, 'positions': {k: [r3(-at(tc[k], D)[0]), r3(at(tc[k], D)[1])] for k in IDS},
               'ball': 'O5 (caught, facing the rim)', 'shared_by': ['z131x-corner', 'z131x-tail']},
              open(os.path.join(OUTD, 'FLASH_MIDDLE_CATCH_STATE.json'), 'w'), indent=1)
    print('traps', {k: MT[k] for k in ('pass1', 'catch1', 'trap1', 'pass2', 'catch2', 'trap2', 'end')})
    print('corner', {k: Mc[k] for k in ('pass', 'catch', 'decide', 'pass2', 'catch2', 'release', 'make', 'end')})
    print('tail', {k: Mt[k] for k in ('pass', 'catch', 'decide', 'x5go', 'cut', 'pass2', 'catch2', 'release', 'make', 'end')})


if __name__ == '__main__':
    main()
