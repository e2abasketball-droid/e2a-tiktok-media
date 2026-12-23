#!/usr/bin/env python3
"""E2A ORIGINALS EP01 - THE WARRIORS' ELEVATOR SCREEN (owner directive 2026-12-13 15:51Z). Canonical play generator.

REPRESENTATIVE RECONSTRUCTION of the classic Golden State 'elevator doors' action for Stephen Curry, NOT a tracked copy of one
possession: the real possession could not be verified or obtained in this session (the NBA.com candidate video
youtu.be/vZ6LjIVRo6s is no longer available on YouTube; the other references are third-party compilations). Source of the
mechanism: NBA.com (Lang Whitaker, 30 May 2017): 'Curry ... sprints up the lane and the two big men slide together,
effectively shutting the door on the defender and creating an open look' at the top of the key. Positions = E2A model
(+/- 0.5 m, never presented as tracking data). Once the owner supplies the authorised clip, re-key SPOTS below to it
(docs/REAL_TO_3D_EVENT_MAP.json lists the events to match).

Diagram coords: x - = picture LEFT, y = m from the baseline (FIBA, rim (0, 1.575)). The generator mirrors x once at the end.
  O1 passer, right wing         O2 = CURRY #30 (shooter)        O3 left corner (spacing)
  O4 / O5 bigs = the two doors at the free-throw line (they open, Curry runs through, they slide together, then hold)
  X2 = Curry's defender: trails the baseline run and the burst, is shut out by the closed doors, goes AROUND O5, closes out late.
Legality (FIBA 33.7 / NBA screen rules, E2A Learn 037 kit rule): the doors close in ONE short step (0.6 m, 0.42 s) right after
Curry's back has passed, and both screeners are stationary >= 0.12 s before X2 arrives; no arms out, no move into the chaser.
  python3 tactical/specs/_gen-elevcurry.py -> tactical/plays/elevcurry.json
"""
import copy, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
PLAYS = os.path.join(HERE, '..', 'plays')
G, H = 9.81, 0.42
AIR_UP = math.sqrt(2 * H / G)
r3 = lambda x: round(x, 3)
RIM = (0.0, 1.575)


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def run(pts, t0, v=4.5, acc=6.0, dec=7.0, step=0.12, v0=0.0, v1=0.0):
    """time a polyline by arc length with a trapezoid speed profile (start v0, cruise v, end v1); keyframes every ~step s"""
    seg = [dist(a, b) for a, b in zip(pts, pts[1:])]
    L = sum(seg)
    # distance needed to accelerate / decelerate
    da = max(0.0, (v * v - v0 * v0) / (2 * acc)); dd = max(0.0, (v * v - v1 * v1) / (2 * dec))
    if da + dd > L:   # triangle profile
        vp = math.sqrt(max(0.01, (2 * acc * dec * L + dec * v0 * v0 + acc * v1 * v1) / (acc + dec)))
        v = vp; da = (v * v - v0 * v0) / (2 * acc); dd = (v * v - v1 * v1) / (2 * dec)
    ta, td = (v - v0) / acc, (v - v1) / dec
    tc = (L - da - dd) / v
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
    out = [[r3(t0 + T * i / n), *[r3(c) for c in p_at(min(L, s_at(T * i / n)))]] for i in range(n + 1)]
    return out, r3(t0 + T)


def smooth(pts, k=2):
    """Chaikin corner cutting (keeps the end points) -> curved, continuous routes"""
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


def hold(w, t, p=None):
    p = p or w[-1][1:3]
    return w + [[r3(t), r3(p[0]), r3(p[1])]]


def cut_after(w, t):
    return [x for x in w if x[0] <= t + 1e-6]




def closest(w, p):
    best = min(w, key=lambda k: dist(k[1:3], p))
    return best[0], dist(best[1:3], p)


def between(p, k=0.95):
    d = (RIM[0] - p[0], RIM[1] - p[1]); n = math.hypot(*d)
    return (r3(p[0] + d[0] / n * k), r3(p[1] + d[1] / n * k))


