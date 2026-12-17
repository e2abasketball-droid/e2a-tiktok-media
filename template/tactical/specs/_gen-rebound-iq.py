#!/usr/bin/env python3
"""E2A Basketball IQ "REBOUND IQ: READ. SEAL. ATTACK." (owner brief 4 Dec 2026, thread "Producir Reel de rebote").
Original E2A plays, generic coaching knowledge (no reference choreography copied).

Same possession, two decisions (comparison must be fair: SAME shot, SAME ring contact, SAME rebound flight timing):
  reb-ready   X7 (6'7", E2A navy) READS the release, finds O9 (7'0"), turns and SEALS (legal: arms bent inside the
              cylinder, no push / hold), holds the seal while O9 looks for a route, then ATTACKS the ball off the ring:
              1-2 stop, two-foot jump, two-hand catch at the apex, chin, balanced landing. O9 contests late.
  reb-late    X7 watches the ball and starts moving only after the ring contact; O9 crashes past him, takes the space
              and the rebound.
  reb-proof   reb-ready without X2 (motion proof: shooter, rebounder, opponent, ball, basket)
  reb-heights two players standing side by side (6'7" vs 7'0") for the Rodman beat (no ball action)

Ball (single authoritative object, V3.3 ballV33): hold -> shot (gravity arc to the ring) -> reb (gravity arc from the
ring contact to the catcher's body-derived overhead catch point) -> hold (chin). The ring contact is on the far-left
side of the ring (hit 0.08 m past the centre, 0.26 m to the side): the ball leaves with ~1.6 m/s along the shot line,
~1.4 m/s to the side and ~3 m/s up (backspin + ring friction bleed the forward speed). Audited by
tools/motion/rebound_audit.py (restitution, tangential retention, apex, catch continuity).

  python3 tactical/specs/_gen-rebound-iq.py
"""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
PLAYS = os.path.join(HERE, '..', 'plays')
G = 9.81

SHOT_T0, RIM_T = 1.00, 2.05          # release, ring contact (1.05 s flight: 3-pt arc apex ~4.3 m)
CATCH_T = 2.67                       # rebound caught at the apex of X7's jump (0.62 s off the ring)
H_REB = 0.50                         # rebound jump height (m)
AIR = math.sqrt(2 * H_REB / G)       # take-off -> apex 0.319 s
TK = CATCH_T - AIR                   # take-off
LAND = CATCH_T + AIR
DUR = 4.4

COMMON = {
    'squareUp': True, 'catchV2': 2, 'handBallClear': True, 'v33': 'compile', 'realism': 3, 'v4': True,
    'motionTune': {'capLeg': 0.93}, 'kitSet': 'iqfull', 'garment': 'straps', 'v33look': 2, 'v33shotRecover': 'relaxed',
}
PLAYERS = [
    {'id': 'O2', 'team': 'O', 'role': 'Shooter, right wing three'},
    {'id': 'X2', 'team': 'X', 'role': 'Closes out on the shooter', 'guards': 'O2'},
    {'id': 'O9', 'team': 'O', 'role': "7'0\" centre, crashes the glass from the weak side"},
    {'id': 'X7', 'team': 'X', 'role': "6'7\" rebounder (E2A): read, seal, attack", 'guards': 'O9'},
]


def STEP(side, lift, land, f, l):
    return {'k': 'step', 'side': side, 'lift': lift, 'land': land, 'f': f, 'l': l, 'heel': -0.1, 'h': 0.08}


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
        # closeout: arrives under control, contests the shot, then turns to watch the miss (no rebound duty here)
        'X2': [[0.0, 3.95, 4.95], [0.3, 4.0, 5.0], [0.9, 4.42, 5.38], [1.2, 4.47, 5.43], [DUR, 4.45, 5.38]],
    }


def shooter_actions():
    return {
        'O2': [{'type': 'face', 'from': 0.0, 'to': 2.6, 'face': 'rim'}],
        'X2': [{'type': 'contest', 'from': 0.8, 'to': 1.35, 'face': 'O2'}, {'type': 'face', 'from': 1.4, 'to': DUR, 'face': 'ball'}],
    }


