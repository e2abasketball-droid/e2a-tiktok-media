#!/usr/bin/env python3
"""E2A LEARN - 1-2-2 FULL-COURT ZONE PRESS SYSTEM (reusable, 2026-12-09, E2AL-025 "The 1-2-2 Full-Court Press";
E2AL-026 "Breaking the 1-2-2 press" reuses the same rules from the offence side). Additive: press.py (1-2-1-1) and
press221.py (2-2-1) are unchanged.

ONE rule set for every play. Frame = fullcourt.py coach frame: the offence inbounds from behind y = 28 and attacks the
basket at y = 0 (rim y = 1.575), centre line y = 14, sx > 0 = the viewer's right looking down the court the way the offence
attacks. side = +1 when the ball is on the right (sx > 0); side -1 mirrors and swaps X2<->X3, X4<->X5.

  numbering  = the 3-2 zone kit (zone32.py), so the fall-back into the half-court 1-2-2 / 3-2 zone is 1:1:
             X1 (D1) the point (first line) · X2 (D2) LEFT wing · X3 (D3) RIGHT wing (second line) ·
             X4 (D4) LEFT back · X5 (D5) RIGHT back (back line)
  SET        after a made basket, before the inbound (O4 inbounds right of the basket). D1 in front of the inbounder,
             shaded to the MIDDLE, arms high: the pass to the middle is taken away, the pass to the corner is allowed.
             Wings at the backcourt free-throw line extended, INSIDE the receivers. Back line STAGGERED: the ball-side
             back near half court, the other back = the safety, deeper than the deepest attacker.
  CATCH      first catch on one side (deep, near the baseline and the sideline): D1 sprints to the receiver's MIDDLE
             shoulder (arm's length) and turns him to the sideline; the ball-side wing is the wall up the sideline (in
             front); the weak wing drops into the MIDDLE LANE; the ball-side back plays UP THE LINE; the weak back is the
             SAFETY (middle, deepest).
  TRAP       sideline trap in the BACKCOURT, before half court (y ~ 17-19.5): the ball-side wing cuts off the sideline in
             front, D1 closes from behind / the middle side (~1 m, no contact, <= 1.7 m apart) = first line + second line.
             Behind it: weak wing = middle lane level with the ball, ball-side back = up the line (between the ball and the
             receiver), safety = middle, deepest (the diagonal and the basket). The pass back is conceded.
  BACK       pass back to the inbounder (stepped in): D1 contains (no trap), the wings and the back line reset.
  REVERSE    ball reversed = CATCH mirrored (side -1): D1 crosses INSIDE the ball, the new ball-side wing steps up, the
             other wing drops to the middle; the back line slides DIAGONALLY (new ball-side back up the line, the other
             becomes the safety). Fast reversal: contain, no trap.
  MIDDLE     ball caught in the middle between the lines: the nearest back defender steps up and stops it IN FRONT (no
             lunge), the wings pinch from behind, D1 sprints back below the ball and takes the vacated back spot, the
             safety stays home.
  FORWARD    pass up the sideline past the trap: the ball-side back (already up the line) stops the ball in front, the
             trapping wing sprints back (chases from behind), the safety takes the basket, the weak wing the middle, D1 the
             weak side.
  LONG       pass over the press: the safety stays between ball and basket and delays (no fly-by), everybody sprints back.
  ZONE       ball over half court under control: press over -> half-court 1-2-2 (3-2) zone (zone32.zone32_spots): every
             defender keeps his line (D1 top, D2/D3 wings, D4/D5 low).

Spots are SETTLED positions; plays may override any spot (overrides are logged in learnMeta.press).
Compared with the other two presses (Chapter 1 of E2AL-025): 1-2-1-1 = one front defender, a MIDDLE interceptor, ONE
safety, early corner trap; 2-2-1 = TWO front defenders, one safety, trap near half court; 1-2-2 = one front defender,
NO middle interceptor (the weak wing owns the middle), TWO deep (up the line + safety): the most conservative of the three,
built for tempo / clock control and sideline traps with support.
"""
import math
from playkit import r3, REACT
from press import PressPlay
from fullcourt import hold_all  # noqa: F401  (re-exported for the episode scripts)
from zone32 import zone32_spots

# offence alignment vs the 1-2-2 (shared with E2AL-026): O4 inbounds right of the basket and steps in to SAFE122,
# O1 / O2 first receivers, O3 middle between the lines, O5 deep (frontcourt, left)
OFF_SET122 = {'O4': (1.35, 28.75), 'O1': (3.3, 23.2), 'O2': (-3.5, 23.0), 'O3': (0.3, 18.4), 'O5': (-2.2, 12.2)}
SAFE122 = (1.2, 25.2)
CATCH122 = (4.7, 24.6)          # first catch: deep right, near the baseline and the sideline

