#!/usr/bin/env python3
"""E2A BASKETBALL IQ - RAM SPAIN PICK & ROLL: THE SKIP PASS TRAP (owner master prompt 2026-12-05 16:44Z).

Reconstruction of the two source diagrams (third-party reel "Ram Spain PNR Skip", analysed only, never reused):
  diagram 1: 2 (left wing) sets the RAM screen for 5 (left short corner) -> 5 runs to the top; 2 relocates to the left
             corner (blue); 3 (right block) flashes to the free-throw line; 4 (right wing) to the right corner; 1 dribbles in.
  diagram 2: 5 sets the ball screen high, 1 attacks the RIGHT wing; 3 back-screens 5's defender (Spain); 5 rolls to the
             rim (blue); skip pass 1 -> 2 in the left corner (blue dashed).
Coordinates (as written below): x lateral (negative = the offence's LEFT, diagram view; mirrored at output, see build()), y from the baseline (rim at (0, 1.575)), metres, FIBA court.

Coverage chosen (E2A didactic, stated in the docs): man-to-man, X5 forced into a DROP by the RAM (he never reaches the
level of the screen), X1 over the top, X3 stays attached to the back-screener O3 (who pops to the right slot), X4 stays
with O4 (strong-side corner, one pass away). Help on the roll = the weak-side LOW MAN X2 (O2's defender).
The two plays are IDENTICAL up to the decision (marks.decide = 4.40 s) and only diverge after it:
  rs-a-help  READ 1: X2 tags the roller -> O1 skips to O2 -> corner three (the source's result).
  rs-b-stay  READ 2: X2 stays home with O2 -> O1 bounce-passes the roller -> left-hand layup (E2A counter, not in the source).
  python3 tactical/specs/_gen-ramspain-skip.py   (writes tactical/plays/rs-a-help.json + rs-b-stay.json)
"""
import copy, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
PLAYS = os.path.join(HERE, '..', 'plays')
G, H = 9.81, 0.42
AIR_UP = math.sqrt(2 * H / G)
TD = 4.40