def ready():
    tr = shooter_tracks()
    # X7: help side -> READ at the release -> meets O9 (hit first) -> turn -> seal, slides with O9 -> ATTACK -> 1-2 stop
    tr['X7'] = [[0.0, -1.6, 3.52], [1.0, -1.6, 3.52], [1.12, -1.7, 3.38], [1.5, -2.26, 2.42], [1.62, -2.32, 2.32],
                [2.08, -2.32, 2.32], [2.18, -2.25, 2.13], [r(TK - 0.06), -2.13, 1.88],
                [r(CATCH_T), -2.0, 1.75], [r(LAND), -1.95, 1.7], [r(LAND + 0.45), -1.92, 1.71], [DUR, -1.92, 1.71]]
    # O9: crashes from the weak-side wing at the release, is met and sealed (tries to lean through: no route), then goes
    # for the ball when X7 releases the seal and contests late (jump apex after the catch)
    tr['O9'] = [[0.0, -4.2, 3.72], [1.05, -4.2, 3.72], [1.3, -3.6, 3.3], [1.55, -3.05, 2.75], [1.75, -2.93, 2.58],
                [2.1, -2.9, 2.5], [2.55, -2.62, 2.2], [3.0, -2.58, 2.16], [DUR, -2.62, 2.2]]
    act = shooter_actions()
    act['X7'] = [
        {'type': 'face', 'from': 0.0, 'to': 1.08, 'face': 'ball'},
        {'type': 'face', 'from': 1.1, 'to': 1.5, 'face': 'O9'},          # find your man
        {'type': 'boxout', 'from': 1.58, 'to': 2.08, 'face': 'rim'},      # turn and seal (legal)
        {'type': 'face', 'from': 2.09, 'to': r(LAND + 0.2), 'face': 0.0},  # attack the ball side of the ring
        {'type': 'chin', 'from': r(CATCH_T), 'to': DUR, 'face': 0.25},
    ]
    act['O9'] = [
        {'type': 'face', 'from': 0.0, 'to': 1.02, 'face': 'ball'},
        {'type': 'crash', 'from': 1.3, 'to': 2.6, 'face': 'rim'},
        {'type': 'rebjump', 'from': 2.98, 'to': 2.98, 'H': 0.4},          # contests late (apex 0.18 s after the catch)
        {'type': 'face', 'from': 2.62, 'to': DUR, 'face': 'X7'},
    ]
    extra = {
        'X7': [{'k': 'look', 't': 0.9, 'at': 'ball', 'b': 0.2}, {'k': 'look', 't': 1.1, 'at': 'O9', 'b': 0.22},
               {'k': 'look', 't': 1.62, 'at': 'ball', 'b': 0.3},
               # three quick steps to meet O9 (hit first): the cadence model gives one stride for a 0.5 s approach
               STEP(1, 1.02, 1.19, 0.16, 0.12), STEP(0, 1.15, 1.32, 0.18, -0.12), STEP(1, 1.29, 1.46, 0.14, 0.14), STEP(0, 1.44, 1.6, 0.02, -0.2),
               # reverse turn into the seal: both feet re-planted wide under the new facing (sit, hips back)
               STEP(1, 1.66, 1.82, -0.05, 0.3), STEP(0, 1.8, 1.97, -0.04, -0.3)],
        'O9': [{'k': 'look', 't': 1.0, 'at': 'ball', 'b': 0.25},
               STEP(1, 1.07, 1.23, 0.18, 0.12), STEP(0, 1.2, 1.36, 0.2, -0.12), STEP(1, 1.33, 1.49, 0.15, 0.13), STEP(0, 1.47, 1.63, 0.04, -0.17)],
    }
    marks = {'start': 0.0, 'release': SHOT_T0, 'read': 1.0, 'find': 1.1, 'contact': 1.5, 'seal': 1.65, 'rim': RIM_T,
             'attack': 2.15, 'takeoff': r(TK), 'catch': CATCH_T, 'land': r(LAND), 'end': DUR}
    pieces = {'X7': [{'a': 1.0, 'b': 1.62, 'mode': 'run'}, {'a': 2.08, 'b': 3.0, 'mode': 'run'}]}
    return play('reb-ready', 'Rebound IQ: READ, SEAL, ATTACK (X7 wins the space first)', tr, shot_events('X7', CATCH_T), act,
                extra, marks, pieces, {'X7': [[1.62, 2.08]]})


