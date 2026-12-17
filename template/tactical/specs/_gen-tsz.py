#!/usr/bin/env python3
"""E2A BASKETBALL - TRIPLE SCREEN ZONE OVERLOAD ("Three screens. One defender.") - owner brief 2026-12-08 11:46Z.
Canonical play generator: ONE common action up to ZONE_OVERLOAD_DECISION_STATE (marks.decide) and THREE reads from it.

Reconstruction of a third-party whiteboard explainer (WhatsApp 2026-12-08 12.33.50, 384x848, 86.3 s, screen recording of a
Spanish coaching reel; ANALYSED ONLY, never committed or reused). The recording zooms/pans and a hand covers the board, so
positions were read on key frames with a pixel grid and normalised per frame with the court marks (rim centre, lane width
4.90 m, rim->FT line 4.225 m; 34-42 px/m depending on the zoom; +/- 0.4 m). Full registry: episodes/tsz/docs/RECONSTRUCTION.md.

Diagram coordinates: x lateral, NEGATIVE = picture LEFT (reference orientation: basket at the TOP, ball side LEFT, overload
RIGHT), y = m from the baseline. The engine (orbit yaw 0) draws +x on the LEFT, so x is flipped ONCE at the end (as in
_gen-box-elevator-v2.py).

  ref s   observed (A)                                                     reconstruction
  3-19    O1 top (-0.3, 9.6) ball, O3 left wing, O2 right wing (5.7, 6.9), O4 right corner (6.1, 1.4), O5 left dunker
          spot (-2.65, 0.8). Zone 2-1-2: X1 (-2.2, 7.15), X2 (1.7, 7.2), X5 (0.0, 3.9), X4 (-3.85, 2.4), X3 (3.75, 2.95).
  19-21   O1 -> O3 (left wing, (-5.7, 7.4)). X1 steps out to (-4.1, 7.1), X2 slides to the middle (-0.3, 6.5), X5 (-1.2, 4.4).
  22-29   O2 wing -> right corner (6.8, 1.5); O4 corner -> up (3.8, 5.8 in transit) towards X2.
  30-36   SCREEN 1: O1 on X1's MIDDLE side (~1 m right of X1, vertical screen bar). SCREEN 2: O4 ~1 m right of X2.
  44-50   O3 dribbles over both screens along the arc (0.2, 8.6). O5 leaves the dunker spot into the lane (-0.15, 3.4).
  52-57   SCREEN 3: O5 sets a diagonal (blind) screen on X5's right/baseline side; X5 faces the ball. O3 (1.6, 8.2) -> right.
  59-77   2 vs 1 (green disc): O3 stops at (4.4, 5.65) = INSIDE the arc (5.9 m from the rim), O2 in the corner, X3 between.
  65-76   options: shot / attack to fix X3 and pass to the corner / corner cut.  79-83: X3 steps up to O3, O2 cuts
          corner -> short baseline area right of the lane (2.8, 1.75), ball dragged O3 -> O2 -> rim.
Screeners hold their spots after the screens (no roll, no slip in the reference); X1/X2/X5/X4 are static on the board:
their reactions here are E2A interpretations (B) / animation adaptations (C), documented in RECONSTRUCTION.md.

  python3 tactical/specs/_gen-tsz.py -> tactical/plays/tsz-shoot.json, tsz-kick.json, tsz-cut.json (+ decision state)
"""
import copy, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
PLAYS = os.path.join(HERE, '..', 'plays')
G, H = 9.81, 0.42
AIR_UP = math.sqrt(2 * H / G)
r3 = lambda x: round(x, 3)
RIM = (0.0, 1.575)
IDS = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def run(pts, t0, v=4.5, acc=6.0, dec=7.0, step=0.1, v0=0.0, v1=0.0):
    """time a polyline by arc length with a trapezoid speed profile; keyframes every ~step s"""
    seg = [dist(a, b) for a, b in zip(pts, pts[1:])]
    L = sum(seg)
    da = max(0.0, (v * v - v0 * v0) / (2 * acc)); dd = max(0.0, (v * v - v1 * v1) / (2 * dec))
    if da + dd > L:
        vp = math.sqrt(max(0.01, (2 * acc * dec * L + dec * v0 * v0 + acc * v1 * v1) / (acc + dec)))
        v = vp; da = (v * v - v0 * v0) / (2 * acc); dd = (v * v - v1 * v1) / (2 * dec)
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
    out = [[r3(t0 + T * i / n), *[r3(c) for c in p_at(min(L, s_at(T * i / n)))]] for i in range(n + 1)]
    return out, r3(t0 + T)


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


def hold(w, t, p=None):
    p = p or w[-1][1:3]
    return w + [[r3(t), r3(p[0]), r3(p[1])]]


def cut_after(w, t):
    return [x for x in w if x[0] <= t + 1e-6]


def toward(a, b, d):
    n = dist(a, b)
    return (a[0] + (b[0] - a[0]) / n * d, a[1] + (b[1] - a[1]) / n * d)