# ------------------------------------------------------------------ geometry (E2A model of the classic set)
START = {'O1': (5.15, 7.35), 'O2': (2.35, 1.35), 'O3': (-6.55, 1.25), 'O4': (-1.95, 5.75), 'O5': (1.95, 5.75)}
X0 = {'X1': (4.45, 6.75), 'X2': (1.85, 1.95), 'X3': (-5.35, 2.35), 'X4': (-1.75, 4.65), 'X5': (1.75, 4.65)}
PLANT = (-0.85, 1.35)                       # Curry's change-of-pace plant under the rim (left side of the lane)
C = (0.0, 5.6)                              # door midpoint (free-throw line, centre of the lane)
CATCH_SPOT = (0.45, 9.15)                   # top of the key, 7.6 m from the rim (behind the 6.75 m arc)
din = (C[0] - PLANT[0], C[1] - PLANT[1]); dout = (CATCH_SPOT[0] - C[0], CATCH_SPOT[1] - C[1])
n_in, n_out = math.hypot(*din), math.hypot(*dout)
AX = ((din[0] / n_in + dout[0] / n_out) / 2, (din[1] / n_in + dout[1] / n_out) / 2)
_n = math.hypot(*AX); AX = (AX[0] / _n, AX[1] / _n)
NP = (AX[1], -AX[0])                        # unit normal pointing to picture RIGHT (O5 side)
if NP[0] < 0:
    NP = (-NP[0], -NP[1])
OPEN_HALF, CLOSED_HALF = 1.15, 0.55
DOOR_L_OPEN = (C[0] - OPEN_HALF * NP[0], C[1] - OPEN_HALF * NP[1])      # O4
DOOR_R_OPEN = (C[0] + OPEN_HALF * NP[0], C[1] + OPEN_HALF * NP[1])      # O5
DOOR_L_SHUT = (C[0] - CLOSED_HALF * NP[0], C[1] - CLOSED_HALF * NP[1])
DOOR_R_SHUT = (C[0] + CLOSED_HALF * NP[0], C[1] + CLOSED_HALF * NP[1])
X2_STOP = (C[0] - 0.56 * AX[0], C[1] - 0.56 * AX[1])

T = {}
tr = {}
# O1: holds on the right wing, one dribble up to set the passing angle (no travel: dribble while moving)
o1a, _ = run([START['O1'], (4.95, 7.55), (4.75, 7.75)], 0.7, v=1.4, acc=2.5, dec=3.0, step=0.2)
tr['O1'] = [[0.0, *START['O1']]] + o1a
# O3: stays in the corner (spacing), small lift
tr['O3'] = [[0.0, *START['O3']], [1.2, *START['O3']], [2.2, -6.5, 1.45]]
# O4 / O5: from the elbows to the open doors (small adjustments, set >= 0.5 s before Curry reaches them)
o4a, T['doorL'] = run([START['O4'], DOOR_L_OPEN], 0.55, v=1.8, acc=3.0, dec=3.0)
o5a, T['doorR'] = run([START['O5'], DOOR_R_OPEN], 0.62, v=1.8, acc=3.0, dec=3.0)
tr['O4'] = [[0.0, *START['O4']]] + o4a
tr['O5'] = [[0.0, *START['O5']]] + o5a
T['built'] = max(T['doorL'], T['doorR'])
# O2 CURRY: baseline jog under the rim (sell), plant, burst up the lane through the doors, decelerate into the catch spot
o2s, T['plant'] = run(smooth([START['O2'], (1.2, 0.95), (0.0, 0.85), PLANT], 2), 0.25, v=2.6, acc=3.5, dec=5.5)
T['cut'] = r3(max(T['plant'] + 0.12, T['built'] + 0.35))
o2c, T['o2top'] = run(smooth([PLANT, (-0.55, 3.0), C, (0.3, 7.6), CATCH_SPOT], 2), T['cut'], v=6.2, acc=8.5, dec=6.0, step=0.08)
tr['O2'] = [[0.0, *START['O2']], [0.25, *START['O2']]] + o2s[1:] + [[T['cut'], *PLANT]] + o2c[1:]


def cross_time(w, off=0.0):
    for a, b in zip(w, w[1:]):
        sa = (a[1] - C[0]) * AX[0] + (a[2] - C[1]) * AX[1]; sb = (b[1] - C[0]) * AX[0] + (b[2] - C[1]) * AX[1]
        if sa <= off < sb:
            return r3(a[0] + (b[0] - a[0]) * (off - sa) / (sb - sa))
    raise ValueError('no crossing')


T['gapIn'] = cross_time(o2c, -0.9)          # Curry enters the gap
T['through'] = cross_time(o2c, 0.0)
T['close0'] = cross_time(o2c, 0.4)          # his back has cleared the door line
T['shut'] = r3(T['close0'] + 0.42)
for k, (o, s) in (('O4', (DOOR_L_OPEN, DOOR_L_SHUT)), ('O5', (DOOR_R_OPEN, DOOR_R_SHUT))):
    tr[k] = hold(tr[k], T['close0'], o) + [[r3(T['close0'] + 0.15), r3(o[0] + 0.25 * (s[0] - o[0])), r3(o[1] + 0.25 * (s[1] - o[1]))],
                                         [r3(T['close0'] + 0.28), r3(o[0] + 0.75 * (s[0] - o[0])), r3(o[1] + 0.75 * (s[1] - o[1]))], [T['shut'], r3(s[0]), r3(s[1])]]
