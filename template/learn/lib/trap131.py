#!/usr/bin/env python3
"""E2A LEARN - 1-3-1 HALF-COURT TRAP kit (2026-12-10, E2AL-035 "The 1-3-1 Half-Court Trap"; the offence lesson E2AL-036
"Breaking Half-Court Traps" reuses these rules unchanged). Additive: zone131.py (E2AL-013/014), fullcourt.py and
playkit.py are unchanged.

Frame = fullcourt.py coach frame: the offence attacks the basket at y = 0 (rim (0, 1.575)); the CENTRE LINE is y = 14
(FIBA: the centre line belongs to the backcourt); sx > 0 = the viewer's right looking at the attacked basket; sidelines
at |sx| = 7.5. Numbering = zone131.py (one 1-3-1 language across the library):
  X1 CHASER (top)   X2 LEFT WING   X3 MIDDLE   X4 RIGHT WING   X5 BASELINE

ONE TRAPPING PHILOSOPHY (right side written; the left side mirrors, X2 <-> X4):
  PICKUP   (T_TOP)  the alignment is EXTENDED compared with the 013 zone: X1 picks the ball up just past the centre line
           (~1.1 m, y ~ 12); wings high at y ~ 9.7, wide (|sx| 4.6); X3 at the top of the key (y ~ 7); X5 in front of
           the rim. Influence, no trap.
  STEER    (T_R_STEER) X1 on the ball's INSIDE (middle) shoulder, turns it to the right sideline; X4 waits BELOW the ball,
           out of the dribbler's sight; X3 shades ball side (middle lane); X2 sinks toward the middle; X5 shades ball side.
  SIDELINE TRAP (T_R_SIDE_TRAP) near the centre line and the sideline (ball |sx| >= 5.2, 10 <= y < 14): X4 comes from the
           BASELINE side (cuts off the pass and the drive down the line), X1 SEALS THE MIDDLE side; both ~1.0-1.2 m off the
           ball, <= 1.7 m apart (no split), hands up, no contact. Behind the trap = the three closest passes:
             X3 = MIDDLE LANE (flash / middle pass, the interceptor of the lob back to the middle),
             X5 = DOWN THE LINE (ball-side wing / short pass along the sideline),
             X2 = the weak wing = GOALIE: in front of the rim, reads the skip (the trap concedes the weak side).
           The centre line and the sideline are the extra defenders (FIBA 30: the ball may not return to the backcourt).
  CORNER TRAP = zone131 R_CORNER_TRAP: X4 (top side) + X5 (baseline side) trap on the catch; X3 fronts the ball-side post;
           X1 denies the pass back to the wing; X2 protects the rim.
  TRIGGERS (selective, never automatic): dribbler turns his back / head down / dribble picked up near the sideline; a slow
           or lob pass into the corner (trap on the catch). Ball in the middle, head up, outlets ready -> STEER, no trap.
  SKIP / ESCAPE -> ABANDON: the trap is over at the release; basket first (the defender nearest the rim takes the rim /
           stops the ball), the trappers sprint back to their zone spots, everybody rebuilds the 013 1-3-1 zone
           (zone131_spots keys R_/L_ WING, CORNER, SLOT, TOP...).
Variations and mistakes are written explicitly in the plays (over= / explicit moves) and flagged (flags['mistake']).
"""
import math
from playkit import r3, OFF, DEF  # noqa: F401
from fullcourt import FCPlay, hold_all  # noqa: F401
from zone131 import zone131_spots, MIRROR131, AREAS131  # noqa: F401

