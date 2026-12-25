#!/usr/bin/env python3
"""E2A LEARN - 1-3-1 ZONE kit (2026-12-09, E2AL-013 "The 1-3-1 Zone Defense"; shared with E2AL-014 "How to Attack a
1-3-1 Zone"). Additive on playkit.py. ONE rotation system: every play of both lessons uses these tables, so the
defenders of 014 behave exactly like the ones 013 teaches. If a number changes here, tell the other lesson.

Numbering (same as the 8 Dec reel "The 1-3-1 Zone Explained", z131x), coach frame (sx > 0 = RIGHT of the basket as seen
from half court, y = metres from the baseline):
  X1 CHASER (top)   X2 LEFT WING   X3 MIDDLE (free-throw line / high post)   X4 RIGHT WING   X5 BASELINE (the "tail")

THE E2A LEARN 1-3-1 RULES (right side written; the left side is mirrored, X2 <-> X4):
  ball top       X1 pressures the ball and turns it to one side; wings at the free-throw line extended; X3 on the
                 free-throw line (owns the high post); X5 in front of the rim.
  ball slot      X1 on the ball (inside shoulder, pushes it to the sideline); ball-side wing up, ready; X3 shades ball
                 side; weak wing sinks; X5 shades ball side.
  ball wing      (CONTAIN, no trap) ball-side wing (X4) closes out; X1 drops to the ball-side slot (cuts off the pass
                 back to the top); X3 ball-side high post; X5 slides to the ball-side block (owns the corner); weak wing
                 (X2) sinks to the weak-side lane line (rim + skip).
  ball wing TRAP (R_WING_TRAP) X4 (baseline / inside side) + X1 (top side) trap the ball; X3 denies the flash middle /
                 high post; X5 denies the corner (in the lane, ball side); X2 = the "interceptor": weak-side lane line,
                 protects the rim and reads the skip. The trap gives up the weak side: the skip is the risk.
  ball corner    (CONTAIN) X5 takes the corner (the baseline defender owns BOTH corners); X4 sinks to cut off the pass
                 back to the wing; X3 drops to the ball-side post; X1 ball-side elbow; X2 to the rim.
  ball corner TRAP (R_CORNER_TRAP) X5 (baseline side) + X4 (top side) trap; X3 fronts the ball-side post / short
                 corner; X1 denies the pass back to the wing; X2 protects the rim. The sideline and baseline are the
                 extra defenders.
  short corner   X5 plays the ball; X3 fronts the post; X4 sinks to the wing gap; X1 ball-side elbow; X2 rim.
  high post      X3 on the ball (between ball and rim); X1 digs from behind; the wings pinch the elbows; X5 holds the rim.
  skip to the weak-side wing: X2 (the interceptor) closes out short; everybody slides back into the mirrored picture.
  skip to the weak-side corner: X5 sprints the baseline (long rotation); X2 closes out short first only if X5 cannot
                 arrive in time (variation, written explicitly in the plays), then returns to the wing.
  shot           everybody finds a body: X5 + X3 + the weak-side wing take the glass, the chaser takes the long rebound.
Variations (traps, late rotations, mistakes) are written explicitly in the plays with `over=` so the base rule never
changes silently.
"""
import math
from playkit import Play, SPOTS, r3, REACT, OFF, DEF  # noqa: F401

ZONE131_R = {
    'TOP':           {'X1': (0.0, 7.75), 'X2': (-4.1, 6.1), 'X3': (0.0, 5.35), 'X4': (4.1, 6.1), 'X5': (0.0, 2.45)},
    'R_SLOT':        {'X1': (1.75, 7.6), 'X2': (-3.3, 5.75), 'X3': (0.7, 5.35), 'X4': (4.35, 6.6), 'X5': (0.9, 2.35)},
    'R_WING':        {'X1': (2.4, 7.75), 'X2': (-1.35, 3.6), 'X3': (1.65, 5.15), 'X4': (4.3, 6.25), 'X5': (3.75, 2.15)},
    'R_WING_TRAP':   {'X1': (4.35, 7.85), 'X2': (-1.25, 3.45), 'X3': (2.1, 5.45), 'X4': (4.5, 6.15), 'X5': (4.6, 2.55)},
    'R_CORNER':      {'X1': (2.05, 5.85), 'X2': (-0.45, 2.45), 'X3': (2.6, 2.75), 'X4': (4.85, 4.05), 'X5': (6.0, 1.6)},
    'R_CORNER_TRAP': {'X1': (3.95, 5.4), 'X2': (-0.35, 2.45), 'X3': (3.25, 2.55), 'X4': (6.3, 2.25), 'X5': (5.95, 0.95)},
    'R_SHORT':       {'X1': (2.5, 5.7), 'X2': (-0.5, 2.4), 'X3': (2.05, 2.75), 'X4': (4.9, 3.65), 'X5': (3.55, 1.45)},
    'HIGH_POST':     {'X1': (0.3, 6.4), 'X2': (-2.75, 5.4), 'X3': (0.0, 4.3), 'X4': (2.75, 5.4), 'X5': (0.0, 2.35)},
}
MIRROR131 = {'X1': 'X1', 'X2': 'X4', 'X4': 'X2', 'X3': 'X3', 'X5': 'X5'}
ROLES131 = ['Chaser', 'Left wing', 'Middle', 'Right wing', 'Baseline']
ROLE_SHORT = {'X1': 'CHASER', 'X2': 'LEFT WING', 'X3': 'MIDDLE', 'X4': 'RIGHT WING', 'X5': 'BASELINE'}
AREAS131 = {'X1': 'chaser: ball pressure at the top, turns the ball, denies the pass back to the top',
            'X2': 'left wing: left wing area; weak side = rim + skip interceptor',
            'X3': 'middle: free-throw line, high post, ball-side post',
            'X4': 'right wing: right wing area; weak side = rim + skip interceptor',
            'X5': 'baseline: rim, both corners, short corners'}
