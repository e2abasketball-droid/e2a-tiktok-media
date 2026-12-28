#!/usr/bin/env python3
"""E2A LEARN - 2-1-2 THREE-QUARTER COURT PRESS kit (reusable, 2026-12-10, E2AL-058 "The 2-1-2 Three-Quarter Court Press").
Additive: press.py (1-2-1-1), press221.py, press122.py, press131.py, trap131.py and the zone kits are unchanged.

This is ONE specific, internally consistent version of a 2-1-2 three-quarter press (E2A teaching choice, not a universal
standard). Frame = fullcourt.py coach frame: the offence inbounds from behind y = 28 and attacks the basket at y = 0
(rim y = 1.575); centre line y = 14 (FIBA: it belongs to the backcourt); far (backcourt) free-throw line y = 22.2;
sx > 0 = the viewer's right looking down the court the way the offence attacks; sidelines |sx| = 7.5.

Numbering:  X1 FRONT RIGHT   X2 FRONT LEFT   X3 CENTRAL INTERCEPTOR   X4 DEEP RIGHT   X5 DEEP LEFT
side = +1 when the ball is on the RIGHT (sx > 0: X1 = ball-side front, X4 = ball-side deep); side -1 mirrors and swaps
X1 <-> X2 and X4 <-> X5.

ONE PHILOSOPHY: controlled pressure, protect the centre, trap only on the trigger, and keep TWO defenders deep at all times.
  SET      after a made basket. The inbound is ALLOWED (no denial). Front line at the far free-throw line (y ~ 22), inside
           the two receivers, ~4.8 m apart (no gap to dribble through); X3 in the middle (y ~ 17.6, the centre circle,
           backcourt side); X4 / X5 in the frontcourt (y ~ 10), ~5.6 m apart, deeper than the deepest attacker.
  PICKUP   first catch deep on one side: the ball-side front defender meets the catch on the INSIDE (middle) shoulder, arm's
           length, no reach, and turns the ball up the sideline; the other front defender sinks into the middle lane (the
           central driving lane); X3 slides ball side; ball-side deep steps up a little (reads up the line); weak deep
           sinks toward the basket.
  STEER    dribble up the sideline: the ball-side front defender shadows on the middle shoulder; the other front defender
           drops behind him into the middle; X3 waits AHEAD near the centre line, inside the sideline, out of sight
           (>= 2.2 m until the trigger); ball-side deep up the line, weak deep in front of the basket.
  TRAP     SELECTIVE: only on the trigger (sideline + head down / pick-up, near the centre line, BEFORE it: ball |sx| >= 4.6,
           14.0 < y <= 19.5). X3 comes from the FRONT (cuts off the sideline and the dribble over the line), the ball-side
           front defender closes from BEHIND / middle side; both ~1 m off the ball, <= 1.7 m apart, hands up, no contact.
           Behind the trap (the other three):  weak front defender = the MIDDLE (replaces X3 as the interceptor),
           ball-side deep = UP THE LINE (still in the frontcourt),  weak deep = the BASKET + the diagonal.
           The two deep defenders NEVER join the trap. The pass back is conceded.
  BACK     pass back to the trailer: no chase. The nearest front defender contains, the other returns to his line, X3 back
           to the middle, the deep pair resets.
  REVERSE  ball back, then across: the shape slides with the ball while it is in the air = PICKUP / STEER mirrored.
           Fast reversal: contain, no trap.
  MIDDLE   ball caught behind the front line (central progression): X3 stops it IN FRONT (no lunge), the front pair digs from
           behind and sprints back below the ball, the deep pair holds the basket and the wings (2 deep, no fly-by).
  LONG     long pass over the press: the nearer deep defender stops the ball in front and delays, the other takes the basket,
           the front three sprint back below the ball.
  ZONE     ball over half court under control: the press is over. Basket first, ball second, shooters third: the same five
           shrink into the half-court 2-1-2 zone (front pair = top two, X3 = middle, X4 / X5 = low two).
Spots are SETTLED positions; plays may override any spot (overrides are logged in learnMeta.press).

Public API: PRESS212_R, press212_spots(state, side), trap_spots212(ball, side), jobs212(state, side), OFF_SET212 /
off_set212(side), SWAP212, ROLE212, LINES212, PICKUP_LINE212, zone212_spots(key), Press212Play (.press212(t, state, side,
over=, only=, kinds=, react=, vmax=, spots=), .trap212(t, ball, side, ...), .trap_mark(t, ball_id, side, until, settle),
.zone212(t, key, over=)), setup212(pid, title, side, off=, deff=, ball=).  Validator: validate_press212.py.
"""
import math
from playkit import r3, REACT, zone_spots
from press import PressPlay
from fullcourt import hold_all  # noqa: F401  (re-exported for the episode scripts)

