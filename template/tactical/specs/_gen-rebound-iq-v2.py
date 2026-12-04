#!/usr/bin/env python3
"""E2A Basketball IQ "REBOUNDING IQ V2" (owner ultra-premium rebuild brief 4 Dec 2026 17:05Z). Original E2A plays,
generic coaching knowledge. V1 plays (_gen-rebound-iq.py) are untouched.

V2 vs V1:
  * opt-in play.v33arms2 (human arms: shoulder girdle that elevates / protracts, asymmetric arm timing, live seal arms,
    arms that trail the turn, phased rebound catch). See produccion/rebound-iq/v2/E2A_Rebounding_V1_Animation_Diagnosis.md
  * the SEAL is a phase sequence on the play clock, never a freeze:
      A locate        1.00-1.16  head glance to O9 at the release (the eyes leave the ball)
      B plant + turn  1.16-1.84  three quick steps to meet O9 (hit first), reverse turn: hips lead, torso follows,
                                 arms swing with the turn
      C establish     1.84-2.04  wide base, sit, elbows bent inside the stance width, back and hips on O9's thighs
      D maintain      2.04-2.50  O9 tries the baseline side, then the middle: X7 shifts his weight over planted feet
                                 and slides one short step with him (micro-adjustments, no hands on O9)
      E release       2.50-2.60  the ball is off the ring and coming down: X7 releases the seal and goes to it
  * a longer shot (1.3 s, higher arc) and a longer, higher rebound off the ring (0.85 s)
  * ATTACK on the jump clock (motion33.reboundOut2): track, load, push-off, arm drive, reach, contact at the apex,
    give, pull to the chin, land with the ball chinned
  * reb2-open: the opening contrast (same miss, two rebounders: X7 prepares early, X4 waits for the miss and loses O4)

  python3 tactical/specs/_gen-rebound-iq-v2.py
"""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
PLAYS = os.path.join(HERE, '..', 'plays')
G = 9.81

SHOT_T0, RIM_T = 1.00, 2.30
CATCH_T = 3.15
H_REB = 0.50
AIR = math.sqrt(2 * H_REB / G)
TK = CATCH_T - AIR
LAND = CATCH_T + AIR
DUR = 4.9

COMMON = {
    'squareUp': True, 'catchV2': 2, 'handBallClear': True, 'v33': 'compile', 'realism': 3, 'v4': True,
    'motionTune': {'capLeg': 0.93}, 'kitSet': 'iqfull', 'garment': 'straps', 'v33look': 2, 'v33shotRecover': 'relaxed',
    'v33arms2': True,
}
PLAYERS = [
    {'id': 'O2', 'team': 'O', 'role': 'Shooter, right wing three'},
    {'id': 'X2', 'team': 'X', 'role': 'Closes out on the shooter', 'guards': 'O2'},
    {'id': 'O9', 'team': 'O', 'role': "7'0\" centre, crashes the glass from the weak side"},
    {'id': 'X7', 'team': 'X', 'role': "6'7\" rebounder (E2A): read, seal, attack", 'guards': 'O9'},
]


def STEP(side, lift, land, f, l, h=0.08):
    return {'k': 'step', 'side': side, 'lift': r(lift), 'land': r(land), 'f': f, 'l': l, 'heel': -0.1, 'h': h}


def r(x):
    return round(x, 3)


def shot_events(catcher, catch_t):
    return [
        {'type': 'hold', 'player': 'O2', 'from': 0.0, 'to': SHOT_T0},
        {'type': 'shot', 'player': 'O2', 't0': SHOT_T0, 't1': RIM_T, 'make': False, 'hit': 0.08, 'hitLat': -0.26},
        {'type': 'reb', 'player': catcher, 't0': RIM_T, 't1': catch_t, 'H': H_REB},
        {'type': 'hold', 'player': catcher, 'from': catch_t, 'to': DUR + 0.05},
    ]


def shooter_tracks():
    return {
        'O2': [[0.0, 5.0, 6.0], [DUR, 5.0, 6.0]],
        'X2': [[0.0, 3.95, 4.95], [0.3, 4.0, 5.0], [0.9, 4.42, 5.38], [1.2, 4.47, 5.43], [DUR, 4.45, 5.38]],
    }


