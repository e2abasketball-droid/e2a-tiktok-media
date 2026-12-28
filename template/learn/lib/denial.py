#!/usr/bin/env python3
"""E2A LEARN - DENIAL / TOP LOCK KIT (reusable, 2026-12-10, pilot E2AL-048 Defensive Denial and Top Lock).

Off-ball defender spots used by every denial lesson, in the Learn coach frame (sx right of the basket line seen from half
court, y from the baseline, rim (0, 1.575)). They are TARGETS for screenkit.OSPlay.route() / offball.OBPlay.follow(): the
defender's body (reaction lag, speed and acceleration limits, no overlap) decides how he gets there.

  standard / pistol  one step off his man toward the ball, shaded to the rim: sees ball and man, can help
  gap                about 2.3 m off his man toward the ball-rim gap: the pass is allowed, the drive is not
  deny               on the passing line, one arm away (0.95 m) + 0.3 m toward the rim: hand and foot in the lane
  overplay           the MISTAKE: 1.9 m up the passing line (too far up): one backdoor cut beats him
  toplock            above his man, between him and the screen (`toward`), 0.95 m: takes the ROUTE away, not the pass

    import denial as DN
    place(p, 'X2', DN.spot('gap', (5.25, 6.35), (-0.45, 8.85)))
    p.route('X2', 0, 4, [(0, ('man', 'O2', 'deny', 0.12))], avoid=['O2'])      # screenkit stance targets (moving man)

Help on the backdoor (X5, the big, from the weak-side dunker spot): big_help_spot() is a point in the backdoor lane, in
front of the rim, about 1.2 m in front of where the cutter's run ends, so the cutter has nothing and the bounce pass is
in the big's hands. Validate with learn/lib/validate_man.py + scripts/test-play.mts (spacing, legal distances, open /
contested claims) and the ball audits in learn/tools/ (see E2AL-048).
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import RIM, r3  # noqa: E402
from spacing import unit  # noqa: E402

DIST = {'pistol': 1.15, 'standard': 1.15, 'gap': 2.3, 'deny': 0.95, 'overplay': 1.9, 'toplock': 0.95}


def spot(kind, man, ball, toward=None):
    """the off-ball spot of kind for a man at `man` with the ball at `ball` (toplock: `toward` = the screen)"""
    ub, ur = unit(man, ball), unit(man, RIM)
    if kind in ('pistol', 'standard'):
        d = DIST[kind]
        return (r3(man[0] + ub[0] * d + ur[0] * 0.35), r3(man[1] + ub[1] * d + ur[1] * 0.35))
    if kind == 'gap':
        mid = ((ball[0] + RIM[0]) / 2, (ball[1] + RIM[1]) / 2)
        u = unit(man, mid)
        return (r3(man[0] + u[0] * DIST['gap']), r3(man[1] + u[1] * DIST['gap']))
    if kind == 'deny':
        return (r3(man[0] + ub[0] * 0.95 + ur[0] * 0.3), r3(man[1] + ub[1] * 0.95 + ur[1] * 0.3))
    if kind == 'overplay':
        return (r3(man[0] + ub[0] * DIST['overplay']), r3(man[1] + ub[1] * DIST['overplay']))
    if kind == 'toplock':
        u = unit(man, toward or ball)
        return (r3(man[0] + u[0] * 0.95), r3(man[1] + u[1] * 0.95))
    raise ValueError(kind)


def onball_spot(o, d=1.0):
    """the on-ball defender: d m from his man toward the rim"""
    u = unit(o, RIM)
    return (r3(o[0] + u[0] * d), r3(o[1] + u[1] * d))


def big_help_spot(mode='help', side=1):
    """where the big meets a backdoor cut from the right wing (side=-1: from the left wing), in front of the rim"""
    return (r3(side * 1.25), 2.25)


def stance_of(px, man, ball):
    """classify a defender position relative to his man and the ball (for the validator and the edit labels)"""
    d = math.dist(px, man)
    L = math.dist(man, ball)
    ub = unit(man, ball)
    along = (px[0] - man[0]) * ub[0] + (px[1] - man[1]) * ub[1]
    off = abs((px[0] - man[0]) * -ub[1] + (px[1] - man[1]) * ub[0])
    if along > 1.45 and off < 0.9:
        return 'overplay'
    if d <= 1.4 and along > 0.4 and off < 0.75:
        return 'deny'
    if d >= 1.8:
        return 'gap'
    return 'standard' if L > 0 else '?'


from screenkit import OSPlay  # noqa: E402
from offball import _ball_pos  # noqa: E402


class DNPlay(OSPlay):
    """OSPlay + the denial stances as MOVING route targets: ('man', o, 'gap'|'overplay', lag) follow his man with the
    ball where it is (the screenkit stances pistol / deny / toplock / sag / straight keep working unchanged)"""

    def __init__(self, pid, title, align, roles=None):
        super().__init__(pid, title, align, roles)
        self.concept = 'e2a-learn-denial'
        self.denial = []

    def _target(self, spec, t, me, vel_cache):
        if spec[0] == 'man' and spec[2] in ('gap', 'overplay'):
            o, st = spec[1], spec[2]
            lag = spec[3] if len(spec) > 3 else 0.2
            m = self.m[o].at(max(0.0, t - lag))
            return spot(st, m, _ball_pos(self, t))
        return super()._target(spec, t, me, vel_cache)

    def to_dict(self):
        d = super().to_dict()
        d['learnMeta']['denial'] = self.denial
        d['source'] = 'E2A Learn original teaching play (learn/lib/denial.py on screenkit/offball/spacing/mankit/playkit); man-to-man, FIBA half court.'
        return d