# who traps where (right side; mirror for the left)
TRAPPERS = {'R_WING_TRAP': ('X1', 'X4'), 'R_CORNER_TRAP': ('X5', 'X4'),
            'L_WING_TRAP': ('X1', 'X2'), 'L_CORNER_TRAP': ('X5', 'X2')}


def zone131_spots(key):
    """settled 1-3-1 spots (coach frame) for a ball key: TOP, HIGH_POST, R_/L_ SLOT, WING, WING_TRAP, CORNER,
    CORNER_TRAP, SHORT"""
    if key in ZONE131_R:
        return dict(ZONE131_R[key])
    if key.startswith('L_') and ('R_' + key[2:]) in ZONE131_R:
        return {MIRROR131[x]: (-p[0], p[1]) for x, p in ZONE131_R['R_' + key[2:]].items()}
    raise KeyError(key)


def mix(a, b, w):
    """spots between two zone pictures (w = share of b)"""
    return {x: (a[x][0] + (b[x][0] - a[x][0]) * w, a[x][1] + (b[x][1] - a[x][1]) * w) for x in a}


# reaction delay after the pass release (s): the chaser and the wings read the passer's eyes, the baseline man reacts last
REACT131 = {'X1': 0.1, 'X2': 0.12, 'X3': 0.12, 'X4': 0.12, 'X5': 0.15}


class Play131(Play):
    """Play with 1-3-1 zone reactions (string keys resolve to zone131_spots) and 1-3-1 metadata"""

    def zone(self, t_rel, key_or_spots, catch=None, onball=None, only=None, over=None, react=None, kinds=None):
        spots = zone131_spots(key_or_spots) if isinstance(key_or_spots, str) else dict(key_or_spots)
        rc = dict(REACT131)
        rc.update(react or {})
        ends = Play.zone(self, t_rel, spots, catch=catch, onball=onball, only=only, over=over, react=rc, kinds=kinds)
        if isinstance(key_or_spots, str):
            self.zone_events[-1]['key'] = key_or_spots
        return ends

    def trap(self, t, x, o, side, dist=1.0, t_end=None):
        """trapper x arrives on the ball handler o: stance facing him, hands high (closeout -> stance), `side` = unit
        vector (coach frame) from o to the spot the trapper takes; returns the arrival time"""
        po = self.m[o].pos
        tgt = (r3(po[0] + side[0] * dist), r3(po[1] + side[1] * dist))
        end = self.move(x, max(t, self.m[x].t + 0.01), [tgt], 'closeout', tag='trap')
        self.act(x, {'type': 'closeout', 'face': o, 'from': r3(end - 0.25), 'to': r3(t_end or end + 1.4)})
        return end

    def steal(self, a, x, t0, style='overhead', fl=None, arc=None, mark='steal', **kw):
        """a pass from attacker `a` intercepted by defender `x` (the defender catches it; clear_lanes skips it)"""
        c = self.pass_(a, x, t0, style=style, fl=fl, arc=arc, mark=mark, **kw)
        self.ball[-1]['intercept'] = True
        self.act(x, {'type': 'catchReady', 'face': a, 'from': r3(t0 + 0.1), 'to': r3(c + 0.04)})
        self.marks['steal_c'] = c
        return c

    def to_dict(self):
        d = Play.to_dict(self)
        d['zone'] = {'type': '1-3-1', 'side': 'defence', 'areas': dict(AREAS131)}
        if getattr(self, 'x5_stepup', False):
            d['x5StepUp'] = True        # validate.py: baseline defender may step up to 4.4 m (high-post variation)
        d['source'] = 'E2A Learn original teaching play (learn/lib/zone131.py); one 1-3-1 zone rotation system, FIBA half court.'
        for p in d['players']:
            if p['team'] == 'X':
                p['role'] = ROLES131[DEF.index(p['id'])]
        d['notes'] = d['notes'] + ['1-3-1 zone: X1 chaser, X2 left wing, X3 middle, X4 right wing, X5 baseline (coach frame).']
        return d