def closest(w, p, t0=0.0, t1=99.0):
    best = min([k for k in w if t0 <= k[0] <= t1], key=lambda k: dist(k[1:3], p))
    return best[0], dist(best[1:3], p)


# ------------------------------------------------------------------ reference spots (diagram coords, see header)
S0 = {'O1': (-0.3, 9.6), 'O2': (5.6, 6.9), 'O3': (-5.5, 7.3), 'O4': (6.3, 1.3), 'O5': (-2.65, 0.85),
      'X1': (-2.1, 7.0), 'X2': (1.7, 7.0), 'X3': (3.6, 2.95), 'X4': (-3.75, 2.4), 'X5': (0.0, 3.9)}
X1_OUT = (-4.0, 7.15)          # X1 steps out to the ball on the first pass (ref 21 s: -4.1, 7.1)
X2_MID = (-0.25, 6.6)          # X2 slides to the middle (ref -0.3, 6.5)
X5_SH = (-1.05, 4.4)           # X5 shifts to the ball side (ref -1.2, 4.4)
X3_SH = (2.55, 3.35)           # X3 sinks a little to the middle (ref 2.3-2.4, 3.3-3.5)
X4_SH = (-3.85, 2.3)
O2_CORNER = (6.75, 1.45)       # ref 6.8, 1.5 (behind the corner-three line, 6.6 m)
SCR_GAP = 0.78                 # screener centre -> screened defender centre (legal contact distance, bodies ~0.25 m radius)
SCR1 = (X1_OUT[0] + SCR_GAP, X1_OUT[1] + 0.05)        # O1 on X1's MIDDLE side (ref: ~1 m right of X1, same depth)
SCR2 = (X2_MID[0] + SCR_GAP + 0.04, X2_MID[1] - 0.04)  # O4 on X2's right side (ref: ~1 m right of X2)
O3_END = (4.4, 5.65)           # O3's arrival spot = reference (5.86 m from the rim: INSIDE the arc -> long two, never "+3")
X3_D = (3.85, 3.25)            # X3 at the decision: between the ball and the corner (ref 2.3-2.9, 3.3-4.0)

T, tr = {}, {}
# ---- PHASE A: pass O1 -> O3 + weak-side exchange O2/O4 -------------------------------------------------------------------
T['pass1'] = 0.6
T['catch1'] = r3(T['pass1'] + 0.62)
tr['O3'] = [[0.0, *S0['O3']], [0.35, *S0['O3']], [0.8, -5.62, 7.18], [r3(T['catch1']), -5.55, 7.22]]   # small v-step to meet the pass
# defence shifts on the pass (zone rules: ball-side top defender out, the rest adjust; no man-to-man chase)
x1a, T['x1out'] = run([S0['X1'], (-3.2, 7.05), X1_OUT], r3(T['pass1'] + 0.12), v=3.6, acc=6.0, dec=6.5)
tr['X1'] = [[0.0, *S0['X1']]] + x1a
x2a, _ = run([S0['X2'], (0.7, 6.85), X2_MID], r3(T['pass1'] + 0.25), v=2.6, acc=4.0, dec=4.0)
tr['X2'] = [[0.0, *S0['X2']]] + x2a
x5a, _ = run([S0['X5'], X5_SH], r3(T['pass1'] + 0.3), v=1.8, acc=3.0, dec=3.0)
tr['X5'] = [[0.0, *S0['X5']]] + x5a
x3a, _ = run([S0['X3'], X3_SH], r3(T['pass1'] + 0.4), v=1.6, acc=3.0, dec=3.0)
tr['X3'] = [[0.0, *S0['X3']]] + x3a
x4a, _ = run([S0['X4'], X4_SH], r3(T['pass1'] + 0.4), v=1.0, acc=2.0, dec=2.0)
tr['X4'] = [[0.0, *S0['X4']]] + x4a
# exchange: O2 down the sideline side, O4 up the inside lane -> they never share a spot (closest approach checked)
o2a, T['o2corner'] = run(smooth([S0['O2'], (6.5, 5.0), (6.85, 3.0), O2_CORNER], 1), 0.75, v=4.2, acc=5.0, dec=5.0)
tr['O2'] = [[0.0, *S0['O2']]] + o2a
O4_PATH = smooth([S0['O4'], (5.3, 2.4), (4.6, 4.2), (3.6, 5.7), (2.2, 6.45), SCR2], 2)
o4a, T['scr2Set'] = run(O4_PATH, 0.95, v=4.0, acc=5.0, dec=4.0)
tr['O4'] = [[0.0, *S0['O4']]] + o4a
# ---- PHASE B: O1 sets SCREEN 1 on X1 (approach, decelerate, plant; pivot handled by play.turnSteps) ---------------------
o1a, T['scr1Set'] = run(smooth([S0['O1'], (-1.6, 9.0), (-2.7, 7.9), SCR1], 1), r3(T['pass1'] + 0.3), v=3.4, acc=4.5, dec=3.5)
tr['O1'] = [[0.0, *S0['O1']]] + o1a
# O3 holds (jab / read) and starts only when BOTH ball screens are set (owner: no late moving screens)
T['o3go'] = r3(max(T['scr1Set'], T['scr2Set']) + 0.35)
O3_PATH = smooth([tr['O3'][-1][1:3], (-4.75, 7.95), (-3.35, 8.2), (-1.55, 8.3), (0.55, 7.78), (2.15, 7.3), (3.5, 6.55), O3_END], 2)
o3, T['o3end'] = run(O3_PATH, T['o3go'], v=4.6, acc=5.5, dec=4.2, step=0.1)
tr['O3'] = hold(tr['O3'], T['o3go']) + o3[1:]
T['use1'], d_use1 = closest(o3, SCR1)
T['use2'], d_use2 = closest(o3, SCR2)


