#!/usr/bin/env python3
"""E2A BASKETBALL LIBRARY - OFF-BALL SCREEN TO SEAL: Reading and Punishing the Defensive Switch (owner brief 2026-12-05 20:21Z).

Reconstruction of a third-party 2D diagram reel (analysed only, never reused), tracked frame by frame with
tools/reference/diagram_tracker.py -> tactical/episodes/offball-seal/reference/reference_tracking_60fps.json.
The tracked marker paths ARE the canonical source for OPTION 1 (the observed switch): every keyframe below is derived
from them (moving average 5 frames, Ramer-Douglas-Peucker 0.06 m), then the few conservative 3D corrections listed in
CORRECTIONS are applied (each one documented in reference/REFERENCE_TRACKING.md).

Court frame of the reference data: u = metres from the baseline, v = lateral metres, +v = the UPPER side of the reference
picture (the initial O2/O4 side). Engine frame: y = u, x = XS * v (XS chosen so the 'tactical' camera shows the basket on
the RIGHT and the O2/O4 side at the TOP, like the reference; verified on a still).
Time: play t = (t_ref - 1.2) * K. K = 1.3 slows the diagram's animation (cuts at 6.4 m/s) to athletic speeds (~4.9 m/s),
keeping every relative timing (simultaneous movements stay simultaneous). Passes keep realistic flight times: release at
the reference release (O1->O4, O4->O1) or catch at the reference catch place/time (O1->O4 seal pass).

  obs-a-switch     OPTION 1 (the reference): X4 switches onto the cutter O3, X3 takes O4, O4 seals and finishes.
  obs-b-noswitch   OPTION 2 (E2A addition, NOT in the reference): X3 is caught on O4's screen and trails, X4 stays with
                   O4, O1 hits O3 on the cut, layup. Identical to A up to marks.decide.
  python3 tactical/specs/_gen-offball-seal.py
"""
import copy, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(HERE))
PLAYS = os.path.join(HERE, '..', 'plays')
REF = os.path.join(HERE, '..', 'episodes', 'offball-seal', 'reference', 'reference_tracking_60fps.json')
K, T0REF, HOLD0 = 1.3, 1.05, 0.6
XS = 1
G, H = 9.81, 0.42
AIR_UP = math.sqrt(2 * H / G)
IDS = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']
tp = lambda tr: round((tr - T0REF) * K + HOLD0, 3)   # HOLD0: the opening formation stands still first

# ----------------------------------------------------------------------------------------- reference -> keyframes
def ref_paths(win=21):
    """60 fps marker paths, moving average over `win` frames (0.35 s): rounds the diagram's instant starts and stops
    (constant-speed tweens) into believable accelerations without moving any spot the players hold."""
    S = json.load(open(REF))['samples']
    t = [s['t'] for s in S]
    out = {}
    h = win // 2
    for k in IDS:
        u = [s['players'][k]['u'] for s in S]; v = [s['players'][k]['v'] for s in S]
        n = len(u); su, sv = [], []
        for i in range(n):
            a, b = max(0, i - h), min(n, i + h + 1)
            su.append(sum(u[a:b]) / (b - a)); sv.append(sum(v[a:b]) / (b - a))
        out[k] = list(zip(t, su, sv))
    return out


def keyframes(path, tr0, tr1, step=0.1, still=0.02):
    """uniform knots every `step` reference-seconds while moving; a still stretch keeps only its two ends (= the spline
    run stops there: standing still is exact, no drift)."""
    sub = [p for p in path if tr0 - 1e-6 <= p[0] <= tr1 + 1e-6]
    pts = [sub[0]]
    for p in sub[1:]:
        if p[0] - pts[-1][0] >= step - 1e-6 or p is sub[-1]:
            pts.append(p)
    out = [pts[0]]
    for i in range(1, len(pts)):
        a, b = out[-1], pts[i]
        moving_next = i + 1 < len(pts) and math.hypot(pts[i + 1][1] - b[1], pts[i + 1][2] - b[2]) > still
        if math.hypot(b[1] - a[1], b[2] - a[2]) <= still and len(out) >= 2 and math.hypot(out[-1][1] - out[-2][1], out[-1][2] - out[-2][2]) <= still and not moving_next and i < len(pts) - 1:
            out[-1] = [b[0], a[1], a[2]]          # extend the still stretch
        elif math.hypot(b[1] - a[1], b[2] - a[2]) <= still:
            out.append([b[0], a[1], a[2]])
        else:
            out.append(b)
    return [[tp(a), round(b, 3), round(c, 3)] for a, b, c in out]


