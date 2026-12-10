#!/usr/bin/env python3
"""E2A 2-1-2 WEAK-SIDE PIN & SKIP ("ONE SCREEN. TWO WAYS TO SCORE.") - owner brief 2026-12-10 (PROJECT ZONE BREAKER).
E2A_212_ZONE_BREAKER_MASTER: ONE common action up to PIN_SKIP_DECISION_STATE (= skip-pass release) and TWO reads from it.

Concept: SHIFT THE ZONE -> SCREEN THE RECOVERY -> ATTACK THE OPPOSITE SIDE. Adaptation to a 2-1-2 of the documented
"pin and skip" vs the 2-3 (coachesclipboard.net ZoneOffense: the weak-side post "stays opposite and back-screens
(pin-screens) the weakside low defender" while the ball is skipped to the weak-side corner). Not presented as a historic set.

Diagram coordinates: x lateral, NEGATIVE = picture LEFT (basket at the TOP, ball side RIGHT, weak side LEFT), y = metres
from the baseline; rim (0, 1.575). The engine (orbit yaw 0) draws +x on the LEFT, so x is flipped ONCE at the end.

Identities (owner, fixed): O1 PG top, O2 right-wing receiver, O3 weak-side shooter (left wing -> left corner), O4 high post,
O5 weak-side screener (low left). X1 top left, X2 top right, X5 middle (high-post area, NOT a 2-3 centre), X3 low right,
X4 low left (the defender who has to recover).

Variant illustrated (documented in docs/TACTICAL_VALIDATION.md): ball to the right wing -> X2 takes the ball, X3 shows a help
step then returns low, X1 sinks to the middle/high post, X5 slides ball side to protect the post, X4 stays in the lane as
weak-side help (zone rule: the weak-side low man protects the rim until the ball comes to his side) -> a skip to the far
corner makes X4 recover the longest distance; O5's pin (blind screen, >= 1 normal step) sits on that recovery path.
  READ A (delayed): X4 meets the pin, loses ~0.3 s, goes over the top and closes out late -> contested corner three.
  READ B (recovers): X4 anticipates, fights over fast and closes out at the catch -> O3 does not force it; O5 spins to the
          block (screen-and-seal), bounce pass, layup before X3/X5 arrive (the window is shown as conditional).

  python3 tactical/specs/_gen-zb212.py -> tactical/plays/zb212-three.json, zb212-inside.json + episodes/zb212/PIN_SKIP_DECISION_STATE.json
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


IDS = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']
# ------------------------------------------------------------------ starting spots (diagram coords)
S0 = {'O1': (0.0, 9.05), 'O2': (5.35, 6.75), 'O3': (-5.35, 6.75), 'O4': (0.55, 6.05), 'O5': (-3.05, 1.2),
      'X1': (-1.95, 7.25), 'X2': (1.95, 7.25), 'X5': (0.05, 4.95), 'X3': (2.85, 2.25), 'X4': (-2.85, 2.25)}
O3_CORNER = (-6.85, 1.05)       # behind the corner line (|x| >= 6.6), inside the sideline (7.5)
X4_HELP = (-1.35, 2.3)          # weak-side low help spot (lane line) once the ball is on the right wing
PIN_GAP = 1.08                  # blind screen: >= one normal step from X4 when set (FIBA 33.7: outside the field of vision)
_u = ((O3_CORNER[0] - X4_HELP[0]), (O3_CORNER[1] - X4_HELP[1])); _n = math.hypot(*_u); _u = (_u[0] / _n, _u[1] / _n)
PIN = (r3(X4_HELP[0] + _u[0] * PIN_GAP), r3(X4_HELP[1] + _u[1] * PIN_GAP))   # ON X4's recovery line to the corner

T, tr = {}, {}
# ---- PHASE 0 "passing around the zone" (hook A problem): O1 -> O3 -> O1, the zone shifts and resets, no advantage -------
T['p0'] = 0.25; T['c0'] = r3(T['p0'] + 0.62)
T['p1'] = r3(T['c0'] + 0.55); T['c1'] = r3(T['p1'] + 0.62)
T['pass1'] = r3(T['c1'] + 0.9); T['catch1'] = r3(T['pass1'] + 0.66)          # THE KEY PASS: O1 -> O2, right wing
tr['O1'] = [[0.0, *S0['O1']], [0.25, *S0['O1']], [T['p1'], -0.25, 9.0], [T['c1'], -0.1, 9.1], [r3(T['pass1'] + 0.05), -0.05, 9.1], [r3(T['pass1'] + 0.45), 0.6, 9.15]]
o1b, _ = run([(0.6, 9.15), (1.0, 9.08), (1.35, 8.95)], r3(T['pass1'] + 0.5), v=2.2, acc=4.0, dec=4.0)   # slide behind the pass (safety / reversal outlet)
tr['O1'] += o1b[1:]
tr['O3'] = [[0.0, *S0['O3']], [0.3, -5.45, 6.85], [T['c0'], -5.4, 6.95], [T['p1'], -5.3, 6.95], [r3(T['p1'] + 0.6), -5.35, 6.8]]
tr['O2'] = [[0.0, *S0['O2']], [r3(T['pass1'] - 0.55), 5.45, 6.9], [r3(T['pass1'] - 0.2), 5.6, 6.95], [T['catch1'], 5.5, 6.85]]  # v-step to meet the pass
# zone follows the ball (no man chase): ball left -> X1 out, X2 middle, X5 slides; ball back to the top -> reset
tr['X1'] = [[0.0, *S0['X1']], [r3(T['p0'] + 0.15), -2.1, 7.2], [r3(T['c0'] + 0.1), -3.9, 7.1], [r3(T['p1'] + 0.25), -3.1, 6.85], [r3(T['c1'] + 0.2), -1.95, 7.4]]
tr['X2'] = [[0.0, *S0['X2']], [r3(T['p0'] + 0.25), 1.8, 7.2], [r3(T['c0'] + 0.3), 0.15, 6.85], [r3(T['p1'] + 0.35), 0.4, 6.9], [r3(T['c1'] + 0.3), 1.85, 7.2]]
tr['X5'] = [[0.0, *S0['X5']], [r3(T['p0'] + 0.3), 0.0, 4.95], [r3(T['c0'] + 0.35), -1.1, 4.7], [r3(T['p1'] + 0.4), -0.9, 4.75], [r3(T['c1'] + 0.35), 0.1, 5.0]]
tr['X4'] = [[0.0, *S0['X4']], [r3(T['p0'] + 0.3), -2.85, 2.25], [r3(T['c0'] + 0.4), -3.35, 2.45], [r3(T['p1'] + 0.4), -3.2, 2.4], [r3(T['c1'] + 0.4), -2.75, 2.25]]
tr['X3'] = [[0.0, *S0['X3']], [r3(T['p0'] + 0.35), 2.85, 2.25], [r3(T['c0'] + 0.45), 1.8, 2.2], [r3(T['p1'] + 0.45), 1.95, 2.2], [r3(T['c1'] + 0.45), 2.75, 2.25]]
tr['O4'] = [[0.0, *S0['O4']], [T['c0'], -0.35, 6.0], [T['c1'], 0.4, 6.05]]
tr['O5'] = [[0.0, *S0['O5']], [T['c0'], -3.25, 1.1], [T['c1'], -3.1, 1.2]]
# ---- PHASE 1 SHIFT THE ZONE: O1 -> O2 (right wing). X2 takes the ball, X3 shows help then returns, X1 sinks middle,
#      X5 slides ball side (post), X4 drops into the lane as weak-side help.
x2a, T['x2on'] = run([tr['X2'][-1][1:3], (3.0, 7.4), (4.5, 7.65)], r3(T['pass1'] + 0.1), v=4.6, acc=7.0, dec=7.5)
tr['X2'] += x2a[1:]
x1a, _ = run([tr['X1'][-1][1:3], (-1.2, 7.0), (-0.35, 6.45)], r3(T['pass1'] + 0.2), v=2.8, acc=5.0, dec=5.0)
tr['X1'] += x1a[1:]
x5a, _ = run([tr['X5'][-1][1:3], (0.9, 4.6), (1.6, 4.0)], r3(T['pass1'] + 0.25), v=2.4, acc=4.5, dec=4.5)
tr['X5'] += x5a[1:]
x3a, T['x3show'] = run([tr['X3'][-1][1:3], (3.45, 3.05)], r3(T['pass1'] + 0.3), v=2.6, acc=5.0, dec=6.0)
x3b, _ = run([(3.45, 3.05), (2.95, 2.3)], r3(T['x3show'] + 0.35), v=2.0, acc=4.0, dec=4.0)
tr['X3'] += x3a[1:] + hold([], r3(T['x3show'] + 0.35), (3.45, 3.05)) + x3b[1:]
x4a, T['x4help'] = run([tr['X4'][-1][1:3], (-2.1, 2.3), X4_HELP], r3(T['pass1'] + 0.35), v=2.2, acc=4.0, dec=4.0)
tr['X4'] += x4a[1:]
# O2 credible triple threat: catch, square up, jab (drive threat) and rip back, eyes on O4, then the skip
tr['O2'] += [[r3(T['catch1'] + 0.35), 5.45, 6.8], [r3(T['catch1'] + 0.75), 5.05, 6.5], [r3(T['catch1'] + 1.05), 5.15, 6.6], [r3(T['catch1'] + 1.45), 5.4, 6.75]]
# ---- PHASE 2 OCCUPY THE MIDDLE: O4 flashes to the ball-side elbow facing O2 (real inside pass option, X5/X1 must respect it)
o4a, T['o4flash'] = run([tr['O4'][-1][1:3], (1.25, 5.85), (1.95, 5.55)], r3(T['catch1'] - 0.1), v=3.2, acc=5.5, dec=6.0)
tr['O4'] += o4a[1:]
# ---- O3 drops to the far corner while the defence watches the ball
O3_PATH = smooth([tr['O3'][-1][1:3], (-6.2, 5.6), (-6.85, 3.6), (-6.95, 2.0), O3_CORNER], 2)
o3a, T['o3corner'] = run(O3_PATH, r3(T['catch1'] - 0.05), v=4.4, acc=5.5, dec=5.0)
tr['O3'] += o3a[1:]
# ---- PHASE 3 THE PIN: O5 walks into X4's recovery line, decelerates and plants (feet set, still) BEFORE the skip
O5_PATH = smooth([tr['O5'][-1][1:3], (-2.95, 1.55), PIN], 1)
_, d5 = run(O5_PATH, 0.0, v=2.4, acc=4.0, dec=3.6)
T['pinSet'] = r3(T['catch1'] + 1.05)
o5a, _ = run(O5_PATH, r3(T['pinSet'] - d5), v=2.4, acc=4.0, dec=3.6)
tr['O5'] = hold(tr['O5'], o5a[0][0]) + o5a[1:]
# ---- PHASE 4 THE SKIP: overhead pass O2 -> O3 (over the top line), released once the pin is set and O3 is ready
T['skip'] = r3(max(T['pinSet'] + 0.55, T['o3corner'] + 0.2, T['catch1'] + 1.55))   # PIN_SKIP_DECISION_STATE
T['skipCatch'] = r3(T['skip'] + 1.02)
T['decide'] = T['skip']
COMMON = copy.deepcopy(tr)
CT = dict(T)
SKIP_ARC = 3.45          # apex height (m) of the overhead skip: over the top line's reach, not a lob


def common_actions():
    return {
        'O1': [{'type': 'face', 'from': 0.0, 'to': T['p0'], 'face': 'O3'},
               {'type': 'face', 'from': r3(T['p0'] + 0.05), 'to': r3(T['c1'] - 0.5), 'face': 'ball'},
               {'type': 'catchReady', 'from': r3(T['c1'] - 0.45), 'to': r3(T['c1'] + 0.02), 'face': 'O3'},
               {'type': 'face', 'from': r3(T['c1'] + 0.02), 'to': 40.0, 'face': 'ball'}],
        'O2': [{'type': 'catchReady', 'from': r3(T['catch1'] - 0.5), 'to': r3(T['catch1'] + 0.02), 'face': 'O1'},
               {'type': 'face', 'from': r3(T['catch1'] + 0.05), 'to': r3(T['catch1'] + 0.7), 'face': 'rim'},
               {'type': 'face', 'from': r3(T['catch1'] + 0.75), 'to': r3(T['skip'] - 0.35), 'face': 'O4'},
               {'type': 'face', 'from': r3(T['skip'] - 0.3), 'to': 40.0, 'face': 'O3'}],
        'O3': [{'type': 'catchReady', 'from': r3(T['c0'] - 0.45), 'to': r3(T['c0'] + 0.02), 'face': 'O1'},
               {'type': 'face', 'from': r3(T['c0'] + 0.05), 'to': r3(T['skip'] - 0.45), 'face': 'ball'},
               {'type': 'catchReady', 'from': r3(T['skip'] - 0.4), 'to': r3(T['skipCatch'] + 0.02), 'face': 'O2'}],
        'O4': [{'type': 'face', 'from': 0.0, 'to': 40.0, 'face': 'ball'}],
        'O5': [{'type': 'face', 'from': 0.0, 'to': r3(T['pinSet'] - 0.4), 'face': 'ball'},
               {'type': 'screen', 'from': T['pinSet'], 'to': r3(T['skip'] + 0.7), 'face': 'X4'}],
        'X1': [{'type': 'stance', 'from': 0.0, 'to': 40.0, 'face': 'ball'}],
        'X2': [{'type': 'stance', 'from': 0.0, 'to': r3(T['x2on'] - 0.3), 'face': 'ball'},
               {'type': 'closeout', 'from': r3(T['x2on'] - 0.3), 'to': r3(T['x2on'] + 0.1), 'face': 'O2'},
               {'type': 'stance', 'from': r3(T['x2on'] + 0.15), 'to': 40.0, 'face': 'O2'}],
        'X3': [{'type': 'stance', 'from': 0.0, 'to': 40.0, 'face': 'ball'}],
        'X4': [{'type': 'stance', 'from': 0.0, 'to': 40.0, 'face': 'ball'}],
        'X5': [{'type': 'stance', 'from': 0.0, 'to': 40.0, 'face': 'ball'}],
    }


V33X = {'O2': [{'k': 'look', 't': r3(T['catch1'] + 0.8), 'at': 'O4', 'b': 0.2}, {'k': 'look', 't': r3(T['skip'] - 0.35), 'at': 'O3', 'b': 0.2}],
        'O3': [{'k': 'look', 't': r3(T['o3corner'] - 0.4), 'at': 'ball', 'b': 0.2}],
        'O5': [{'k': 'look', 't': r3(T['pinSet'] - 0.6), 'at': 'X4', 'b': 0.2}],
        'X4': [{'k': 'look', 't': r3(T['catch1'] + 0.2), 'at': 'O2', 'b': 0.15}],
        'X5': [{'k': 'look', 't': r3(T['o4flash'] - 0.2), 'at': 'O4', 'b': 0.15}],
        'X1': [{'k': 'look', 't': r3(T['o4flash']), 'at': 'O4', 'b': 0.15}]}

PLAYERS = [
    ('O1', 'O', 'PG: ball at the top, swings O3 and back, then the key pass to O2; slides behind as the outlet'),
    ('O2', 'O', 'right-wing receiver: catch, square up, jab (drive/shot threat), looks at O4, throws the SKIP'),
    ('O3', 'O', 'weak-side shooter: left wing -> left corner (behind the line); shoots (read A) or passes inside (read B)'),
    ('O4', 'O', 'high-post threat: flashes to the ball-side elbow facing O2 (real inside option, occupies X5/X1)'),
    ('O5', 'O', "weak-side screener: low left -> PIN on X4's recovery line (blind, set early); seals to the block in read B"),
    ('X1', 'X', 'Zone 2-1-2: top left (first line) - sinks to the middle on the wing catch'),
    ('X2', 'X', 'Zone 2-1-2: top right (first line) - takes the ball on the wing'),
    ('X5', 'X', 'Zone 2-1-2: MIDDLE (high-post area) - protects the post, rotates to the paint on the skip'),
    ('X3', 'X', 'Zone 2-1-2: low right - shows help on the wing, returns low, slides to the rim on the skip'),
    ('X4', 'X', 'Zone 2-1-2: low left - weak-side help, has to recover to the corner on the skip (the screened defender)')]

BASE = {'turnSteps': True, 'turnStepsThr': 0.3, 'turnStepsAccel': 1.2, 'courtLook': {'matte': 1.0}, 'squareUp': True, 'catchV2': 2,
        'handBallClear': True, 'v33': 'compile', 'realism': 3, 'v4': True, 'motionTune': {'capLeg': 0.93}, 'kitSet': 'iqfull',
        'garment': 'straps', 'v33look': 2, 'v33shotRecover': 'relaxed', 'v33arms2': True, 'calmArms': True, 'screens': [],
        'concept': 'zone-offence-weak-side-pin-and-skip', 'noCeiling': True,
        'defence': 'zone 2-1-2 (two up, middle at the high post, two low), zone areas, no man assignments',
        'source': 'E2A adaptation of the pin-and-skip zone concept (coachesclipboard.net) to a 2-1-2; FIBA court.'}
SCREEN_REF = [{'n': 1, 'screener': 'O5', 'on': 'X4', 'spot': PIN, 'kind': 'pin (blind) screen',
               'side': "X4's corner side, on his recovery line to O3 (outside his field of vision, >= 1 normal step)"}]


def build(branch):
    tr = copy.deepcopy(COMMON); T = dict(CT); act = common_actions(); v33 = copy.deepcopy(V33X)
    D = T['decide']; SC = T['skipCatch']
    tr['O2'] = hold(tr['O2'], D, (5.4, 6.75))
    # skip flight: everybody reacts during the flight (no waiting for the catch)
    # X3 (now weak-side low) slides to the rim, X5 rotates from the post to the paint, X1 drops to the left elbow,
    # X2 sinks off O2 toward the middle (ball left his side)
    x3s, _ = run([tr['X3'][-1][1:3], (1.85, 2.05), (0.95, 1.9)], r3(D + 0.12), v=3.4, acc=6.0, dec=6.0)
    tr['X3'] = hold(tr['X3'], r3(D + 0.12)) + x3s[1:]
    x5s, _ = run([tr['X5'][-1][1:3], (0.95, 3.4), (0.15, 2.75)], r3(D + 0.15), v=3.6, acc=6.5, dec=6.0)
    tr['X5'] = hold(tr['X5'], r3(D + 0.15)) + x5s[1:]
    x1s, _ = run([tr['X1'][-1][1:3], (-1.6, 6.0), (-2.6, 5.5)], r3(D + 0.15), v=3.8, acc=6.5, dec=6.0)
    tr['X1'] = hold(tr['X1'], r3(D + 0.15)) + x1s[1:]
    x2s, _ = run([tr['X2'][-1][1:3], (3.4, 7.0), (2.3, 6.3)], r3(D + 0.25), v=2.8, acc=5.0, dec=5.0)
    tr['X2'] = hold(tr['X2'], r3(D + 0.25)) + x2s[1:]
    tr['O3'] = hold(tr['O3'], SC, O3_CORNER)
    X4_0 = tr['X4'][-1][1:3]
    if branch == 'three':
        # READ A: X4 reacts on the release, runs INTO the pin (contact), loses ~0.3 s with moving feet, goes over the top
        # (compact path around O5's body) and closes out LATE: the shot is contested, not wide open.
        BUMP = (r3(PIN[0] + 0.62), r3(PIN[1] + 0.12))
        xa, T['bump'] = run([X4_0, BUMP], r3(D + 0.08), v=3.4, acc=7.0, dec=6.0, v1=0.6)
        FIGHT = (r3(PIN[0] + 0.48), r3(PIN[1] + 0.4))
        xb, T['fight'] = run([BUMP, FIGHT], T['bump'], v=1.0, acc=4.0, dec=4.0, v0=0.6, v1=0.6)   # contact ~0.25 s, feet keep moving
        REC = smooth([FIGHT, (PIN[0] + 0.05, PIN[1] + 0.72), (PIN[0] - 0.7, PIN[1] + 0.55), (-4.6, 2.0), (-5.85, 1.85)], 2)
        xc, T['x4close'] = run(REC, T['fight'], v=7.0, acc=8.0, dec=7.5, v0=0.6)
        tr['X4'] = hold(tr['X4'], r3(D + 0.08)) + xa[1:] + xb[1:] + xc[1:]
        GA = SC; REL = r3(SC + 0.7); MAKE = r3(REL + 1.08); DUR = r3(MAKE + 1.5)
        tr['O3'] = hold(tr['O3'], DUR, O3_CORNER)
        tr['O5'] = hold(tr['O5'], r3(T['fight'] + 0.15), PIN) + [[r3(T['fight'] + 0.8), r3(PIN[0] + 0.35), r3(PIN[1] - 0.2)], [DUR, r3(PIN[0] + 0.35), r3(PIN[1] - 0.2)]]
        ball_tail = [{'type': 'hold', 'player': 'O3', 'from': SC, 'to': REL},
                     {'type': 'shot', 'player': 'O3', 't0': REL, 't1': MAKE, 'make': True, 'three': True, 'contested': True}]
        act['O3'] += [{'type': 'face', 'from': r3(SC + 0.04), 'to': MAKE, 'face': 'rim'}, {'type': 'celebrate', 'from': r3(MAKE + 0.3), 'to': r3(MAKE + 0.95)}]
        act['X4'] = [{'type': 'stance', 'from': 0.0, 'to': T['bump'], 'face': 'ball'},
                     {'type': 'bump', 'from': T['bump'], 'to': r3(T['bump'] + 0.25), 'face': 'O5'},
                     {'type': 'closeout', 'from': r3(T['fight'] + 0.05), 'to': r3(REL - 0.06), 'face': 'O3'},
                     {'type': 'contest', 'from': r3(REL - 0.05), 'to': MAKE, 'face': 'O3'}]
        act['O5'] = [{'type': 'face', 'from': 0.0, 'to': r3(T['pinSet'] - 0.4), 'face': 'ball'},
                     {'type': 'screen', 'from': T['pinSet'], 'to': r3(T['fight'] + 0.1), 'face': 'X4'},
                     {'type': 'face', 'from': r3(T['fight'] + 0.15), 'to': DUR, 'face': 'ball'}]
        marks = {'bump': T['bump'], 'fight': T['fight'], 'x4close': T['x4close'], 'gather': GA, 'release': REL, 'make': MAKE}
        claims = [{'type': 'far', 'a': 'X4', 'b': 'O3', 'at': 'skipCatch', 'min': 2.3, 'says': 'the screen buys time: X4 is late at the catch'},
                  {'type': 'open', 'player': 'O3', 'at': 'release', 'min': 1.1, 'says': 'small but real shot window (contested late)'}]
        title = '2-1-2 Pin & Skip - READ A: X4 delayed by the pin -> corner three (late contest)'
    else:
        # READ B: X4 reads O2's eyes, leaves EARLY (anticipation), brushes the pin, takes a tight path over it and closes
        # out under control at the catch -> no shot. O5 has just been 'run over the top': he spins (reverse pivot) and
        # seals to the block; bounce pass along the baseline; layup while X3/X5 are still arriving.
        BUMP = (r3(PIN[0] + 0.6), r3(PIN[1] + 0.2))
        xa, T['bump'] = run([X4_0, BUMP], r3(D + 0.02), v=3.8, acc=8.0, dec=6.0, v1=0.8)       # reacts on the release, decisive
        REC = smooth([BUMP, (PIN[0] + 0.12, PIN[1] + 0.68), (PIN[0] - 0.6, PIN[1] + 0.5), (-4.6, 2.05), (-6.15, 1.9)], 2)
        xc, T['x4close'] = run(REC, r3(T['bump'] + 0.04), v=7.2, acc=8.0, dec=8.0, v0=0.8)      # brushes the pin (~0.05 s), tight path over it
        tr['X4'] = hold(tr['X4'], r3(D + 0.02)) + xa[1:] + xc[1:]
        PASS = r3(SC + 0.64); CATCH = r3(PASS + 0.58)
        SEAL = (-1.3, 1.3)
        o5s, T['seal'] = run(smooth([PIN, (PIN[0] + 0.35, PIN[1] - 0.25), SEAL], 1), r3(T['bump'] + 0.2), v=3.4, acc=6.0, dec=6.0)
        GA = r3(CATCH + 0.06); TK = r3(GA + 0.26); REL = r3(TK + AIR_UP - 0.035); MAKE = r3(REL + 0.42); LAND = r3(TK + 2 * AIR_UP); DUR = r3(MAKE + 1.5)
        tr['O5'] = hold(tr['O5'], r3(T['bump'] + 0.2), PIN) + o5s[1:] + [[GA, -1.15, 1.5], [TK, -0.85, 1.55], [r3(TK + AIR_UP), -0.55, 1.6], [LAND, -0.45, 1.6], [DUR, -0.5, 1.65]]
        # X4 stays with O3 (closeout -> stance), late turn to the pass
        tr['X4'] = hold(tr['X4'], DUR)
        tr['O3'] = hold(tr['O3'], DUR, O3_CORNER)
        # help arrives LATE: X3 from the right block, X5 from the paint -> contest the layup, cannot stop it
        x3h, _ = run([tr['X3'][-1][1:3], (0.45, 1.75)], r3(PASS + 0.2), v=3.6, acc=6.0, dec=6.0)
        tr['X3'] = tr['X3'] + x3h[1:]
        x5h, _ = run([tr['X5'][-1][1:3], (-0.3, 2.55)], r3(PASS + 0.15), v=3.4, acc=6.0, dec=6.0)
        tr['X5'] = tr['X5'] + x5h[1:]
        ball_tail = [{'type': 'hold', 'player': 'O3', 'from': SC, 'to': PASS},
                     {'type': 'pass', 'from': 'O3', 'to': 'O5', 't0': PASS, 't1': CATCH, 'style': 'bounce', 'eyes': 0.3, 'ballistic': True, 'lead': True},
                     {'type': 'hold', 'player': 'O5', 'from': CATCH, 'to': REL},
                     {'type': 'layup', 'player': 'O5', 't0': REL, 't1': MAKE, 'make': True, 'hand': 1, 'H': H, 'contested': True}]
        act['O3'] += [{'type': 'face', 'from': r3(SC + 0.04), 'to': PASS, 'face': 'X4'}, {'type': 'face', 'from': r3(PASS + 0.08), 'to': DUR, 'face': 'ball'}]
        act['O5'] = [{'type': 'face', 'from': 0.0, 'to': r3(T['pinSet'] - 0.4), 'face': 'ball'},
                     {'type': 'screen', 'from': T['pinSet'], 'to': r3(T['bump'] + 0.15), 'face': 'X4'},
                     {'type': 'catchReady', 'from': r3(CATCH - 0.45), 'to': r3(CATCH + 0.02), 'face': 'O3'},
                     {'type': 'face', 'from': r3(CATCH + 0.04), 'to': r3(MAKE + 0.3), 'face': 'rim'},
                     {'type': 'celebrate', 'from': r3(MAKE + 0.5), 'to': r3(MAKE + 1.15)}]
        act['X4'] = [{'type': 'stance', 'from': 0.0, 'to': T['bump'], 'face': 'ball'},
                     {'type': 'bump', 'from': T['bump'], 'to': r3(T['bump'] + 0.12), 'face': 'O5'},
                     {'type': 'closeout', 'from': r3(T['bump'] + 0.14), 'to': r3(SC + 0.1), 'face': 'O3'},
                     {'type': 'stance', 'from': r3(SC + 0.12), 'to': DUR, 'face': 'O3'}]
        act['X3'] = [{'type': 'stance', 'from': 0.0, 'to': r3(PASS + 0.1), 'face': 'ball'}, {'type': 'help', 'from': r3(PASS + 0.15), 'to': r3(REL - 0.1), 'face': 'O5'},
                     {'type': 'contest', 'from': r3(REL - 0.08), 'to': r3(MAKE + 0.2), 'face': 'O5'}]
        act['X5'] = [{'type': 'stance', 'from': 0.0, 'to': r3(PASS + 0.1), 'face': 'ball'}, {'type': 'help', 'from': r3(PASS + 0.12), 'to': r3(MAKE), 'face': 'O5'}]
        v33['O3'].append({'k': 'look', 't': r3(PASS - 0.3), 'at': 'O5', 'b': 0.2})
        v33['O5'].append({'k': 'look', 't': r3(T['seal'] - 0.3), 'at': 'O3', 'b': 0.2})
        marks = {'bump': T['bump'], 'x4close': T['x4close'], 'seal': T['seal'], 'pass': PASS, 'catch': CATCH, 'gather': GA, 'takeoff': TK, 'release': REL, 'make': MAKE}
        claims = [{'type': 'near', 'a': 'X4', 'b': 'O3', 'at': 'pass', 'max': 1.5, 'says': 'If he fights through and closes out'},
                  {'type': 'far', 'a': 'X5', 'b': 'O5', 'at': 'catch', 'min': 1.3, 'says': 'look for the screener opening inside (if the help is late)'},
                  {'type': 'near_rim', 'player': 'O5', 'at': 'release', 'max': 1.6, 'says': 'quick finish'}]
        title = '2-1-2 Pin & Skip - READ B: X4 recovers to the shooter -> O5 seals inside, bounce pass, layup'
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': T['p0']},
            {'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': T['p0'], 't1': T['c0'], 'style': 'chest', 'eyes': 0.4, 'ballistic': True},
            {'type': 'hold', 'player': 'O3', 'from': T['c0'], 'to': T['p1']},
            {'type': 'pass', 'from': 'O3', 'to': 'O1', 't0': T['p1'], 't1': T['c1'], 'style': 'chest', 'eyes': 0.3, 'ballistic': True},
            {'type': 'hold', 'player': 'O1', 'from': T['c1'], 'to': T['pass1']},
            {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': T['pass1'], 't1': T['catch1'], 'style': 'chest', 'eyes': 0.4, 'ballistic': True},
            {'type': 'hold', 'player': 'O2', 'from': T['catch1'], 'to': D},
            {'type': 'pass', 'from': 'O2', 'to': 'O3', 't0': D, 't1': SC, 'style': 'overhead', 'eyes': 0.35, 'arc': SKIP_ARC}] + ball_tail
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
        {'type': 'near', 'a': 'X2', 'b': 'O2', 'at': 'x2on', 'max': 1.6, 'says': 'the top defender takes the wing'},
        {'type': 'near', 'a': 'O5', 'b': 'X4', 'at': 'bump', 'max': 0.95, 'says': 'he screens the defender who needs to recover'}]
    p = {'id': 'zb212-' + branch, 'title': title, 'duration': DUR, **BASE,
         'players': [{'id': x[0], 'team': x[1], 'role': x[2]} for x in PLAYERS],
         'tracks': tr, 'ball': ball, 'marks': marks, 'actions': act, 'v33extra': v33, 'claims': common_claims + claims,
         'screenRef': [{**s, 'spot': [r3(-s['spot'][0]), r3(s['spot'][1])]} for s in SCREEN_REF],
         'zone': {'type': '2-1-2', 'first': ['X1', 'X2'], 'middle': ['X5'], 'second': ['X4', 'X3'],
                  'areas': {'X1': 'top left', 'X2': 'top right', 'X5': 'middle / high post', 'X4': 'low left', 'X3': 'low right'}},
         'notes': [f'Generated by tactical/specs/_gen-zb212.py (read {branch}); identical to the other read up to marks.decide (PIN_SKIP_DECISION_STATE = skip release).']}
    for w in p['tracks'].values():          # ENGINE MIRROR: orbit yaw 0 draws +x on the LEFT
        for k in w:
            k[1] = round(-k[1], 3)
    return p


def decision_state(plays):
    p = plays[0]; t = p['marks']['decide']
    st = {'id': 'PIN_SKIP_DECISION_STATE', 't': t, 'engine_frame': 'x flipped (yaw 0: +x drawn on the LEFT), y = m from the baseline',
          'positions': {k: [r3(c) for c in at(p['tracks'][k], t)] for k in IDS},
          'velocities': {k: [r3((a - b) / 0.1) for a, b in zip(at(p['tracks'][k], t), at(p['tracks'][k], t - 0.1))] for k in IDS},
          'ball': 'O2 releases the overhead skip to O3 (left corner)', 'skip': {'t0': t, 't1': p['marks']['skipCatch'], 'apex_m': SKIP_ARC},
          'screens': p['screenRef'], 'pinSet': p['marks']['pinSet'],
          'help': {'X5': 'post -> paint on the skip', 'X3': 'right low -> rim on the skip', 'X1': 'middle -> left elbow'},
          'windows': {'readA_shot': 'X4 late (pin contact ~0.3 s)', 'readB_inside': 'O5 seal vs X3/X5 late rotation'},
          'orientations': {k: 'ball' for k in IDS},
          'shared_by': [q['id'] for q in plays]}
    for q in plays[1:]:
        for k in IDS:
            for a, b in zip(q['tracks'][k], p['tracks'][k]):
                if a[0] > t - 0.05 + 1e-6:
                    break
                assert a == b, ('reads differ before the decision', q['id'], k, a, b)
    return st


def main():
    plays = [build(b) for b in ('three', 'inside')]
    for p in plays:
        json.dump(p, open(os.path.join(PLAYS, p['id'] + '.json'), 'w'), indent=1, ensure_ascii=False)
        print(p['id'], p['duration'], {k: v for k, v in p['marks'].items() if k in ('p0', 'p1', 'pass1', 'catch1', 'o3corner', 'pinSet', 'skip', 'skipCatch', 'bump', 'x4close', 'pass', 'release', 'make')})
    st = decision_state(plays)
    out = os.path.join(HERE, '..', 'episodes', 'zb212')
    os.makedirs(out, exist_ok=True)
    json.dump(st, open(os.path.join(out, 'PIN_SKIP_DECISION_STATE.json'), 'w'), indent=1)
    print('PIN', PIN, 'decide', st['t'])


main()
