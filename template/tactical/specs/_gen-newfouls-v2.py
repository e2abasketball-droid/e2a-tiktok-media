#!/usr/bin/env python3
"""EuroLeague new fouls V02 REPAIR (owner brief 2026-12-05 18:50Z). Rebuilt contact choreography; the V01 plays
(nf-dis / nf-fla, _gen-newfouls.py) stay untouched for V01.

  nf2-dis  DISRUPTIVE (FIBA OBR 2026 Art. 37.1.1): fast break on the FULL court (parquet under the whole run:
           play.court = 'full'). O1 dribbles right-handed up the middle, nobody ahead. X1 chases from BEHIND-left,
           never plays the ball, reaches with his RIGHT hand and holds the back of O1's jersey at the left shoulder
           blade (v33hold: the palm is locked to that spot of the jersey). O1 is pulled back AFTER the contact (lean
           back, sharp slow-down), X1 lets go, both stay on their feet. Not in the act of shooting -> 2 FT + possession.
  nf2-fla  FLAGRANT (Art. 38.1.1): O3 drives from the right wing, dribbling left-handed (ball away from X3). X3,
           the help defender, steps up into the lane facing him and drives his LEFT forearm / palm hard into O3's
           upper chest: no play on the ball, not a legal guarding position, violent / excessive. O3 runs into it,
           is knocked back, stumbles, keeps his balance. Not shooting -> 2 FT + possession; counts
           toward game disqualification (Art. 38.2.3).
python3 tactical/specs/_gen-newfouls-v2.py"""
import importlib.util, json, math, os
D = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('v1', os.path.join(D, '_gen-newfouls.py'))
v1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v1)
R, unit, heading, path_track, smooth, pos_at, DT = v1.R, v1.unit, v1.heading, v1.path_track, v1.smooth, v1.pos_at, v1.DT
COMMON = dict(v1.COMMON)
PLAYS = v1.PLAYS