PRESS122_R = {
    'SET':      {'X1': (0.5, 27.2), 'X2': (-2.9, 21.5), 'X3': (2.9, 21.5), 'X4': (-1.0, 10.9), 'X5': (3.0, 15.4)},
    'CATCH':    {'X1': (3.65, 23.95), 'X2': (0.5, 20.6), 'X3': (4.4, 18.8), 'X4': (0.2, 10.6), 'X5': (4.6, 15.4)},
    'TRAP':     {'X1': (5.0, 18.85), 'X2': (1.8, 18.0), 'X3': (5.5, 17.3), 'X4': (1.0, 9.8), 'X5': (5.0, 13.8)},
    'BACK':     {'X1': (1.6, 24.4), 'X2': (-2.6, 21.4), 'X3': (2.9, 21.2), 'X4': (-0.6, 10.8), 'X5': (3.4, 15.2)},
    'MIDDLE':   {'X1': (3.4, 15.4), 'X2': (-1.2, 19.6), 'X3': (1.9, 20.0), 'X4': (0.0, 9.4), 'X5': (0.8, 16.2)},
    'FORWARD':  {'X1': (-1.8, 12.6), 'X2': (0.6, 11.4), 'X3': (5.2, 15.4), 'X4': (1.6, 5.4), 'X5': (5.1, 11.6)},
    'LONG':     {'X1': (0.2, 13.0), 'X2': (-2.4, 11.6), 'X3': (2.8, 11.4), 'X4': (0.4, 4.4), 'X5': (3.2, 8.4)},
}
SWAP122 = {'X1': 'X1', 'X2': 'X3', 'X3': 'X2', 'X4': 'X5', 'X5': 'X4'}

# the three questions per state (ball side +1; side -1 swaps): who has the ball, the middle, the basket (+ the next pass)
JOBS122 = {
    'SET':     {'ball': 'X1 (influence the inbound)', 'middle': 'X1 + X2/X3', 'next': 'X5 (up the line)', 'basket': 'X4', 'recover': []},
    'CATCH':   {'ball': 'X1 (contain, middle shoulder)', 'middle': 'X2', 'next': 'X5 (up the line)', 'basket': 'X4', 'recover': []},
    'TRAP':    {'ball': 'X1+X3 (trap)', 'middle': 'X2', 'next': 'X5 (up the line) / X4 (diagonal)', 'basket': 'X4', 'recover': []},
    'BACK':    {'ball': 'X1 (contain)', 'middle': 'X2', 'next': 'X3/X5', 'basket': 'X4', 'recover': ['X3']},
    'MIDDLE':  {'ball': 'X5 (in front)', 'middle': 'X5', 'next': 'X1 (replaces X5)', 'basket': 'X4', 'recover': ['X1', 'X2', 'X3']},
    'FORWARD': {'ball': 'X5 (in front)', 'middle': 'X2', 'next': 'X1 (weak side)', 'basket': 'X4', 'recover': ['X3']},
    'LONG':    {'ball': 'X4 (delay)', 'middle': 'X1', 'next': 'X5', 'basket': 'X4', 'recover': ['X1', 'X2', 'X3', 'X5']},
}
LINES122 = {'first': ['X1'], 'second': ['X2', 'X3'], 'back': ['X4', 'X5']}
ROLE122 = {'X1': 'D1 the point (first line)', 'X2': 'D2 left wing (second line)', 'X3': 'D3 right wing (second line)',
           'X4': 'D4 left back (back line)', 'X5': 'D5 right back (back line)'}


def press122_spots(state, side=1):
    """settled spots of the five defenders (coach frame) for a 1-2-2 state; side -1 mirrors and swaps X2/X3, X4/X5"""
    src = PRESS122_R[state]
    if side > 0:
        return dict(src)
    return {SWAP122[x]: (-p[0], p[1]) for x, p in src.items()}


def jobs122(state, side=1):
    j = dict(JOBS122[state])
    if side < 0:
        def sw(s):
            if isinstance(s, list):
                return [sw(v) for v in s]
            for a, b in (('X2', '#2'), ('X3', 'X2'), ('#2', 'X3'), ('X4', '#4'), ('X5', 'X4'), ('#4', 'X5')):
                s = s.replace(a, b)
            return s
        j = {k: sw(v) for k, v in j.items()}
    return j


def off_set122(side=1):
    return dict(OFF_SET122) if side > 0 else {k: (-p[0], p[1]) for k, p in OFF_SET122.items()}