CENTRE = 14.0
PICKUP_LINE212 = 22.0            # front line picks up here (far free-throw line = three-quarter court)
DEEP_LINE212 = 10.0              # the deep pair in the SET (frontcourt)

# offence alignment vs the 2-1-2 3/4 press: O4 inbounds right of the basket and steps in as the trailer (SAFE212), O1 / O2
# first receivers deep, O3 between the lines (middle), O5 deep in the frontcourt (left)
OFF_SET212 = {'O4': (1.35, 28.75), 'O1': (3.4, 24.6), 'O2': (-3.4, 24.4), 'O3': (-0.6, 19.4), 'O5': (-2.4, 12.2)}
SAFE212 = (1.0, 25.4)
CATCH212 = (4.5, 25.0)           # first catch: deep right, allowed

PRESS212_R = {
    'SET':     {'X1': (2.4, 22.0), 'X2': (-2.4, 22.0), 'X3': (0.0, 17.6), 'X4': (2.8, 10.0), 'X5': (-2.8, 10.0)},
    'PICKUP':  {'X1': (3.4, 23.9), 'X2': (0.3, 21.6), 'X3': (1.6, 18.2), 'X4': (3.6, 10.8), 'X5': (-1.4, 8.8)},
    'STEER':   {'X1': (3.9, 20.6), 'X2': (1.6, 17.8), 'X3': (4.0, 15.4), 'X4': (4.6, 11.2), 'X5': (-0.2, 8.2)},
    'TRAP':    {'X1': (5.1, 16.85), 'X2': (2.4, 16.0), 'X3': (5.8, 15.6), 'X4': (5.2, 11.2), 'X5': (0.0, 7.6)},
    'BACK':    {'X1': (1.8, 22.6), 'X2': (-2.4, 21.4), 'X3': (0.4, 17.6), 'X4': (2.8, 10.4), 'X5': (-2.6, 10.0)},
    'MIDDLE':  {'X1': (1.8, 15.6), 'X2': (-1.4, 15.8), 'X3': (0.4, 16.4), 'X4': (3.0, 9.4), 'X5': (-2.6, 9.0)},
    'LONG':    {'X1': (1.4, 11.0), 'X2': (-1.4, 11.4), 'X3': (0.2, 8.6), 'X4': (3.4, 8.4), 'X5': (-0.6, 4.6)},
}
SWAP212 = {'X1': 'X2', 'X2': 'X1', 'X3': 'X3', 'X4': 'X5', 'X5': 'X4'}
# the questions per state (ball side +1; side -1 swaps): who has the ball, the middle, the next pass, the basket
JOBS212 = {
    'SET':     {'ball': 'X1/X2 (allow the inbound)', 'middle': 'X3', 'next': 'X1 / X2 (meet the catch)', 'basket': 'X4 + X5', 'recover': []},
    'PICKUP':  {'ball': 'X1 (inside shoulder)', 'middle': 'X2 + X3', 'next': 'X3 (ahead)', 'basket': 'X5', 'recover': []},
    'STEER':   {'ball': 'X1 (shadow, middle shoulder)', 'middle': 'X2', 'next': 'X3 (waits) / X4 (up the line)', 'basket': 'X5', 'recover': []},
    'TRAP':    {'ball': 'X1+X3 (trap)', 'middle': 'X2', 'next': 'X4 (up the line)', 'basket': 'X5 (diagonal)', 'recover': []},
    'BACK':    {'ball': 'X1 (contain)', 'middle': 'X3', 'next': 'X2 (his line)', 'basket': 'X4 + X5', 'recover': []},
    'MIDDLE':  {'ball': 'X3 (stop in front)', 'middle': 'X3', 'next': 'X4 / X5 (wings)', 'basket': 'X4 + X5', 'recover': ['X1', 'X2']},
    'LONG':    {'ball': 'X4 (stop in front, delay)', 'middle': 'X3', 'next': 'X5', 'basket': 'X5', 'recover': ['X1', 'X2', 'X3']},
}
LINES212 = {'front': ['X1', 'X2'], 'middle': ['X3'], 'deep': ['X4', 'X5']}
ROLE212 = {'X1': 'X1 front right', 'X2': 'X2 front left', 'X3': 'X3 central interceptor', 'X4': 'X4 deep right', 'X5': 'X5 deep left'}
# 2-1-2 role -> playkit 2-3 zone role (playkit: X1 top left, X2 top right, X3 low left, X4 low right, X5 middle)
TO_ZONE212 = {'X1': 'X2', 'X2': 'X1', 'X3': 'X5', 'X4': 'X4', 'X5': 'X3'}


