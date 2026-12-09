#!/usr/bin/env python3
"""E2A LEARN - 2-2-1 FULL-COURT ZONE PRESS SYSTEM (reusable, 2026-12-08, E2AL-010 "The 2-2-1 Full-Court Press";
E2AL-011 "Breaking a 2-2-1 Full-Court Press" reuses it from the offence side). Additive: press.py (1-2-1-1) is unchanged.

ONE rule set for every play of both lessons. Frame = fullcourt.py coach frame: the offence inbounds from behind y = 28
and attacks the basket at y = 0 (rim y = 1.575), centre line y = 14, sx > 0 = the viewer's right looking down the court
the way the offence attacks. side = +1 when the ball is on the right (sx > 0); side -1 mirrors and swaps X1<->X2, X3<->X4.

  roles   X1 (D1) front line right · X2 (D2) front line left · X3 (D3) second line right · X4 (D4) second line left ·
          X5 (D5) safety
  SET     after a made basket. Front line near the backcourt free-throw line, INSIDE the receivers (the catch is
          allowed, the middle is not), 5.2 m apart. Second line ~2 m into the backcourt, inside the lanes. Safety deep,
          deeper than the deepest attacker.
  CATCH   first catch on one side: the ball-side front-liner contains on the inside shoulder (arm's length, hips to the
          sideline), the weak front-liner drops into the middle lane, the ball-side second-liner steps up the line, the weak
          second-liner slides to the middle, the safety shades ball side.
  TRAP    sideline trap near half court: the ball-side second-liner steps up and cuts off the sideline IN FRONT, the
          ball-side front-liner closes from BEHIND / the middle side (knees close, ~1 m, no contact). Behind the trap: weak
          front-liner = middle lane, weak second-liner = frontcourt middle (diagonal pass + weak side), safety = ball side,
          still the deepest (pass up the line + the basket). The pass back is conceded.
  BACK    safety pass back to the inbounder (stepped in): the nearest front-liner contains (no trap), the other front-liner
          back to its spot, the second line resets to SET.
  REVERSE ball reversed to the other side = CATCH mirrored (side -1): X2 takes the ball, X1 drops to the middle, X4 steps
          up the line, X3 slides inside.
  MIDDLE  pass into the gap between the lines: the nearest second-liner stops the ball (in front, no lunge), the other
          drops middle-deep, the front line sprints back BELOW the ball, the safety holds the basket.
          Variants: MIDDLE_STAY (second line holds deep, front line pinches from behind), MIDDLE_COLLAPSE (stopper + weak
          second-liner + weak front-liner squeeze the middle).
  FORWARD pass up the sideline past the trap (frontcourt): the safety stops the ball in front, the trapper sprints back,
          the weak second-liner takes the basket, contain. FORWARD_TRAP = second trap (chasing second-liner from behind +
          safety in front) ONLY when the weak second-liner already has the basket.
  LONG    long pass over the press: the safety stays between ball and basket and delays (no fly-by), everybody sprints back.
  BROKEN  ball past the second line and moving forward: press over -> 2-3 zone (front line = the top two; X3, X4 and X5 =
          the back three), basket first, ball second, most dangerous player third. zone23(key) gives the settled spots.

Spots are SETTLED positions; plays may override any spot (overrides are logged in learnMeta.press).
"""
import math
from playkit import r3, REACT, zone_spots
from press import PressPlay
from fullcourt import hold_all  # noqa: F401  (re-exported for the episode scripts)

# offence alignment vs the 2-2-1 (shared with E2AL-011): O4 inbounds from the right of the basket, steps in to SAFE
OFF_SET221 = {'O4': (1.35, 28.75), 'O1': (3.6, 22.6), 'O2': (-3.6, 22.6), 'O3': (0.3, 17.8), 'O5': (-1.6, 9.5)}
SAFE = (2.2, 25.4)

