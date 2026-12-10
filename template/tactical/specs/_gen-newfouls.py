#!/usr/bin/env python3
"""E2A SPORTS - EUROLEAGUE'S NEW FOUL RULES: DISRUPTIVE VS FLAGRANT (owner brief 2026-12-04 23:47Z).
Original E2A choreography, checked against FIBA Official Basketball Rules 2026 (valid as of 1 Oct 2026), which the
EuroLeague applies from the 2026 SuperCup / 2026-27 season (EuroLeague announcement 15 Sep 2026, secondary sources).

  nf-dis  DISRUPTIVE FOUL (Art. 37.1.1, bullets 1 and 3). Fast break: O1 dribbles up the floor, nobody between him
          and the basket. X1 chases from behind / the side, never reaches for the ball, and grabs O1's waist with his
          right hand: unnecessary contact to stop the progress of the team in transition. O1 is NOT in the act of
          shooting (no gather) -> 2 free throws + throw-in from the frontcourt throw-in line (Art. 37.2.2).
  nf-fla  FLAGRANT FOUL (Art. 38.1.1: reckless / dangerous act that may cause injury; excessive hard contact). O3
          drives from the right wing and beats X3. X3, beaten and beside him, swings his right arm HIGH into O3's
          upper chest / collarbone. No play on the ball. O3 is still dribbling (no gather, not shooting) -> 2 free
          throws + throw-in (Art. 38.2.2). Counts toward game disqualification (Art. 38.2.3).

Reactions only AFTER the contact frame (opt-in play.v33react), the arm meets the body surface (opt-in v33strike /
v33grab are solved on the target's own body). python3 tactical/specs/_gen-newfouls.py"""
import json, math, os

D = os.path.dirname(os.path.abspath(__file__))
PLAYS = os.path.join(D, '..', 'plays')
BASKET = (0.0, 1.575)
R = lambda v: round(v, 4)
COMMON = {'squareUp': True, 'catchV2': 2, 'handBallClear': True, 'v33': 'compile', 'realism': 3, 'v4': True,
          'motionTune': {'capLeg': 0.93}, 'kitSet': 'iqfull', 'garment': 'straps', 'v33look': 2, 'v33arms2': True}
DT = 0.05


def unit(v):
    n = math.hypot(*v)
    return (v[0] / n, v[1] / n)


def heading(a, b):
    return math.atan2(b[1] - a[1], b[0] - a[0])