def shooter_actions():
    return {
        'O2': [{'type': 'face', 'from': 0.0, 'to': 2.9, 'face': 'rim'}],
        'X2': [{'type': 'contest', 'from': 0.8, 'to': 1.35, 'face': 'O2'}, {'type': 'face', 'from': 1.4, 'to': DUR, 'face': 'ball'}],
    }


def x7_ready():
    # A locate / B meet + turn / C establish / D maintain (weight shifts over planted feet + one slide) / E release + attack
    tr = [[0.0, -1.6, 3.52], [0.98, -1.6, 3.52], [1.06, -1.625, 3.485], [1.16, -1.72, 3.35], [1.52, -2.26, 2.42], [1.64, -2.32, 2.32],
          [1.84, -2.33, 2.3],
          # D: weight shift toward baseline (O9 leans there), slide one step, back to the middle
          [2.04, -2.33, 2.3], [2.16, -2.38, 2.28], [2.32, -2.45, 2.25], [2.42, -2.43, 2.26], [2.5, -2.39, 2.27],
          # E + attack: two steps to the ball side, 1-2 stop, jump
          [2.6, -2.32, 2.2], [r(TK - 0.06), -2.12, 1.92], [r(CATCH_T), -2.02, 1.8], [r(LAND), -1.98, 1.76],
          [r(LAND + 0.45), -1.95, 1.77], [DUR, -1.95, 1.77]]
    act = [
        {'type': 'face', 'from': 0.0, 'to': 1.04, 'face': 'ball'},
        {'type': 'face', 'from': 1.16, 'to': 1.54, 'face': 'O9'},
        {'type': 'boxout', 'from': 1.6, 'to': 2.5, 'face': 'rim'},
        {'type': 'face', 'from': 2.52, 'to': r(LAND + 0.2), 'face': 0.0},
        {'type': 'chin', 'from': r(CATCH_T), 'to': DUR, 'face': 0.25},
    ]
    extra = [
        # A: the head finds O9 at the release (glance), back to the ball once the seal is set
        {'k': 'look', 't': 1.12, 'at': 'O9', 'b': 0.26}, {'k': 'look', 't': 1.9, 'at': 'ball', 'b': 0.3},
        # B: three quick steps to meet O9, then the reverse turn re-plants both feet wide under the new facing
        STEP(1, 1.04, 1.2, 0.16, 0.12), STEP(0, 1.17, 1.33, 0.18, -0.12), STEP(1, 1.3, 1.46, 0.14, 0.14),
        STEP(0, 1.44, 1.6, 0.02, -0.2),
        STEP(1, 1.62, 1.78, -0.05, 0.3), STEP(0, 1.74, 1.9, -0.04, -0.3),
        # D: one short slide toward the baseline with O9 (lead foot, then the trail foot), then hold
        STEP(1, 2.14, 2.25, -0.02, 0.32, 0.05), STEP(0, 2.23, 2.34, -0.02, -0.3, 0.05),
    ]
    still = [[1.64, 2.5]]
    pieces = [{'a': 1.0, 'b': 1.64, 'mode': 'run'}, {'a': 2.5, 'b': 3.45, 'mode': 'run'}]
    return tr, act, extra, still, pieces


def o9_ready():
    tr = [[0.0, -4.2, 3.72], [1.05, -4.2, 3.72], [1.3, -3.6, 3.3], [1.55, -3.05, 2.75], [1.8, -2.93, 2.56],
          # D: tries the baseline side (left in his eyes), is held, tries back to the middle
          [2.05, -2.9, 2.5], [2.2, -2.97, 2.43], [2.34, -3.02, 2.39], [2.46, -2.96, 2.45],
          # after the release: goes for the ball late
          [2.75, -2.76, 2.3], [3.3, -2.62, 2.2], [DUR, -2.64, 2.22]]
    act = [
        {'type': 'face', 'from': 0.0, 'to': 1.02, 'face': 'ball'},
        {'type': 'crash', 'from': 1.3, 'to': 3.0, 'face': 'rim'},
        {'type': 'rebjump', 'from': 3.46, 'to': 3.46, 'H': 0.4},
        {'type': 'face', 'from': 3.02, 'to': DUR, 'face': 'X7'},
    ]
    extra = [{'k': 'look', 't': 1.0, 'at': 'ball', 'b': 0.25},
             STEP(1, 1.07, 1.23, 0.18, 0.12), STEP(0, 1.2, 1.36, 0.2, -0.12), STEP(1, 1.33, 1.49, 0.15, 0.13), STEP(0, 1.47, 1.63, 0.04, -0.17),
             STEP(0, 2.1, 2.24, 0.02, -0.17, 0.05), STEP(1, 2.3, 2.42, 0.0, 0.17, 0.05)]
    return tr, act, extra