PRESS221_R = {
    'SET':      {'X1': (2.6, 21.8), 'X2': (-2.6, 21.8), 'X3': (3.2, 16.5), 'X4': (-3.2, 16.5), 'X5': (-0.4, 7.8)},
    'CATCH':    {'X1': (2.85, 21.75), 'X2': (0.4, 21.0), 'X3': (4.6, 17.6), 'X4': (-1.2, 16.4), 'X5': (0.6, 8.0)},
    'TRAP':     {'X1': (5.1, 17.85), 'X2': (2.0, 17.5), 'X3': (5.6, 16.3), 'X4': (-0.6, 12.0), 'X5': (2.6, 9.0)},
    'BACK':     {'X1': (1.9, 24.1), 'X2': (-2.4, 22.2), 'X3': (3.2, 16.5), 'X4': (-3.2, 16.5), 'X5': (-0.4, 7.8)},
    'MIDDLE':   {'X1': (2.6, 15.4), 'X2': (-2.4, 15.8), 'X3': (0.9, 16.9), 'X4': (-1.0, 12.5), 'X5': (0.0, 7.0)},
    'MIDDLE_STAY':     {'X1': (1.6, 19.2), 'X2': (-1.2, 19.4), 'X3': (2.0, 15.2), 'X4': (-2.0, 15.2), 'X5': (0.0, 7.6)},
    'MIDDLE_COLLAPSE': {'X1': (2.4, 16.0), 'X2': (-0.6, 19.0), 'X3': (0.9, 16.9), 'X4': (-1.0, 17.3), 'X5': (0.0, 7.4)},
    'FORWARD':  {'X1': (1.6, 12.6), 'X2': (-3.0, 10.0), 'X3': (2.8, 7.4), 'X4': (-0.4, 4.6), 'X5': (5.0, 11.4)},
    'FORWARD_TRAP': {'X1': (2.0, 13.2), 'X2': (-2.6, 10.5), 'X3': (5.2, 13.25), 'X4': (-0.2, 4.5), 'X5': (5.1, 11.7)},
    'LONG':     {'X1': (1.0, 11.5), 'X2': (-2.0, 12.5), 'X3': (2.6, 8.5), 'X4': (-2.4, 7.5), 'X5': (-0.4, 4.4)},
}
SWAP221 = {'X1': 'X2', 'X2': 'X1', 'X3': 'X4', 'X4': 'X3', 'X5': 'X5'}
# 2-2-1 role -> playkit 2-3 zone role (playkit: X1 top left, X2 top right, X3 low left, X4 low right, X5 middle)
TO_ZONE = {'X1': 'X2', 'X2': 'X1', 'X3': 'X4', 'X4': 'X3', 'X5': 'X5'}

# the five questions per state (ball side +1; side -1 swaps): who has the ball, the middle, the next pass, the basket,
# who recovers. 'deep' = the long pass.
JOBS221 = {
    'SET':      {'ball': '-', 'middle': 'X1+X2', 'next': 'X3/X4', 'deep': 'X5', 'basket': 'X5', 'recover': []},
    'CATCH':    {'ball': 'X1', 'middle': 'X2', 'next': 'X3', 'deep': 'X5', 'basket': 'X5', 'recover': []},
    'TRAP':     {'ball': 'X1+X3 (trap)', 'middle': 'X2', 'next': 'X4 (diagonal) / X5 (up the line)', 'deep': 'X5', 'basket': 'X5', 'recover': []},
    'BACK':     {'ball': 'X1 (contain)', 'middle': 'X2', 'next': 'X3/X4', 'deep': 'X5', 'basket': 'X5', 'recover': ['X3']},
    'MIDDLE':   {'ball': 'X3', 'middle': 'X3', 'next': 'X4', 'deep': 'X5', 'basket': 'X5', 'recover': ['X1', 'X2']},
    'FORWARD':  {'ball': 'X5 (contain)', 'middle': 'X1', 'next': 'X2', 'deep': 'X4', 'basket': 'X4', 'recover': ['X3']},
    'FORWARD_TRAP': {'ball': 'X5+X3 (trap)', 'middle': 'X1', 'next': 'X2', 'deep': 'X4', 'basket': 'X4', 'recover': []},
    'LONG':     {'ball': 'X5', 'middle': 'X1', 'next': 'X3', 'deep': 'X5', 'basket': 'X5', 'recover': ['X1', 'X2', 'X3', 'X4']},
}
JOBS221['MIDDLE_STAY'] = dict(JOBS221['MIDDLE'], ball='X1+X2 (from behind)', middle='X3+X4 (hold deep)')
JOBS221['MIDDLE_COLLAPSE'] = dict(JOBS221['MIDDLE'], ball='X3+X4+X2 (squeeze)', recover=['X1'])
LINES = {'front': ['X1', 'X2'], 'second': ['X3', 'X4'], 'safety': ['X5']}


def press221_spots(state, side=1):
    """settled spots of the five defenders (coach frame) for a 2-2-1 state; side -1 mirrors and swaps X1/X2, X3/X4"""
    src = PRESS221_R[state]
    if side > 0:
        return dict(src)
    return {SWAP221[x]: (-p[0], p[1]) for x, p in src.items()}


