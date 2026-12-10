#!/usr/bin/env python3
"""E2A LEARN - TRIANGLE-AND-TWO kit (reusable, 2026-12-10, pilot E2AL-040 The Triangle-and-Two Defense). Additive: a
subclass of the shared hybrid kit learn/lib/boxone.py (BoxPlay, E2AL-032), which is not changed. Same chase() physics,
ball rules, validate_man.py, validate_box.py generic checks (+ validate_tri.py for the two-chaser rules).

A HYBRID defence: TWO CHASERS guard one target each, everywhere (man-to-man, chase()); the other THREE defenders play a
TRIANGLE zone that reacts to the ball with a table of settled spots.

Numbering (coach frame: sx metres right of the basket line seen from half court, y from the baseline):
  X1 = chaser on target O1, X2 = chaser on target O2.
  Primary triangle (ONE HIGH, TWO LOW, 'point up'): X5 top (free-throw line), X3 low left, X4 low right.
  Variation (TWO HIGH, ONE LOW, 'point down'): X3 high left, X4 high right, X5 low (rim)  -> TriInvPlay.

ONE rotation system (primary, right side; the left side is mirrored, X3 <-> X4):
  ball top     X5 plays the ball (non-target, key TOP_ON) / sits on the free-throw line in front of a target's drive
               (key TOP); X3 / X4 hold the lane lines in front of the blocks.
  target wing  (key R_WING_T) the chaser is on the ball; X5 shades the gap one step, X4 block, X3 rim.
  ball wing    X5 closes out; near low (X4) takes the ball-side block; far low (X3) in front of the rim.
  ball corner  near low (X4) closes out; far low (X3) slides across to the ball-side block; X5 drops to the ball-side
               elbow (the wing-to-post gap).
  short corner X4 on the ball, X3 behind him inside, X5 ball-side elbow.
  high post    X5 plays the receiver from the rim side; the lows hold the rim (the short corners / dunker spots open).
  other side   same table mirrored; everybody moves while the ball is in the air.
Chaser rules: deny one pass away, sag two passes away (help line, close enough to deny the next pass); off-ball screen by a
NON-target: chase over the top, the zone defender whose area it is bumps and recovers; a catch: closeout under control,
nearest zone defender shades the gap one step; a drive: one stunt + the low man at the rim, then recover; NO double team.
Two-player actions BETWEEN THE TARGETS (ball screen, off-ball screen, handoff, screening exchange): the two chasers
SWITCH, called early; the zone stays home. A chaser never switches with a zone defender. Rebound: zone defenders box out
the nearest attacker in their area, chasers box out their own man.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import r3, RIM  # noqa: E402
from boxone import BoxPlay, box_spots, deny_spot, dist  # noqa: E402

TRI_R = {
    'TOP':       {'X5': (0.0, 6.35), 'X3': (-1.95, 2.6), 'X4': (1.95, 2.6)},
    'TOP_ON':    {'X5': (0.0, 7.6), 'X3': (-1.95, 2.6), 'X4': (1.95, 2.6)},       # a NON-target holds the ball at the top
    'R_WING_T':  {'X5': (2.35, 5.95), 'X3': (0.2, 2.3), 'X4': (2.55, 2.4)},      # a TARGET holds it on the wing: X5 shades the gap
    'R_SLOT':    {'X5': (1.35, 6.75), 'X3': (-1.45, 2.45), 'X4': (2.2, 2.55)},
    'R_WING':    {'X5': (4.2, 6.2), 'X3': (0.15, 2.3), 'X4': (2.6, 2.35)},
    'R_CORNER':  {'X5': (2.0, 4.95), 'X3': (2.2, 2.0), 'X4': (5.95, 1.6)},
    'R_SHORT':   {'X5': (1.85, 4.65), 'X3': (1.45, 2.05), 'X4': (3.45, 1.5)},
    'HIGH_POST': {'X5': (0.0, 4.35), 'X3': (-1.6, 2.45), 'X4': (1.6, 2.45)},
}
# variation: two high, one low (point down)
TRI_INV_R = {
    'TOP':       {'X3': (-1.85, 6.3), 'X4': (1.85, 6.3), 'X5': (0.0, 2.65)},
    'R_WING':    {'X3': (0.25, 5.6), 'X4': (4.25, 6.2), 'X5': (1.75, 2.35)},
    'R_CORNER':  {'X3': (0.6, 4.9), 'X4': (3.6, 4.4), 'X5': (5.9, 1.65)},
    'HIGH_POST': {'X3': (-0.85, 5.0), 'X4': (0.85, 5.0), 'X5': (0.0, 2.65)},
}
MIRROR_TRI = {'X3': 'X4', 'X4': 'X3', 'X5': 'X5', 'X1': 'X1', 'X2': 'X2'}
TRI = ['X3', 'X4', 'X5']
ROLES_TRI = {'X1': 'Chaser 1 (guards target O1)', 'X2': 'Chaser 2 (guards target O2)', 'X3': 'Triangle: low left',
             'X4': 'Triangle: low right', 'X5': 'Triangle: top'}
ROLES_INV = {**ROLES_TRI, 'X3': 'Triangle: high left', 'X4': 'Triangle: high right', 'X5': 'Triangle: low (rim)'}
AREA_TRI = {'X3': (-7.2, 3.0), 'X4': (-3.0, 7.2), 'X5': (-5.6, 5.6)}
REACT_TRI = {'X3': 0.16, 'X4': 0.16, 'X5': 0.12}
CHASERS = {'X1': 'O1', 'X2': 'O2'}


def tri_spots(key, inv=False):
    return box_spots(key, TRI_INV_R if inv else TRI_R, MIRROR_TRI)


class TriPlay(BoxPlay):
    TABLE, MIRROR, ZONE, REACT, ROLES, AREA = TRI_R, MIRROR_TRI, TRI, REACT_TRI, ROLES_TRI, AREA_TRI
    KIND = 'triangle-and-two'

    def __init__(self, pid, title, off, ball='O1', key='TOP', chasers=None, c0=None, roles=None, d0=None):
        super().__init__(pid, title, off, ball=ball, key=key, chasers=chasers or dict(CHASERS), c0=c0, roles=roles, d0=d0)
        self.concept = 'e2a-learn-tri2'
        self.box_meta['switches'] = []

    def switch(self, t, why='target screen'):
        """the two chasers trade targets at t (only between chasers: the triangle never takes a target)"""
        (xa, oa), (xb, ob) = list(self.chasers.items())[:2]
        self.chasers = {xa: ob, xb: oa}
        self.guard(xa, ob, t)
        self.guard(xb, oa, t)
        self.box_meta['switches'].append({'t': r3(t), 'why': why, 'pairs': {xa: ob, xb: oa}})

    def to_dict(self):
        d = super().to_dict()
        d['learnMeta']['box']['chasers'] = dict(self.box_meta['chasers'])     # the STARTING assignment
        d['learnMeta']['man'] = dict(self.box_meta['chasers'])                # validate_man: start + guardLog switches
        d['zone']['chasers'] = dict(self.box_meta['chasers'])
        d['source'] = d['source'].replace('learn/lib/boxone.py', 'learn/lib/tri2.py on boxone.py')
        d['notes'] = ['Generated by learn/lib/tri2.py (triangle-and-two). Coach frame: X1 chaser on O1, X2 chaser on O2, '
                      'X5 triangle top, X3 low left, X4 low right.'] + d.get('notes', [])[1:]
        return d


class TriInvPlay(TriPlay):
    TABLE, ROLES = TRI_INV_R, ROLES_INV
    KIND = 'triangle-and-two (two high, one low)'
    AREA = {'X3': (-7.2, 3.0), 'X4': (-3.0, 7.2), 'X5': (-7.2, 7.2)}
