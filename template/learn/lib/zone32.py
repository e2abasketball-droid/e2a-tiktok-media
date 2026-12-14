#!/usr/bin/env python3
"""E2A LEARN - 3-2 ZONE kit (2026-12-08, E2AL-008 "How to Attack a 3-2 Zone Defense"). Additive on playkit.py.

ONE rotation system, used by every play of the lesson (coach frame, right side; the left side is mirrored):
  numbering   (repo convention, coverage3d '3-2', zone32d reel 25 Nov) X1 top (point), X2 LEFT wing, X3 RIGHT wing,
              X4 LEFT low, X5 RIGHT low (coach view). Shared with E2AL-012 (The 3-2 Zone Defense).
  ball top    X1 on the ball, X3/X2 at the wings (elbow extended), X5/X4 on the lane edges in front of the blocks.
  ball slot   X1 on the ball, ball-side wing a step up, weak wing sinks to the elbow, lows shade ball side.
  ball wing   ball-side wing (X3) closes out, X1 sinks to the ball-side elbow, weak wing (X2) drops to the free-throw
              line, ball-side low (X5) takes the block, weak low (X4) protects the rim.
  ball corner ball-side low (X5) closes out, weak low (X4) slides across to front the ball-side post, weak wing (X2)
              drops to the rim, X3 sinks to cover the short corner / wing gap, X1 to the ball-side elbow.
  short corner X5 plays the ball, X4 behind him inside, X3 sinks, X1 ball-side elbow, X2 rim.
  high post   X1 drops onto the high post (digs from behind), wings pinch the elbows, the lows stay home. A low defender
              stepping up is a VARIATION, written explicitly in the plays.
Variations shown in the lesson (wing defender rotating down to the corner, a late closeout, a low defender stepping up)
are written explicitly in the plays with `over=` so the base rule never changes silently.
"""
import math
from playkit import Play, SPOTS, r3, REACT, OFF, DEF  # noqa: F401

ZONE32_R = {
    'TOP':       {'X1': (0.0, 7.65), 'X3': (3.6, 6.8), 'X2': (-3.6, 6.8), 'X5': (1.95, 2.55), 'X4': (-1.95, 2.55)},
    'R_SLOT':    {'X1': (1.75, 7.5), 'X3': (4.2, 6.45), 'X2': (-2.5, 6.45), 'X5': (2.3, 2.5), 'X4': (-1.4, 2.45)},
    'R_WING':    {'X1': (1.85, 6.0), 'X3': (4.35, 6.2), 'X2': (-0.95, 5.75), 'X5': (2.9, 2.45), 'X4': (-0.35, 2.05)},
    'R_CORNER':  {'X1': (1.6, 5.5), 'X3': (4.3, 4.85), 'X2': (-0.6, 2.35), 'X5': (6.05, 1.7), 'X4': (2.35, 1.9)},
    'R_SHORT':   {'X1': (1.45, 5.35), 'X3': (4.4, 4.6), 'X2': (-1.2, 2.6), 'X5': (3.6, 1.55), 'X4': (1.35, 2.05)},
    'HIGH_POST': {'X1': (0.2, 6.35), 'X3': (2.75, 6.1), 'X2': (-2.75, 6.1), 'X5': (1.45, 2.6), 'X4': (-1.45, 2.6)},
}
MIRROR32 = {'X1': 'X1', 'X3': 'X2', 'X2': 'X3', 'X5': 'X4', 'X4': 'X5'}
ROLES32 = ['Top', 'Left wing', 'Right wing', 'Left low', 'Right low']


def zone32_spots(key):
    """settled 3-2 spots (coach frame) for a ball location key: TOP, R_/L_ SLOT, WING, CORNER, SHORT, HIGH_POST"""
    if key in ZONE32_R:
        return dict(ZONE32_R[key])
    if key.startswith('L_') and ('R_' + key[2:]) in ZONE32_R:
        return {MIRROR32[x]: (-p[0], p[1]) for x, p in ZONE32_R['R_' + key[2:]].items()}
    raise KeyError(key)


def mix(a, b, w):
    """spots between two zone pictures (w = share of b)"""
    return {x: (a[x][0] + (b[x][0] - a[x][0]) * w, a[x][1] + (b[x][1] - a[x][1]) * w) for x in a}


REACT32 = {'X1': 0.12, 'X2': 0.12, 'X3': 0.12, 'X4': 0.16, 'X5': 0.16}


class Play32(Play):
    """Play with 3-2 zone reactions (string keys resolve to zone32_spots) and 3-2 metadata"""

    def zone(self, t_rel, key_or_spots, catch=None, onball=None, only=None, over=None, react=None, kinds=None):
        spots = zone32_spots(key_or_spots) if isinstance(key_or_spots, str) else dict(key_or_spots)
        rc = dict(REACT32)
        rc.update(react or {})
        ends = Play.zone(self, t_rel, spots, catch=catch, onball=onball, only=only, over=over, react=rc, kinds=kinds)
        if isinstance(key_or_spots, str):
            self.zone_events[-1]['key'] = key_or_spots
        return ends

    def to_dict(self):
        d = Play.to_dict(self)
        d['zone'] = {'type': '3-2', 'side': 'defence'}
        d['source'] = 'E2A Learn original teaching play (learn/lib/zone32.py); one 3-2 zone rotation system, FIBA half court.'
        for p in d['players']:
            if p['team'] == 'X':
                p['role'] = ROLES32[DEF.index(p['id'])]
        d['notes'] = d['notes'] + ['3-2 zone: X1 top, X2 left wing, X3 right wing, X4 left low, X5 right low (coach frame).']
        return d