# ------------------------------------------------------------------- conservative corrections (documented in the md)
def shift(w, t_on, t_off, delta, ramp=0.45):
    """add `delta` (du, dv) to a keyframe list with a smooth ramp-in before t_on and ramp-out after t_off (play s)"""
    out = []
    for t, u, v in w:
        if t < t_on - ramp or t > t_off + ramp:
            f = 0.0
        elif t < t_on:
            x = (t - (t_on - ramp)) / ramp; f = x * x * (3 - 2 * x)
        elif t <= t_off:
            f = 1.0
        else:
            x = (t - t_off) / ramp; f = 1 - x * x * (3 - 2 * x)
        out.append([t, round(u + f * delta[0], 3), round(v + f * delta[1], 3)])
    return out


def shift_to(w, t_on, t_off, target, ramp=0.45):
    """like shift(), with the delta that puts the knot at t_off exactly on `target` (u, v)"""
    k = min(w, key=lambda x: abs(x[0] - t_off))
    return shift(w, t_on, t_off, (target[0] - k[1], target[1] - k[2]), ramp)


def soft_side(v, knee=6.4, lim=7.0):
    a = abs(v)
    if a <= knee:
        return v
    return math.copysign(knee + (lim - knee) * math.tanh((a - knee) / (lim - knee)), v)


def correct(P):
    # C1 O2 arrives under the rim in the diagram (u 1.30, v -1.02 = inside the ring's footprint): his arrival spot is
    #    moved 0.45 m lower (low block under the rim), blended over the end of the cut; same timing.
    P['O2'] = shift(P['O2'], tp(2.55), tp(4.85), (0.0, -0.45), ramp=0.5)
    # C3 screen contact: O4 stands ON the reference screen line (centre u 6.53 v 3.73) and X3 meets his chest at
    #    0.6 m centre to centre (diagram: O4 0.4 m off the line, markers drawn 0.73 m apart). Blended, same timing.
    P['O4'] = shift_to(P['O4'], tp(6.1), tp(R['decide']), (6.42, 3.98), ramp=0.5)
    P['X3'] = shift_to(P['X3'], tp(6.1), tp(R['decide']), (6.86, 3.48), ramp=0.5)
    # C5 O1 / X1 baseline spots: both markers are cut by the frame edge (centre estimated from the visible arc,
    #    +/-0.3 m): O1 is kept 1.15 m off the baseline so his overhead pass loads in front of the backboard plane.
    P['O1'] = [[t, max(u, 1.15), v] for t, u, v in P['O1']]
    P['X1'] = [[t, max(u, 0.95), v] for t, u, v in P['X1']]
    # C4 bounds: the diagram draws the corner players ON the sideline / baseline: keep every body 0.45 m inside
    for k in P:
        P[k] = [[t, max(u, 0.55), soft_side(v)] for t, u, v in P[k]]
    return P


SCREEN = {'centre_uv': [6.53, 3.73], 'image_angle_deg': 42, 'visible_ref': [4.5, 6.4],
          # line direction in (u, v): picture +x = -u, picture +y = -v  ->  (cos42, sin42) -> (-0.743, -0.669)
          'dir_uv': [-0.743, -0.669], 'normal_to_x3_uv': [0.669, -0.743]}


def to_engine(P):
    return {k: [[t, round(XS * v, 3), round(u, 3)] for t, u, v in w] for k, w in P.items()}


PLAYERS = [
    ('O1', 'O', 'Initiator and passer: dribbles into the space O2 clears, passes to O4, relocates to the upper baseline, reads the defence'),
    ('O2', 'O', 'First cutter: clears the upper side to the rim, then empties to the lower corner and lifts to the wing'),
    ('O3', 'O', 'Receives the off-ball screen: fills the top, cuts through the paint to the lower side of the basket'),
    ('O4', 'O', 'Corner receiver, returns the ball, sets the angled off-ball screen on X3, seals (option 1)'),
    ('O5', 'O', 'Weak-side spacer: lifts from the lower corner to the wing, then to the frontal area'),
    ('X1', 'X', 'Guards O1', 'O1'), ('X2', 'X', 'Guards O2', 'O2'), ('X3', 'X', "Guards O3 (option 1: switches onto O4)", 'O3'),
    ('X4', 'X', 'Guards O4 (option 1: switches onto the cutter O3)', 'O4'), ('X5', 'X', 'Guards O5', 'O5'),
]