def o3_at(t):
    return at(tr['O3'], t)


# X1: tries to slide with the ball, hits O1 (bump), goes over the screen and recovers towards his top area, LATE
T['bump1'] = r3(T['use1'] - 0.12)
X1_BUMP = (r3(SCR1[0] - 0.62), r3(SCR1[1] + 0.12))
x1b, _ = run([X1_OUT, X1_BUMP], r3(T['o3go'] + 0.15), v=2.2, acc=5.0, dec=8.0)
x1c, T['x1rec'] = run(smooth([X1_BUMP, (SCR1[0] - 0.35, SCR1[1] + 0.75), (SCR1[0] + 0.7, SCR1[1] + 0.85), (0.4, 7.55), (1.6, 7.25)], 2),
                      r3(T['bump1'] + 0.28), v=4.4, acc=6.0, dec=5.0)
tr['X1'] = hold(tr['X1'], r3(T['o3go'] + 0.15), X1_OUT) + x1b[1:] + hold([], r3(T['bump1'] + 0.28), X1_BUMP) + x1c[1:]
# X2: shows to the ball as O3 comes across the top, is held by O4 (bump on his right side), goes UNDER and chases late
X2_SHOW = (r3(X2_MID[0] - 0.25), r3(X2_MID[1] + 0.2))
T['bump2'] = r3(T['use2'] - 0.05)
X2_BUMP = (r3(SCR2[0] - 0.6), r3(SCR2[1] - 0.05))
x2b, t_show = run([X2_MID, X2_SHOW], r3(T['use1'] - 0.35), v=1.6, acc=4.0, dec=5.0)
t_x2c = r3(max(t_show + 0.08, T['bump2'] - 0.55))
x2c, _ = run([X2_SHOW, X2_BUMP], t_x2c, v=2.4, acc=5.0, dec=7.0)
x2d, T['x2rec'] = run(smooth([X2_BUMP, (SCR2[0] - 0.35, SCR2[1] - 0.75), (SCR2[0] + 0.55, SCR2[1] - 0.9), (1.45, 5.85), (1.75, 5.8)], 2),
                      r3(T['bump2'] + 0.35), v=3.6, acc=6.0, dec=5.0)
tr['X2'] = hold(tr['X2'], r3(T['use1'] - 0.35)) + x2b[1:] + hold([], t_x2c, X2_SHOW) + x2c[1:] + hold([], r3(T['bump2'] + 0.3), X2_BUMP) + x2d[1:]
# ---- PHASE D: O5 blind screen on X5 (dunker spot -> X5's right / baseline side, >= 1.0 m, stationary before contact) ------
SCR3_OFF = (0.78, -0.62)                      # relative to X5: right and behind (ref: diagonal bar right/below X5)
SCR3 = (X5_SH[0] + SCR3_OFF[0], X5_SH[1] + SCR3_OFF[1])
T['scr3Set'] = r3(T['use2'] - 0.25)           # set while O3 is between the two ball screens
O5_PATH = smooth([S0['O5'], (-2.3, 1.75), (-1.4, 2.55), (-0.6, 3.05), SCR3], 2)
_, d5 = run(O5_PATH, 0.0, v=3.0, acc=4.5, dec=4.0)
o5a, _ = run(O5_PATH, r3(T['scr3Set'] - d5), v=3.0, acc=4.5, dec=4.0)
tr['O5'] = [[0.0, *S0['O5']], [o5a[0][0], *S0['O5']]] + o5a[1:]
# X5: reads the ball going right, wants to help (towards the right elbow / right block) -> contact with O5 -> around the top
T['x5go'] = r3(T['use2'] - 0.05)
X5_BUMP = (r3(SCR3[0] - 0.55), r3(SCR3[1] + 0.45))
x5b, _ = run([X5_SH, X5_BUMP], T['x5go'], v=2.0, acc=6.0, dec=9.0)
T['bump3'] = x5b[-1][0]
x5c, T['x5rec'] = run(smooth([X5_BUMP, (SCR3[0] - 0.1, SCR3[1] + 0.95), (SCR3[0] + 0.85, SCR3[1] + 0.6), (1.75, 3.55)], 2),
                      r3(T['bump3'] + 0.3), v=3.4, acc=5.0, dec=4.5)