CENTRE = 14.0
TRAP131_R = {
    'T_TOP':         {'X1': (0.0, 12.0), 'X2': (-4.6, 9.7), 'X3': (0.0, 7.0), 'X4': (4.6, 9.7), 'X5': (0.0, 2.6)},
    'T_R_STEER':     {'X1': (2.7, 11.9), 'X2': (-2.4, 7.6), 'X3': (1.5, 8.2), 'X4': (5.0, 9.3), 'X5': (1.0, 3.0)},
    'T_R_SIDE_TRAP': {'X1': (4.85, 12.25), 'X2': (-0.6, 3.0), 'X3': (3.0, 10.0), 'X4': (5.85, 11.0), 'X5': (5.5, 8.5)},
}
ROLES_T = ['Chaser', 'Left wing', 'Middle', 'Right wing', 'Baseline']
LABEL_T = {'X1': 'X1', 'X2': 'X2', 'X3': 'X3', 'X4': 'X4', 'X5': 'X5', 'O1': '1', 'O2': '2', 'O3': '3', 'O4': '4', 'O5': '5'}
TRAPPERS_T = {'R_SIDE': ('X1', 'X4'), 'L_SIDE': ('X1', 'X2'), 'R_CORNER': ('X4', 'X5'), 'L_CORNER': ('X2', 'X5')}
# support jobs behind each trap (validator + overlays)
SUPPORT_T = {'R_SIDE': {'middle': 'X3', 'line': 'X5', 'rim': 'X2'}, 'L_SIDE': {'middle': 'X3', 'line': 'X5', 'rim': 'X4'},
             'R_CORNER': {'post': 'X3', 'back': 'X1', 'rim': 'X2'}, 'L_CORNER': {'post': 'X3', 'back': 'X1', 'rim': 'X4'}}
REACT_T = {'X1': 0.1, 'X2': 0.12, 'X3': 0.12, 'X4': 0.12, 'X5': 0.15}


def trap131_spots(key):
    """settled spots (coach frame) for a trap key (T_TOP, T_R_/T_L_ STEER, SIDE_TRAP) or any zone131 key"""
    if key in TRAP131_R:
        return dict(TRAP131_R[key])
    if key.startswith('T_L_') and ('T_R_' + key[4:]) in TRAP131_R:
        return {MIRROR131[x]: (-p[0], p[1]) for x, p in TRAP131_R['T_R_' + key[4:]].items()}
    return zone131_spots(key)


def side_trap_spots(ball, side=1):
    """sideline trap around the ball handler's position `ball` (coach frame); side = +1 right, -1 left"""
    bx, by = ball
    s = side
    sp = {'X1': (bx - s * 1.05, by + 0.15), 'X4': (bx - s * 0.05, by - 1.1)}
    base = trap131_spots('T_R_SIDE_TRAP' if s > 0 else 'T_L_SIDE_TRAP')
    if s < 0:
        sp = {'X1': sp['X1'], 'X2': sp['X4']}
    for k, v in base.items():
        sp.setdefault(k, v)
    return sp


class Trap131Play(FCPlay):
    """FCPlay (FIBA full court, trap / steal events) with the 1-3-1 half-court trap rules and 1-3-1 role names"""

    def __init__(self, pid, title, concept='e2a-learn-trap131'):
        super().__init__(pid, title, concept=concept)

    def zone(self, t_rel, key_or_spots, catch=None, onball=None, only=None, over=None, react=None, kinds=None):
        spots = trap131_spots(key_or_spots) if isinstance(key_or_spots, str) else dict(key_or_spots)
        rc = dict(REACT_T)
        rc.update(react or {})
        ends = FCPlay.zone(self, t_rel, spots, catch=catch, onball=onball, only=only, over=over, react=rc, kinds=kinds)
        if isinstance(key_or_spots, str):
            self.zone_events[-1]['key'] = key_or_spots
        return ends

    def trap131(self, t, kind, ball, until, settle=0.6):
        """mark a trap (kind R_SIDE / L_SIDE / R_CORNER / L_CORNER): validate_trap131 checks the trappers and the support"""
        d1, d2 = TRAPPERS_T[kind]
        self.trap(t, ball, d1, d2, until=until, settle=settle)
        self.events[-1]['kind'] = kind
        self.events[-1]['support'] = SUPPORT_T[kind]

    def to_dict(self):
        d = FCPlay.to_dict(self)
        d['zone'] = {'type': '1-3-1 trap', 'side': 'defence', 'areas': dict(AREAS131)}
        d['source'] = 'E2A Learn original teaching play (learn/lib/trap131.py on fullcourt.py); 1-3-1 half-court trap, FIBA court.'
        for p in d['players']:
            if p['team'] == 'X':
                p['role'] = ROLES_T[DEF.index(p['id'])]
        d['learnMeta']['labels'] = dict(LABEL_T)
        d['notes'] = d['notes'] + ['1-3-1 half-court trap: X1 chaser, X2 left wing, X3 middle, X4 right wing, X5 baseline (coach frame).']
        return d
