#!/usr/bin/env python3
"""E2A LEARN - 1-3-1 THREE-QUARTER COURT PRESS kit (reusable, 2026-12-10, E2AL-045 "The 1-3-1 Three-Quarter Court Press";
E2AL-049 "Breaking the 1-3-1 3/4 Court Press" reuses these rules unchanged from the offence side). Additive: press.py
(1-2-1-1), press221.py, press122.py, trap131.py (half-court trap) and zone131.py (1-3-1 zone) are unchanged.

Frame = fullcourt.py coach frame: the offence inbounds from behind y = 28 and attacks the basket at y = 0 (rim y = 1.575);
centre line y = 14 (FIBA: it belongs to the backcourt); far (backcourt) free-throw line y = 22.2; sx > 0 = the viewer's
right looking down the court the way the offence attacks; sidelines |sx| = 7.5.

Numbering = zone131.py / trap131.py (ONE 1-3-1 language across the library, so the fall-back into the half-court 1-3-1 zone
is 1:1):   X1 FRONT (point)   X2 LEFT WING   X3 MIDDLE   X4 RIGHT WING   X5 SAFETY (deep; baseline in the half-court zone)

side = +1 when the ball is on the RIGHT (sx > 0, X4 = ball-side wing); side -1 mirrors and swaps X2 <-> X4.

ONE PHILOSOPHY: show the sideline, take the middle, trap BEFORE half court, protect the basket first.
  SET      after a made basket. The inbound is ALLOWED (no denial): X1 at the far free-throw line (y ~ 21.3) shaded to the
           middle; X2 / X4 at the sidelines just before half court (|sx| 4.6, y ~ 17); X3 in the middle (y ~ 16.6, the
           centre circle, backcourt side); X5 deep in the frontcourt (y ~ 8), deeper than the deepest attacker.
  PICKUP   (first catch, deep on one side) X1 meets the catch on the receiver's INSIDE (middle) shoulder, arm's length,
           no reach, and turns him up the sideline; X4 waits ahead near half court on the sideline; X3 slides ball side;
           X2 sinks toward the middle (below the ball line); X5 shades ball side.
  STEER    (dribble up the sideline) X1 shadows on the middle shoulder; X4 holds AHEAD at the centre line, inside the
           sideline and out of the dribbler's sight (>= 2.2 m until the trigger: he must not show the trap early); X3 ball-side middle lane; X2 drops to the deep middle (the new goalie); X5 up the line.
  TRAP     near the centre line on the sideline, BEFORE it (ball |sx| >= 4.8, 14.6 <= y <= 19): X4 comes from the FRONT
           (frontcourt side, cuts off the sideline and the dribble over the line), X1 closes from BEHIND / middle side;
           both ~1.0-1.3 m off the ball, <= 1.7 m apart (no split), hands up vertical, no contact. Behind the trap:
             X3 = the MIDDLE (pass to the centre),  X5 = UP THE LINE (sideline pass ahead of the trap),
             X2 = the BASKET (weak wing drops deep: reads the long diagonal; he is the deepest defender while X5 is up).
           The pass back (to the trailer / inbounder) is conceded. The sideline, the centre line (FIBA 30), the 8 s
           (FIBA 28) and the 5 s closely guarded (FIBA 27) are the extra defenders.
  REVERSE  ball back, then across: nobody chases. X1 sprints across INSIDE the ball and meets it again; the other wing
           (X2) steps up to the new sideline; the first wing (X4) drops to the middle / deep; X3 and X5 slide with the
           ball = STEER mirrored (side -1). Fast reversal: contain, no trap; shift while the ball is in the air.
  LONG     long pass over the press: X5 (or the deep wing) stays between ball and basket, stops it IN FRONT and delays
           (no fly-by); everybody sprints back below the ball.
  BROKEN / ZONE  ball over half court under control: press over. Basket first, ball second, shooters third; the five
           slide into the half-court 1-3-1 zone (zone131_spots: X1 top, X2/X4 wings, X3 high post, X5 baseline), or the
           designated half-court defence (match up).
Spots are SETTLED positions; plays may override any spot (overrides are logged in learnMeta.press).

Public API (E2AL-049 builds its offence on top of it):
  PRESS131_R, press131_spots(state, side), trap_spots131(ball, side), jobs131(state, side), OFF_SET131 / off_set131(side),
  SWAP131, ROLE131, LINES131, PICKUP_LINE, Press131Play (.press131(t, state, side, over=, only=, kinds=, react=, vmax=,
  spots=), .trap131p(t, ball, side, ...), .trap_mark(t, ball_id, side, until, settle), .zone131(t, key, over=)),
  setup131(pid, title, side, off=, deff=, ball=).  Validator: validate_press131.py.
"""
import math
from playkit import r3, REACT
from press import PressPlay
from fullcourt import hold_all  # noqa: F401  (re-exported for the episode scripts)
from zone131 import zone131_spots

