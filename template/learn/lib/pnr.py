#!/usr/bin/env python3
"""E2A LEARN - PICK AND ROLL DEFENSIVE COVERAGE SYSTEM (reusable, 2026-12-08, pilot E2AL-004).

The SAME offensive action can be played against different coverages: an alignment (where the five attackers and five
defenders start, where the screen is set, which way the ball handler attacks) + a coverage (what X1 / X5 / the low man /
the two weak-side helpers do) + an offensive option (roll, pop, pull-up, short roll, slip, reject, split...). Everything is
built with learn/lib/playkit.py (same motion rules, same validator) and written as engine play JSON.

Roles (man-to-man, numbering kept in every alignment):
    O1 ball handler / X1 his defender          O5 screener / X5 the screener's defender (the "big")
    low man = the weak-side defender nearest the rim (alignment key 'low')   helpers = the other two ('help')
Coach frame (see playkit): sx = metres to the RIGHT of the basket line seen from half court, y = metres from the baseline.

Alignments:
    HIGH  middle pick and roll, screen on X1's right hip, O1 attacks to his right. O2 right corner, O3 left corner,
          O4 left wing. Low man X3 (left corner defender), helpers X4 (left wing) and X2 (strong corner).
    SIDE  side pick and roll from the right wing, screen on X1's top (middle) side. O2 left corner, O3 left wing,
          O4 top-left slot. Low man X2 (left corner defender), helpers X3, X4. Used for ICE.

Coverages (keyword `cov`): 'drop' (depth: 'high' | 'normal' | 'deep'), 'hedge', 'switch', 'blitz', 'ice', plus the
teaching mistakes in learn/episodes/E2AL-004/plays.py. Future lessons (attacking drop, switch hunting, short-roll reads,
weak-side rotations, pick and pop defense) add options here; the spots below are the single source of truth.
"""
import math
from playkit import Play, r3

# ------------------------------------------------------------------------------------------------ alignments (coach)
HIGH = {
    'name': 'high',
    'off': {'O1': (-0.35, 9.55), 'O2': (6.55, 1.35), 'O3': (-6.55, 1.35), 'O4': (-5.05, 7.05), 'O5': (2.35, 5.6)},
    'def': {'X1': (-0.3, 8.6), 'X2': (5.15, 2.35), 'X3': (-4.75, 2.45), 'X4': (-3.75, 6.55), 'X5': (1.75, 4.85)},
    'screen': (0.45, 8.78),          # where O5 sets the screen (on X1's right hip)
    'low': 'X3', 'help': ['X4', 'X2'], 'side': 1,
}
SIDE = {
    'name': 'side',
    'off': {'O1': (5.35, 7.75), 'O2': (-6.55, 1.35), 'O3': (-5.05, 7.05), 'O4': (-1.9, 9.25), 'O5': (2.2, 5.0)},
    'def': {'X1': (4.65, 6.95), 'X2': (-4.6, 2.5), 'X3': (-3.7, 6.35), 'X4': (-1.45, 8.05), 'X5': (1.7, 4.2)},
    'screen': (3.95, 7.55),          # on X1's top (middle) side
    'low': 'X2', 'help': ['X3', 'X4'], 'side': 1,
}
T_SET = 2.05      # screen set (O5 arrives)
T_GO = 2.2        # O1 comes off the screen

ROLES = {'O1': 'Ball handler', 'O2': 'Spacer', 'O3': 'Spacer', 'O4': 'Spacer', 'O5': 'Screener',
         'X1': "Ball handler's defender", 'X5': "Screener's defender (big)"}


class PnRPlay(Play):
    """playkit.Play for man-to-man pick and roll lessons: no zone block, man roles, screen + coverage metadata"""

    def __init__(self, pid, title, align, cov, option):
        super().__init__(pid, title, concept='e2a-learn-pnr')
        self.align, self.cov, self.option = align, cov, option
        self.screens_meta = []

    def move(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
        """lenient start: a reaction that overlaps the previous move starts when that move ends (+0.02 s)"""
        t0 = max(t0, self.m[pid].t + 0.02) if t0 < self.m[pid].t else t0
        return super().move(pid, t0, pts, kind, dur, vmax, tag)

    def screen(self, pid, t0, t1, face):
        self.act(pid, {'type': 'screen', 'from': r3(t0), 'to': r3(t1), 'face': face})
        self.screens_meta.append({'player': pid, 'from': r3(t0), 'to': r3(t1), 'at': [r3(v) for v in self.pos(pid, t0)], 'on': face})
        self.mark('screen', t0)

    def to_dict(self):
        d = super().to_dict()
        d.pop('zone', None)
        low, help_ = self.align['low'], self.align['help']
        for p in d['players']:
            r = ROLES.get(p['id'])
            if p['id'] == low:
                r = 'Low man'
            elif p['id'] in help_:
                r = 'Weak-side helper'
            p['role'] = r or p['role']
        d['source'] = 'E2A Learn original teaching play (learn/lib/pnr.py on playkit.py); man-to-man pick and roll coverage, FIBA half court.'
        d['learnMeta']['pnr'] = {'alignment': self.align['name'], 'coverage': self.cov, 'option': self.option,
                                 'screens': self.screens_meta, 'low': low, 'help': help_}
        d['screens'] = []
        return d


def setup(pid, title, align, cov, option, screener_in=0.25):
    """start positions + the screener walking into the screen (arrives ~T_SET) + O1 live dribble in place"""
    p = PnRPlay(pid, title, align, cov, option)
    p.start(dict(align['off']), dict(align['def']))
    S = align['screen']
    p.move('O5', screener_in, [S], 'jog', dur=T_SET - screener_in, tag='to screen')
    o1 = align['off']['O1']
    p.dribble('O1', 0.0, T_GO - 0.05, [(o1[0] - 0.12, o1[1] + 0.05)], 'walk')
    return p


def hold_all(p, t):
    for k in p.m:
        p.m[k].hold(t)