# ------------------------------------------------------------------ defence (E2A model, man-to-man, competing)
# X2: guards Curry on the baseline (lane side), trails the jog at ~1 m, reads the plant 0.2 s late, chases the burst from
# behind, meets the CLOSED doors, then goes around O5 (outside) and closes out late with a hand up.
x2a, _ = run(smooth([X0['X2'], (1.5, 1.6), (0.75, 1.45), (0.15, 1.3)], 1), 0.7, v=2.3, acc=3.5, dec=5.0)
T['x2read'] = r3(T['cut'] + 0.34)
x2b, T['x2stop'] = run(smooth([(0.15, 1.3), (-0.2, 3.1), X2_STOP], 1), T['x2read'], v=5.0, acc=6.5, dec=9.0, step=0.08)
tr['X2'] = [[0.0, *X0['X2']], [0.7, *X0['X2']]] + x2a[1:] + [[T['x2read'], 0.15, 1.3]] + x2b[1:]
assert T['x2stop'] >= T['shut'] + 0.12, ('X2 reaches the doors before they are set (illegal moving screen)', T['x2stop'], T['shut'])
# X4 / X5: stay between their big and the rim, shade toward the lane as Curry comes through, recover
tr['X4'] = [[0.0, *X0['X4']], [0.6, *X0['X4']], [r3(T['doorL'] + 0.1), *between(DOOR_L_OPEN, 1.05)], [r3(T['gapIn']), *between(DOOR_L_OPEN, 1.05)],
            [r3(T['through'] + 0.2), r3(between(DOOR_L_OPEN, 1.05)[0] + 0.18), r3(between(DOOR_L_OPEN, 1.05)[1] + 0.05)]]
X5_SPOT = (r3(between(DOOR_R_OPEN, 1.15)[0] + 0.3), r3(between(DOOR_R_OPEN, 1.15)[1] - 0.05))
tr['X5'] = [[0.0, *X0['X5']], [0.65, *X0['X5']], [r3(T['doorR'] + 0.1), *X5_SPOT]]
# X1: on the passer (between him and the rim), follows the dribble; X3: helps one step from the corner, recovers
tr['X1'] = [[0.0, *X0['X1']], [0.8, *X0['X1']], [1.9, 4.2, 7.05], [2.4, 4.1, 7.2]]
tr['X3'] = [[0.0, *X0['X3']], [1.4, *X0['X3']], [2.1, -5.1, 2.6], [r3(T['through'] + 0.5), -5.25, 2.45]]

PASS = r3(T['o2top'] - 0.5); CATCH = r3(PASS + 0.56); REL = r3(CATCH + 0.6); MAKE = r3(REL + 1.07); DUR = r3(MAKE + 1.6)
# X2 around O5 (outside), accelerates, closes out late (stops ~1.1 m short with a hand up at the release)
X2_AROUND1 = smooth([X2_STOP, (0.8, 4.75), (1.55, 4.98), (1.9, 5.55)], 3)
X2_AROUND2 = smooth([(1.9, 5.55), (2.0, 6.35), (1.55, 7.45), (1.0, 8.1)], 3)
x2c, t_c = run(X2_AROUND1, r3(T['x2stop'] + 0.14), v=4.0, acc=6.0, dec=5.0, v1=2.8, step=0.08)
x2d, T['x2late'] = run(X2_AROUND2, t_c, v=5.6, acc=6.0, dec=6.0, v0=2.8, step=0.08)
x2c = x2c + x2d[1:]
# resample at 0.04 s + Gaussian smoothing (sigma 0.1 s) of the run around O5: no acceleration spikes at the bend
_t0, _t1 = x2c[0][0], x2c[-1][0]; _rs = []
_t = _t0
while _t <= _t1 + 1e-9:
    _rs.append([_t, *at(x2c, _t)]); _t += 0.04
_rs += [[_rs[-1][0] + 0.04 * (k + 1), _rs[-1][1], _rs[-1][2]] for k in range(12)]
_sm = []
for i, w in enumerate(_rs):
    ax = ay = ws = 0.0
    for j in range(max(0, i - 8), min(len(_rs), i + 9)):
        g = math.exp(-((_rs[j][0] - w[0]) / 0.1) ** 2); ax += g * _rs[j][1]; ay += g * _rs[j][2]; ws += g
    _sm.append([r3(w[0]), r3(ax / ws), r3(ay / ws)])