def ready(pid='reb2-ready', title='Rebounding IQ V2: READ, SEAL, ATTACK (X7 wins the space first)'):
    tr = shooter_tracks()
    act = shooter_actions()
    x7, ax7, ex7, st7, pc7 = x7_ready()
    o9, ao9, eo9 = o9_ready()
    tr['X7'], act['X7'], tr['O9'], act['O9'] = x7, ax7, o9, ao9
    extra = {'X7': ex7, 'O9': eo9}
    marks = {'start': 0.0, 'release': SHOT_T0, 'locate': 1.0, 'turn': 1.6, 'establish': 1.84, 'maintain': 2.04,
             'rim': RIM_T, 'releaseSeal': 2.5, 'takeoff': r(TK), 'catch': CATCH_T, 'land': r(LAND), 'end': DUR}
    return play(pid, title, tr, shot_events('X7', CATCH_T), act, extra, marks, {'X7': pc7}, {'X7': st7, 'O9': [[1.8, 2.48]]})


def late():
    tr = shooter_tracks()
    tr['X7'] = [[0.0, -1.55, 3.55], [2.36, -1.58, 3.5], [2.8, -1.75, 2.75], [3.3, -1.8, 2.45], [DUR, -1.82, 2.42]]
    tr['O9'] = [[0.0, -4.25, 3.75], [1.05, -4.2, 3.72], [1.6, -3.1, 2.75], [2.1, -2.4, 1.98], [r(TK - 0.06), -2.12, 1.8],
                [r(CATCH_T), -2.02, 1.74], [r(LAND), -1.98, 1.7], [r(LAND + 0.45), -1.95, 1.72], [DUR, -1.95, 1.72]]
    act = shooter_actions()
    act['X7'] = [{'type': 'face', 'from': 0.0, 'to': 2.44, 'face': 'ball'}, {'type': 'rebjump', 'from': 3.49, 'to': 3.49, 'H': 0.35},
                 {'type': 'face', 'from': 2.48, 'to': DUR, 'face': 'ball'}]
    act['O9'] = [{'type': 'face', 'from': 0.0, 'to': 1.02, 'face': 'ball'},
                 {'type': 'face', 'from': 2.2, 'to': r(LAND + 0.2), 'face': 0.0},
                 {'type': 'chin', 'from': r(CATCH_T), 'to': DUR, 'face': 0.25}]
    extra = {'X7': [{'k': 'look', 't': 0.9, 'at': 'ball', 'b': 0.2}], 'O9': [{'k': 'look', 't': 1.0, 'at': 'ball', 'b': 0.25}]}
    marks = {'start': 0.0, 'release': SHOT_T0, 'crash': 1.05, 'rim': RIM_T, 'lateMove': 2.36, 'takeoff': r(TK),
             'catch': CATCH_T, 'land': r(LAND), 'end': DUR}
    return play('reb2-late', 'Rebounding IQ V2: the late reaction (X7 waits for the miss, O9 takes the space)', tr,
                shot_events('O9', CATCH_T), act, extra, marks)


def opening():
    """the hook: SAME miss, two rebounders. X7 (prepared) seals O9 early on the weak side; X4 (late) watches the ball
    on the strong side and O4 runs past him. The ball comes to X7's side."""
    p = ready('reb2-open', 'Rebounding IQ V2 opening: one rebounder prepares early, one waits for the miss')
    p['players'] = PLAYERS + [{'id': 'O4', 'team': 'O', 'role': 'Strong-side forward, crashes'},
                              {'id': 'X4', 'team': 'X', 'role': 'Late rebounder: watches the ball', 'guards': 'O4'}]
    p['tracks']['X4'] = [[0.0, 1.55, 3.35], [2.3, 1.5, 3.3], [2.7, 1.25, 2.85], [3.1, 1.05, 2.5], [DUR, 1.0, 2.45]]
    p['tracks']['O4'] = [[0.0, 2.7, 3.0], [1.05, 2.7, 3.0], [1.5, 2.05, 2.35], [1.95, 1.35, 1.95], [2.5, 1.0, 1.75], [DUR, 0.9, 1.72]]
    p['actions']['X4'] = [{'type': 'face', 'from': 0.0, 'to': DUR, 'face': 'ball'}]
    p['actions']['O4'] = [{'type': 'face', 'from': 0.0, 'to': 1.02, 'face': 'ball'}, {'type': 'crash', 'from': 1.3, 'to': 3.0, 'face': 'rim'},
                          {'type': 'face', 'from': 3.02, 'to': DUR, 'face': 'ball'}]
    p['v33extra']['X4'] = [{'k': 'look', 't': 0.9, 'at': 'ball', 'b': 0.2}]
    p['v33extra']['O4'] = [{'k': 'look', 't': 1.0, 'at': 'ball', 'b': 0.25}]
    return p