def trap_spots122(ball, side=1, extra=None):
    """TRAP spots that follow the real ball point (sideline trap before half court): ball-side wing in front (towards
    y = 0, sideline side), D1 behind / middle side, both ~1.1 m from the ball and <= 1.7 m apart; weak wing = middle lane
    level with the ball, ball-side back = up the line, the other back = safety (middle, deepest)."""
    bx, by = ball
    s = 1 if side > 0 else -1
    cl = lambda x: max(-7.05, min(7.05, x))
    wing, weak, bback, safety = ('X3', 'X2', 'X5', 'X4') if s > 0 else ('X2', 'X3', 'X4', 'X5')
    sp = {
        wing: (r3(cl(bx - 0.45 * s)), r3(by - 1.05)),
        'X1': (r3(cl(bx - 1.0 * s)), r3(by + 0.45)),
        weak: (r3(1.8 * s), r3(by - 0.4)),
        bback: (r3(cl(bx - 1.0 * s)), r3(min(13.9, by - 4.6))),
        safety: (r3(1.0 * s), r3(min(9.8, by - 8.6))),
    }
    sp.update(extra or {})
    return sp


class Press122Play(PressPlay):
    """FCPlay + the 1-2-2 reactions (press122). The inherited press() is the 1-2-1-1 rule set: do not use it here."""

    def __init__(self, pid, title, concept='e2a-learn-press122'):
        super().__init__(pid, title, concept=concept)

    def move(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
        """sprints capped at 5.75 m/s peak (keeps acceleration <= 12 m/s2 over 0.2 s, as press.py)"""
        if kind == 'sprint' and vmax is None:
            vmax = 5.75
        return super().move(pid, t0, pts, kind, dur, vmax, tag)

    def press122(self, t_rel, state, side=1, over=None, only=None, kinds=None, react=None, vmax=None, spots=None):
        """the defenders react at t_rel (a pass release or a dribble) and settle on press122_spots(state, side)
        (+ overrides; or explicit `spots`). Long moves are sprints, short ones shuffle / adjust."""
        sp = dict(spots) if spots else press122_spots(state, side)
        sp.update(over or {})
        ends = {}
        for x in ['X1', 'X2', 'X3', 'X4', 'X5']:
            if (only is not None and x not in only) or x not in sp:
                continue
            tgt, cur = sp[x], self.m[x].pos
            L = math.hypot(tgt[0] - cur[0], tgt[1] - cur[1])
            if L < 0.12:
                continue
            k = (kinds or {}).get(x) or ('adjust' if L < 0.8 else 'shuffle' if L < 2.2 else 'sprint' if L > 6 else 'run')
            st = max(t_rel + (react or {}).get(x, REACT[x]), self.m[x].t + 0.02)
            vm = (vmax or {}).get(x) or (5.75 if k == 'sprint' else None)
            ends[x] = self.m[x].go(st, [tgt], k, tag='122:' + state, vmax=vm)
        self.press_events.append({'t': r3(t_rel), 'state': state, 'side': side, 'over': {k: list(v) for k, v in (over or {}).items()},
                                  'ends': {k: r3(v) for k, v in ends.items()}})
        return ends

    def trap122(self, t_rel, ball, side=1, extra=None, **kw):
        """TRAP that follows the real ball point (see trap_spots122)"""
        return self.press122(t_rel, 'TRAP', side, spots=trap_spots122(ball, side, extra), **kw)

    def zone(self, t_rel, key, over=None, **kw):
        """press over: the five settle into the half-court 1-2-2 / 3-2 zone (zone32_spots(key) + overrides)"""
        sp = zone32_spots(key)
        sp.update(over or {})
        if 'zone32' not in self.marks:
            self.mark('zone32', t_rel)
        return self.press122(t_rel, 'ZONE32:' + key, 1, spots=sp, **kw)

    def to_dict(self):
        d = super().to_dict()
        d['press'] = {'type': '1-2-2', 'side': 'defence'}
        d['zone'] = {'type': '1-2-2 full-court zone press', 'side': 'defence', 'areas': {
            'X1': 'the point: inbound, contain, trap from behind', 'X2': 'left wing: sideline wall / middle lane',
            'X3': 'right wing: sideline wall / middle lane', 'X4': 'left back: up the line / safety',
            'X5': 'right back: up the line / safety'}}
        for p in d['players']:
            if p['id'] in ROLE122:
                p['role'] = ROLE122[p['id']]
        return d


def setup122(pid, title, side=1, off=None, deff=None, ball='O4'):
    p = Press122Play(pid, title)
    o = off_set122(side)
    o.update(off or {})
    dd = press122_spots('SET', side)
    dd.update(deff or {})
    p.start(o, dd, ball=ball)
    return p
