#!/usr/bin/env python3
"""E2A LEARN - OFFENCE KIT vs the 1-3-1 THREE-QUARTER COURT PRESS (reusable, 2026-12-10, pilot E2AL-049 "Breaking the
1-3-1 Three-Quarter Court Press"; defensive reference = E2AL-045 "The 1-3-1 Three-Quarter Court Press", kit
learn/lib/press131.py, imported and never copied).

Same pattern as pb122.py (E2AL-026) and pb221.py (E2AL-011): the defenders always run ONE rule set (press131 states with
settled spots, side +1 = ball on the right, side -1 mirrors and swaps X2 <-> X4); a lesson's defensive choice is a named
state or a logged override (learnMeta.press). Offence side = pressbreak.PBPlay (E2AL-006: stance shuffle, sprint cap,
keep_safety, pbMeta for validate_pb.py). validate_press131.py (E2AL-045) runs on every E2AL-049 play.

Numbering = E2AL-045 / zone131 (one 1-3-1 language): X1 FRONT · X2 LEFT wing · X3 MIDDLE · X4 RIGHT wing · X5 SAFETY.
Offence (E2AL-006 numbering kept): O4 inbounder (steps in as the trailer / back support), O1 right receiver, O2 left
receiver (both high and wide), O3 the middle (behind the front defender, in front of the middle line), O5 deep (occupies
the safety).

The 1-3-1 3/4 press seen by the offence:
  three lines   front (X1, pick-up at the far free-throw line), middle line (X2 X3 X4 across the court near half court),
                safety (X5, frontcourt).
  two SEAMS     in the middle line, between each wing and the middle defender (SEAM_R / SEAM_L): the receiving spots
                behind the front defender, in front of the middle line, never straight behind a defender.
  the trap      sideline, before half court (ball |sx| >= 4.8, 14.6-19 m): X1 from behind + the ball-side wing from the
                front; the centre line (FIBA 30), the 8 s (FIBA 28) and the 5 s closely guarded (FIBA 27) help them.
Reusable helpers: setup131pb(...), first_catch131(...), seam(P, t, side), escape windows (WINDOWS), drib(...), face(...).
"""
import math

from playkit import r3, catmull, arclen
from pressbreak import PBPlay, S
from press131 import Press131Play, press131_spots, trap_spots131, ROLE131, LINES131  # noqa: F401  (E2AL-045 rule set)

# offence alignment vs the 1-3-1 3/4 chosen by E2AL-049 (the lesson's own spacing): receivers high and wide (the inbound is
# allowed: catch high, off the sideline, never the corner); O3 behind the front defender, in front of the middle line;
# O5 deep in the frontcourt, on the side away from the first catch, holding the safety
OFF_SET131PB = {'O4': (1.35, 28.75), 'O1': (4.6, 24.8), 'O2': (-4.6, 24.8), 'O3': (-0.4, 19.6), 'O5': (-2.6, 10.2)}
SAFE = (1.2, 25.6)                      # inbounder after stepping in: the trailer / back support
SPOTS131 = {
    'INB': OFF_SET131PB['O4'], 'SAFE_R': SAFE, 'SAFE_L': (-SAFE[0], SAFE[1]),
    'REC_R': OFF_SET131PB['O1'], 'REC_L': OFF_SET131PB['O2'], 'MID': OFF_SET131PB['O3'], 'DEEP': OFF_SET131PB['O5'],
    'CATCH_R': (4.6, 24.4), 'CATCH_L': (-4.6, 24.4),       # first catch: high, wide, off the sideline
    'SEAM_R': (2.7, 19.4), 'SEAM_L': (-2.7, 19.4),         # between a wing and the middle defender, behind X1
    'UPLINE_R': (6.3, 12.6), 'UPLINE_L': (-6.3, 12.6),     # up the sideline, past the trap (frontcourt side)
    'LANE_R': (5.4, 7.4), 'LANE_L': (-5.4, 7.4),           # wide frontcourt lanes
}
ALIGN131 = {
    'balanced': {'O4': 'INB', 'O1': 'REC_R', 'O2': 'REC_L', 'O3': 'MID', 'O5': 'DEEP'},
    # mistake: nobody in the middle, everybody outside the press
    'outside': {'O4': 'INB', 'O1': (5.0, 25.0), 'O2': (-5.2, 24.6), 'O3': (-6.2, 18.6), 'O5': (6.0, 10.4)},
    # mistake: O3 straight behind the middle defender (no passing lane)
    'hidden': {'O4': 'INB', 'O1': 'REC_R', 'O2': 'REC_L', 'O3': (0.3, 15.2), 'O5': 'DEEP'},
}
# escape windows around a trapped ball handler on the right sideline (ball ~ (6.1, 16.6)): short outlet BEHIND (pass back,
# conceded by the press), the MIDDLE (behind X1, in front of X3), UP THE SIDELINE (past the trap, beyond X4)
WINDOWS_R = {'behind': (4.2, 20.4), 'middle': (2.0, 18.6), 'line': (6.4, 12.4)}


