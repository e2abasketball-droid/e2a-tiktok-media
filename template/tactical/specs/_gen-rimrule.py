#!/usr/bin/env python3
"""E2A SPORTS "EuroLeague vs NBA: the basket interference rule" (owner brief 2026-12-04 22:10Z + 22:19Z). ONE master
action used for both rulings (never two animations):

  O2 (right wing, 4.75 m: a 2-point jump shot) misses: the ball meets the BACK of the ring (inner top of the tube),
  bounces almost straight up and slightly back toward the centre, and at its apex (ball centre on the basket axis,
  0.39 m above the ring, the whole ball above the ring) X9 - a 7'0" defender who came from the weak-side block, set
  his feet and jumped - plays it with his right hand and redirects it toward the right side, away from the basket.
  He touches neither the ring, nor the net, nor the backboard, and nothing passes through the basket from below.

  FIBA 2026 Art. 31.2.3 (EuroLeague plays FIBA rules): the goaltending restrictions end when the ball has touched the
  ring; no 31.2.4 case applies (no basket/backboard contact while the ball is on the ring, no reach from below, the
  ball is not within the basket, no free throw, no whistle, no end-of-period signal) -> LEGAL, play on.
  NBA Rule 11 Sec. I: touching the ball while it is above the ring and within the imaginary cylinder -> basket
  interference by the defence: the shot counts (2 points).

Ball physics (gravity arcs, metres, seconds): shot release -> ring contact point (aim) in 1.05 s; ring -> apex in
sqrt(2h/g); deflection -> floor -> two decaying bounces. All arcs are written to play.ballArcs (opt-in, motion33).
  python3 tactical/specs/_gen-rimrule.py
"""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
PLAYS = os.path.join(HERE, '..', 'plays')
G = 9.81
BALL_R, RING_R, TUBE_R = 0.121, 0.2286, 0.008
RIM = (0.0, 1.575, 3.05)
SHOOT = (3.4, 4.9)
SHOT_T0, RIM_T = 1.0, 2.05
T_TOUCH = 0.50                   # ring -> touch: the ball pops up (apex ~0.33 m over the contact) and is played on its way down
TOUCH_T = round(RIM_T + T_TOUCH, 3)
DUR = 4.4
r = lambda x: round(x, 4)


def unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return [c / n for c in v]


# shot direction (horizontal, shooter -> rim) and the contact point at the back of the ring
d = unit([RIM[0] - SHOOT[0], RIM[1] - SHOOT[1]])
RAD_HIT, Z_HIT = 0.150, 0.110     # ball centre: 0.150 m from the axis toward the back, 0.110 m above the ring plane
HIT = [r(RIM[0] + d[0] * RAD_HIT), r(RIM[1] + d[1] * RAD_HIT), r(RIM[2] + Z_HIT)]
# the tube point under the ball (back of the ring, along d) and the contact distance (must equal BALL_R + TUBE_R)
tube = [RIM[0] + d[0] * RING_R, RIM[1] + d[1] * RING_R, RIM[2]]
gap = math.dist(HIT, tube) - (BALL_R + TUBE_R)
# apex: back toward (and onto) the basket axis, a touch toward the defender's side (still deep inside the cylinder)
APEX = [r(RIM[0] - 0.062), r(RIM[1] + 0.04), 3.31]   # the TOUCH point (ball centre), on the way down
OUT = unit([1.0, 0.16, 0.6])     # redirected toward the right side and up, away from the ring and the backboard
V_OUT = 3.4                       # m/s after the touch
POP = r(HIT[2] + 0.5 * G * (T_TOUCH / 2) ** 2 + (APEX[2] - HIT[2]) / 2)   # highest ball centre between ring and touch
v0 = [OUT[0] * V_OUT, OUT[1] * V_OUT, OUT[2] * V_OUT]
# deflection -> floor (ball centre at BALL_R)
a, b_, c = -0.5 * G, v0[2], APEX[2] - BALL_R
T1 = (-b_ - math.sqrt(b_ * b_ - 4 * a * c)) / (2 * a)
F1 = [r(APEX[0] + v0[0] * T1), r(APEX[1] + v0[1] * T1), BALL_R]
arcs = [{'t0': RIM_T, 't1': TOUCH_T, 'P0': HIT, 'P1': APEX}, {'t0': TOUCH_T, 't1': r(TOUCH_T + T1), 'P0': APEX, 'P1': F1}]
vz = -(b_ - G * T1)               # impact vertical speed (down)
vh = [v0[0], v0[1]]
t, P = TOUCH_T + T1, F1
for k in range(3):
    vz *= 0.62
    vh = [vh[0] * 0.8, vh[1] * 0.8]
    Tb = 2 * vz / G
    Q = [r(P[0] + vh[0] * Tb), r(P[1] + vh[1] * Tb), BALL_R]
    arcs.append({'t0': r(t), 't1': r(t + Tb), 'P0': P, 'P1': Q})
    t, P = t + Tb, Q