# ------------------------------------------------------------------ common action (0 -> TD)
C = {
    'O1': [[0.0, -4.4, 11.0, 'fly'], [0.6, -3.8, 10.85], [1.4, -3.05, 10.6], [2.2, -2.55, 10.45], [2.7, -2.3, 10.4],
           [3.0, -2.0, 10.38], [3.3, -1.2, 10.42], [3.6, 0.2, 10.35], [3.9, 1.55, 9.9], [4.2, 2.8, 8.95], [4.4, 3.5, 8.25]],
    'O2': [[0.0, -5.4, 6.9, 'fly'], [0.3, -5.1, 6.3], [0.6, -4.4, 5.3], [0.85, -3.75, 4.5], [1.05, -3.38, 4.14], [1.2, -3.25, 4.05], [1.8, -3.25, 4.05],
           [1.92, -3.35, 4.06], [2.05, -3.62, 4.04], [2.2, -4.05, 3.85], [2.4, -4.6, 3.4], [2.65, -5.35, 2.65], [3.15, -6.5, 1.75], [3.6, -6.95, 1.38], [3.8, -7.0, 1.35], [4.4, -7.0, 1.35]],
    'O5': [[0.0, -4.4, 1.9, 'fly'], [1.0, -4.45, 1.95], [1.25, -4.38, 2.55], [1.5, -4.05, 3.65], [1.7, -3.65, 4.7], [2.0, -2.9, 5.9],
           [2.35, -1.95, 7.3], [2.7, -1.05, 8.6], [2.92, -0.62, 9.3], [3.05, -0.55, 9.4], [3.5, -0.55, 9.4], [3.65, -0.53, 9.3],
           [3.8, -0.52, 9.05], [4.0, -0.5, 8.5], [4.2, -0.5, 7.75], [4.4, -0.5, 6.95]],
    'O3': [[0.0, 3.1, 2.2, 'fly'], [1.5, 3.1, 2.25], [1.9, 2.6, 2.9], [2.4, 1.6, 4.0], [2.9, 0.85, 5.3], [3.3, 0.62, 6.0],
           [3.65, 0.7, 6.6], [3.88, 0.75, 6.8], [4.4, 0.75, 6.8]],
    'O4': [[0.0, 3.4, 5.6, 'fly'], [1.0, 3.5, 5.5], [1.6, 4.3, 4.6], [2.2, 5.6, 3.2], [2.7, 6.6, 2.0], [3.1, 6.95, 1.45], [4.4, 6.95, 1.45]],
    'X1': [[0.0, -3.85, 10.2, 'fly'], [0.6, -3.3, 10.05], [1.4, -2.6, 9.8], [2.2, -2.1, 9.65], [2.7, -1.9, 9.62], [3.0, -1.65, 9.62],
           [3.25, -1.12, 9.66], [3.55, -1.05, 9.72], [3.75, -0.85, 10.15], [3.95, -0.15, 10.42], [4.2, 1.0, 10.05], [4.4, 1.95, 9.45]],
    'X2': [[0.0, -4.55, 6.2, 'fly'], [0.3, -4.3, 5.85], [0.6, -3.55, 5.0], [0.9, -2.75, 4.5], [1.15, -2.5, 4.4], [1.8, -2.5, 4.4], [2.0, -2.75, 4.3],
           [2.6, -3.6, 3.6], [3.2, -4.3, 2.9], [3.7, -4.55, 2.55], [4.4, -4.6, 2.45]],
    'X5': [[0.0, -3.7, 2.3, 'fly'], [1.0, -3.72, 2.4], [1.3, -3.62, 2.95], [1.52, -3.42, 3.42], [1.85, -3.3, 3.5], [2.0, -2.95, 3.55], [2.2, -2.4, 3.85],
           [2.5, -1.75, 5.0], [2.9, -1.25, 6.4], [3.3, -0.92, 7.3], [3.6, -0.1, 7.55], [3.9, 0.82, 7.55], [4.05, 0.98, 7.47],
           [4.4, 1.0, 7.45]],
    'X3': [[0.0, 2.4, 2.7, 'fly'], [1.5, 2.4, 2.75], [1.9, 2.05, 2.6], [2.4, 1.4, 3.4], [2.9, 0.95, 4.55], [3.3, 1.1, 5.3],
           [3.85, 1.45, 5.85], [4.4, 1.6, 6.0]],
    'X4': [[0.0, 2.7, 4.9, 'fly'], [1.0, 2.75, 4.85], [1.6, 3.4, 4.15], [2.2, 4.6, 3.0], [2.7, 5.5, 2.25], [3.2, 5.7, 2.05], [4.4, 5.7, 2.05]],
}

PLAYERS = [
    ('O1', 'O', 'Ball handler: brings it in, uses the ball screen, attacks the RIGHT wing, reads the low man'),
    ('O2', 'O', 'RAM screener for O5, then relocates to the LEFT corner (weak-side shooter)'),
    ('O3', 'O', 'Spain back-screener: flashes to the free-throw line, back-screens X5, pops to the right slot'),
    ('O4', 'O', 'Strong-side spacer: right corner'),
    ('O5', 'O', 'Uses the RAM, sets the ball screen high, rolls behind the back screen'),
    ('X1', 'X', 'On the ball: hit by the ball screen, trails over the top', 'O1'),
    ('X2', 'X', 'On O2: weak-side LOW MAN, the help decision (helps = A / stays = B)', 'O2'),
    ('X3', 'X', 'On the back-screener O3: stays attached, follows the pop', 'O3'),
    ('X4', 'X', 'On O4: strong-side corner, one pass away, stays', 'O4'),
    ('X5', 'X', 'On O5: caught by the RAM (forced into a drop), then back-screened by O3', 'O5'),
]

MARKS = {'start': 0.0, 'ram': 1.22, 'ramhit': 1.6, 'ramoff': 1.8, 'relocate': 1.85, 'ballscreen': 3.05, 'screenhit': 3.3, 'roll': 3.52,
         'backscreen': 3.9, 'backhit': 4.15, 'decide': TD}