def press212_spots(state, side=1):
    """settled spots of the five defenders (coach frame) for a 2-1-2 3/4 press state; side -1 mirrors and swaps"""
    src = PRESS212_R[state]
    if side > 0:
        return dict(src)
    return {SWAP212[x]: (-p[0], p[1]) for x, p in src.items()}


def jobs212(state, side=1):
    j = dict(JOBS212[state])
    if side < 0:
        def sw(s):
            if isinstance(s, list):
                return [sw(v) for v in s]
            for a, b in (('X1', '#1'), ('X2', 'X1'), ('#1', 'X2'), ('X4', '#4'), ('X5', 'X4'), ('#4', 'X5')):
                s = s.replace(a, b)
            return s
        j = {k: sw(v) for k, v in j.items()}
    return j


def off_set212(side=1):
    return dict(OFF_SET212) if side > 0 else {k: (-p[0], p[1]) for k, p in OFF_SET212.items()}


def zone212_spots(key, lift=1.2):
    """half-court 2-1-2 zone in press numbering: playkit 2-3 spots with the middle man lifted `lift` m (high-low middle)"""
    z = zone_spots(key)
    inv = {v: k for k, v in TO_ZONE212.items()}
    out = {inv[k]: p for k, p in z.items()}
    out['X3'] = (out['X3'][0], r3(out['X3'][1] + lift))
    return out


def trap_spots212(ball, side=1, extra=None):
    """TRAP spots that follow the real ball point (sideline trap before half court): X3 in FRONT (towards y = 0, cuts the
    sideline and the dribble over the centre line), the ball-side front defender behind / middle side, both ~1.05 m from
    the ball and ~1.45 m apart; weak front = the middle lane, ball-side deep = up the line, weak deep = the basket."""
    bx, by = ball
    s = 1 if side > 0 else -1
    cl = lambda x: max(-7.05, min(7.05, x))
    fr, wf, bd, wd = ('X1', 'X2', 'X4', 'X5') if s > 0 else ('X2', 'X1', 'X5', 'X4')
    sp = {
        'X3': (r3(cl(bx - 0.3 * s)), r3(by - 1.0)),
        fr: (r3(cl(bx - 1.0 * s)), r3(by + 0.25)),
        wf: (r3(2.4 * s), r3(by - 0.6)),
        bd: (r3(cl(bx - 0.9 * s)), r3(min(11.4, by - 5.4))),
        wd: (r3(0.0), r3(7.6)),
    }
    sp.update(extra or {})
    return sp