tr['X5'] = hold(tr['X5'], T['x5go']) + x5b[1:] + hold([], r3(T['bump3'] + 0.3), X5_BUMP) + x5c[1:]
# X3: low right, between the ball and the corner (zone: protects the corner and the block), turns his hips to the ball
x3b, _ = run([X3_SH, X3_D], r3(T['use2'] + 0.2), v=2.2, acc=4.0, dec=4.0)
tr['X3'] = hold(tr['X3'], r3(T['use2'] + 0.2)) + x3b[1:]
# X4: sinks to the middle as the ball goes right (possible interior help)
x4b, _ = run([X4_SH, (-2.0, 2.25)], r3(T['use2'] + 0.1), v=2.2, acc=4.0, dec=4.0)
tr['X4'] = hold(tr['X4'], r3(T['use2'] + 0.1)) + x4b[1:]
# screeners hold their spots (reference) and face the ball
T['decide'] = r3(T['o3end'] - 0.15)          # ZONE_OVERLOAD_DECISION_STATE
COMMON = copy.deepcopy(tr)
CT = dict(T)


def common_actions():
    return {
        'O1': [{'type': 'face', 'from': 0.0, 'to': T['pass1'], 'face': 'O3'},
               {'type': 'screen', 'from': T['scr1Set'], 'to': r3(T['use1'] + 0.45), 'face': 'X1'},
               {'type': 'face', 'from': r3(T['use1'] + 0.5), 'to': 40.0, 'face': 'ball'}],
        'O2': [{'type': 'face', 'from': 0.0, 'to': 40.0, 'face': 'ball'}],
        'O3': [{'type': 'catchReady', 'from': r3(T['catch1'] - 0.5), 'to': r3(T['catch1'] + 0.02), 'face': 'O1'},
               {'type': 'face', 'from': r3(T['catch1'] + 0.05), 'to': T['o3go'], 'face': 'rim'}],
        'O4': [{'type': 'face', 'from': 0.0, 'to': 0.9, 'face': 'ball'},
               {'type': 'screen', 'from': T['scr2Set'], 'to': r3(T['use2'] + 0.45), 'face': 'X2'},
               {'type': 'face', 'from': r3(T['use2'] + 0.5), 'to': 40.0, 'face': 'ball'}],
        'O5': [{'type': 'face', 'from': 0.0, 'to': r3(T['scr3Set'] - 1.0), 'face': 'ball'},
               {'type': 'screen', 'from': T['scr3Set'], 'to': r3(T['bump3'] + 0.5), 'face': 'X5'},
               {'type': 'face', 'from': r3(T['bump3'] + 0.55), 'to': 40.0, 'face': 'ball'}],
        'X1': [{'type': 'stance', 'from': 0.0, 'to': T['bump1'], 'face': 'ball'},
               {'type': 'bump', 'from': T['bump1'], 'to': r3(T['bump1'] + 0.25), 'face': 'O1'},
               {'type': 'stance', 'from': r3(T['bump1'] + 0.3), 'to': 40.0, 'face': 'ball'}],
        'X2': [{'type': 'stance', 'from': 0.0, 'to': T['bump2'], 'face': 'ball'},
               {'type': 'bump', 'from': T['bump2'], 'to': r3(T['bump2'] + 0.25), 'face': 'ball'},
               {'type': 'stance', 'from': r3(T['bump2'] + 0.3), 'to': 40.0, 'face': 'ball'}],
        'X3': [{'type': 'stance', 'from': 0.0, 'to': 40.0, 'face': 'ball'}],
        'X4': [{'type': 'stance', 'from': 0.0, 'to': 40.0, 'face': 'ball'}],
        'X5': [{'type': 'stance', 'from': 0.0, 'to': T['bump3'], 'face': 'ball'},
               {'type': 'bump', 'from': T['bump3'], 'to': r3(T['bump3'] + 0.25), 'face': 'ball'},
               {'type': 'stance', 'from': r3(T['bump3'] + 0.3), 'to': 40.0, 'face': 'ball'}],
    }


V33X = {'O3': [{'k': 'look', 't': r3(T['catch1'] + 0.2), 'at': 'X1', 'b': 0.2}, {'k': 'burst', 't': T['o3go'], 'side': 1, 'wide': 0.3},
               {'k': 'look', 't': r3(T['o3end'] - 0.6), 'at': 'X3', 'b': 0.2}],
        'X1': [{'k': 'look', 't': T['pass1'], 'at': 'O3', 'b': 0.15}],
        'X2': [{'k': 'look', 't': r3(T['use1']), 'at': 'O3', 'b': 0.15}],
        'X5': [{'k': 'look', 't': r3(T['use1']), 'at': 'O3', 'b': 0.15}],
        'X3': [{'k': 'look', 't': r3(T['use2'] + 0.3), 'at': 'O3', 'b': 0.15}],
        'O2': [{'k': 'look', 't': r3(T['o2corner'] + 0.2), 'at': 'ball', 'b': 0.2}]}