def common_actions():
    return {
        'O1': [{'type': 'face', 'from': 3.85, 'to': 4.35, 'face': 'O5'}],
        'O2': [{'type': 'face', 'from': 0.0, 'to': 0.7, 'face': 'ball'}, {'type': 'screen', 'from': 1.22, 'to': 1.8, 'face': 'X5'},
               {'type': 'face', 'from': 1.85, 'to': 4.4, 'face': 'ball'}],
        'O3': [{'type': 'face', 'from': 0.0, 'to': 3.6, 'face': 'ball'}, {'type': 'screen', 'from': 3.9, 'to': 4.45, 'face': 'X5'}],
        'O4': [{'type': 'face', 'from': 0.0, 'to': 9.0, 'face': 'ball'}],
        'O5': [{'type': 'face', 'from': 0.0, 'to': 1.0, 'face': 'ball'}, {'type': 'screen', 'from': 3.06, 'to': 3.5, 'face': 'X1'},
               {'type': 'roll', 'from': 3.52, 'to': 4.6, 'face': 'O1'}],
        'X1': [{'type': 'stance', 'from': 0.0, 'to': 3.2, 'face': 'O1'}, {'type': 'bump', 'from': 3.25, 'to': 3.55},
               {'type': 'stance', 'from': 3.62, 'to': 9.0, 'face': 'O1'}],
        'X2': [{'type': 'stance', 'from': 0.0, 'to': 0.95, 'face': 'O2'}, {'type': 'stance', 'from': 1.0, 'to': 1.8, 'face': 'O5'},
               {'type': 'stance', 'from': 1.9, 'to': 4.38, 'face': 'ball'}],
        'X3': [{'type': 'stance', 'from': 0.0, 'to': 9.0, 'face': 'O3'}],
        'X4': [{'type': 'stance', 'from': 0.0, 'to': 2.75, 'face': 'O4'}, {'type': 'stance', 'from': 2.8, 'to': 9.0, 'face': 'ball'}],
        'X5': [{'type': 'stance', 'from': 0.0, 'to': 1.45, 'face': 'O5'}, {'type': 'bump', 'from': 1.5, 'to': 1.85, 'face': 'O2'},
               {'type': 'stance', 'from': 1.9, 'to': 4.0, 'face': 'O1'}, {'type': 'bump', 'from': 4.05, 'to': 4.45, 'face': 'O3'}],
    }


V33X = {
    'O5': [{'k': 'look', 't': 0.6, 'at': 'O2', 'b': 0.2}, {'k': 'burst', 't': 1.28, 'side': 1, 'wide': 0.3}, {'k': 'look', 't': 2.2, 'at': 'X1', 'b': 0.2},
           {'k': 'burst', 't': 3.54, 'side': 0, 'wide': 0.3}, {'k': 'look', 't': 3.95, 'at': 'O1', 'b': 0.2}],
    'O1': [{'k': 'look', 't': 0.4, 'at': 'X1', 'b': 0.2}, {'k': 'burst', 't': 3.22, 'side': 1, 'wide': 0.3}, {'k': 'look', 't': 4.15, 'at': 'X2', 'b': 0.2}],
    'O2': [{'k': 'look', 't': 0.85, 'at': 'X5', 'b': 0.2}, {'k': 'look', 't': 2.6, 'at': 'O1', 'b': 0.2}],
    'O3': [{'k': 'look', 't': 3.55, 'at': 'X5', 'b': 0.2}],
    'X5': [{'k': 'look', 't': 1.2, 'at': 'O5', 'b': 0.15}, {'k': 'look', 't': 2.4, 'at': 'O1', 'b': 0.15}, {'k': 'look', 't': 4.5, 'at': 'O5', 'b': 0.15}],
    'X2': [{'k': 'look', 't': 1.0, 'at': 'O5', 'b': 0.2}, {'k': 'look', 't': 2.4, 'at': 'O2', 'b': 0.2}, {'k': 'look', 't': 4.0, 'at': 'O5', 'b': 0.2}],
}

BASE = {'squareUp': True, 'catchV2': 2, 'handBallClear': True, 'v33': 'compile', 'realism': 3, 'v4': True, 'motionTune': {'capLeg': 0.93},
        'kitSet': 'iqfull', 'garment': 'straps', 'v33look': 2, 'v33shotRecover': 'relaxed', 'v33arms2': True, 'screens': [],
        'concept': 'ram-spain-pnr-skip',
        'source': ("Third-party reel 'Barcelona Ram Spain PNR Skip' (EuroLeague footage + 2 diagrams, analysed only, never reused); "
                   "E2A didactic reconstruction; FIBA court (3-pt 6.75 m, corner 6.60 m).")}