CENTRE = 14.0
PICKUP_LINE = 21.3              # X1 picks up here (far free-throw line, top of the key = three-quarter court)
FULL_LINE, HALF_LINE = 27.0, 12.0  # comparison lines for chapter 1 (full-court pick-up / half-court trap pick-up)

# offence alignment vs the 1-3-1 3/4 press (shared with E2AL-049): O4 inbounds right of the basket and steps in as the
# trailer (SAFE131), O1 / O2 first receivers deep, O3 between the lines (middle), O5 deep in the frontcourt (left)
OFF_SET131 = {'O4': (1.35, 28.75), 'O1': (3.4, 24.4), 'O2': (-3.4, 24.2), 'O3': (-0.6, 19.4), 'O5': (-2.4, 11.4)}
SAFE131 = (1.0, 25.4)
CATCH131 = (4.5, 25.0)          # first catch: deep right, allowed

PRESS131_R = {
    'SET':     {'X1': (0.4, 21.3), 'X2': (-4.6, 17.0), 'X3': (0.0, 16.6), 'X4': (4.6, 17.0), 'X5': (0.0, 8.2)},
    'PICKUP':  {'X1': (3.3, 23.9), 'X2': (-3.2, 16.2), 'X3': (1.3, 18.4), 'X4': (5.3, 17.6), 'X5': (1.0, 8.4)},
    'STEER':   {'X1': (3.9, 20.6), 'X2': (-1.6, 12.6), 'X3': (2.2, 16.4), 'X4': (4.7, 14.7), 'X5': (2.2, 9.4)},
    'TRAP':    {'X1': (5.1, 16.85), 'X2': (-0.4, 7.2), 'X3': (2.4, 15.2), 'X4': (5.8, 15.6), 'X5': (5.2, 11.2)},
    'BACK':    {'X1': (1.8, 22.6), 'X2': (-2.6, 14.0), 'X3': (1.0, 17.8), 'X4': (4.4, 17.4), 'X5': (0.8, 8.4)},
    'LONG':    {'X1': (1.0, 11.5), 'X2': (-1.6, 6.0), 'X3': (0.4, 9.0), 'X4': (3.4, 9.6), 'X5': (2.0, 5.2)},
}
SWAP131 = {'X1': 'X1', 'X2': 'X4', 'X3': 'X3', 'X4': 'X2', 'X5': 'X5'}
# the questions per state (ball side +1; side -1 swaps X2/X4): who has the ball, the middle, the next pass, the basket
JOBS131 = {
    'SET':     {'ball': 'X1 (allow the inbound)', 'middle': 'X3', 'next': 'X2 / X4 (sidelines)', 'basket': 'X5', 'recover': []},
    'PICKUP':  {'ball': 'X1 (inside shoulder)', 'middle': 'X3', 'next': 'X4 (ahead, sideline)', 'basket': 'X5', 'recover': []},
    'STEER':   {'ball': 'X1 (shadow, middle shoulder)', 'middle': 'X3', 'next': 'X4 (waits) / X5 (up the line)', 'basket': 'X2', 'recover': []},
    'TRAP':    {'ball': 'X1+X4 (trap)', 'middle': 'X3', 'next': 'X5 (up the line)', 'basket': 'X2 (diagonal)', 'recover': []},
    'BACK':    {'ball': 'X1 (contain)', 'middle': 'X3', 'next': 'X2 (steps up)', 'basket': 'X5', 'recover': ['X4']},
    'LONG':    {'ball': 'X5 (stop in front, delay)', 'middle': 'X3', 'next': 'X2', 'basket': 'X5', 'recover': ['X1', 'X2', 'X3', 'X4']},
}
LINES131 = {'front': ['X1'], 'middle': ['X2', 'X3', 'X4'], 'safety': ['X5']}
ROLE131 = {'X1': 'X1 front defender (point)', 'X2': 'X2 left wing', 'X3': 'X3 middle', 'X4': 'X4 right wing', 'X5': 'X5 safety'}


def press131_spots(state, side=1):
    """settled spots of the five defenders (coach frame) for a 1-3-1 3/4 press state; side -1 mirrors and swaps X2/X4"""
    src = PRESS131_R[state]
    if side > 0:
        return dict(src)
    return {SWAP131[x]: (-p[0], p[1]) for x, p in src.items()}


def jobs131(state, side=1):
    j = dict(JOBS131[state])
    if side < 0:
        def sw(s):
            if isinstance(s, list):
                return [sw(v) for v in s]
            return s.replace('X2', '#').replace('X4', 'X2').replace('#', 'X4')
        j = {k: sw(v) for k, v in j.items()}
    return j


def off_set131(side=1):
    return dict(OFF_SET131) if side > 0 else {k: (-p[0], p[1]) for k, p in OFF_SET131.items()}