def disruptive():
    DUR, TG, HOLD = 5.2, 2.30, 0.52
    TR = TG + HOLD
    O1_0 = (1.6, 19.6)
    END = (0.4, 4.6)
    dO = unit((END[0] - O1_0[0], END[1] - O1_0[1]))
    left = (-dO[1], dO[0])
    VMAX = 5.2

    def vO(t):
        if t < TG:
            return 4.5 + (VMAX - 4.5) * smooth(t / 0.6)
        if t < TR + 0.05:                       # pulled: the jersey hold brakes him
            return VMAX - (VMAX - 2.0) * smooth((t - TG) / (HOLD + 0.15))
        return 2.0 * max(0.0, 1 - (t - TR - 0.05) / 0.8)
    o1 = path_track(O1_0, dO, vO, DUR)
    # X1: BEHIND and to O1's left at the hold (0.50 m behind, 0.34 m left), the chase closes that offset smoothly
    OFF = (left[0] * 0.40 - dO[0] * 0.44, left[1] * 0.40 - dO[1] * 0.44)
    R0 = (left[0] * 1.5 - dO[0] * 2.6, left[1] * 1.5 - dO[1] * 2.6)
    x1 = []
    t = 0.0
    while t <= DUR + 1e-9:
        o = pos_at(o1, t)
        if t <= TR:
            w = smooth(min(1.0, t / (TG - 0.05)))
            P = (o[0] + R0[0] + (OFF[0] - R0[0]) * w, o[1] + R0[1] + (OFF[1] - R0[1]) * w)
        else:
            # after the release X1 brakes harder than O1 and drifts back to 1.1 m behind
            u = smooth((t - TR) / 0.9)
            OFF2 = (left[0] * 0.45 - dO[0] * 1.15, left[1] * 0.45 - dO[1] * 1.15)
            P = (o[0] + OFF[0] + (OFF2[0] - OFF[0]) * u, o[1] + OFF[1] + (OFF2[1] - OFF[1]) * u)
        x1.append([R(t), R(P[0]), R(P[1])])
        t += DT
    O2_0 = (-3.6, 20.4)
    dO2 = unit((-2.4 - O2_0[0], 6.2 - O2_0[1]))
    o2 = path_track(O2_0, dO2, lambda t: 4.7 * smooth(t / 0.4) * (1 if t < TR else max(0.0, 1 - (t - TR) / 0.9)), DUR)
    hRun = R(heading(O1_0, END))
    return {
        'id': 'nf2-dis', 'title': 'DISRUPTIVE FOUL V02: X1 holds the fast-break dribbler\'s jersey from behind (no play on the ball)',
        'duration': DUR, **COMMON, 'court': 'full', 'v33armSmooth': ['O1', 'O2', 'X1'],
        'players': [{'id': 'O1', 'team': 'O', 'role': 'Fast-break dribbler, nobody between him and the basket'},
                    {'id': 'O2', 'team': 'O', 'role': 'Lane filler on the left wing'},
                    {'id': 'X1', 'team': 'X', 'role': 'Chases from behind, holds the back of the jersey (illegal, not a play on the ball)', 'guards': 'O1'}],
        'tracks': {'O1': o1, 'O2': o2, 'X1': x1},
        'ball': [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': R(TG + 0.12), 'dribble': True, 'hand': 1},
                 {'type': 'hold', 'player': 'O1', 'from': R(TG + 0.12), 'to': DUR}],
        'actions': {'O1': [{'type': 'face', 'from': 0.0, 'to': DUR, 'face': hRun}],
                    'O2': [{'type': 'face', 'from': 0.0, 'to': DUR, 'face': R(heading(O2_0, (-2.4, 6.2)))}],
                    'X1': [{'type': 'face', 'from': 0.0, 'to': DUR, 'face': hRun}]},
        'v33hold': [{'player': 'X1', 'target': 'O1', 'hand': 1, 't0': R(TG - 0.5), 't': TG, 't1': R(TR), 'rel': 0.38,
                     'at': [0.8, -0.6, 0.06], 'from': [0.35, -1.0, 0.1], 'fingers': [0.1, 0.0, -1.0], 'pole': [0.9, -0.4, -0.15], 'reach': 0.68, 'press': 0.015, 'tilt': 0.5}],
        'v33react': [{'player': 'O1', 't': R(TG + 0.04), 'dir': [R(-dO[0]), R(-dO[1])], 'amp': 0.12, 'decay': 0.6},
                     {'player': 'X1', 't': R(TG + 0.03), 'dir': [R(-dO[0]), R(-dO[1])], 'amp': 0.12, 'decay': 0.4}],
        'marks': {'start': 0.0, 'grab': TG, 'release': R(TR), 'end': DUR}, 'screens': [], 'claims': [],
        'newfouls': {'grabAt': TG, 'releaseAt': R(TR), 'contactHand': 'X1 right', 'target': 'O1 back of the jersey, left shoulder blade'},
        'notes': ['generated by tactical/specs/_gen-newfouls-v2.py; do not edit by hand']}