_sm[0] = [r3(_rs[0][0]), r3(_rs[0][1]), r3(_rs[0][2])]; T['x2late'] = _sm[-1][0]
x2c = _sm
tr['X2'] += x2c[1:]
for k in tr:
    tr[k] = hold(tr[k], DUR)

ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': r3(PASS - 0.45), 'dribble': True},
        {'type': 'hold', 'player': 'O1', 'from': r3(PASS - 0.45), 'to': PASS},
        {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': PASS, 't1': CATCH, 'style': 'chest', 'eyes': 0.4, 'ballistic': True},
        {'type': 'hold', 'player': 'O2', 'from': CATCH, 'to': REL},
        {'type': 'shot', 'player': 'O2', 't0': REL, 't1': MAKE, 'make': True, 'three': True}]
act = {
    'O1': [{'type': 'face', 'from': 0.0, 'to': DUR, 'face': 'ball'}],
    'O2': [{'type': 'face', 'from': 0.0, 'to': r3(T['plant'] - 0.1), 'face': 'ball'},
           {'type': 'catchReady', 'from': r3(CATCH - 0.5), 'to': CATCH, 'face': 'O1'}, {'type': 'face', 'from': r3(CATCH + 0.06), 'to': MAKE, 'face': 'rim'},
           {'type': 'celebrate', 'from': r3(MAKE + 0.3), 'to': r3(MAKE + 1.1)}],
    'O3': [{'type': 'face', 'from': 0.0, 'to': DUR, 'face': 'ball'}],
    'O4': [{'type': 'face', 'from': 0.0, 'to': 0.5, 'face': 'ball'}, {'type': 'screen', 'from': T['doorL'], 'to': r3(T['close0'] - 0.02), 'face': 'X2'},
           {'type': 'screen', 'from': r3(T['shut'] + 0.02), 'to': r3(T['shut'] + 1.0), 'face': 'X2'}, {'type': 'face', 'from': r3(T['shut'] + 1.05), 'to': DUR, 'face': 'ball'}],
    'O5': [{'type': 'face', 'from': 0.0, 'to': 0.55, 'face': 'ball'}, {'type': 'screen', 'from': T['doorR'], 'to': r3(T['close0'] - 0.02), 'face': 'X2'},
           {'type': 'screen', 'from': r3(T['shut'] + 0.02), 'to': r3(T['shut'] + 1.0), 'face': 'X2'}, {'type': 'face', 'from': r3(T['shut'] + 1.05), 'to': DUR, 'face': 'ball'}],
    'X1': [{'type': 'stance', 'from': 0.0, 'to': DUR, 'face': 'O1'}],
    'X2': [{'type': 'stance', 'from': 0.0, 'to': r3(T['x2read']), 'face': 'O2'}, {'type': 'bump', 'from': r3(T['x2stop'] - 0.02), 'to': r3(T['x2stop'] + 0.22), 'face': 'O5'},
           {'type': 'closeout', 'from': r3(T['x2stop'] + 0.6), 'to': r3(MAKE + 0.2), 'face': 'O2'}],
    'X3': [{'type': 'stance', 'from': 0.0, 'to': DUR, 'face': 'ball'}],
    'X4': [{'type': 'stance', 'from': 0.0, 'to': DUR, 'face': 'ball'}],
    'X5': [{'type': 'stance', 'from': 0.0, 'to': DUR, 'face': 'ball'}],
}
v33 = {'O2': [{'k': 'look', 't': 0.6, 'at': 'X2', 'b': 0.2}, {'k': 'burst', 't': T['cut'], 'side': 0, 'wide': 0.3}, {'k': 'look', 't': r3(PASS - 0.2), 'at': 'O1', 'b': 0.2}],
       'X2': [{'k': 'look', 't': r3(T['x2read']), 'at': 'O2', 'b': 0.15}],
       'O1': [{'k': 'look', 't': 0.8, 'at': 'O2', 'b': 0.2}, {'k': 'look', 't': r3(PASS - 0.5), 'at': 'O2', 'b': 0.2}],
       'X5': [{'k': 'look', 't': r3(T['gapIn']), 'at': 'O2', 'b': 0.15}], 'X4': [{'k': 'look', 't': r3(T['gapIn']), 'at': 'O2', 'b': 0.15}]}
