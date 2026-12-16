#!/usr/bin/env python3
"""E2A LEARN - OFFENSIVE SPACING KIT (reusable, 2026-12-08, pilot E2AL-007 European Spacing Principles).

Man-to-man spacing lessons: offensive alignments (five-out, four-out one-in, three-out two-in), a rule-based man-to-man
defence that places every defender from the ball position ("pack line": on the ball, one pass away in the gap, two passes
away in help), and drive / help / closeout / rotation helpers. Built on learn/lib/mankit.py (MPlay -> playkit.Play), so the
motion rules and the validator (learn/lib/validate_man.py) are the same as every other E2A Learn lesson.

Coach frame (see playkit): sx = metres to the RIGHT of the basket line seen from half court, y = metres from the baseline,
rim (0, 1.575). Numbering inside an alignment is free; each defender Xn guards On.

    p = SPlay('e2al7-mid-x5', 'Middle drive, the big steps up', FOUR_ONE)
    p.drive('O1', 0.6, [(1.3, 6.2), (0.6, 3.9)])
    p.help('X5', 1.2, (0.25, 3.3))
    ...
    p.write()

Principles encoded (no universal distances are claimed: every number is a teaching default, adjust per situation):
  * on-ball defender 1 m in front of his man on the rim line
  * off-ball defender on the line from his man toward a point between ball and rim; the further the ball (in metres),
    the deeper the sag (one pass away ~30 % = gap, two passes away ~55-60 % = help at the lane line)
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playkit import RIM, OFF, DEF, r3  # noqa: E402
from mankit import MPlay  # noqa: E402

# ------------------------------------------------------------------------------------------------ alignments (coach)
FIVE_OUT = {'name': 'five-out', 'ball': 'O1',
            'off': {'O1': (0.0, 9.05), 'O2': (4.95, 6.9), 'O3': (-4.95, 6.9), 'O4': (6.7, 1.3), 'O5': (-6.7, 1.3)}}
FOUR_ONE = {'name': 'four-out one-in', 'ball': 'O1',
            'off': {'O1': (2.45, 8.45), 'O2': (-2.45, 8.45), 'O3': (6.7, 1.3), 'O4': (-6.7, 1.3), 'O5': (-2.95, 1.05)}}
THREE_TWO = {'name': 'three-out two-in', 'ball': 'O1',
             'off': {'O1': (0.0, 9.05), 'O2': (4.95, 6.9), 'O3': (-4.95, 6.9), 'O4': (0.35, 5.55), 'O5': (-2.6, 1.9)}}
# ball on the right wing, big on the ball-side dunker spot (baseline-drive lessons)
WING_41 = {'name': 'four-out one-in (ball on the wing)', 'ball': 'O1',
           'off': {'O1': (5.05, 7.05), 'O2': (6.7, 1.3), 'O3': (-2.6, 8.4), 'O4': (-6.7, 1.3), 'O5': (2.95, 1.05)}}

ROLES7 = {'O1': 'Ball handler', 'O2': 'Spacer', 'O3': 'Spacer', 'O4': 'Spacer', 'O5': 'Interior player'}


def unit(a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(vx, vy) or 1.0
    return vx / L, vy / L


def man_spot(man, ball, on_ball=False, sag=None):
    """rule-based man-to-man spot (coach frame) for the defender of `man` with the ball at `ball`"""
    if on_ball:
        u = unit(man, RIM)
        return (r3(man[0] + u[0] * 1.0), r3(man[1] + u[1] * 1.0))
    H = (0.55 * ball[0] + 0.45 * RIM[0], 0.55 * ball[1] + 0.45 * RIM[1])
    d = math.hypot(man[0] - ball[0], man[1] - ball[1])
    f = sag if sag is not None else min(0.62, max(0.25, 0.2 + (d - 3.0) / 12.0 * 0.55))
    if sag is None and math.hypot(man[0] - RIM[0], man[1] - RIM[1]) < 3.6:
        f = min(f, 0.3)          # a post / dunker-spot attacker is guarded closely (high side), not from the help line
    p = (man[0] + (H[0] - man[0]) * f, man[1] + (H[1] - man[1]) * f)
    # never closer than 1.0 m to his man (no body contact off the ball)
    if math.hypot(p[0] - man[0], p[1] - man[1]) < 1.0:
        u = unit(man, H)
        p = (man[0] + u[0] * 1.0, man[1] + u[1] * 1.0)
    return (r3(p[0]), r3(p[1]))


def man_defence(off, ball_pid):
    return {'X' + o[1]: man_spot(p, off[ball_pid], o == ball_pid) for o, p in off.items()}


class SPlay(MPlay):
    """MPlay for spacing lessons: alignment start, rule-based defence reactions, drive / help / closeout helpers"""

    def __init__(self, pid, title, align, roles=None):
        super().__init__(pid, title, concept='e2a-learn-spacing')
        self.align = align
        off = dict(align['off'])
        self.start(off, man_defence(off, align['ball']), ball=align['ball'])
        for k, v in ROLES7.items():
            self.role(k, v)
        for k, v in (roles or {}).items():
            self.role(k, v)
        self.events = []
        self.taught = []

    def teach(self, x, t0, t1, why):
        """(V4 E2AL-007, additive) declare a defender the lesson SHOWS off his man (a help the offence punishes):
        learnMeta.taught, read by validate_man 'defence active'. Written only when used (other plays unchanged)."""
        self.taught.append({'x': x, 't0': r3(t0), 't1': r3(t1), 'why': why})

    def lmove(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
        """lenient start: a reaction that overlaps the previous move starts when that move ends (+0.02 s)"""
        t0 = max(t0, self.m[pid].t + 0.02)
        return self.move(pid, t0, pts, kind, dur, vmax, tag)

    def ev(self, kind, t, **kw):
        self.events.append({'kind': kind, 't': r3(t), **kw})
        self.mark(kind if kind not in self.marks else kind + str(len(self.events)), t)

    def settle(self, t, ball_at, only=None, sag=None, skip=(), react=0.14, onball=None):
        """every defender (or `only`) slides to his rule spot for the ball at `ball_at` (a pid: its position at the end of
        his current move; or a point). Off-ball attackers are taken where they will be at the end of their moves."""
        bp = self.m[ball_at].pos if isinstance(ball_at, str) else ball_at
        ends = {}
        for x in DEF:
            if (only and x not in only) or x in skip:
                continue
            o = 'O' + x[1]
            mp = self.m[o].pos
            tgt = man_spot(mp, bp, on_ball=(onball == o) or (isinstance(ball_at, str) and ball_at == o), sag=(sag or {}).get(x))
            cur = self.m[x].pos
            L = math.hypot(tgt[0] - cur[0], tgt[1] - cur[1])
            if L < 0.15:
                continue
            k = 'adjust' if L < 0.9 else ('shuffle' if L < 2.4 else 'run')
            if onball == o and L >= 2.2:
                k = 'closeout'
            ends[x] = self.lmove(x, t + react, [tgt], k, tag='settle')
        return ends

    def drive(self, pid, t0, pts, t1=None, kind='run', mark='drive'):
        """live-dribble drive; duration from the motion law unless t1 is given"""
        end = self.dribble(pid, t0, t1 or t0 + 0.6, pts, kind, mark=mark)
        return end

    def help(self, x, t0, at, kind='run', tag='help'):
        self.ev('help', t0, who=x)
        return self.lmove(x, t0, [at], kind, tag=tag)

    def closeout(self, x, t0, at, short=False, tag='closeout'):
        """closeout toward `at` (a point 0.9-1.2 m in front of the shooter for a good one; `short` = arrives late/short)"""
        return self.lmove(x, t0, [at], 'closeout', tag=tag)

    def to_dict(self):
        d = super().to_dict()
        d['learnMeta']['spacing'] = {'alignment': self.align['name'], 'events': self.events}
        if self.taught:
            d['learnMeta']['taught'] = self.taught
        d['source'] = 'E2A Learn original teaching play (learn/lib/spacing.py on mankit/playkit); man-to-man, FIBA half court.'
        d['notes'] = ['Generated by learn/lib/spacing.py (man-to-man spacing).'] + d.get('notes', [])[1:]
        return d


def front(p, d=1.0):
    """point d metres from attacker p toward the rim (where a closeout ends)"""
    u = unit(p, RIM)
    return (r3(p[0] + u[0] * d), r3(p[1] + u[1] * d))