def flagrant():
    DUR, TD, TC = 4.0, 0.45, 1.45
    O3_0 = (4.6, 6.6)
    TGT = (1.9, 3.7)
    dD = unit((TGT[0] - O3_0[0], TGT[1] - O3_0[1]))
    right = (dD[1], -dD[0])                  # right of the drive

    def vO(t):
        if t < TD:
            return 0.0
        if t < TC:
            return 4.4 * smooth((t - TD) / 0.35) * (1 - 0.55 * smooth((t - TC + 0.3) / 0.3))   # gathers as the help arrives
        return 1.98 * max(0.0, 1 - (t - TC) / 0.07) ** 1.5    # runs into the forearm: stopped within 0.1 s (the arm does not give)

    def extra(t):                            # knocked back after the contact, a stagger step, stays on his feet
        if t <= TC:
            return (0.0, 0.0)
        u = smooth((t - TC) / 0.6)
        return (-dD[0] * 0.5 * u, -dD[1] * 0.5 * u)
    o3 = path_track(O3_0, dD, vO, DUR, extra)
    C = pos_at(o3, TC)
    # X3 = the help defender: low block -> steps up INTO the driving lane, facing O3, 0.62 m in front of him at the hit
    XC = (C[0] + dD[0] * 0.66 + right[0] * 0.2, C[1] + dD[1] * 0.66 + right[1] * 0.2)
    X3_0 = (0.9, 2.3)
    x3 = []
    t = 0.0
    XS = (XC[0] + dD[0] * 0.22, XC[1] + dD[1] * 0.22)   # set spot in the lane, 0.3 m further, reached early
    while t <= DUR + 1e-9:
        if t < 0.15:                         # V02: the help rotation starts early (no 3 m/s burst from a stand)
            P = X3_0
        elif t <= TC - 0.32:
            u = smooth((t - 0.15) / (TC - 0.32 - 0.15))
            P = (X3_0[0] + (XS[0] - X3_0[0]) * u, X3_0[1] + (XS[1] - X3_0[1]) * u)
        elif t <= TC:                        # steps INTO the driver (0.3 m) as the forearm goes out
            u = smooth((t - TC + 0.32) / 0.32)
            P = (XS[0] + (XC[0] - XS[0]) * u, XS[1] + (XC[1] - XS[1]) * u)
        else:                                # balance: settles, half a step back
            u = smooth((t - TC + 0.08) / 0.34) - smooth(0.08 / 0.34)   # absorbs the collision: a short step back
            P = (XC[0] + dD[0] * 0.2 * u, XC[1] + dD[1] * 0.2 * u)
        x3.append([R(t), R(P[0]), R(P[1])])
        t += DT
    hD = R(heading(O3_0, TGT))
    return {
        'id': 'nf2-fla', 'title': 'FLAGRANT FOUL V02: the help defender drives his forearm into the driver\'s upper chest (no play on the ball)',
        'duration': DUR, **COMMON, 'v33armSmooth': ['O3', 'X3'],
        'players': [{'id': 'O3', 'team': 'O', 'role': 'Drives from the right wing, dribbling left-handed (ball away from the contact)'},
                    {'id': 'X3', 'team': 'X', 'role': 'Help defender: steps into the lane and drives his forearm into the chest (flagrant)', 'guards': 'O3'}],
        'tracks': {'O3': o3, 'X3': x3},
        'ball': [{'type': 'hold', 'player': 'O3', 'from': 0.0, 'to': TD},
                 {'type': 'hold', 'player': 'O3', 'from': TD, 'to': R(TC + 0.05), 'dribble': True, 'hand': -1},
                 {'type': 'hold', 'player': 'O3', 'from': R(TC + 0.05), 'to': DUR}],
        'actions': {'O3': [{'type': 'face', 'from': 0.0, 'to': TD, 'face': 'rim'}, {'type': 'face', 'from': TD + 0.05, 'to': DUR, 'face': hD}],
                    'X3': [{'type': 'face', 'from': 0.0, 'to': DUR, 'face': 'O3'}]},
        # knocked back = backpedal facing the drive (not a 180-degree cut / turn-around)
        'v33pieces': {'O3': [{'a': R(TC - 0.02), 'b': R(TC + 1.2), 'mode': 'backpedal'}]},
        'v33hold': [{'player': 'X3', 'target': 'O3', 'hand': 0, 't0': R(TC - 0.24), 't': TC, 't1': R(TC + 0.12), 'rel': 0.7,
                     'at': [0.35, 0.94, -0.08], 'from': [0.2, 1.0, 0.0], 'fingers': [0.4, 0.0, 0.9],
                     'reach': 0.58, 'press': 0.012, 'strike': True, 'tilt': 0.5}],
        'v33react': [{'player': 'O3', 't': R(TC + 0.02), 'dir': [R(-dD[0]), R(-dD[1])], 'amp': 0.3, 'decay': 0.45}],
        'marks': {'start': 0.0, 'drive': TD, 'contact': TC, 'end': DUR}, 'screens': [], 'claims': [],
        'newfouls': {'contactAt': TC, 'contactHand': 'X3 left forearm / palm', 'target': 'O3 right upper chest (front)', 'dribbling': True},
        'notes': ['generated by tactical/specs/_gen-newfouls-v2.py; do not edit by hand']}


if __name__ == '__main__':
    for p in (disruptive(), flagrant()):
        ids = list(p['tracks'])
        a, b = ids[0], ids[-1]
        dmin = min((math.hypot(x[1] - y[1], x[2] - y[2]), x[0]) for x, y in zip(p['tracks'][a], p['tracks'][b]))
        print(p['id'], 'min root distance', a, b, round(dmin[0], 3), 'at', dmin[1])
        json.dump(p, open(os.path.join(PLAYS, p['id'] + '.json'), 'w'), indent=1)