FACE = {'player': 'X7', 'src': 'rebound-iq-v2/private/face.png', 'w': 0.31, 'h': 0.33, 'up': 0.075, 'fwd': 0.12, 'wrap': 1.05, 'tint': '#EDE3DA'}


def heights():
    """the Rodman beat: X7 (6'7", owner-supplied face cutout, illustration) next to O9 (7'0"). Real head motion for the
    face proof: X7 looks ahead, turns to size up O9 (three-quarter), back to the front."""
    D = 4.0
    return {'id': 'reb2-heights', 'title': "Rebounding IQ V2: 6'7\" vs 7'0\" (illustration, not archival)", 'duration': D, **COMMON,
            'faceDecal': FACE,
            'players': [{'id': 'X7', 'team': 'X', 'role': "6'7\""}, {'id': 'O9', 'team': 'O', 'role': "7'0\""}],
            'tracks': {'X7': [[0.0, -0.55, 8.0], [D, -0.55, 8.0]], 'O9': [[0.0, 0.45, 8.0], [D, 0.45, 8.0]]},
            'ball': [{'type': 'hold', 'player': 'O9', 'from': 0.0, 'to': D}],
            'actions': {'X7': [{'type': 'face', 'from': 0, 'to': D, 'face': -math.pi / 2}, {'type': 'relax', 'from': 0, 'to': D}],
                        'O9': [{'type': 'face', 'from': 0, 'to': D, 'face': -math.pi / 2}, {'type': 'relax', 'from': 0, 'to': D}]},
            'v33extra': {'X7': [{'k': 'look', 't': 0.0, 'at': -1.5708, 'b': 0.1}, {'k': 'look', 't': 1.1, 'at': -1.12, 'b': 0.5},
                                {'k': 'look', 't': 2.5, 'at': -1.45, 'b': 0.5}]},
            'marks': {'start': 0.0, 'end': D}, 'screens': [], 'claims': []}


def play(pid, title, tracks, ball, actions, extra, marks, pieces=None, still=None):
    return {**({'v33pieces': pieces} if pieces else {}), **({'v33still': still} if still else {}), 'id': pid, 'title': title, 'duration': DUR, **COMMON, 'players': PLAYERS, 'tracks': tracks, 'ball': ball,
            'marks': marks, 'actions': actions, 'v33extra': extra, 'screens': [], 'claims': [],
            'notes': ['Rebounding IQ V2 (4 Dec 2026): generated by tactical/specs/_gen-rebound-iq-v2.py; do not edit by hand.']}


def main():
    a, b, o = ready(), late(), opening()
    proof = json.loads(json.dumps(a))
    proof['id'] = 'reb2-proof'
    proof['title'] = 'Rebounding IQ V2 motion proof (shooter, rebounder, opponent, ball, basket; no graphics)'
    proof['players'] = [p for p in proof['players'] if p['id'] != 'X2']
    for k in ('tracks', 'actions'):
        proof[k].pop('X2', None)
    # V1 motion on the V2 choreography (A/B of the arm system only)
    v1arms = json.loads(json.dumps(proof))
    v1arms['id'] = 'reb2-proof-v1arms'
    v1arms['title'] = 'Rebounding IQ V2 choreography with the V1 arm system (A/B reference)'
    v1arms['v33arms2'] = False
    for p in (a, b, o, proof, v1arms, heights()):
        with open(os.path.join(PLAYS, p['id'] + '.json'), 'w') as f:
            json.dump(p, f, indent=1)
        print('wrote', p['id'])


if __name__ == '__main__':
    main()
