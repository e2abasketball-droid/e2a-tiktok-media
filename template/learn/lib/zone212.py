#!/usr/bin/env python3
"""E2A LEARN - 2-1-2 HALF-COURT ZONE kit (2026-12-10, E2AL-057 "The 2-1-2 Zone Defense"). Additive on playkit.py;
nothing in playkit.ZONE_R (the 2-3 of E2AL-002), zone32.py, zone122.py or zone131.py changes.

Numbering = the E2A Learn 2-3 (playkit): X1 top-left, X2 top-right, X3 low-left, X4 low-right, X5 = THE CENTRAL DEFENDER.
The difference with the 2-3 is X5's home: not the rim, but the middle of the lane just under the free-throw line
(between the high post and the rim). The lows sit on the blocks and own the rim between them.

ONE rotation system, used by every play of the lesson (coach frame, right side; the left side is mirrored):
  ball top     ball-side top on the ball, the other top level with him (in the gap), X5 under the free-throw line
               (high post), lows on the blocks.
  ball wing    ball-side top (X2) closes out; weak top (X1) sinks to the free-throw line; X5 slides to the ball-side
               mid-post (between elbow and block: protects the high post and the pass inside); ball-side low (X4) takes
               the low post; weak low (X3) owns the rim.
  ball corner  the ball-side LOW (X4) takes the corner (as in the E2A 2-3); X5 RECOVERS DOWN to the ball-side block and
               fronts the post; weak low (X3) at the rim; ball-side top (X2) sinks to cut the pass back to the wing;
               weak top (X1) fills the high post that X5 left.
  short corner (E2AL-057 V3, owner 20 Dec 2026) X5 plays the ball, X4 stays with the corner, X3 ball-side rim, X1 sinks
               into the middle, X2 holds the pass back (episode-local spots: E2AL-057 plays.SHORT_V3; R_SHORT kept for old plays).
  high post    X5 owns it: fronts / denies the flash from the ball side; on a catch X5 plays the ball, the tops dig from
               above, the lows stay home for the high-low (the low on the side of the pass meets it).
  skip pass    wing to wing: the weak top (sunk at the free-throw line) closes out short, everybody slides; X5 crosses
               through the middle to the new ball-side mid-post.
  shot         closeout defender boxes the shooter, the lows box the blocks, X5 drops to the middle and takes the
               nearest crasher (the high post / the middle), the weak top takes the long rebound.
Variations and taught mistakes are written explicitly in the plays with `over=` so the base rule never changes silently.
"""
from playkit import Play, SPOTS, r3, REACT, OFF, DEF  # noqa: F401

ZONE212_R = {
    'TOP':       {'X1': (-1.6, 7.0), 'X2': (1.6, 7.0), 'X3': (-2.6, 2.3), 'X4': (2.6, 2.3), 'X5': (0.0, 4.75)},
    'R_SLOT':    {'X1': (-0.55, 6.6), 'X2': (1.95, 7.35), 'X3': (-2.2, 2.2), 'X4': (2.95, 2.35), 'X5': (0.5, 4.6)},
    'R_WING':    {'X1': (-0.2, 6.1), 'X2': (4.15, 6.1), 'X3': (-0.9, 2.1), 'X4': (3.55, 2.55), 'X5': (1.95, 4.05)},
    'R_CORNER':  {'X1': (0.25, 5.2), 'X2': (3.55, 5.0), 'X3': (-0.55, 2.0), 'X4': (6.0, 1.65), 'X5': (2.75, 1.9)},
    'R_SHORT':   {'X1': (0.15, 5.25), 'X2': (3.0, 5.1), 'X3': (-0.8, 2.1), 'X4': (3.55, 1.55), 'X5': (1.6, 2.4)},
    'HIGH_POST': {'X1': (-1.0, 6.45), 'X2': (1.0, 6.45), 'X3': (-2.3, 2.35), 'X4': (2.3, 2.35), 'X5': (0.0, 4.5)},
}
MIRROR212 = {'X1': 'X2', 'X2': 'X1', 'X3': 'X4', 'X4': 'X3', 'X5': 'X5'}
ROLES212 = ['Left top', 'Right top', 'Left low', 'Right low', 'Central defender']
AREAS212 = {'X1': 'left top: ball pressure on the left, left wing; weak side = free-throw line / high post',
            'X2': 'right top: ball pressure on the right, right wing; weak side = free-throw line / high post',
            'X3': 'left low: left block, left corner, baseline; weak side = rim',
            'X4': 'right low: right block, right corner, baseline; weak side = rim',
            'X5': 'central defender: high post, interior passing lanes, help on penetration, recovery to the ball-side block'}
REACT212 = {'X1': 0.12, 'X2': 0.1, 'X3': 0.16, 'X4': 0.14, 'X5': 0.1}


def zone212_spots(key):
    """settled 2-1-2 spots (coach frame) for a ball location key: TOP, R_/L_ SLOT, WING, CORNER, SHORT, HIGH_POST"""
    if key in ZONE212_R:
        return dict(ZONE212_R[key])
    if key.startswith('L_') and ('R_' + key[2:]) in ZONE212_R:
        return {MIRROR212[x]: (-p[0], p[1]) for x, p in ZONE212_R['R_' + key[2:]].items()}
    raise KeyError(key)


class Play212(Play):
    """Play with 2-1-2 zone reactions (string keys resolve to zone212_spots) and 2-1-2 metadata"""

    def move(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
        # a move asked to start before the player's previous move ended starts right after it
        return Play.move(self, pid, max(t0, self.m[pid].t + 0.01), pts, kind, dur, vmax, tag)

    def zone(self, t_rel, key_or_spots, catch=None, onball=None, only=None, over=None, react=None, kinds=None):
        spots = zone212_spots(key_or_spots) if isinstance(key_or_spots, str) else dict(key_or_spots)
        rc = dict(REACT212)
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
        d['zone'] = {'type': '2-1-2', 'side': 'defence', 'areas': dict(AREAS212)}
        d['source'] = 'E2A Learn original teaching play (learn/lib/zone212.py); one 2-1-2 half-court zone rotation system, FIBA half court.'
        for p in d['players']:
            if p['team'] == 'X':
                p['role'] = ROLES212[DEF.index(p['id'])]
        d['notes'] = d['notes'] + ['2-1-2 zone: X1 left top, X2 right top, X3 left low, X4 right low, X5 central defender (coach frame); the low takes the corner, X5 recovers to the ball-side block.']
        return d