def build(branch):
    tr = copy.deepcopy(C)
    act = common_actions()
    marks = dict(MARKS)
    v33 = copy.deepcopy(V33X)
    if branch == 'A':
        PASS, CATCH = 5.0, 6.05
        REL = 6.68
        MAKE = round(REL + 1.07, 3)
        DUR = 9.0
        tr['O1'] += [[4.75, 4.35, 7.2], [4.98, 4.58, 6.9], [DUR, 4.6, 6.88]]
        tr['O2'] += [[DUR, -7.0, 1.35]]
        tr['O5'] += [[4.65, -0.5, 5.95], [4.95, -0.46, 5.02], [5.3, -0.4, 4.35], [5.7, -0.36, 4.1], [DUR, -0.36, 4.08]]
        tr['O3'] += [[4.5, 0.8, 6.85], [4.8, 1.5, 7.6], [5.1, 2.1, 8.3], [5.4, 2.35, 8.55], [DUR, 2.35, 8.55]]
        tr['O4'] += [[DUR, 6.95, 1.45]]
        tr['X1'] += [[4.7, 3.0, 8.55], [5.0, 3.5, 8.05], [5.3, 3.65, 7.85], [DUR, 3.65, 7.85]]
        tr['X2'] += [[4.65, -3.9, 2.75], [4.95, -2.75, 3.1], [5.3, -1.45, 3.45], [5.6, -1.4, 3.45], [5.95, -2.55, 2.95],
                     [6.3, -3.85, 2.45], [6.65, -4.95, 2.05], [6.95, -5.65, 1.8], [7.4, -5.85, 1.74], [DUR, -5.85, 1.74]]
        tr['X5'] += [[4.48, 0.92, 7.52], [4.66, 0.5, 7.76], [4.85, 0.02, 7.58], [5.05, -0.22, 6.95], [5.25, -0.1, 6.0], [5.6, 0.3, 5.15], [6.0, 0.42, 4.9], [DUR, 0.42, 4.9]]
        tr['X3'] += [[4.8, 2.05, 6.95], [5.1, 2.3, 7.45], [5.4, 2.25, 7.75], [DUR, 2.25, 7.75]]
        tr['X4'] += [[DUR, 5.7, 2.05]]
        ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 4.57, 'dribble': True},
                {'type': 'hold', 'player': 'O1', 'from': 4.57, 'to': PASS},
                {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': PASS, 't1': CATCH, 'style': 'overhead', 'eyes': 0.4, 'phased': True, 'arc': 3.1},
                {'type': 'hold', 'player': 'O2', 'from': CATCH, 'to': REL},
                {'type': 'shot', 'player': 'O2', 't0': REL, 't1': MAKE, 'make': True, 'three': True}]
        act['O1'] += [{'type': 'face', 'from': 4.45, 'to': 5.2, 'face': 'O2'}, {'type': 'face', 'from': 5.25, 'to': DUR, 'face': 'ball'}]
        act['O2'] += [{'type': 'catchReady', 'from': 5.45, 'to': CATCH, 'face': 'O1'}, {'type': 'face', 'from': CATCH + 0.06, 'to': MAKE, 'face': 'rim'},
                      {'type': 'celebrate', 'from': round(MAKE + 0.25, 3), 'to': round(MAKE + 0.95, 3)}]
        act['O3'] += [{'type': 'face', 'from': 4.5, 'to': DUR, 'face': 'ball'}]
        act['O5'] += [{'type': 'seal', 'from': 5.3, 'to': 6.4, 'face': 'X2'}, {'type': 'face', 'from': 6.45, 'to': DUR, 'face': 'ball'}]
        act['X2'] += [{'type': 'stance', 'from': 4.42, 'to': 5.55, 'face': 'O5'}, {'type': 'closeout', 'from': 5.62, 'to': 6.65, 'face': 'O2'},
                      {'type': 'contest', 'from': 6.66, 'to': 7.2, 'face': 'O2'}, {'type': 'stance', 'from': 7.3, 'to': DUR, 'face': 'ball'}]
        act['X5'] += [{'type': 'stance', 'from': 4.5, 'to': DUR, 'face': 'O5'}]
        v33['O1'].append({'k': 'look', 't': 4.62, 'at': 'O2', 'b': 0.2})
        v33['O2'].append({'k': 'look', 't': 4.9, 'at': 'O1', 'b': 0.2})
        marks.update({'tag': 5.3, 'pass': PASS, 'catch': CATCH, 'release': REL, 'make': MAKE, 'end': DUR})
        claims = [
            {'type': 'far', 'a': 'X2', 'b': 'O2', 'at': 'pass', 'min': 3.0, 'says': 'If the corner defender helps stop the roll'},
            {'type': 'near', 'a': 'X2', 'b': 'O5', 'at': 'tag', 'max': 1.6, 'says': 'the corner defender helps on the roll'},
            {'type': 'open', 'player': 'O2', 'at': 'release', 'min': 1.8, 'says': 'the skip pass finds the open shooter'},
            {'type': 'behind_arc', 'player': 'O2', 'at': 'release', 'says': 'Catch. Shoot. Three.'},
            {'type': 'order', 'marks': ['ram', 'ballscreen', 'roll', 'backscreen', 'decide', 'pass', 'catch', 'release', 'make'], 'says': 'order'}]
        pid, title = 'rs-a-help', 'RAM Spain PnR Skip - READ 1: X2 helps on the roll -> skip pass -> corner three'
    else:
        PASS, CATCH = 4.8, 5.35
        TK = round(CATCH + 0.41, 3)
        REL = round(TK + AIR_UP - 0.035, 3)
        MAKE = round(REL + 0.40, 3)
        LAND = TK + 2 * AIR_UP
        DUR = 8.0
        tr['O1'] += [[4.7, 4.3, 7.35], [4.9, 4.52, 7.05], [5.15, 4.6, 6.92], [DUR, 4.6, 6.92]]
        tr['O2'] += [[DUR, -7.0, 1.35]]
        tr['O5'] += [[4.65, -0.5, 5.95], [4.95, -0.45, 5.05], [5.15, -0.4, 4.5], [CATCH, -0.37, 3.98], [TK, -0.45, 3.08], [round(TK + AIR_UP, 3), -0.42, 2.66],
                     [round(LAND, 3), -0.4, 2.3], [round(LAND + 0.3, 3), -0.48, 2.0], [round(LAND + 0.7, 3), -0.62, 1.88], [DUR, -0.64, 1.87]]
        tr['O3'] += [[4.5, 0.8, 6.85], [4.8, 1.5, 7.6], [5.1, 2.1, 8.3], [5.4, 2.35, 8.55], [DUR, 2.35, 8.55]]
        tr['O4'] += [[DUR, 6.95, 1.45]]
        tr['X1'] += [[4.7, 3.0, 8.6], [5.0, 3.45, 8.15], [5.3, 3.6, 7.95], [DUR, 3.6, 7.95]]
        tr['X2'] += [[4.6, -4.84, 2.3], [4.82, -5.26, 2.05], [5.15, -5.55, 1.92], [5.5, -5.65, 1.88], [DUR, -5.65, 1.88]]
        tr['X5'] += [[4.48, 0.92, 7.52], [4.66, 0.5, 7.76], [4.85, 0.02, 7.58], [5.05, -0.22, 6.95], [5.3, -0.36, 5.9], [5.65, -0.22, 4.75], [6.0, 0.14, 3.8], [6.35, 0.38, 3.18],
                     [6.75, 0.5, 2.9], [DUR, 0.5, 2.9]]
        tr['X3'] += [[4.8, 2.05, 6.95], [5.1, 2.3, 7.45], [5.4, 2.25, 7.75], [DUR, 2.25, 7.75]]
        tr['X4'] += [[5.0, 5.5, 2.15], [5.4, 5.25, 2.25], [DUR, 5.25, 2.25]]
        ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 4.64, 'dribble': True},
                {'type': 'hold', 'player': 'O1', 'from': 4.64, 'to': PASS},
                {'type': 'pass', 'from': 'O1', 'to': 'O5', 't0': PASS, 't1': CATCH, 'style': 'bounce', 'lead': True, 'eyes': 0.3},
                {'type': 'hold', 'player': 'O5', 'from': CATCH, 'to': REL},
                {'type': 'layup', 'player': 'O5', 't0': REL, 't1': MAKE, 'make': True, 'hand': 1, 'H': H, 'glass': [0.27, 3.42]}]
        act['O1'] += [{'type': 'face', 'from': 4.4, 'to': 5.0, 'face': 'O5'}, {'type': 'face', 'from': 5.05, 'to': DUR, 'face': 'ball'}]
        act['O2'] += [{'type': 'face', 'from': 4.45, 'to': DUR, 'face': 'ball'}]
        act['O3'] += [{'type': 'face', 'from': 4.5, 'to': DUR, 'face': 'ball'}]
        act['O5'] += [{'type': 'catchReady', 'from': 4.62, 'to': round(CATCH + 0.02, 3), 'face': 'O1'},
                      {'type': 'face', 'from': round(CATCH + 0.03, 3), 'to': round(MAKE + 0.4, 3), 'face': 'rim'},
                      {'type': 'celebrate', 'from': round(MAKE + 0.55, 3), 'to': round(MAKE + 1.3, 3)}]
        act['X2'] += [{'type': 'stance', 'from': 4.42, 'to': DUR, 'face': 'O2'}]
        act['X5'] += [{'type': 'stance', 'from': 4.5, 'to': round(REL - 0.05, 3), 'face': 'O5'},
                      {'type': 'contest', 'from': REL, 'to': round(MAKE + 0.05, 3), 'face': 'O5'}]
        v33['O1'].append({'k': 'look', 't': 4.45, 'at': 'O5', 'b': 0.2})
        v33['X2'].append({'k': 'look', 't': 4.6, 'at': 'O2', 'b': 0.2})
        marks.update({'stay': 4.6, 'pass': PASS, 'catch': CATCH, 'gather': CATCH, 'takeoff': TK, 'release': REL, 'make': MAKE, 'end': DUR})
        claims = [
            {'type': 'near', 'a': 'X2', 'b': 'O2', 'at': 'pass', 'max': 2.0, 'says': 'if that defender stays home'},
            {'type': 'far', 'a': 'X5', 'b': 'O5', 'at': 'catch', 'min': 1.5, 'says': 'the big can roll behind the defense'},
            {'type': 'near_rim', 'player': 'O5', 'at': 'release', 'max': 1.3, 'says': 'Finish at the rim.'},
            {'type': 'open', 'player': 'O5', 'at': 'release', 'min': 1.0, 'says': 'Pass inside. Finish at the rim.'},
            {'type': 'order', 'marks': ['ram', 'ballscreen', 'roll', 'backscreen', 'decide', 'pass', 'catch', 'takeoff', 'release', 'make'], 'says': 'order'}]
        pid, title = 'rs-b-stay', 'RAM Spain PnR Skip - READ 2: X2 stays home -> pass to the roller -> layup'
    common_claims = [
        {'type': 'near', 'a': 'O2', 'b': 'X5', 'at': 'ramhit', 'max': 0.8, 'says': 'the RAM screen frees the big'},
        {'type': 'near', 'a': 'O5', 'b': 'X1', 'at': 'screenhit', 'max': 0.75, 'says': 'the big sets the pick'},
        {'type': 'near', 'a': 'O3', 'b': 'X5', 'at': 'backhit', 'max': 0.8, 'says': "a second player back-screens the roller's defender"},
        {'type': 'far', 'a': 'X5', 'b': 'O5', 'at': 'decide', 'min': 1.5, 'says': 'the roller is ahead of his defender at the decision'}]
    p = {'id': pid, 'title': title, 'duration': DUR, **BASE,
         'players': [{'id': x[0], 'team': x[1], 'role': x[2], **({'guards': x[3]} if len(x) > 3 else {})} for x in PLAYERS],
         'tracks': tr, 'ball': ball, 'marks': marks, 'actions': act, 'v33extra': v33, 'claims': common_claims + claims,
         'notes': [f'Generated by tactical/specs/_gen-ramspain-skip.py (branch {branch}); identical to the other read up to {TD} s.']}
    # ENGINE MIRROR (verified on a still 2026-12-05): with the standard camera (orbit yaw 0, basket at the top of the
    # frame, as in the source diagrams) +x is drawn on the LEFT. The tracks above are written in diagram coordinates
    # (negative = the offence's left); flip x once here so the render matches the diagrams (O2 left corner, O1 right wing).
    for k in p['tracks'].values():
        for w in k:
            w[1] = round(-w[1], 3)
    return p


def main():
    for b in 'AB':
        p = build(b)
        json.dump(p, open(os.path.join(PLAYS, p['id'] + '.json'), 'w'), indent=1, ensure_ascii=False)
        print(p['id'], p['duration'], p['marks'])


main()
