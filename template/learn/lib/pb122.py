#!/usr/bin/env python3
"""E2A LEARN - OFFENCE KIT vs the 1-2-2 FULL-COURT PRESS (reusable, 2026-12-09, pilot E2AL-026 "Breaking a 1-2-2
Full-Court Press"; defensive reference = E2AL-025 "The 1-2-2 Full-Court Press", kit learn/lib/press122.py).

Same pattern as pb221.py (E2AL-011): the defenders always run ONE 1-2-2 rule set (named states with settled spots,
side +1 = ball on the right, side -1 mirrors); a lesson's defensive choice is a named state or a logged override.
Offence side = pressbreak.PBPlay (E2AL-006: stance shuffle, sprint cap, keep_safety, pbMeta for validate_pb.py).

Numbering = E2AL-025 / zone32.py (so the retreat into the half-court 1-2-2 / 3-2 zone is 1:1):
  X1 point (first line) · X2 LEFT wing · X3 RIGHT wing (second line) · X4 LEFT deep · X5 RIGHT deep (back line).
  Back line staggered: the deep defender on the side of the deepest attacker is the SAFETY (deeper than him), the other
  sits near half court and steps up the sideline when the ball comes to his side.
Rules = E2AL-025 learn/lib/press122.py (imported, never copied; see its docstring): SET / CATCH / TRAP (backcourt sideline,
y ~ 17-19.5, ball-side wing in front + X1 behind) / BACK / REVERSE (= CATCH mirrored, back line slides diagonally) /
MIDDLE (the nearest back steps up IN FRONT of the ball, the wings pinch from behind, X1 sprints back into the vacated back
spot, the safety stays home) / FORWARD / LONG / ZONE (half-court 3-2 via zone32_spots).
E2AL-026 adds ONE named variant for Chapter 10 ("if they stay deep"): MIDDLE_STAY (the back line holds, staggered).
validate_press122.py (E2AL-025) runs on every E2AL-026 play.

Spots below are SETTLED positions; plays may override any spot (overrides are logged in learnMeta.press).
"""
import math

from playkit import r3, REACT
from pressbreak import PBPlay, S
from zone32 import zone32_spots

from press122 import PRESS122_R as _R025, SWAP122, LINES122, ROLE122 as ROLES122, trap_spots122  # E2AL-025 rule set

# offence alignment vs the 1-2-2 chosen by E2AL-026 (the lesson's own spacing: O3 in the middle BEHIND THE POINT, between
# the first and the second line; O5 deep stretching the back line). E2AL-025's OFF_SET122 is its defensive-lesson picture.
OFF_SET122 = {'O4': (1.35, 28.75), 'O1': (4.6, 23.4), 'O2': (-4.6, 23.4), 'O3': (0.0, 22.6), 'O5': (-2.2, 12.2)}
SAFE = (2.2, 25.4)

# the E2AL-025 states + one named variant used by E2AL-026 Chapter 10 ("if they stay deep"): MIDDLE_STAY = ball caught in
# the middle, the back line does NOT step up (both stay deep, staggered), the wings and the point pinch from behind.
PRESS122_R = dict(_R025)
PRESS122_R['MIDDLE_STAY'] = {'X1': (1.4, 22.4), 'X3': (2.4, 19.4), 'X2': (-1.4, 19.6), 'X5': (2.2, 14.4), 'X4': (-1.0, 8.8)}

SPOTS122 = {
    'INB': OFF_SET122['O4'], 'SAFE_R': SAFE, 'SAFE_L': (-SAFE[0], SAFE[1]),
    'REC_R': OFF_SET122['O1'], 'REC_L': OFF_SET122['O2'], 'MID': OFF_SET122['O3'], 'DEEP': OFF_SET122['O5'],
    'CATCH_R': (4.9, 23.0), 'CATCH_L': (-4.9, 23.0),       # first catch: wide, high, off the sideline, never the corner
    'GAP1': (0.4, 23.0),                                   # middle behind the point (first gap)
    'GAP2': (0.4, 17.6),                                   # middle between the wings and the back line (second gap)
    'UPLINE_R': (6.2, 14.6), 'UPLINE_L': (-6.2, 14.6),     # sideline at half court
    'LANE_R': (5.4, 7.4), 'LANE_L': (-5.4, 7.4),           # wide frontcourt lanes
}
ALIGN122 = {
    'balanced': {'O4': 'INB', 'O1': 'REC_R', 'O2': 'REC_L', 'O3': 'MID', 'O5': 'DEEP'},
    # mistake: poor spacing, two players in one space on the ball side
    'crowd': {'O4': 'INB', 'O1': 'REC_R', 'O2': (2.8, 22.4), 'O3': (2.2, 21.0), 'O5': (-1.6, 10.2)},
    # mistake: nobody in the middle, everybody outside the press
    'outside': {'O4': 'INB', 'O1': (5.4, 24.2), 'O2': (-5.4, 24.2), 'O3': (-6.4, 16.0), 'O5': (6.3, 9.6)},
}