def trap_spots131(ball, side=1, extra=None):
    """TRAP spots that follow the real ball point (sideline trap before half court): ball-side wing in FRONT (towards
    y = 0, cuts the sideline and the dribble over the centre line), X1 behind / middle side, both ~1.05 m from the ball and
    ~1.45 m apart; X3 = middle lane level
    with the ball, X5 = up the line, the weak wing = the basket (deep middle)."""
    bx, by = ball
    s = 1 if side > 0 else -1
    cl = lambda x: max(-7.05, min(7.05, x))
    wing, weak = ('X4', 'X2') if s > 0 else ('X2', 'X4')
    sp = {
        wing: (r3(cl(bx - 0.3 * s)), r3(by - 1.0)),
        'X1': (r3(cl(bx - 1.0 * s)), r3(by + 0.25)),
        'X3': (r3(2.4 * s), r3(by - 1.4)),
        'X5': (r3(cl(bx - 0.9 * s)), r3(min(11.2, by - 5.4))),
        weak: (r3(-0.4 * s), r3(7.2)),
    }
    sp.update(extra or {})
    return sp


class Press131Play(PressPlay):
    """FCPlay + the 1-3-1 three-quarter press reactions (press131). The inherited press() is the 1-2-1-1 rule set: do not
    use it here."""

    def __init__(self, pid, title, concept='e2a-learn-press131'):
        super().__init__(pid, title, concept=concept)

    def move(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
        """sprints capped at 5.75 m/s peak (keeps acceleration <= 12 m/s2 over 0.2 s, as press.py)"""
        if kind == 'sprint' and vmax is None:
            vmax = 5.75
        return super().move(pid, t0, pts, kind, dur, vmax, tag)

    def press131(self, t_rel, state, side=1, over=None, only=None, kinds=None, react=None, vmax=None, spots=None):
        """the defenders react at t_rel (a pass release or a dribble) and settle on press131_spots(state, side)
        (+ overrides; or explicit `spots`). Long moves are sprints, short ones shuffle / adjust."""
        sp = dict(spots) if spots else press131_spots(state, side)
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
            ends[x] = self.m[x].go(st, [tgt], k, tag='131p:' + state, vmax=vm)
        self.press_events.append({'t': r3(t_rel), 'state': state, 'side': side, 'over': {k: list(v) for k, v in (over or {}).items()},
                                  'ends': {k: r3(v) for k, v in ends.items()}})
        return ends

    def trap131p(self, t_rel, ball, side=1, extra=None, **kw):
        """TRAP that follows the real ball point (see trap_spots131)"""
        return self.press131(t_rel, 'TRAP', side, spots=trap_spots131(ball, side, extra), **kw)

    def trap_mark(self, t, ball_id, side=1, until=None, settle=0.6):
        """mark the sideline trap on the ball handler (validator: trappers X1 + ball-side wing, support behind it)"""
        wing, weak = ('X4', 'X2') if side > 0 else ('X2', 'X4')
        self.trap(t, ball_id, 'X1', wing, until=until, settle=settle)
        self.events[-1]['kind'] = 'R_SIDE' if side > 0 else 'L_SIDE'
        self.events[-1]['support'] = {'middle': 'X3', 'line': 'X5', 'basket': weak}

    def zone131(self, t_rel, key, over=None, **kw):
        """press over: the five settle into the half-court 1-3-1 zone (zone131_spots(key) + overrides)"""
        sp = zone131_spots(key)
        sp.update(over or {})
        if 'zone131' not in self.marks:
            self.mark('zone131', t_rel)
        return self.press131(t_rel, 'ZONE131:' + key, 1, spots=sp, **kw)

    def to_dict(self):
        d = super().to_dict()
        d['press'] = {'type': '1-3-1 three-quarter', 'side': 'defence'}
        d['zone'] = {'type': '1-3-1 three-quarter court press', 'side': 'defence', 'areas': {
            'X1': 'front: pick-up at the far free-throw line, turn the ball, trap from behind',
            'X2': 'left wing: sideline trap / weak side = the basket', 'X3': 'middle: the centre of the floor',
            'X4': 'right wing: sideline trap / weak side = the basket', 'X5': 'safety: long pass, up the line, the basket'}}
        for p in d['players']:
            if p['id'] in ROLE131:
                p['role'] = ROLE131[p['id']]
        d['learnMeta']['labels'] = {'X1': 'X1', 'X2': 'X2', 'X3': 'X3', 'X4': 'X4', 'X5': 'X5', 'O1': '1', 'O2': '2', 'O3': '3', 'O4': '4', 'O5': '5'}
        d['notes'] = d.get('notes', []) + ['1-3-1 3/4 press: X1 front, X2 left wing, X3 middle, X4 right wing, X5 safety (coach frame).']
        return d


def setup131(pid, title, side=1, off=None, deff=None, ball='O4'):
    p = Press131Play(pid, title)
    o = off_set131(side)
    o.update(off or {})
    dd = press131_spots('SET', side)
    dd.update(deff or {})
    p.start(o, dd, ball=ball)
    return p