PLAYERS = [
    ('O1', 'O', 'PG: starts with the ball at the top, passes to O3, SCREEN 1 on X1 (middle side), holds'),
    ('O2', 'O', 'SG: right wing -> right corner (exchange with O4); corner shooter, baseline cutter in read 3'),
    ('O3', 'O', 'SF: left wing, catches, uses BOTH ball screens with the dribble, attacks the right side, reads X3'),
    ('O4', 'O', 'PF: right corner -> up (exchange with O2), SCREEN 2 on X2, holds'),
    ('O5', 'O', 'C: left dunker spot -> into the lane, SCREEN 3 (blind) on X5, holds'),
    ('X1', 'X', 'Zone 2-1-2: top left (first line)'), ('X2', 'X', 'Zone 2-1-2: top right (first line)'),
    ('X3', 'X', 'Zone 2-1-2: low right (second line) - the defender with two threats'),
    ('X4', 'X', 'Zone 2-1-2: low left (second line)'), ('X5', 'X', 'Zone 2-1-2: middle')]

BASE = {'turnSteps': True, 'turnStepsThr': 0.3, 'turnStepsAccel': 1.2, 'courtLook': {'matte': 1.0}, 'squareUp': True, 'catchV2': 2,
        'handBallClear': True, 'v33': 'compile', 'realism': 3, 'v4': True, 'motionTune': {'capLeg': 0.93}, 'kitSet': 'iqfull',
        'garment': 'straps', 'v33look': 2, 'v33shotRecover': 'relaxed', 'v33arms2': True, 'calmArms': True, 'screens': [],
        'concept': 'zone-offence-triple-screen-overload',
        'defence': 'zone 2-1-2 (reference), five numbered defenders with zone areas, no man assignments',
        'source': 'Third-party whiteboard explainer (analysed only, never reused); E2A reconstruction, FIBA court.'}
SCREEN_REF = [
    {'n': 1, 'screener': 'O1', 'on': 'X1', 'spot': SCR1, 'kind': 'ball screen', 'side': "X1's middle side (between X1 and the ball's path)"},
    {'n': 2, 'screener': 'O4', 'on': 'X2', 'spot': SCR2, 'kind': 'ball screen', 'side': "X2's right side"},
    {'n': 3, 'screener': 'O5', 'on': 'X5', 'spot': SCR3, 'kind': 'blind screen', 'side': "behind / right of X5 (outside his field of vision)"}]