def path_track(p0, d, speed_fn, dur, extra=None):
    """integrates a speed profile along direction d (plus an optional lateral displacement extra(t) -> (dx, dy))"""
    out, s, t = [], 0.0, 0.0
    while t <= dur + 1e-9:
        e = extra(t) if extra else (0.0, 0.0)
        out.append([R(t), R(p0[0] + d[0] * s + e[0]), R(p0[1] + d[1] * s + e[1])])
        s += speed_fn(t + DT / 2) * DT
        t += DT
    return out


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def pos_at(track, t):
    for a, b in zip(track, track[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / (b[0] - a[0])
            return (a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u)
    return (track[-1][1], track[-1][2])


# ---------------------------------------------------------------- DISRUPTIVE (transition grab)
def disruptive():
    DUR, TG = 5.8, 3.30                     # grab at 3.30 s (the break starts deep in the backcourt)
    STOP = TG + 0.80
    O1_0 = (2.6, 21.7)
    dO = unit((0.55 - O1_0[0], 5.2 - O1_0[1]))
    VMAX = 5.1

    def vO(t):
        if t < TG + 0.05:
            return 4.4 + (VMAX - 4.4) * smooth(t / 0.5)
        u = (t - TG - 0.05) / (STOP - TG - 0.05)
        return VMAX * max(0.0, 1 - u) ** 1.6 if u < 1 else 0.0
    o1 = path_track(O1_0, dO, vO, DUR)
    G = pos_at(o1, TG)
    # X1 arrives beside / slightly behind O1's left (screen-agnostic: +x side), 0.62 m lateral, 0.30 m behind
    lat = (-dO[1], dO[0])                  # left of O1's running direction
    off = (lat[0] * -0.62 if lat[0] < 0 else lat[0] * 0.62, 0)
    side = (-lat[0], -lat[1]) if lat[0] < 0 else lat
    OFF = (side[0] * 0.60 - dO[0] * 0.30, side[1] * 0.60 - dO[1] * 0.30)
    X1_0 = (5.3, 23.3)
    XG = (G[0] + OFF[0], G[1] + OFF[1])
    x1 = []
    t = 0.0
    while t <= DUR + 1e-9:
        # chase: X1 starts BEHIND O1 and to his side; his offset relative to O1 closes smoothly (smoothstep) to the grab
        # offset at TG, so his speed peaks ~6.8 m/s mid-chase and matches O1's pace at the grab (no speed step)
        o = pos_at(o1, t)
        R0 = (X1_0[0] - O1_0[0], X1_0[1] - O1_0[1])
        w = smooth(t / TG)
        P = (o[0] + R0[0] + (OFF[0] - R0[0]) * w, o[1] + R0[1] + (OFF[1] - R0[1]) * w)
        x1.append([R(t), R(P[0]), R(P[1])])
        t += DT
    # O2 lane filler on the other wing, behind the play (the advantage: 2 attackers, no defender ahead)
    O2_0 = (-3.4, 22.5)
    dO2 = unit((-2.3 - O2_0[0], 6.0 - O2_0[1]))
    o2 = path_track(O2_0, dO2, lambda t: 4.6 * smooth(t / 0.4) * (1 if t < TG + 0.3 else max(0.0, 1 - (t - TG - 0.3) / 0.9)), DUR)
    hRun = R(heading(O1_0, (0.55, 5.2)))
    marks = {'start': 0.0, 'grab': TG, 'stopped': R(STOP), 'end': DUR}
    return {
        'id': 'nf-dis', 'title': 'DISRUPTIVE FOUL: X1 grabs the fast-break dribbler (no play on the ball, nobody ahead)',
        'duration': DUR, **COMMON,
        'players': [{'id': 'O1', 'team': 'O', 'role': 'Fast-break dribbler, nobody between him and the basket'},
                    {'id': 'O2', 'team': 'O', 'role': 'Lane filler on the left wing'},
                    {'id': 'X1', 'team': 'X', 'role': 'Chases from behind / the side, grabs the waist (illegal, not a play on the ball)', 'guards': 'O1'}],
        'tracks': {'O1': o1, 'O2': o2, 'X1': x1},
        'ball': [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': R(STOP + 0.05), 'dribble': True, 'hand': 1},
                 {'type': 'hold', 'player': 'O1', 'from': R(STOP + 0.05), 'to': DUR}],
        'actions': {'O1': [{'type': 'face', 'from': 0.0, 'to': DUR, 'face': hRun}],
                    'O2': [{'type': 'face', 'from': 0.0, 'to': DUR, 'face': R(heading(O2_0, (-2.3, 6.0)))}],
                    'X1': [{'type': 'face', 'from': 0.0, 'to': DUR, 'face': hRun}]},
        'v33grab': [{'player': 'X1', 'target': 'O1', 'hand': 1, 'from': R(TG - 0.08), 'to': R(STOP + 0.55), 'reach': 0.74, 'z': 0.12}],
        'v33react': [{'player': 'O1', 't': TG, 'dir': [R(-dO[0] * 0.8 + OFF[0] * 0.6), R(-dO[1] * 0.8 + OFF[1] * 0.6)], 'amp': 0.22, 'decay': 0.4}],
        'marks': marks, 'screens': [], 'claims': [],
        'newfouls': {'grabAt': TG, 'speedAtGrab': VMAX, 'contactHand': 'X1 right', 'target': 'O1 waist (left hip)'},
        'notes': ['generated by tactical/specs/_gen-newfouls.py; do not edit by hand',
                  'FIBA OBR 2026 Art. 37.1.1: unnecessary contact, not legitimately attempting to directly play the ball, to stop the progress of the offensive team in transition; from behind/laterally on a player progressing to the basket with no opponent between him and the basket.']}


# ---------------------------------------------------------------- FLAGRANT (high arm on the drive)
def flagrant():
    DUR, TD, TC = 4.2, 0.55, 1.42          # drive starts 0.55, contact 1.42
    O3_0 = (4.5, 6.3)
    WAY = [(4.5, 6.3), (3.6, 5.2), (2.0, 3.9)]
    dD = unit((WAY[2][0] - WAY[0][0], WAY[2][1] - WAY[0][1]))

    def vO(t):
        if t < TD:
            return 0.0
        if t < TC:
            return 4.6 * smooth((t - TD) / 0.35)
        return 4.6 * max(0.0, 1 - (t - TC) / 0.75) ** 1.3
    push = unit((-dD[1], dD[0]))           # perpendicular to the drive
    # X3 attacks from O3's left-back: the push direction goes away from X3
    X3_SIDE = (dD[1], -dD[0])               # right of the drive direction
    pdir = (-X3_SIDE[0], -X3_SIDE[1])

    def extra(t):
        u = smooth((t - TC) / 0.7) if t > TC else 0.0
        return (pdir[0] * 0.6 * u, pdir[1] * 0.6 * u)
    o3 = path_track(O3_0, dD, vO, DUR, extra)
    C = pos_at(o3, TC)
    X3_0 = (O3_0[0] + dD[0] * 0.95 + X3_SIDE[0] * 0.55, O3_0[1] + dD[1] * 0.95 + X3_SIDE[1] * 0.55)
    XC = (C[0] + X3_SIDE[0] * 0.58 - dD[0] * 0.30, C[1] + X3_SIDE[1] * 0.58 - dD[1] * 0.30)
    x3 = []
    t = 0.0
    while t <= DUR + 1e-9:
        if t < TD + 0.12:
            P = X3_0
        elif t <= TC:
            u = smooth((t - TD - 0.12) / (TC - TD - 0.12))
            P = (X3_0[0] + (XC[0] - X3_0[0]) * u, X3_0[1] + (XC[1] - X3_0[1]) * u)
        else:
            u = smooth((t - TC) / 0.55)
            P = (XC[0] + dD[0] * 0.55 * u, XC[1] + dD[1] * 0.55 * u)
        x3.append([R(t), R(P[0]), R(P[1])])
        t += DT
    hD = R(heading(O3_0, WAY[2]))
    marks = {'start': 0.0, 'drive': TD, 'contact': TC, 'end': DUR}
    return {
        'id': 'nf-fla', 'title': 'FLAGRANT FOUL: beaten X3 swings his arm high into the driver (not a basketball play, reckless)',
        'duration': DUR, **COMMON,
        'players': [{'id': 'O3', 'team': 'O', 'role': 'Drives from the right wing, still dribbling at the contact'},
                    {'id': 'X3', 'team': 'X', 'role': 'Beaten defender, high arm swing into the upper chest (flagrant)', 'guards': 'O3'}],
        'tracks': {'O3': o3, 'X3': x3},
        'ball': [{'type': 'hold', 'player': 'O3', 'from': 0.0, 'to': TD},
                 {'type': 'hold', 'player': 'O3', 'from': TD, 'to': R(TC + 0.06), 'dribble': True, 'hand': -1},
                 {'type': 'hold', 'player': 'O3', 'from': R(TC + 0.06), 'to': DUR}],
        'actions': {'O3': [{'type': 'face', 'from': 0.0, 'to': TD, 'face': 'rim'}, {'type': 'face', 'from': TD + 0.05, 'to': DUR, 'face': hD}],
                    'X3': [{'type': 'stance', 'from': 0.0, 'to': TD + 0.1, 'face': 'O3'}, {'type': 'face', 'from': TD + 0.25, 'to': DUR, 'face': hD}]},
        'v33strike': [{'player': 'X3', 'target': 'O3', 'hand': 0, 't0': R(TC - 0.42), 't': TC, 't1': R(TC + 0.6), 'dz': 0.0, 'out': 0.19}],
        'v33react': [{'player': 'O3', 't': TC, 'dir': [R(pdir[0] * 0.7 - dD[0] * 0.7), R(pdir[1] * 0.7 - dD[1] * 0.7)], 'amp': 0.42, 'decay': 0.42}],
        'marks': marks, 'screens': [], 'claims': [],
        'newfouls': {'contactAt': TC, 'contactHand': 'X3 left', 'target': 'O3 upper chest / collarbone', 'dribbling': True},
        'notes': ['generated by tactical/specs/_gen-newfouls.py; do not edit by hand',
                  'FIBA OBR 2026 Art. 38.1.1: not a legitimate basketball play; reckless, violent or dangerous act which may cause injury; excessive, hard contact.']}


if __name__ == '__main__':
    for p in (disruptive(), flagrant()):
        a, b = list(p['tracks'])[0], list(p['tracks'])[-1]
        dmin = min((math.hypot(x[1] - y[1], x[2] - y[2]), x[0]) for x, y in zip(p['tracks'][a], p['tracks'][b]))
        print(p['id'], 'min root distance', a, b, round(dmin[0], 3), 'at', dmin[1])
        json.dump(p, open(os.path.join(PLAYS, p['id'] + '.json'), 'w'), indent=1)
        print(p['id'], p['duration'], p['marks'])