def jobs221(state, side=1):
    j = dict(JOBS221[state])
    if side < 0:
        def sw(s):
            if isinstance(s, list):
                return [sw(v) for v in s]
            for a, b in (('X1', '#1'), ('X2', 'X1'), ('#1', 'X2'), ('X3', '#3'), ('X4', 'X3'), ('#3', 'X4')):
                s = s.replace(a, b)
            return s
        j = {k: sw(v) for k, v in j.items()}
    return j


def zone23(key):
    """2-3 zone settled spots in 2-2-1 numbering (front line = top two, X3/X4 low, X5 middle); key = playkit zone key"""
    z = zone_spots(key)
    inv = {v: k for k, v in TO_ZONE.items()}
    return {inv[k]: p for k, p in z.items()}


def off_set221(side=1):
    return dict(OFF_SET221) if side > 0 else {k: (-p[0], p[1]) for k, p in OFF_SET221.items()}


def trap_spots(ball, side=1, extra=None):
    """TRAP spots that follow the real ball point (sideline trap): second-liner in front (towards y = 0, sideline side),
    front-liner behind / middle side, both ~1.15 m from the ball and <= 1.7 m apart; weak front = middle lane level with
    the ball, weak second = frontcourt middle, safety ball side and deepest."""
    bx, by = ball
    s = 1 if side > 0 else -1
    cl = lambda x: max(-7.05, min(7.05, x))
    fr, sc, wf, ws = ('X1', 'X3', 'X2', 'X4') if s > 0 else ('X2', 'X4', 'X1', 'X3')
    sp = {
        sc: (r3(cl(bx - 0.5 * s)), r3(by - 1.1)),
        fr: (r3(cl(bx - 1.0 * s)), r3(by + 0.45)),
        wf: (r3(2.0 * s), r3(by + 0.1)),
        ws: (r3(-0.6 * s), r3(min(12.6, by - 5.4))),
        'X5': (r3(2.6 * s), r3(min(9.4, by - 8.4))),
    }
    sp.update(extra or {})
    return sp


class Press221Play(PressPlay):
    """FCPlay + the 2-2-1 reactions (press221). The inherited press() is the 1-2-1-1 rule set: do not use it here."""

    def __init__(self, pid, title, concept='e2a-learn-press221'):
        super().__init__(pid, title, concept=concept)

    def move(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
        """sprints capped at 5.75 m/s peak (keeps acceleration <= 12 m/s2 over 0.2 s, as press.py)"""
        if kind == 'sprint' and vmax is None:
            vmax = 5.75
        return super().move(pid, t0, pts, kind, dur, vmax, tag)

    def press221(self, t_rel, state, side=1, over=None, only=None, kinds=None, react=None, vmax=None, spots=None):
        """the defenders react at t_rel (a pass release or a dribble) and settle on press221_spots(state, side)
        (+ overrides; or explicit `spots`). Long moves are sprints, short ones shuffle / adjust."""
        sp = dict(spots) if spots else press221_spots(state, side)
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
            ends[x] = self.m[x].go(st, [tgt], k, tag='221:' + state, vmax=vm)
        self.press_events.append({'t': r3(t_rel), 'state': state, 'side': side, 'over': {k: list(v) for k, v in (over or {}).items()},
                                  'ends': {k: r3(v) for k, v in ends.items()}})
        return ends

    def trap221(self, t_rel, ball, side=1, extra=None, **kw):
        """TRAP that follows the real ball point (see trap_spots)"""
        return self.press221(t_rel, 'TRAP', side, spots=trap_spots(ball, side, extra), **kw)

    def zone23(self, t_rel, key, over=None, **kw):
        """press broken / over: the five settle into the 2-3 half-court zone (zone23(key) + overrides)"""
        sp = zone23(key)
        sp.update(over or {})
        self.mark('zone23', t_rel) if 'zone23' not in self.marks else None
        return self.press221(t_rel, 'ZONE23:' + key, 1, spots=sp, **kw)

    def to_dict(self):
        d = super().to_dict()
        d['press'] = {'type': '2-2-1', 'side': 'defence'}
        d['zone'] = {'type': '2-2-1 full-court zone press', 'side': 'defence', 'areas': {
            'X1': 'front line right: first pass, contain, middle', 'X2': 'front line left: first pass, contain, middle',
            'X3': 'second line right: lanes, sideline trap', 'X4': 'second line left: lanes, sideline trap',
            'X5': 'safety: long pass and the basket'}}
        return d


def setup221(pid, title, side=1, off=None, deff=None, ball='O4'):
    p = Press221Play(pid, title)
    o = off_set221(side)
    o.update(off or {})
    dd = press221_spots('SET', side)
    dd.update(deff or {})
    p.start(o, dd, ball=ball)
    return p