# key moments of the reference (seconds of the reference video)
# players whose paths differ after the decision, and the time (play s) from which each one stands still until it
BRANCHING = {'O3': tp(6.18), 'O4': tp(6.18), 'X3': tp(6.18), 'X4': tp(6.18), 'X5': tp(6.18)}
R = {'start': 1.05, 'o2cut': 1.1, 'o2arrive': 2.6, 'pass1': 3.35, 'o4catch1': 4.2, 'o1baseline': 4.5, 'pass2': 5.0,
     'o4screenGo': 5.0, 'screenSet': 6.1, 'decide': 6.33, 'switch': 6.75, 'o3low': 8.0, 'sealGo': 8.5, 'pass3': 8.7,
     'catch3': 9.75, 'drive': 10.3, 'finish': 11.45, 'end': 11.9}


def build(branch):
    paths = ref_paths()
    TD = tp(R['decide'])
    # split at the decision so both branches share EXACTLY the same knots before it; the five players whose paths
    # differ between the branches are standing still at the decision (stationary knot = the spline run ends there)
    P = {}
    for k in IDS:
        pre, post = keyframes(paths[k], T0REF, R['decide']), keyframes(paths[k], R['decide'], 11.9)
        pre = [[0.0, pre[0][1], pre[0][2]]] + pre
        if k in BRANCHING:
            hold = BRANCHING[k]
            pre = [w for w in pre if w[0] < hold - 1e-6]
            pre += [[hold, pre[-1][1], pre[-1][2]], [TD, pre[-1][1], pre[-1][2]]]
        P[k] = pre + post[1:]
    P = correct(P)
    marks = {k: tp(v) for k, v in R.items()}
    P1 = tp(3.35); C1 = round(P1 + 0.72, 3)            # O1 -> O4 (corner), ~7.9 m, released on the move
    P2 = tp(5.0); C2 = round(P2 + 0.42, 3)             # O4 -> O1 (baseline), ~2.6 m
    act = {
        'O1': [{'type': 'face', 'from': round(P1 - 0.5, 3), 'to': P1, 'face': 'O4'}, {'type': 'face', 'from': round(C1 + 0.1, 3), 'to': round(P2 + 0.4, 3), 'face': 'O4'},
               {'type': 'face', 'from': round(C2 + 0.1, 3), 'to': 30, 'face': 'ball'}],
        'O2': [{'type': 'face', 'from': 0.0, 'to': 0.3, 'face': 'ball'}, {'type': 'face', 'from': tp(2.7), 'to': 30, 'face': 'ball'}],
        'O3': [{'type': 'face', 'from': 0.0, 'to': tp(6.55), 'face': 'ball'}],
        'O4': [{'type': 'face', 'from': 0.0, 'to': P2, 'face': 'ball'}, {'type': 'screen', 'from': tp(6.22), 'to': tp(6.85), 'face': 'X3'}],
        'O5': [{'type': 'face', 'from': 0.0, 'to': 30, 'face': 'ball'}],
        'X1': [{'type': 'stance', 'from': 0.0, 'to': 30, 'face': 'O1'}],
        'X2': [{'type': 'stance', 'from': 0.0, 'to': 30, 'face': 'O2'}],
        'X3': [{'type': 'stance', 'from': 0.0, 'to': tp(6.0), 'face': 'O3'}, {'type': 'bump', 'from': tp(6.1), 'to': tp(6.62), 'face': 'O4'}],
        'X4': [{'type': 'stance', 'from': 0.0, 'to': tp(6.68), 'face': 'O4'}],
        'X5': [{'type': 'stance', 'from': 0.0, 'to': 30, 'face': 'O5'}],
    }
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': round(P1 - 0.3, 3), 'dribble': True},
            {'type': 'hold', 'player': 'O1', 'from': round(P1 - 0.3, 3), 'to': P1},
            {'type': 'pass', 'from': 'O1', 'to': 'O4', 't0': P1, 't1': C1, 'style': 'chest', 'eyes': 0.5, 'ballistic': True},
            {'type': 'hold', 'player': 'O4', 'from': C1, 'to': P2},
            {'type': 'pass', 'from': 'O4', 'to': 'O1', 't0': P2, 't1': C2, 'style': 'chest', 'eyes': 0.4, 'ballistic': True}]
    v33 = {'O1': [{'k': 'look', 't': tp(6.4), 'at': 'O3', 'b': 0.2}], 'O3': [{'k': 'look', 't': tp(6.2), 'at': 'O4', 'b': 0.2}],
           'O4': [{'k': 'look', 't': tp(5.6), 'at': 'X3', 'b': 0.2}], 'X3': [{'k': 'look', 't': tp(6.3), 'at': 'O3', 'b': 0.15}],
           'X4': [{'k': 'look', 't': tp(6.5), 'at': 'O3', 'b': 0.15}]}

    if branch == 'A':
        P3 = round(tp(9.75) - 0.5, 3); C3 = tp(9.75)        # seal pass: caught where/when the diagram catches it
        GA = round(tp(10.3) + 0.55, 3)                       # O4 pivots (drop step) after the catch, gathers
        TK = round(GA + 0.41, 3); REL = round(TK + AIR_UP - 0.035, 3); MAKE = round(REL + 0.40, 3); LAND = round(TK + 2 * AIR_UP, 3)
        DUR = round(MAKE + 1.4, 3)
        # O4 holds the screen spot until the cutter is past (diagram: he only drifts after ~6.9 s)
        hold = [w for w in P['O4'] if w[0] <= TD + 1e-6][-1]
        P['O4'] = [w for w in P['O4'] if w[0] <= TD + 1e-6] + [[tp(6.95), hold[1], hold[2]]] + [w for w in P['O4'] if w[0] > tp(7.15)]
        # O4 after the catch (the diagram's final approach: catch at u 3.42 v 1.10 -> rim, diagonal, high side)
        P['O4'] = [w for w in P['O4'] if w[0] < C3 - 1e-6] + [[C3, 3.42, 1.10], [tp(10.3), 3.36, 1.05], [GA, 2.95, 0.98], [TK, 2.25, 0.86],
                                                              [round(TK + AIR_UP, 3), 1.92, 0.78], [LAND, 1.70, 0.72], [round(LAND + 0.5, 3), 1.62, 0.95], [DUR, 1.62, 0.98]]
        for k in IDS:
            if P[k][-1][0] < DUR:
                P[k].append([DUR, P[k][-1][1], P[k][-1][2]])
        ball += [{'type': 'hold', 'player': 'O1', 'from': C2, 'to': P3},
                 {'type': 'pass', 'from': 'O1', 'to': 'O4', 't0': P3, 't1': C3, 'style': 'overhead', 'eyes': 0.5, 'arc': 2.9, 'load': 0.55},
                 {'type': 'hold', 'player': 'O4', 'from': C3, 'to': REL},
                 {'type': 'layup', 'player': 'O4', 't0': REL, 't1': MAKE, 'make': True}]
        act['O4'] += [{'type': 'seal', 'from': tp(8.5), 'to': round(C3 - 0.05, 3), 'face': 'X3'},
                      {'type': 'catchReady', 'from': round(C3 - 0.5, 3), 'to': round(C3 + 0.02, 3), 'face': 'O1'},
                      {'type': 'face', 'from': round(C3 + 0.03, 3), 'to': round(MAKE + 0.4, 3), 'face': 'rim'}]
        act['O3'] += [{'type': 'face', 'from': tp(8.1), 'to': DUR, 'face': 'ball'}]
        act['X4'] += [{'type': 'stance', 'from': tp(7.9), 'to': DUR, 'face': 'O3'}]
        act['X3'] += [{'type': 'stance', 'from': tp(6.7), 'to': round(REL - 0.05, 3), 'face': 'O4'},
                      {'type': 'contest', 'from': REL, 'to': round(MAKE + 0.05, 3), 'face': 'O4'}]
        v33['O1'].append({'k': 'look', 't': tp(8.3), 'at': 'O4', 'b': 0.2})
        v33['X4'].append({'k': 'look', 't': tp(7.4), 'at': 'O3', 'b': 0.15})
        marks.update({'pass1': P1, 'catch1': C1, 'pass2': P2, 'catch2': C2, 'pass': P3, 'catch': C3, 'gather': GA, 'takeoff': TK,
                      'release': REL, 'make': MAKE, 'decide': TD, 'end': DUR})
        claims = [
            {'type': 'near', 'a': 'X4', 'b': 'O3', 'at': 'o3low', 'max': 1.4, 'says': "four's defender follows three towards the basket"},
            {'type': 'near', 'a': 'X3', 'b': 'O4', 'at': 'sealGo', 'max': 1.6, 'says': "three's original defender is now responsible for four"},
            {'type': 'far', 'a': 'X4', 'b': 'O4', 'at': 'catch', 'min': 2.5, 'says': 'the cut moves the other defender away from the receiving space'}]
        pid, title = 'obs-a-switch', 'Off-Ball Screen to Seal - OPTION 1 (reference): switch -> O4 seals X3 -> pass inside -> finish'
    else:
        # O3's cut is the reference path up to the catch, then he curls to the rim instead of drifting to the short corner
        C3 = tp(7.62)                                        # O3 curls to the rim off the reference cut
        P3 = round(C3 - 0.5, 3)
        TK = round(C3 + 0.41, 3); REL = round(TK + AIR_UP - 0.035, 3); MAKE = round(REL + 0.40, 3); LAND = round(TK + 2 * AIR_UP, 3)
        DUR = round(MAKE + 1.4, 3)
        cut = [w for w in P['O3'] if w[0] <= TD + 1e-6] + keyframes(ref_paths()['O3'], R['decide'], 7.2)[1:]
        P['O3'] = cut + [[tp(7.41), 4.62, 0.12], [C3, 3.72, -0.3], [TK, 2.68, -0.36], [round(TK + AIR_UP, 3), 2.12, -0.22], [LAND, 1.86, -0.15], [round(LAND + 0.5, 3), 1.6, -0.45], [DUR, 1.55, -0.55]]
        # X3: caught on O4's body (contact held 0.35 s after the cut starts), then trails 1.5-2 m behind the cutter
        P['X3'] = [w for w in P['X3'] if w[0] <= TD + 1e-6] + [[tp(7.0), 6.74, 3.38], [tp(7.2), 6.38, 2.82],
                                                             [tp(7.42), 5.8, 1.95], [C3, 5.05, 1.2], [TK, 4.3, 0.62], [round(MAKE, 3), 3.55, 0.2], [DUR, 3.35, 0.1]]
        # X4 stays with O4 (stays home, does not jump the cutter), O4 holds the screen spot then opens to the ball
        P['X4'] = [w for w in P['X4'] if w[0] <= TD + 1e-6] + [[tp(6.95), 5.25, 4.0], [tp(7.35), 5.35, 4.05], [DUR, 5.4, 4.1]]
        o4 = [w for w in P['O4'] if w[0] <= TD + 1e-6]
        P['O4'] = o4 + [[tp(6.95), o4[-1][1], o4[-1][2]], [tp(7.4), 6.6, 4.5], [DUR, 6.6, 4.55]]
        # X5 (weak side, top): late rotation, arrives after the catch (no effective help: the read is correct)
        x5 = [w for w in P['X5'] if w[0] <= TD + 1e-6]
        P['X5'] = x5 + [[tp(7.45), 6.46, -2.88], [TK, 4.8, -1.75], [MAKE, 4.0, -1.2], [DUR, 3.9, -1.15]]
        # O1, O2, O5, X1, X2 keep the reference spacing movement (same knots as option 1)
        ball += [{'type': 'hold', 'player': 'O1', 'from': C2, 'to': P3},
                 {'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': P3, 't1': C3, 'style': 'overhead', 'eyes': 0.45, 'arc': 2.9, 'lead': True, 'load': 0.55},
                 {'type': 'hold', 'player': 'O3', 'from': C3, 'to': REL},
                 {'type': 'layup', 'player': 'O3', 't0': REL, 't1': MAKE, 'make': True}]
        act['O3'] += [{'type': 'catchReady', 'from': round(C3 - 0.5, 3), 'to': round(C3 + 0.02, 3), 'face': 'O1'},
                      {'type': 'face', 'from': round(C3 + 0.03, 3), 'to': round(MAKE + 0.4, 3), 'face': 'rim'}]
        act['X3'] += [{'type': 'bump', 'from': TD, 'to': tp(6.95), 'face': 'O4'}, {'type': 'stance', 'from': tp(7.0), 'to': round(REL - 0.05, 3), 'face': 'O3'},
                      {'type': 'contest', 'from': REL, 'to': round(MAKE + 0.05, 3), 'face': 'O3'}]
        act['X4'] += [{'type': 'stance', 'from': tp(6.7), 'to': DUR, 'face': 'O4'}]
        act['O4'] += [{'type': 'face', 'from': tp(6.9), 'to': DUR, 'face': 'ball'}]
        act['X5'] = [{'type': 'stance', 'from': 0.0, 'to': tp(7.45), 'face': 'O5'}, {'type': 'stance', 'from': tp(7.5), 'to': DUR, 'face': 'O3'}]
        v33['O1'].append({'k': 'look', 't': tp(6.8), 'at': 'O3', 'b': 0.2})
        marks.update({'pass1': P1, 'catch1': C1, 'pass2': P2, 'catch2': C2, 'pass': P3, 'catch': C3, 'gather': C3, 'takeoff': TK,
                      'release': REL, 'make': MAKE, 'decide': TD, 'trail': tp(7.15), 'end': DUR})
        claims = [
            {'type': 'near', 'a': 'X4', 'b': 'O4', 'at': 'pass', 'max': 1.8, 'says': "four's defender stays attached to four"},
            {'type': 'far', 'a': 'X3', 'b': 'O3', 'at': 'pass', 'min': 1.3, 'says': "three's defender gets caught behind the screen"},
            {'type': 'open', 'player': 'O3', 'at': 'catch', 'min': 1.2, 'says': 'the cutting lane can open'}]
        pid, title = 'obs-b-noswitch', 'Off-Ball Screen to Seal - OPTION 2 (E2A, not in the reference): no switch -> X3 trails -> pass to the cutter -> layup'
    common = [{'type': 'near', 'a': 'O4', 'b': 'X3', 'at': 'decide', 'max': 0.8, 'says': 'four sets an off-ball screen for three'},
              {'type': 'far', 'a': 'O2', 'b': 'O4', 'at': 'o2arrive', 'min': 5.0, 'says': 'two clears the side'}]
    p = {'id': pid, 'title': title, 'duration': DUR, 'squareUp': True, 'catchV2': 2, 'handBallClear': True, 'v33': 'compile', 'realism': 3, 'v4': True,
         'motionTune': {'capLeg': 0.93}, 'kitSet': 'iqfull', 'garment': 'straps', 'v33look': 2, 'v33shotRecover': 'relaxed', 'v33arms2': True,
         'screens': [], 'concept': 'off-ball-screen-to-seal',
         'source': "Third-party 2D diagram reel (analysed only, never reused), tracked with tools/reference/diagram_tracker.py; E2A reconstruction, FIBA court.",
         'screenRef': SCREEN, 'timeMap': {'K': K, 'tRef0': T0REF, 'hold0': HOLD0, 'xs': XS},
         'players': [{'id': x[0], 'team': x[1], 'role': x[2], **({'guards': x[3]} if len(x) > 3 else {})} for x in PLAYERS],
         'tracks': to_engine(P), 'ball': ball, 'marks': marks, 'actions': act, 'v33extra': v33, 'claims': common + claims,
         'branch': {'group': 'offball-seal', 'read': 'SWITCH' if branch == 'A' else 'NO SWITCH', 'result': 'rim_finish', 'reader': 'X4',
                    'distinctBy': 'finisher', 'fork': TD, 'offenceSharedUntil': TD, 'payoff': {'type': 'layup', 't': MAKE}},
         'notes': [f'Generated by tactical/specs/_gen-offball-seal.py (branch {branch}); A and B identical up to decide = {TD} s.']}
    return p


def main():
    out = {}
    for b in 'AB':
        p = build(b)
        json.dump(p, open(os.path.join(PLAYS, p['id'] + '.json'), 'w'), indent=1, ensure_ascii=False)
        out[b] = p
        print(p['id'], 'dur', p['duration'], {k: p['marks'][k] for k in ('decide', 'pass', 'catch', 'release', 'make')}, 'kf', sum(len(w) for w in p['tracks'].values()))
    # branch identity check up to the decision
    A, B = out['A'], out['B']
    import itertools
    for k in IDS:
        wa = [w for w in A['tracks'][k] if w[0] <= A['marks']['decide'] + 1e-6]
        wb = [w for w in B['tracks'][k] if w[0] <= B['marks']['decide'] + 1e-6]
        if wa != wb:
            print('PRE-DECISION MISMATCH', k, wa[-2:], wb[-2:])


main()