def build(branch):
    tr = copy.deepcopy(COMMON); T = dict(CT); act = common_actions(); v33 = copy.deepcopy(V33X)
    D = T['decide']
    # O3's last keyframes after the decision differ per read; ball held with the dribble until the read
    if branch == 'shoot':
        # READ 1: X3 stays with the corner (drops to O2's side) -> O3 rises up from his arrival spot (long two)
        x3s, _ = run([X3_D, (4.75, 2.85)], r3(D + 0.05), v=2.6, acc=5.0, dec=5.0)
        tr['X3'] = cut_after(tr['X3'], D) + [[D, *X3_D]] + x3s[1:]
        GA = r3(T['o3end'] + 0.05); REL = r3(GA + 0.62); MAKE = r3(REL + 1.0); DUR = r3(MAKE + 1.4)
        tr['O3'] = hold(tr['O3'], DUR, O3_END)
        # X2 recovers and contests LATE (arrives after the release); X1 recovers to the top
        x2s, _ = run([tr['X2'][-1][1:3], (3.0, 5.95)], r3(T['x2rec'] + 0.25), v=3.4, acc=6.0, dec=6.0)
        tr['X2'] = tr['X2'] + x2s[1:]
        ball_tail = [{'type': 'hold', 'player': 'O3', 'from': r3(GA - 0.4), 'to': REL},
                     {'type': 'shot', 'player': 'O3', 't0': REL, 't1': MAKE, 'make': True, 'three': False}]
        act['O3'] += [{'type': 'face', 'from': r3(T['o3end'] - 0.3), 'to': MAKE, 'face': 'rim'}, {'type': 'celebrate', 'from': r3(MAKE + 0.3), 'to': r3(MAKE + 0.95)}]
        act['X2'] += [{'type': 'contest', 'from': r3(REL - 0.05), 'to': MAKE, 'face': 'O3'}]
        marks = {'gather': GA, 'release': REL, 'make': MAKE}
        claims = [{'type': 'far', 'a': 'X3', 'b': 'O3', 'at': 'release', 'min': 2.4, 'says': 'If he stays with the corner, take the shot'},
                  {'type': 'open', 'player': 'O3', 'at': 'release', 'min': 1.8, 'says': 'open shot window'}]
        title = 'Triple Screen Zone Overload - READ 1: X3 stays with the corner -> O3 pull-up shot'
    elif branch == 'kick':
        # READ 2: X3 steps up to O3 -> O3 attacks his inside shoulder (2 dribbles) to fix him -> kick to O2 in the corner, three
        X3_UP = (2.75, 4.1)
        x3k, T3 = run([X3_D, X3_UP], r3(D - 0.05), v=3.6, acc=7.0, dec=8.0)
        DRV = smooth([O3_END, (3.9, 5.3), (3.5, 5.05)], 1)
        o3k, T['drive'] = run(DRV, r3(T['o3end'] + 0.05), v=3.0, acc=6.0, dec=7.0)
        PASS = r3(T['drive'] - 0.05); CATCH = r3(PASS + 0.66)
        REL = r3(CATCH + 0.72); MAKE = r3(REL + 1.07); DUR = r3(MAKE + 1.4)
        tr['O3'] = hold(tr['O3'] + o3k[1:], DUR)
        # X3 sees the pass, recovers to the corner, closes out late
        x3r, T['x3late'] = run(smooth([X3_UP, (3.55, 3.0), (5.55, 2.05)], 1), r3(PASS + 0.36), v=5.0, acc=7.5, dec=7.0)
        tr['X3'] = cut_after(tr['X3'], D) + [[D, *X3_D]] + x3k[1:] + hold([], r3(PASS + 0.36), X3_UP) + x3r[1:]
        # X5 tries to rotate to the block after the screen; X2 sinks onto the driver
        x2k, _ = run([tr['X2'][-1][1:3], (3.0, 5.4)], r3(T['x2rec'] + 0.05), v=3.2, acc=6.0, dec=6.0)
        tr['X2'] = tr['X2'] + x2k[1:]
        tr['O2'] = hold(tr['O2'], DUR, O2_CORNER)
        ball_tail = [{'type': 'hold', 'player': 'O3', 'from': r3(T['o3end'] - 0.2), 'to': PASS, 'dribble': True},
                     {'type': 'pass', 'from': 'O3', 'to': 'O2', 't0': PASS, 't1': CATCH, 'style': 'chest', 'eyes': 0.35, 'ballistic': True},
                     {'type': 'hold', 'player': 'O2', 'from': CATCH, 'to': REL},
                     {'type': 'shot', 'player': 'O2', 't0': REL, 't1': MAKE, 'make': True, 'three': True}]
        act['O3'] += [{'type': 'face', 'from': r3(T['o3end'] - 0.3), 'to': PASS, 'face': 'X3'}, {'type': 'face', 'from': r3(PASS + 0.1), 'to': DUR, 'face': 'ball'}]
        act['O2'] = [{'type': 'face', 'from': 0.0, 'to': r3(CATCH - 0.5), 'face': 'ball'}, {'type': 'catchReady', 'from': r3(CATCH - 0.5), 'to': r3(CATCH + 0.02), 'face': 'O3'},
                     {'type': 'face', 'from': r3(CATCH + 0.06), 'to': MAKE, 'face': 'rim'}, {'type': 'celebrate', 'from': r3(MAKE + 0.25), 'to': r3(MAKE + 0.95)}]
        act['X3'] = [{'type': 'stance', 'from': 0.0, 'to': r3(PASS + 0.1), 'face': 'ball'}, {'type': 'closeout', 'from': r3(PASS + 0.15), 'to': r3(REL - 0.08), 'face': 'O2'},
                     {'type': 'contest', 'from': r3(REL - 0.06), 'to': MAKE, 'face': 'O2'}]
        v33['O3'].append({'k': 'look', 't': r3(PASS - 0.4), 'at': 'O2', 'b': 0.2})
        marks = {'x3up': T3, 'drive': T['drive'], 'pass': PASS, 'catch': CATCH, 'release': REL, 'make': MAKE, 'x3late': T['x3late']}
        claims = [{'type': 'near', 'a': 'X3', 'b': 'O3', 'at': 'pass', 'max': 1.6, 'says': 'If he steps up, draw him in'},
                  {'type': 'far', 'a': 'X3', 'b': 'O2', 'at': 'catch', 'min': 2.3, 'says': 'and find the corner'},
                  {'type': 'behind_arc', 'player': 'O2', 'at': 'release', 'says': 'corner three'}]
        title = 'Triple Screen Zone Overload - READ 2: X3 steps up -> O3 fixes him -> kick to the corner, three'
    else:
        # READ 3: X3 jumps O3 on the baseline side (shading the corner pass) and turns his back to O2 -> O2 cuts corner ->
        # short baseline area right of the lane (reference end spot) -> O3 one dribble to the middle, bounce pass -> layup
        X3_JUMP = (4.55, 4.7)
        x3j, T3 = run([X3_D, X3_JUMP], r3(D - 0.05), v=3.8, acc=7.0, dec=8.0)
        SIDE = smooth([O3_END, (3.95, 5.75), (3.5, 5.8)], 1)
        o3c, T['side'] = run(SIDE, r3(T['o3end'] + 0.05), v=2.4, acc=6.0, dec=7.0)
        CUT = smooth([O2_CORNER, (5.6, 1.55), (4.0, 1.75), (2.75, 1.8)], 1)
        _, dcut = run(CUT, 0.0, v=5.6, acc=7.5, dec=6.0)
        PASS = r3(T['side'] - 0.02)
        CATCH = r3(PASS + 0.62)
        T['cut'] = r3(CATCH + 0.05 - dcut)
        o2c, T['o2in'] = run(CUT, T['cut'], v=5.6, acc=7.5, dec=6.0)
        GA = r3(CATCH + 0.33); TK = r3(GA + 0.34); REL = r3(TK + AIR_UP - 0.035); MAKE = r3(REL + 0.40); LAND = r3(TK + 2 * AIR_UP); DUR = r3(MAKE + 1.4)
        tr['O2'] = cut_after(tr['O2'], T['cut'] - 0.01) + [[T['cut'], *O2_CORNER]] + o2c[1:] + [[GA, 2.15, 1.75], [TK, 1.55, 1.7], [r3(TK + AIR_UP), 1.15, 1.62], [LAND, 0.95, 1.55], [r3(LAND + 0.5), 1.0, 1.6], [DUR, 1.0, 1.6]]
        tr['O3'] = hold(tr['O3'] + o3c[1:], DUR)
        x3r, T['x3late'] = run(smooth([X3_JUMP, (4.1, 3.6), (3.0, 2.55)], 1), r3(PASS + 0.2), v=4.8, acc=7.0, dec=6.0)
        tr['X3'] = cut_after(tr['X3'], D) + [[D, *X3_D]] + x3j[1:] + hold([], r3(PASS + 0.2), X3_JUMP) + x3r[1:]
        # X4 helps across from the weak side (late), X5 recovers from the screen to the rim
        x4h, _ = run([tr['X4'][-1][1:3], (-0.3, 1.95), (0.25, 2.0)], r3(PASS + 0.05), v=4.5, acc=7.0, dec=7.0)
        tr['X4'] = tr['X4'] + x4h[1:]
        x5h, _ = run([tr['X5'][-1][1:3], (1.2, 2.8)], r3(max(T['x5rec'], PASS) + 0.05), v=3.4, acc=6.0, dec=6.0)
        tr['X5'] = tr['X5'] + x5h[1:]
        ball_tail = [{'type': 'hold', 'player': 'O3', 'from': r3(T['o3end'] - 0.2), 'to': PASS, 'dribble': True},
                     {'type': 'pass', 'from': 'O3', 'to': 'O2', 't0': PASS, 't1': CATCH, 'style': 'bounce', 'eyes': 0.35, 'ballistic': True, 'lead': True},
                     {'type': 'hold', 'player': 'O2', 'from': CATCH, 'to': REL},
                     {'type': 'layup', 'player': 'O2', 't0': REL, 't1': MAKE, 'make': True, 'hand': 0, 'H': H}]
        act['O3'] += [{'type': 'face', 'from': r3(T['o3end'] - 0.3), 'to': PASS, 'face': 'X3'}, {'type': 'face', 'from': r3(PASS + 0.1), 'to': DUR, 'face': 'ball'}]
        act['O2'] = [{'type': 'face', 'from': 0.0, 'to': r3(CATCH - 0.45), 'face': 'ball'}, {'type': 'catchReady', 'from': r3(CATCH - 0.45), 'to': r3(CATCH + 0.02), 'face': 'O3'},
                     {'type': 'face', 'from': r3(CATCH + 0.03), 'to': r3(MAKE + 0.4), 'face': 'rim'}, {'type': 'celebrate', 'from': r3(MAKE + 0.55), 'to': r3(MAKE + 1.2)}]
        act['X3'] = [{'type': 'stance', 'from': 0.0, 'to': r3(PASS + 0.15), 'face': 'ball'}, {'type': 'stance', 'from': r3(PASS + 0.2), 'to': DUR, 'face': 'O2'}]
        act['X4'] = [{'type': 'stance', 'from': 0.0, 'to': r3(PASS), 'face': 'ball'}, {'type': 'help', 'from': r3(PASS + 0.05), 'to': r3(REL - 0.12), 'face': 'O2'},
                     {'type': 'contest', 'from': r3(REL - 0.1), 'to': r3(MAKE + 0.2), 'face': 'O2'}]
        v33['O3'].append({'k': 'look', 't': r3(PASS - 0.45), 'at': 'O2', 'b': 0.2})
        v33['O2'].append({'k': 'look', 't': r3(T['cut'] - 0.35), 'at': 'X3', 'b': 0.2})
        marks = {'x3up': T3, 'cut': T['cut'], 'pass': PASS, 'catch': CATCH, 'gather': GA, 'takeoff': TK, 'release': REL, 'make': MAKE, 'x3late': T['x3late']}
        claims = [{'type': 'near', 'a': 'X3', 'b': 'O3', 'at': 'pass', 'max': 1.7, 'says': 'X3 jumps the ball'},
                  {'type': 'far', 'a': 'X3', 'b': 'O2', 'at': 'catch', 'min': 2.3, 'says': 'If the baseline opens up, hit the cutter'},
                  {'type': 'near_rim', 'player': 'O2', 'at': 'release', 'max': 1.5, 'says': 'finish at the rim'}]
        title = 'Triple Screen Zone Overload - READ 3: X3 jumps the ball -> O2 baseline cut, bounce pass, layup'
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': T['pass1']},
            {'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': T['pass1'], 't1': T['catch1'], 'style': 'chest', 'eyes': 0.45, 'ballistic': True},
            {'type': 'hold', 'player': 'O3', 'from': T['catch1'], 'to': r3(T['o3go'] - 0.05)},
            {'type': 'hold', 'player': 'O3', 'from': r3(T['o3go'] - 0.05), 'to': ball_tail[0]['from'], 'dribble': True}] + ball_tail
    for k in IDS:
        tr[k] = [w for w in tr[k] if w[0] <= DUR + 1e-6]
        tr[k].sort(key=lambda w: w[0])
        ded = [tr[k][0]]
        for w in tr[k][1:]:
            if w[0] - ded[-1][0] > 1e-3:
                ded.append(w)
            else:
                ded[-1] = w
        tr[k] = [list(w) for w in ded]
        if tr[k][-1][0] < DUR:
            tr[k].append([DUR, tr[k][-1][1], tr[k][-1][2]])
    marks = {**{k: r3(v) for k, v in T.items()}, **marks, 'start': 0.0, 'end': DUR}
    common_claims = [
        {'type': 'near', 'a': 'O1', 'b': 'X1', 'at': 'bump1', 'max': 0.95, 'says': 'one screens the first top defender'},
        {'type': 'near', 'a': 'O4', 'b': 'X2', 'at': 'bump2', 'max': 0.95, 'says': 'four screens the second top defender'},
        {'type': 'near', 'a': 'O5', 'b': 'X5', 'at': 'bump3', 'max': 0.95, 'says': 'five screens the middle defender'},
        {'type': 'near', 'a': 'X3', 'b': 'O3', 'at': 'decide', 'max': 3.0, 'says': 'Now the low defender has two threats (ball)'},
        {'type': 'near', 'a': 'X3', 'b': 'O2', 'at': 'decide', 'max': 3.6, 'says': 'Now the low defender has two threats (corner)'}]
    p = {'id': 'tsz-' + branch, 'title': title, 'duration': DUR, **BASE,
         'players': [{'id': x[0], 'team': x[1], 'role': x[2]} for x in PLAYERS],
         'tracks': tr, 'ball': ball, 'marks': marks, 'actions': act, 'v33extra': v33, 'claims': common_claims + claims,
         'screenRef': [{**s, 'spot': [r3(-s['spot'][0]), r3(s['spot'][1])]} for s in SCREEN_REF],
         'zone': {'type': '2-1-2 (reference)', 'first': ['X1', 'X2'], 'middle': ['X5'], 'second': ['X4', 'X3'],
                  'areas': {'X1': 'top left, first line', 'X2': 'top right, first line', 'X5': 'middle / high post',
                            'X4': 'low left, second line', 'X3': 'low right, second line'}},
         'notes': [f'Generated by tactical/specs/_gen-tsz.py (read {branch}); identical to the other reads up to marks.decide (ZONE_OVERLOAD_DECISION_STATE).']}
    for w in p['tracks'].values():          # ENGINE MIRROR: orbit yaw 0 draws +x on the LEFT
        for k in w:
            k[1] = round(-k[1], 3)
    return p