def S4(p):
    return SPOTS131[p] if isinstance(p, str) and p in SPOTS131 else S(p)


def mirror(p):
    return (-p[0], p[1])


def windows(side=1):
    return dict(WINDOWS_R) if side > 0 else {k: mirror(v) for k, v in WINDOWS_R.items()}


def seam(P, t, side=1):
    """centre of the ball-side seam of the middle line at t: between the wing and X3, 2.2 m above (behind X1 side) the
    middle line"""
    wing = 'X4' if side > 0 else 'X2'
    a, b = P.pos(wing, t), P.pos('X3', t)
    return (r3((a[0] + b[0]) / 2), r3(max(a[1], b[1]) + 2.2))


def drib(p, pid, t0, t1, pts, kind='run', mark=None):
    """dribble with the library's realistic pace (<= 1.4 m per bounce, ballhandling_audit SHORT)"""
    s0 = max(t0, p.m[pid].t + 0.02)
    L = arclen(catmull([p.m[pid].pos] + [tuple(q) for q in pts]))[-1]
    dur = max(t1 - t0, 1.875 * L / 6.2, (L / 1.25 + 0.6) / 2)
    return p.dribble(pid, r3(s0), r3(s0 + dur), pts, kind, mark=mark)


def face(p, pid, t, dt=0.5, to='rim'):
    p.act(pid, {'type': 'face', 'face': to, 'from': r3(t), 'to': r3(t + dt)})


class PB131Play(PBPlay, Press131Play):
    """PBPlay (E2AL-006 offence kit) whose defenders run the 1-3-1 3/4 press rules (press131, E2AL-045).
    MRO: PBPlay -> Press131Play -> PressPlay: move() keeps the sprint cap, finish() adds the stance shuffle and keep_safety,
    press131 / trap131p / trap_mark / zone131 come from E2AL-045 unchanged."""

    def __init__(self, pid, title, concept='e2a-learn-pressbreak-131'):
        super().__init__(pid, title, concept=concept)
        self.safety = 'X5'
        self.alive_merge = True     # pressbreak.alive: a run of standing keys = one pause
        self.retreat_face = True    # playkit._actions: a defender sprinting back to his basket turns and runs
        self.safety_from = 0.0

    def finish(self, end=None, tail=1.2):
        E = super(PBPlay, self).finish(end, tail)
        if self.safety:
            self.keep_safety(pid=self.safety, t0=self.safety_from)
        self.alive()
        return E

    def to_dict(self):
        d = super().to_dict()
        d['press'] = {'type': '1-3-1 three-quarter', 'side': 'offence', 'safety': self.safety}
        for p in d['players']:
            if p['id'] in ROLE131:
                p['role'] = ROLE131[p['id']]
        d['concept'] = 'e2a-learn-pressbreak-131'
        return d


def setup131pb(pid, title, side=1, off=None, deff=None, ball='O4', align='balanced'):
    """balanced alignment vs the 1-3-1 3/4 SET; side -1 = thrower-in on the left (numbering kept)"""
    p = PB131Play(pid, title)
    o = {k: S4(v) for k, v in ALIGN131[align].items()}
    if side < 0:
        o['O4'] = (-o['O4'][0], o['O4'][1])
    o.update({k: S4(v) for k, v in (off or {}).items()})
    dd = press131_spots('SET', 1)
    dd.update(deff or {})
    deepest = min(o.values(), key=lambda q: q[1])
    if not (deff and 'X5' in deff):          # the safety starts 1.6 m deeper than the deepest attacker (E2AL-045 SET)
        sx, sy = dd['X5']
        dd['X5'] = (sx, r3(min(sy, deepest[1] - 1.6)))
    p.start(o, dd, ball=ball)
    return p


def first_catch131(p, t0=0.15, spot='CATCH_R', rec='O1', side=1, react=None, over=None, step='SAFE_R'):
    """receiver steps to the catch spot (the 3/4 press allows it), throw-in, catch facing the court; the press goes PICKUP"""
    arr = p.move(rec, t0, [S4(spot)], 'jog', tag='to the catch')
    rel = r3(max(0.9, arr - 0.45))
    st = S4(step)
    c = p.inbound('O4', rec, rel, style='chest', step_in=(st if side > 0 else mirror(st)) if step else None)
    p.press131(rel, 'PICKUP', side, react=react, over=over)
    face(p, rec, c + 0.05)
    p.mark('catch', c)
    return rel, c