def late():
    tr = shooter_tracks()
    # X7 watches the flight (stays in the lane), moves only after the ring contact; O9 crashes from the release and
    # takes the space under the ring; O9 catches the SAME rebound flight timing (catch 2.80) at the same zone
    tr['X7'] = [[0.0, -1.55, 3.55], [2.12, -1.58, 3.5], [2.55, -1.75, 2.75], [3.0, -1.8, 2.45], [DUR, -1.82, 2.42]]
    tr['O9'] = [[0.0, -4.25, 3.75], [1.05, -4.2, 3.72], [1.55, -3.1, 2.75], [1.95, -2.4, 1.95], [r(TK - 0.06), -2.12, 1.78],
                [r(CATCH_T), -2.02, 1.72], [r(LAND), -1.98, 1.68], [r(LAND + 0.45), -1.95, 1.7], [DUR, -1.95, 1.7]]
    act = shooter_actions()
    act['X7'] = [{'type': 'face', 'from': 0.0, 'to': 2.2, 'face': 'ball'}, {'type': 'rebjump', 'from': 3.02, 'to': 3.02, 'H': 0.35},
                 {'type': 'face', 'from': 2.25, 'to': DUR, 'face': 'ball'}]
    act['O9'] = [{'type': 'face', 'from': 0.0, 'to': 1.02, 'face': 'ball'},
                 {'type': 'face', 'from': 2.17, 'to': r(LAND + 0.2), 'face': 0.0},
                 {'type': 'chin', 'from': r(CATCH_T), 'to': DUR, 'face': 0.25}]
    extra = {'X7': [{'k': 'look', 't': 0.9, 'at': 'ball', 'b': 0.2}], 'O9': [{'k': 'look', 't': 1.0, 'at': 'ball', 'b': 0.25}]}
    marks = {'start': 0.0, 'release': SHOT_T0, 'crash': 1.05, 'rim': RIM_T, 'lateMove': 2.12, 'takeoff': r(TK),
             'catch': CATCH_T, 'land': r(LAND), 'end': DUR}
    return play('reb-late', 'Rebound IQ: the late reaction (X7 watches, O9 takes the space)', tr, shot_events('O9', CATCH_T), act,
                extra, marks)


def heights():
    p = {'id': 'reb-heights', 'title': "Rebound IQ: 6'7\" vs 7'0\" (generic models, not archival)", 'duration': 3.0, **COMMON,
         'players': [{'id': 'X7', 'team': 'X', 'role': "6'7\""}, {'id': 'O9', 'team': 'O', 'role': "7'0\""}],
         'tracks': {'X7': [[0.0, -0.55, 8.0], [3.0, -0.55, 8.0]], 'O9': [[0.0, 0.55, 8.0], [3.0, 0.55, 8.0]]},
         'ball': [{'type': 'hold', 'player': 'O9', 'from': 0.0, 'to': 3.0}],
         'actions': {'X7': [{'type': 'face', 'from': 0, 'to': 3.0, 'face': -math.pi / 2}],
                     'O9': [{'type': 'face', 'from': 0, 'to': 3.0, 'face': -math.pi / 2}]},
         'marks': {'start': 0.0, 'end': 3.0}, 'screens': [], 'claims': []}
    return p


def play(pid, title, tracks, ball, actions, extra, marks, pieces=None, still=None):
    return {**({'v33pieces': pieces} if pieces else {}), **({'v33still': still} if still else {}), 'id': pid, 'title': title, 'duration': DUR, **COMMON, 'players': PLAYERS, 'tracks': tracks, 'ball': ball,
            'marks': marks, 'actions': actions, 'v33extra': extra, 'screens': [], 'claims': [],
            'notes': ['Rebound IQ (4 Dec 2026): generated by tactical/specs/_gen-rebound-iq.py; do not edit by hand.']}


def main():
    a, b = ready(), late()
    proof = json.loads(json.dumps(a))
    proof['id'] = 'reb-proof'
    proof['title'] = 'Rebound IQ motion proof (shooter, rebounder, opponent, ball, basket; no graphics)'
    proof['players'] = [p for p in proof['players'] if p['id'] != 'X2']
    for k in ('tracks', 'actions'):
        proof[k].pop('X2', None)
    for p in (a, b, proof, heights()):
        with open(os.path.join(PLAYS, p['id'] + '.json'), 'w') as f:
            json.dump(p, f, indent=1)
        print('wrote', p['id'])


if __name__ == '__main__':
    main()