marks = {k: r3(v) for k, v in T.items()}
marks.update({'start': 0.0, 'pass': PASS, 'catch': CATCH, 'release': REL, 'make': MAKE, 'end': DUR})
PLAYERS = [('O1', 'O', 'Passer, right wing: dribbles up to open the angle, hits Curry at the top', None, None),
           ('O2', 'O', 'STEPHEN CURRY #30: baseline jog, plant, burst up the lane through the elevator, catch-and-shoot three', None, '30'),
           ('O3', 'O', 'Spacing, left corner', None, None),
           ('O4', 'O', 'Left door (big at the free-throw line): opens, slides in after Curry, holds', None, None),
           ('O5', 'O', 'Right door (big at the free-throw line): opens, slides in after Curry, holds', None, None),
           ('X1', 'X', 'On the passer', 'O1', None), ('X2', 'X', "Curry's defender: trails, shut out by the doors, around O5, late closeout", 'O2', None),
           ('X3', 'X', 'On O3 (one help step)', 'O3', None), ('X4', 'X', 'On O4 (between big and rim)', 'O4', None), ('X5', 'X', 'On O5 (between big and rim)', 'O5', None)]
claims = [
    {'type': 'far', 'a': 'X2', 'b': 'O2', 'at': 'catch', 'min': 2.0, 'says': 'A split second of space'},
    {'type': 'behind_arc', 'player': 'O2', 'at': 'release', 'says': 'the open three'},
    {'type': 'near', 'a': 'X2', 'b': 'O5', 'at': 'x2stop', 'max': 1.0, 'says': 'forcing his defender to go around'},
    {'type': 'order', 'marks': ['built', 'cut', 'gapIn', 'through', 'shut', 'pass', 'catch', 'release', 'make'], 'says': 'order'}]
for k in tr:
    tr[k].sort(key=lambda w: w[0]); ded = [tr[k][0]]
    for w in tr[k][1:]:
        if w[0] - ded[-1][0] > 1e-3:
            ded.append(w)
        else:
            ded[-1] = w
    tr[k] = [[w[0], -round(w[1], 3), w[2]] for w in ded if w[0] <= DUR + 1e-6]     # ENGINE MIRROR (x flipped once)
BASE = {'turnSteps': True, 'turnStepsThr': 0.42, 'courtLook': {'matte': 1.0}, 'squareUp': True, 'catchV2': 2, 'handBallClear': True, 'v33': 'compile', 'realism': 3, 'v4': True,
        'motionTune': {'capLeg': 0.93}, 'kitSet': 'iqfull', 'garment': 'straps', 'v33look': 2, 'v33shotRecover': 'relaxed', 'v33arms2': True, 'screens': [],
        'concept': 'warriors-elevator-classic',
        'source': "E2A representative reconstruction of the classic Golden State 'elevator doors' set (NBA.com 30 May 2017 description); not tracking data."}
p = {'id': 'elevcurry', 'title': "E2A Originals EP01 - The Warriors' elevator screen for Curry (representative reconstruction)", 'duration': DUR, **BASE,
     'players': [{'id': x[0], 'team': x[1], 'role': x[2], **({'guards': x[3]} if x[3] else {}), **({'num': x[4]} if x[4] else {})} for x in PLAYERS],
     'tracks': tr, 'ball': ball, 'marks': marks, 'actions': act, 'v33extra': v33, 'claims': claims,
     'elevator': {'centre': [r3(-C[0]), r3(C[1])], 'axis': [r3(-AX[0]), r3(AX[1])], 'normal': [r3(-NP[0]), r3(NP[1])], 'openHalf': OPEN_HALF,
                  'closedHalf': CLOSED_HALF, 'doors': ['O4', 'O5'], 'cutter': 'O2', 'chaser': 'X2'},
     'notes': ['Generated by tactical/specs/_gen-elevcurry.py. Representative reconstruction; re-key to the authorised real clip when supplied.']}
json.dump(p, open(os.path.join(PLAYS, 'elevcurry.json'), 'w'), indent=1, ensure_ascii=False)
print('elevcurry', DUR, marks)
print('doors open', [r3(c) for c in DOOR_L_OPEN], [r3(c) for c in DOOR_R_OPEN], 'X2 stop', [r3(c) for c in X2_STOP],
      'X2 at catch->Curry %.2f m' % dist(at(tr['X2'], CATCH) if False else (lambda q: (-q[0], q[1]))(at(tr['X2'], CATCH)), (lambda q: (-q[0], q[1]))(at(tr['O2'], CATCH))))
