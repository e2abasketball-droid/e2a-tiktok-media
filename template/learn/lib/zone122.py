#!/usr/bin/env python3
"""E2A LEARN - 1-2-2 HALF-COURT ZONE kit (2026-12-10, E2AL-043 "The 1-2-2 Half-Court Zone Defense"). Additive on
playkit.py; nothing in zone32.py / press122.py changes.

ONE rotation system, used by every play of the lesson (coach frame, right side; the left side is mirrored):
  numbering   same as zone32 / press122 (E2AL-025 falls back into this shape): X1 top, X2 LEFT wing, X3 RIGHT wing,
              X4 LEFT low, X5 RIGHT low.
  ball top    X1 on the ball above the free-throw line, the wings just outside the elbows (in the gaps), the lows on
              the blocks.
  ball slot   X1 on the ball, ball-side wing a step up into the wing lane, weak wing sinks to the elbow, lows shade.
  ball wing   ball-side wing (X3) closes out, X1 sinks to the ball-side elbow, weak wing (X2) drops to the free-throw
              line, ball-side low (X5) takes the post (high side), weak low (X4) protects the rim.
  ball corner THE 1-2-2 RULE (differs from the E2A 3-2 of E2AL-008/012, where the LOW takes the corner): the ball-side
              WING (X3) follows the ball to the corner (controlled closeout, takes the baseline away); BOTH lows stay
              home: X5 on the ball-side block (baseline + post), X4 at the rim; X1 drops to the wing to cut off the
              pass back; weak wing (X2) sinks into the paint (high post / middle).
  short corner X5 plays the ball, X4 behind inside (ball-side post), X3 sinks between corner and short corner, X1
              ball-side elbow, X2 to the weak block.
  high post   X1 drops onto it (from above, pressures the catch), the wings pinch the elbows, the lows stay home.
Variations and taught mistakes are written explicitly in the plays with `over=` so the base rule never changes silently.
"""
from playkit import Play, SPOTS, r3, REACT, OFF, DEF  # noqa: F401

ZONE122_R = {
    'TOP':       {'X1': (0.0, 7.6), 'X3': (2.9, 5.95), 'X2': (-2.9, 5.95), 'X5': (1.75, 2.2), 'X4': (-1.75, 2.2)},
    'R_SLOT':    {'X1': (1.7, 7.45), 'X3': (3.65, 6.35), 'X2': (-1.75, 5.75), 'X5': (2.0, 2.25), 'X4': (-1.3, 2.1)},
    'R_WING':    {'X1': (1.85, 5.75), 'X3': (4.25, 6.05), 'X2': (-0.8, 5.2), 'X5': (2.55, 2.55), 'X4': (-0.4, 2.0)},
    'R_CORNER':  {'X1': (3.95, 5.55), 'X3': (6.1, 1.75), 'X2': (-0.15, 3.7), 'X5': (3.1, 1.6), 'X4': (0.55, 1.95)},
    'R_SHORT':   {'X1': (2.0, 5.4), 'X3': (4.75, 3.9), 'X2': (-0.8, 2.55), 'X5': (3.65, 1.45), 'X4': (1.35, 2.1)},
    'HIGH_POST': {'X1': (0.15, 6.3), 'X3': (2.2, 5.2), 'X2': (-2.2, 5.2), 'X5': (1.4, 2.45), 'X4': (-1.4, 2.45)},
}
MIRROR122 = {'X1': 'X1', 'X3': 'X2', 'X2': 'X3', 'X5': 'X4', 'X4': 'X5'}
ROLES122 = ['Top', 'Left wing', 'Right wing', 'Left low', 'Right low']
AREAS122 = {'X1': 'top: ball pressure above the free-throw line, high post on a wing pass, the wing on a corner pass',
            'X2': 'left wing: left elbow gap, left wing, left corner; weak side = free-throw line / paint',
            'X3': 'right wing: right elbow gap, right wing, right corner; weak side = free-throw line / paint',
            'X4': 'left low: left block, post, baseline; weak side = rim',
            'X5': 'right low: right block, post, baseline; weak side = rim'}
REACT122 = {'X1': 0.1, 'X2': 0.12, 'X3': 0.05, 'X4': 0.15, 'X5': 0.15}


def zone122_spots(key):
    """settled 1-2-2 spots (coach frame) for a ball location key: TOP, R_/L_ SLOT, WING, CORNER, SHORT, HIGH_POST"""
    if key in ZONE122_R:
        return dict(ZONE122_R[key])
    if key.startswith('L_') and ('R_' + key[2:]) in ZONE122_R:
        return {MIRROR122[x]: (-p[0], p[1]) for x, p in ZONE122_R['R_' + key[2:]].items()}
    raise KeyError(key)


class Play122(Play):
    """Play with 1-2-2 zone reactions (string keys resolve to zone122_spots) and 1-2-2 metadata"""

    def move(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
        # a move asked to start before the player's previous move ended starts right after it
        return Play.move(self, pid, max(t0, self.m[pid].t + 0.01), pts, kind, dur, vmax, tag)

    def zone(self, t_rel, key_or_spots, catch=None, onball=None, only=None, over=None, react=None, kinds=None):
        spots = zone122_spots(key_or_spots) if isinstance(key_or_spots, str) else dict(key_or_spots)
        rc = dict(REACT122)
        rc.update(react or {})
        ends = Play.zone(self, t_rel, spots, catch=catch, onball=onball, only=only, over=over, react=rc, kinds=kinds)
        if isinstance(key_or_spots, str):
            self.zone_events[-1]['key'] = key_or_spots
        return ends

    def contested(self):
        """mark the last shot as contested on purpose (the engine test then does not ask for an open shooter)"""
        for e in reversed(self.ball):
            if e['type'] in ('shot', 'layup'):
                e['contested'] = True
                return

    def to_dict(self):
        d = Play.to_dict(self)
        d['zone'] = {'type': '1-2-2', 'side': 'defence', 'areas': dict(AREAS122)}
        d['source'] = 'E2A Learn original teaching play (learn/lib/zone122.py); one 1-2-2 half-court zone rotation system, FIBA half court.'
        for p in d['players']:
            if p['team'] == 'X':
                p['role'] = ROLES122[DEF.index(p['id'])]
        d['notes'] = d['notes'] + ['1-2-2 zone: X1 top, X2 left wing, X3 right wing, X4 left low, X5 right low (coach frame); the wing takes the corner, the lows stay home.']
        return d