def decision_state(plays):
    p = plays[0]; t = p['marks']['decide']
    st = {'id': 'ZONE_OVERLOAD_DECISION_STATE', 't': t, 'engine_frame': 'x flipped (yaw 0: +x drawn on the LEFT), y = m from the baseline',
          'positions': {k: [r3(c) for c in at(p['tracks'][k], t)] for k in IDS},
          'velocities': {k: [r3((a - b) / 0.1) for a, b in zip(at(p['tracks'][k], t), at(p['tracks'][k], t - 0.1))] for k in IDS},
          'ball': 'O3 (live dribble)', 'screens': p['screenRef'],
          'shared_by': [q['id'] for q in plays]}
    for q in plays[1:]:
        for k in IDS:
            for a, b in zip(q['tracks'][k], p['tracks'][k]):
                if a[0] > t + 1e-6:
                    break
                assert a == b, ('reads differ before the decision', q['id'], k, a, b)
    return st


def main():
    plays = [build(b) for b in ('shoot', 'kick', 'cut')]
    for p in plays:
        json.dump(p, open(os.path.join(PLAYS, p['id'] + '.json'), 'w'), indent=1, ensure_ascii=False)
        print(p['id'], p['duration'], {k: v for k, v in p['marks'].items() if k in ('pass1', 'scr1Set', 'scr2Set', 'o3go', 'use1', 'use2', 'scr3Set', 'bump3', 'decide', 'pass', 'release', 'make')})
    st = decision_state(plays)
    out = os.path.join(HERE, '..', 'episodes', 'tsz')
    os.makedirs(out, exist_ok=True)
    json.dump(st, open(os.path.join(out, 'ZONE_OVERLOAD_DECISION_STATE.json'), 'w'), indent=1)
    print('screen use distances O3-O1 %.2f O3-O4 %.2f' % (d_use1, d_use2), 'decide', st['t'])


main()
