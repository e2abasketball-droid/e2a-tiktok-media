#!/usr/bin/env python3
"""E2A BASKETBALL - BREAK THE ZONE FROM WITHIN (owner brief 2026-12-06 10:54Z). Canonical play generator.

Reconstruction of a third-party 2D diagram reel (analysed only, never reused), tracked frame by frame with
tools/reference/diagram_tracker.py (config tools/reference/configs/btz.json, blue offence discs) ->
tactical/episodes/btz/reference/reference_tracking_60fps.json. Frame 0 of the reference is the END of the previous loop and
frame 1 a transition: the play is read from t_ref = 0.05 s (restart) to 8.95 s.

What the reference shows (verified on the tracked numbers, u = m from the baseline, v = lateral, +v = O2/O4 side):
  0.30-1.50  O1 (top) passes to O3 (lower wing) and relocates to the upper wing; O2 comes down from the upper wing to X1.
  1.45-2.15  SCREEN 1: O2 stands on X1's upper side (0.8 m, the first black line), X2 has stepped out towards O1.
  2.15-3.80  O1 returns to the top. O2 turns and sets SCREEN 2 under / inside X2 (the diagonal black line), X2 drops onto it.
  3.80-4.95  O2 dives from the high post into the lane; O3 passes inside (O1 -> O3 -> O2). At the same moment O4 starts his
             baseline run from the upper corner, O5 lifts from the lower corner towards the short corner, and X4 leaves his
             spot (upper block) towards the middle of the lane to wall the catch.
  5.55-6.90  X4 steps up to O2, X2 and X1 sink; O2 passes to O4 who arrives on the upper side of the lane at the baseline.
  6.90-8.95  O4 goes to the rim. X5 rotates late from the lower block. No other pass, no dribble hand-off, no pick and roll.
Ball: ONE ball, O1 -> O3 -> O2 -> O4, no dribble before the finish.

Court frame u/v -> engine x = XS * v, y = u (XS = 1, same convention as the One Screen Two Reads plays: orbit yaw 90 shows
the basket on the RIGHT and the O2/O4 side at the TOP, like the reference).
Time: play t = (t_ref - 0.05) * K + HOLD0, K = 1.15 (diagram tweens -> athletic speeds, relative timing preserved).
Passes keep realistic flight times (~0.6 s): released at the reference release (O1 -> O3) or caught at the reference catch
time and place (O3 -> O2 overhead over the first line, O2 -> O4 bounce pass past X4).

  python3 tactical/specs/_gen-btz.py      -> tactical/plays/btz-main.json
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
PLAYS = os.path.join(HERE, '..', 'plays')
REF = os.path.join(HERE, '..', 'episodes', 'btz', 'reference', 'reference_tracking_60fps.json')
K, T0REF, HOLD0, XS = 1.15, 0.05, 0.5, 1
G, H = 9.81, 0.42
AIR_UP = math.sqrt(2 * H / G)
IDS = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']
tp = lambda tr: round((tr - T0REF) * K + HOLD0, 3)
r3 = lambda x: round(x, 3)

# key moments of the reference (seconds of the reference video), measured on the tracking
R = {'start': 0.05, 'pass1': 0.30, 'o2atX1': 1.45, 'scr1': 1.5, 'scr1End': 2.15, 'o1back': 2.2, 'scr2': 3.3, 'scr2End': 3.8,
     'cutGo': 3.8, 'o4go': 3.75, 'x4go': 3.8, 'catch2': 4.95, 'x4up': 5.6, 'catch3': 6.85, 'drive': 7.4, 'end': 8.95}


def ref_paths(win=21):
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
    sub = [p for p in path if tr0 - 1e-6 <= p[0] <= tr1 + 1e-6]
    pts = [sub[0]]
    for p in sub[1:]:
        if p[0] - pts[-1][0] >= step - 1e-6 or p is sub[-1]:
            pts.append(p)
    out = [list(pts[0])]
    for i in range(1, len(pts)):
        a, b = out[-1], pts[i]
        moving_next = i + 1 < len(pts) and math.hypot(pts[i + 1][1] - b[1], pts[i + 1][2] - b[2]) > still
        if math.hypot(b[1] - a[1], b[2] - a[2]) <= still and len(out) >= 2 and math.hypot(out[-1][1] - out[-2][1], out[-1][2] - out[-2][2]) <= still and not moving_next and i < len(pts) - 1:
            out[-1] = [b[0], a[1], a[2]]
        elif math.hypot(b[1] - a[1], b[2] - a[2]) <= still:
            out.append([b[0], a[1], a[2]])
        else:
            out.append(list(b))
    return [[tp(a), round(b, 3), round(c, 3)] for a, b, c in out]


def shift(w, t_on, t_off, delta, ramp=0.45):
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


def at(w, t):
    """linear position of a keyframe list at play time t"""
    if t <= w[0][0]:
        return w[0][1:]
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return [a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])]
    return w[-1][1:]


def soft_side(v, knee=6.3, lim=6.85):
    a = abs(v)
    if a <= knee:
        return v
    return math.copysign(knee + (lim - knee) * math.tanh((a - knee) / (lim - knee)), v)


def cut_after(w, t):
    return [x for x in w if x[0] <= t + 1e-6]


SCREENS = [  # documented screen geometry (reference black lines), for the overlays and the validator
    {'n': 1, 'screener': 'O2', 'on': 'X1', 'ref': [1.45, 2.15], 'side': 'upper side of X1 (between X1 and the O1/O2 wing)', 'gap': 0.72},
    {'n': 2, 'screener': 'O2', 'on': 'X2', 'ref': [3.3, 3.8], 'side': 'under / inside X2 (between X2 and the lane), diagonal line', 'gap': 0.72},
]


def build():
    paths = ref_paths()
    P = {k: [[0.0] + keyframes(paths[k], T0REF, 8.95)[0][1:]] + keyframes(paths[k], T0REF, 8.95) for k in IDS}
    # ---------------------------------------------------------------- conservative corrections (documented in RECONSTRUCTION.md)
    # C1 bounds: the diagram draws the sidelines ~9.2 m out (corner markers read |v| 7.6-8.1 m): every body inside the court
    for k in P:
        P[k] = [[t, max(u, 0.55), soft_side(v)] for t, u, v in P[k]]
    # C2 screen contacts: O2 stands 0.72 m (centre to centre) from the screened defender, on the reference side
    for n, (t0, t1) in ((1, (R['scr1'], R['scr1End'])), (2, (R['scr2'], R['scr2End']))):
        d = 'X1' if n == 1 else 'X2'
        tm = tp((t0 + t1) / 2)
        o, x = at(P['O2'], tm), at(P[d], tm)
        dd = math.hypot(o[0] - x[0], o[1] - x[1])
        tgt = [x[0] + (o[0] - x[0]) / dd * 0.72, x[1] + (o[1] - x[1]) / dd * 0.72]
        P['O2'] = shift(P['O2'], tp(t0), tp(t1), (tgt[0] - o[0], tgt[1] - o[1]), ramp=0.4)
        # a legal screen is stationary: O2 is planted on the screen spot for the whole window (the diagram drifts 0.2-0.4 m)
        a, b = tp(t0), tp(t1)
        P['O2'] = [w for w in P['O2'] if not (a - 0.35 <= w[0] <= b + 0.25)] + [[a, r3(tgt[0]), r3(tgt[1])], [b, r3(tgt[0]), r3(tgt[1])]]
        P['O2'].sort(key=lambda w: w[0])
    # passes (realistic flight times)
    P1 = tp(R['pass1']); C1 = r3(P1 + 0.62)                        # O1 -> O3 chest pass, ~5.3 m, released on the move
    C2 = tp(R['catch2']); P2 = r3(C2 - 0.66)                       # O3 -> O2 overhead pass over the first line (lead pass)
    C3 = tp(R['catch3']); P3 = r3(C3 - 0.5)                        # O2 -> O4 bounce pass past X4 (~3.6 m)
    # C3 O2 after the catch: two-step stop at the free-throw line extended into the lane (reference keeps drifting 0.6 m
    #    towards the rim with the ball: a stop is legal and keeps him where X4 has to step up), then pivots and passes.
    o2c = at(P['O2'], C2)
    P['O2'] = cut_after(P['O2'], C2 - 0.02) + [[C2, r3(o2c[0]), r3(o2c[1])], [r3(C2 + 0.45), 4.38, 0.45], [tp(8.95) + 3, 4.38, 0.45]]
    # C4 O4: catches on the upper side of the lane at the baseline (reference 1.3 / 2.6: 0.15 m in front of the backboard
    #    plane), one gather step and a baseline-side layup (the reference ends with the ball at the rim, no finish drawn).
    GA = r3(C3 + 0.42); TK = r3(GA + 0.36); REL = r3(TK + AIR_UP - 0.035); MAKE = r3(REL + 0.40); LAND = r3(TK + 2 * AIR_UP)
    DUR = r3(MAKE + 1.3)
    P['O4'] = cut_after(P['O4'], C3 - 0.25) + [[C3, 1.48, 2.55], [GA, 1.5, 2.05], [TK, 1.47, 1.55], [r3(TK + AIR_UP), 1.42, 1.25],
                                                [LAND, 1.4, 1.05], [r3(LAND + 0.5), 1.45, 1.1], [DUR, 1.45, 1.1]]
    for k in IDS:
        P[k] = [w for w in P[k] if w[0] <= DUR + 1e-6]
        if P[k][-1][0] < DUR:
            P[k].append([DUR, P[k][-1][1], P[k][-1][2]])
    marks = {k: tp(v) for k, v in R.items()}
    marks.update({'pass1': P1, 'catch1': C1, 'pass2': P2, 'catch2': C2, 'pass3': P3, 'catch3': C3, 'gather': GA, 'takeoff': TK,
                  'release': REL, 'make': MAKE, 'end': DUR})
    S1, S1E, S2, S2E = tp(R['scr1']), tp(R['scr1End']), tp(R['scr2']), tp(R['scr2End'])
    act = {
        'O1': [{'type': 'face', 'from': 0.0, 'to': P1, 'face': 'O3'}, {'type': 'face', 'from': r3(P1 + 0.1), 'to': DUR, 'face': 'ball'}],
        'O2': [{'type': 'face', 'from': 0.0, 'to': r3(S1 - 0.3), 'face': 'X1'},
               {'type': 'screen', 'from': S1, 'to': S1E, 'face': 'X1'},
               {'type': 'face', 'from': r3(S1E + 0.05), 'to': r3(S2 - 0.25), 'face': 'X2'},
               {'type': 'screen', 'from': S2, 'to': S2E, 'face': 'X2'},
               {'type': 'catchReady', 'from': r3(C2 - 0.55), 'to': r3(C2 + 0.02), 'face': 'O3'},
               {'type': 'face', 'from': r3(C2 + 0.1), 'to': r3(P3 + 0.1), 'face': 'rim'},
               {'type': 'face', 'from': r3(P3 + 0.15), 'to': DUR, 'face': 'ball'}],
        'O3': [{'type': 'face', 'from': 0.0, 'to': r3(C1 - 0.5), 'face': 'ball'}, {'type': 'catchReady', 'from': r3(C1 - 0.5), 'to': r3(C1 + 0.02), 'face': 'O1'},
               {'type': 'face', 'from': r3(C1 + 0.05), 'to': P2, 'face': 'O2'}, {'type': 'face', 'from': r3(P2 + 0.1), 'to': DUR, 'face': 'ball'}],
        'O4': [{'type': 'face', 'from': 0.0, 'to': r3(C3 - 0.5), 'face': 'ball'}, {'type': 'catchReady', 'from': r3(C3 - 0.5), 'to': r3(C3 + 0.02), 'face': 'O2'},
               {'type': 'face', 'from': r3(C3 + 0.03), 'to': r3(MAKE + 0.4), 'face': 'rim'}],
        'O5': [{'type': 'face', 'from': 0.0, 'to': DUR, 'face': 'ball'}],
        'X1': [{'type': 'stance', 'from': 0.0, 'to': DUR, 'face': 'ball'}],
        'X2': [{'type': 'stance', 'from': 0.0, 'to': r3(S2 - 0.1), 'face': 'ball'}, {'type': 'bump', 'from': S2, 'to': r3(S2E - 0.1), 'face': 'O2'},
               {'type': 'stance', 'from': S2E, 'to': DUR, 'face': 'ball'}],
        'X3': [{'type': 'stance', 'from': 0.0, 'to': DUR, 'face': 'ball'}],
        'X4': [{'type': 'stance', 'from': 0.0, 'to': r3(C3 + 0.2), 'face': 'ball'}, {'type': 'stance', 'from': r3(C3 + 0.25), 'to': r3(REL - 0.05), 'face': 'O4'},
               {'type': 'contest', 'from': REL, 'to': r3(MAKE + 0.05), 'face': 'O4'}],
        'X5': [{'type': 'stance', 'from': 0.0, 'to': r3(REL - 0.05), 'face': 'ball'}, {'type': 'contest', 'from': REL, 'to': r3(MAKE + 0.05), 'face': 'O4'}],
    }
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': P1},
            {'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': P1, 't1': C1, 'style': 'chest', 'eyes': 0.45, 'ballistic': True},
            {'type': 'hold', 'player': 'O3', 'from': C1, 'to': P2},
            {'type': 'pass', 'from': 'O3', 'to': 'O2', 't0': P2, 't1': C2, 'style': 'overhead', 'eyes': 0.5, 'arc': 3.0, 'lead': True, 'load': 0.45},
            {'type': 'hold', 'player': 'O2', 'from': C2, 'to': P3},
            {'type': 'pass', 'from': 'O2', 'to': 'O4', 't0': P3, 't1': C3, 'style': 'bounce', 'eyes': 0.45, 'ballistic': True},
            {'type': 'hold', 'player': 'O4', 'from': C3, 'to': REL},
            {'type': 'layup', 'player': 'O4', 't0': REL, 't1': MAKE, 'make': True}]
    v33 = {'O2': [{'k': 'look', 't': r3(C2 + 0.35), 'at': 'X4', 'b': 0.2}, {'k': 'look', 't': r3(P3 - 0.45), 'at': 'O4', 'b': 0.2}],
           'X4': [{'k': 'look', 't': tp(R['x4go']), 'at': 'O2', 'b': 0.15}, {'k': 'look', 't': r3(C3 - 0.2), 'at': 'O4', 'b': 0.15}],
           'X2': [{'k': 'look', 't': r3(C2 + 0.1), 'at': 'O2', 'b': 0.15}],
           'X1': [{'k': 'look', 't': S1, 'at': 'O2', 'b': 0.15}],
           'X5': [{'k': 'look', 't': r3(C3 - 0.1), 'at': 'O4', 'b': 0.15}],
           'O4': [{'k': 'look', 't': tp(R['o4go']), 'at': 'ball', 'b': 0.2}]}
    claims = [
        {'type': 'near', 'a': 'O2', 'b': 'X1', 'at': 'scr1', 'max': 0.85, 'says': 'two screens the first defender'},
        {'type': 'near', 'a': 'O2', 'b': 'X2', 'at': 'scr2', 'max': 0.85, 'says': 'he targets the next defender'},
        {'type': 'far', 'a': 'X4', 'b': 'O4', 'at': 'catch3', 'min': 2.0, 'says': 'as the low defender steps up, four cuts behind him'},
        {'type': 'open', 'player': 'O4', 'at': 'catch3', 'min': 1.6, 'says': 'advantage at the rim'}]
    players = [
        ('O1', 'O', 'Initiator: passes to O3, relocates to the upper wing, returns to the top'),
        ('O2', 'O', 'Screener: screen 1 on X1, screen 2 on X2, dives into the lane, catches inside, finds O4'),
        ('O3', 'O', 'Lower-wing receiver: holds the ball during both screens, passes inside over the first line'),
        ('O4', 'O', 'Upper-corner spacer: baseline run behind X4, catches at the lane, finishes'),
        ('O5', 'O', 'Lower-corner spacer: lifts to the short corner, keeps X5 honest'),
        ('X1', 'X', 'Zone: top middle (first line)'), ('X2', 'X', 'Zone: upper side of the first line'),
        ('X3', 'X', 'Zone: lower side of the first line'), ('X4', 'X', 'Zone: upper low defender (second line)'),
        ('X5', 'X', 'Zone: lower low defender (second line)')]
    to_engine = lambda w: [[t, round(XS * v, 3), round(u, 3)] for t, u, v in w]
    p = {'id': 'btz-main', 'title': 'Break the Zone from Within: two screens on the first line, inside catch, baseline cut behind X4',
         'duration': DUR, 'squareUp': True, 'catchV2': 2, 'handBallClear': True, 'v33': 'compile', 'realism': 3, 'v4': True,
         'motionTune': {'capLeg': 0.93}, 'kitSet': 'iqfull', 'garment': 'straps', 'v33look': 2, 'v33shotRecover': 'relaxed', 'v33arms2': True,
         'screens': [], 'concept': 'zone-offence-screen-the-first-line', 'defence': 'zone (staggered 3-2 look, five numbered defenders, zone rules: no man assignments)',
         'source': 'Third-party 2D diagram reel (analysed only, never reused), tracked with tools/reference/diagram_tracker.py; E2A reconstruction, FIBA court.',
         'screenRef': SCREENS, 'timeMap': {'K': K, 'tRef0': T0REF, 'hold0': HOLD0, 'xs': XS},
         'players': [{'id': x[0], 'team': x[1], 'role': x[2]} for x in players],
         'zone': {'type': 'staggered 3-2 (reference)', 'areas': {'X1': 'top middle, first line', 'X2': 'upper side, first line', 'X3': 'lower side, first line',
                                                               'X4': 'upper low post / baseline, second line', 'X5': 'lower low post / baseline, second line'},
                  'lines': {'first': ['X2', 'X1', 'X3'], 'second': ['X4', 'X5']}},
         'tracks': {k: to_engine(w) for k, w in P.items()}, 'ball': ball, 'marks': marks, 'actions': act, 'v33extra': v33, 'claims': claims,
         'notes': ['Generated by tactical/specs/_gen-btz.py from the tracked reference; corrections C1-C4 in episodes/btz/docs/RECONSTRUCTION.md.']}
    return p


if __name__ == '__main__':
    p = build()
    json.dump(p, open(os.path.join(PLAYS, p['id'] + '.json'), 'w'), indent=1, ensure_ascii=False)
    print(p['id'], 'dur', p['duration'], {k: p['marks'][k] for k in ('pass1', 'catch1', 'scr1', 'scr2', 'pass2', 'catch2', 'pass3', 'catch3', 'release', 'make')},
          'kf', sum(len(w) for w in p['tracks'].values()))