def press122_spots(state, side=1):
    src = PRESS122_R[state]
    if side > 0:
        return dict(src)
    return {SWAP122[x]: (-p[0], p[1]) for x, p in src.items()}


def off_set122(side=1):
    return dict(OFF_SET122) if side > 0 else {k: (-p[0], p[1]) for k, p in OFF_SET122.items()}


def S3(p):
    return SPOTS122[p] if isinstance(p, str) and p in SPOTS122 else S(p)


def zone122(key):
    """press over: half-court 1-2-2 / 3-2 zone spots (zone32 numbering = 1-2-2 numbering)"""
    return zone32_spots(key)


def line_y(P, t, which='second'):
    ids = LINES122['first' if which == 'front' else which]
    return sum(P.pos(x, t)[1] for x in ids) / len(ids)


def gap_point(P, t, which=1, side=0):
    """centre of a gap of the press at t. which 1 = between the point and the wings (behind X1), 2 = between the wings
    and the back line. side 0 = middle, +1 / -1 = ball side lane."""
    if which == 1:
        y = (P.pos('X1', t)[1] + line_y(P, t, 'second')) / 2
    else:
        y = (line_y(P, t, 'second') + max(P.pos('X4', t)[1], P.pos('X5', t)[1])) / 2
    x = 0.4 if side == 0 else 3.6 * side
    return (r3(x), r3(y))


class PB122Play(PBPlay):
    """PBPlay (E2AL-006 offence kit) whose defenders run the 1-2-2 rules"""

    def __init__(self, pid, title, concept='e2a-learn-pressbreak-122'):
        super().__init__(pid, title, concept=concept)
        self.safety = 'X4'          # the deeper back defender (set by setup122pb from the deepest attacker's side)
        self.alive_merge = True     # pressbreak.alive: a run of standing keys = one pause (keep_safety keys)
        self.retreat_face = True    # playkit._actions: a defender sprinting back to his basket turns and runs
        self.safety_from = 0.0      # keep_safety applies from this time (a back defender who takes over on a reversal)

    def press(self, t_rel, state, side=1, over=None, only=None, kinds=None, react=None, onball=None, vmax=None, spots=None):
        if state == 'REVERSE':
            state = 'CATCH'          # side = the new ball side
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
            vm = (vmax or {}).get(x) or (5.7 if k == 'sprint' else None)
            ends[x] = self.m[x].go(st, [tgt], k, tag='122:' + state, vmax=vm)
        self.press_events.append({'t': r3(t_rel), 'state': state, 'side': side, 'over': {k: list(v) for k, v in (over or {}).items()},
                                  'ends': {k: r3(v) for k, v in ends.items()}})
        return ends

    press122 = press

    def trap122(self, t_rel, ball, side=1, extra=None, **kw):
        return self.press(t_rel, 'TRAP', side, spots=trap_spots122(ball, side, extra), **kw)

    def zone(self, t_rel, key, over=None, **kw):
        sp = zone122(key)
        sp.update(over or {})
        if 'zone32' not in self.marks:
            self.mark('zone32', t_rel)          # E2AL-025 validator: press over from here
        return self.press(t_rel, 'ZONE:' + key, 1, spots=sp, **kw)

    def finish(self, end=None, tail=1.2):
        E = super(PBPlay, self).finish(end, tail)
        if self.safety:
            self.keep_safety(pid=self.safety, t0=self.safety_from)
        self.alive()               # after keep_safety: the stance shuffle stays visible (validator 'defence active')
        return E

    def to_dict(self):
        d = super().to_dict()
        d['press'] = {'type': '1-2-2', 'side': 'offence', 'safety': self.safety}
        for p in d['players']:
            if p['id'] in ROLES122:
                p['role'] = ROLES122[p['id']]
        d['concept'] = 'e2a-learn-pressbreak-122'
        return d


def setup122pb(pid, title, side=1, off=None, deff=None, ball='O4', align='balanced'):
    """balanced 1-2-2 break alignment vs the SET; side -1 = thrower-in on the left (numbering kept)"""
    p = PB122Play(pid, title)
    o = {k: S3(v) for k, v in ALIGN122[align].items()}
    if side < 0:
        o['O4'] = (-o['O4'][0], o['O4'][1])
    o.update({k: S3(v) for k, v in (off or {}).items()})
    dd = press122_spots('SET', side)
    dd.update(deff or {})
    # safety = the deep defender on the side of the deepest attacker
    deepest = min(o.values(), key=lambda q: q[1])
    p.safety = 'X4' if deepest[0] < 0 else 'X5'
    if not (deff and p.safety in deff):     # the safety starts 1.6 m deeper than the deepest attacker (E2AL-025 SET rule)
        sx, sy = dd[p.safety]
        dd[p.safety] = (sx, r3(min(sy, deepest[1] - 1.6)))
    p.start(o, dd, ball=ball)
    return p