# a slow roll to the end of the play (flat 'arc' with no flight time is not allowed: a long, nearly flat hop)
arcs.append({'t0': r(t), 't1': DUR + 0.2, 'P0': P, 'P1': [r(P[0] + vh[0] * 0.5 * (DUR + 0.2 - t)), r(P[1] + vh[1] * 0.5 * (DUR + 0.2 - t)), BALL_R]})
for q in arcs[-1:]:
    pass

# X9: weak-side block -> next to the ring (front-left), 1-2 stop, two-foot jump with the apex at the touch
SPOT = (-0.38, 1.88)
FACE = math.atan2(RIM[1] - SPOT[1], RIM[0] - SPOT[0])
H_J = 0.80
TK = TOUCH_T - math.sqrt(2 * H_J / G)
LAND = TOUCH_T + math.sqrt(2 * H_J / G)

COMMON = {
    'squareUp': True, 'catchV2': 2, 'handBallClear': True, 'v33': 'compile', 'realism': 3, 'v4': True,
    'motionTune': {'capLeg': 0.93}, 'kitSet': 'iqfull', 'garment': 'straps', 'v33look': 2, 'v33shotRecover': 'relaxed',
    'v33arms2': True,
}


def master():
    tracks = {
        'O2': [[0.0, SHOOT[0], SHOOT[1]], [DUR, SHOOT[0], SHOOT[1]]],
        'X9': [[0.0, -1.75, 2.95], [1.02, -1.75, 2.95], [1.25, -1.5, 2.66], [1.5, -0.98, 2.24], [r(TK - 0.1), SPOT[0], SPOT[1]],
               [DUR, SPOT[0], SPOT[1]]],
    }
    actions = {
        'O2': [{'type': 'face', 'from': 0.0, 'to': DUR, 'face': 'rim'}],
        'X9': [{'type': 'face', 'from': 0.0, 'to': 1.05, 'face': 'ball'}, {'type': 'face', 'from': 1.1, 'to': DUR, 'face': r(FACE)},
               {'type': 'rebjump', 'from': TOUCH_T, 'to': TOUCH_T, 'H': H_J}],
    }
    extra = {'X9': [{'k': 'look', 't': 1.0, 'at': 'ball', 'b': 0.25}], 'O2': []}
    marks = {'start': 0.0, 'release': SHOT_T0, 'rim': RIM_T, 'takeoff': r(TK), 'touch': TOUCH_T, 'land': r(LAND),
             'floor': arcs[1]['t1'], 'end': DUR}
    return {'id': 'rimrule-master', 'title': 'EuroLeague vs NBA rim rule: one master action (ring -> up -> defender touch)',
            'duration': DUR, **COMMON,
            'players': [{'id': 'O2', 'team': 'O', 'role': 'Shooter, right wing, 2-point jump shot'},
                        {'id': 'X9', 'team': 'X', 'role': "7'0\" defender: plays the ball above the ring after it touched the ring"}],
            'tracks': tracks,
            'ball': [{'type': 'hold', 'player': 'O2', 'from': 0.0, 'to': SHOT_T0},
                     {'type': 'shot', 'player': 'O2', 't0': SHOT_T0, 't1': RIM_T, 'make': False, 'aim': HIT}],
            'ballArcs': arcs,
            'v33tip': {'X9': {'t': TOUCH_T, 'hand': 1, 'out': [r(x) for x in OUT]}},
            'actions': actions, 'v33extra': extra, 'marks': marks, 'screens': [], 'claims': [],
            'rimrule': {'hit': HIT, 'apex': APEX, 'out': [r(x) for x in OUT], 'contactGap': r(gap), 'touch': TOUCH_T,
                        'touchAboveRing': r(APEX[2] - RIM[2]), 'popCentre': POP, 'ballBottomAboveRing': r(APEX[2] - BALL_R - RIM[2]),
                        'apexFromAxis': r(math.hypot(APEX[0] - RIM[0], APEX[1] - RIM[1]))},
            'notes': ['generated by tactical/specs/_gen-rimrule.py; do not edit by hand']}


if __name__ == '__main__':
    p = master()
    with open(os.path.join(PLAYS, p['id'] + '.json'), 'w') as f:
        json.dump(p, f, indent=1)
    print(json.dumps(p['rimrule']), 'takeoff', round(TK, 3), 'land', round(LAND, 3))