class Press212Play(PressPlay):
    """FCPlay + the 2-1-2 three-quarter press reactions (press212). The inherited press() is the 1-2-1-1 rule set: do not
    use it here."""

    def __init__(self, pid, title, concept='e2a-learn-press212'):
        super().__init__(pid, title, concept=concept)

    def move(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
        """sprints capped at 5.75 m/s peak (keeps acceleration <= 12 m/s2 over 0.2 s, as press.py)"""
        if kind == 'sprint' and vmax is None:
            vmax = 5.75
        return super().move(pid, t0, pts, kind, dur, vmax, tag)

    def press212(self, t_rel, state, side=1, over=None, only=None, kinds=None, react=None, vmax=None, spots=None):
        """the defenders react at t_rel (a pass release or a dribble) and settle on press212_spots(state, side)
        (+ overrides; or explicit `spots`). Long moves are sprints, short ones shuffle / adjust."""
        sp = dict(spots) if spots else press212_spots(state, side)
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
            ends[x] = self.m[x].go(st, [tgt], k, tag='212p:' + state, vmax=vm)
        self.press_events.append({'t': r3(t_rel), 'state': state, 'side': side, 'over': {k: list(v) for k, v in (over or {}).items()},
                                  'ends': {k: r3(v) for k, v in ends.items()}})
        return ends

    def trap212(self, t_rel, ball, side=1, extra=None, **kw):
        """TRAP that follows the real ball point (see trap_spots212)"""
        return self.press212(t_rel, 'TRAP', side, spots=trap_spots212(ball, side, extra), **kw)

    def trap_mark(self, t, ball_id, side=1, until=None, settle=0.6):
        """mark the sideline trap on the ball handler (validator: trappers = ball-side front + X3, support behind it)"""
        fr, wf, bd, wd = ('X1', 'X2', 'X4', 'X5') if side > 0 else ('X2', 'X1', 'X5', 'X4')
        self.trap(t, ball_id, fr, 'X3', until=until, settle=settle)
        self.events[-1]['kind'] = 'R_SIDE' if side > 0 else 'L_SIDE'
        self.events[-1]['support'] = {'middle': wf, 'line': bd, 'basket': wd}

    def zone212(self, t_rel, key, over=None, **kw):
        """press over: the five settle into the half-court 2-1-2 zone (zone212_spots(key) + overrides)"""
        sp = zone212_spots(key)
        sp.update(over or {})
        if 'zone212' not in self.marks:
            self.mark('zone212', t_rel)
        return self.press212(t_rel, 'ZONE212:' + key, 1, spots=sp, **kw)

    def to_dict(self):
        d = super().to_dict()
        d['press'] = {'type': '2-1-2 three-quarter', 'side': 'defence'}
        d['zone'] = {'type': '2-1-2 three-quarter court press', 'side': 'defence', 'areas': {
            'X1': 'front right: meets the catch, turns the ball, traps from behind / middle lane when weak',
            'X2': 'front left: meets the catch, turns the ball, traps from behind / middle lane when weak',
            'X3': 'central interceptor: lanes between the lines, traps from the front on the trigger',
            'X4': 'deep right: the basket, up the line when ball side', 'X5': 'deep left: the basket, up the line when ball side'}}
        for p in d['players']:
            if p['id'] in ROLE212:
                p['role'] = ROLE212[p['id']]
        d['learnMeta']['labels'] = {'X1': 'X1', 'X2': 'X2', 'X3': 'X3', 'X4': 'X4', 'X5': 'X5', 'O1': '1', 'O2': '2', 'O3': '3', 'O4': '4', 'O5': '5'}
        d['notes'] = d.get('notes', []) + ['2-1-2 3/4 press: X1 front right, X2 front left, X3 central interceptor, X4 deep right, X5 deep left (coach frame).']
        return d


def setup212(pid, title, side=1, off=None, deff=None, ball='O4'):
    p = Press212Play(pid, title)
    o = off_set212(side)
    o.update(off or {})
    dd = press212_spots('SET', side)
    dd.update(deff or {})
    p.start(o, dd, ball=ball)
    return p
