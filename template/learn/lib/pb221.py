#!/usr/bin/env python3
"""E2A LEARN - OFFENCE KIT vs the 2-2-1 FULL-COURT PRESS (reusable, 2026-12-08, pilot E2AL-011).

Offensive counterpart of the 2-2-1 rule set (learn/lib/press221.py, the defensive reference of E2AL-010) on the shared
full-court frame (learn/lib/fullcourt.py) and the press-break offence kit of E2AL-006 (learn/lib/pressbreak.py: PBPlay =
stance shuffle for settled defenders, sprint cap, pbMeta for validate_pb.py). The defenders always run the 2-2-1 rules;
a lesson's defensive choice ("the second-liner steps up", "the second line stays deep", "the defence collapses") is a
named state of the same rule set (MIDDLE / MIDDLE_STAY / MIDDLE_COLLAPSE) or a logged timing / target override.

Frame: offence inbounds from behind y = 28, attacks y = 0, half line y = 14, sx > 0 = right. Engine x = -sx.
Offence roles: O4 inbounder -> backward support (SAFE), O1 right receiver, O2 left receiver, O3 between the lines,
O5 deep (stretches the safety).

Reusable pieces (2-2-1 and any two-line press: 2-2-1, 2-1-2, 3/4-court 2-2-1, 1-2-2 half-court trap):
    ALIGN221['balanced'|'behind'|'outside'|'crowd']   start spots (behind / outside / crowd = teaching mistakes)
    gap_point(P, t, side)       centre of the space between the front line and the second line on one side / middle
    line_y(P, t, which)         current mean depth of the front / second line (overlays: defensive line indicators)
    flash_gap(P, pid, t, side)  flash into the gap between the lines (arrival time)
    PB221Play                   PBPlay with the 2-2-1 press() (same signature as press.PressPlay.press)
    setup221pb(pid, title, side, off, deff)
"""
import math

from playkit import r3
from pressbreak import PBPlay, S
from press221 import press221_spots, trap_spots, Press221Play, OFF_SET221 as OFF_221, SAFE   # E2AL-010 rule set

SPOTS221 = {
    'INB': OFF_221['O4'], 'SAFE_R': SAFE, 'SAFE_L': (-SAFE[0], SAFE[1]),
    'REC_R': OFF_221['O1'], 'REC_L': OFF_221['O2'], 'MID': OFF_221['O3'], 'DEEP': OFF_221['O5'],
    'CATCH_R': (4.7, 22.0), 'CATCH_L': (-4.7, 22.0),          # first catch: wide, high, off the sideline
    'GAP_M': (0.4, 18.6),                                     # middle gap between the lines
    'GAP_R': (3.6, 18.8), 'GAP_L': (-3.6, 18.8),              # side gaps (between a front and a second-line defender)
    'UPLINE_R': (6.3, 13.4), 'UPLINE_L': (-6.3, 13.4),        # sideline, behind the second line
    'LANE_R': (5.4, 7.2), 'LANE_L': (-5.4, 7.2),              # wide frontcourt lanes
}
ALIGN221 = {
    'balanced': {'O4': 'INB', 'O1': 'REC_R', 'O2': 'REC_L', 'O3': 'MID', 'O5': 'DEEP'},
    # mistake: three players lined up directly behind second-line / front-line defenders, no angles
    'behind': {'O4': 'INB', 'O1': 'REC_R', 'O2': (-3.2, 15.2), 'O3': (0.0, 15.4), 'O5': (3.2, 15.2)},
    # mistake: everybody outside the press (wide on the sidelines / far away), nobody inside it
    'outside': {'O4': 'INB', 'O1': (5.6, 24.6), 'O2': (-5.6, 24.6), 'O3': (-6.6, 13.0), 'O5': (6.6, 8.0)},
    # mistake: two players in one space
    'crowd': {'O4': 'INB', 'O1': 'REC_R', 'O2': (2.6, 20.6), 'O3': (1.6, 19.4), 'O5': 'DEEP'},
}


def S2(p):
    return SPOTS221[p] if isinstance(p, str) and p in SPOTS221 else S(p)


def start221(name, side=1):
    o = {k: S2(v) for k, v in ALIGN221[name].items()}
    if side < 0:
        o['O4'] = (-o['O4'][0], o['O4'][1])
    return o


# ------------------------------------------------------------------------------------------------ geometry helpers
def line_y(P, t, which='front'):
    ids = {'front': ('X1', 'X2'), 'second': ('X3', 'X4')}[which]
    return sum(P.pos(x, t)[1] for x in ids) / 2.0


def gap_point(P, t, side=0):
    """centre of the space between the two defensive lines; side 0 = middle, +1 / -1 = between the ball-side defenders"""
    if side == 0:
        f = [P.pos(x, t) for x in ('X1', 'X2')]
        s = [P.pos(x, t) for x in ('X3', 'X4')]
        return (r3(sum(p[0] for p in f + s) / 4), r3((sum(p[1] for p in f) / 2 + sum(p[1] for p in s) / 2) / 2))
    a, b = (('X1', 'X3') if side > 0 else ('X2', 'X4'))
    pa, pb = P.pos(a, t), P.pos(b, t)
    return (r3((pa[0] + pb[0]) / 2 - 0.6 * side), r3((pa[1] + pb[1]) / 2))


def flash_gap(P, pid, t, side=0, spot=None, kind='cut'):
    tgt = spot or gap_point(P, t, side)
    return P.move(pid, t, [tgt], kind, tag='flash gap')


# ------------------------------------------------------------------------------------------------ play class
class PB221Play(PBPlay, Press221Play):   # V7: + Press221Play (shared 2-2-1 V9: D5 follows the 5, rotations around attackers)
    """PBPlay (E2AL-006 offence kit) whose defenders run the 2-2-1 rules (press221)"""

    def press(self, t_rel, state, side=1, over=None, only=None, kinds=None, react=None, onball=None, vmax=None, spots=None):
        """E2AL-010 2-2-1 reaction (Press221Play.press221); REVERSE = CATCH mirrored, TRAP follows the real ball point
        when `ball` is given via trap()"""
        if state == 'REVERSE':
            state = 'CATCH'                     # side = the new ball side
        if spots is not None or state not in ('SET', 'CATCH', 'TRAP', 'BACK', 'MIDDLE'):
            self.auto_d5 = False                # V7: back in the half-court zone, X5 plays his zone spot (no D5 shadowing)
        sp = dict(spots) if spots else press221_spots(state, side)
        sp.update(over or {})
        vm = {}
        for x, tgt in sp.items():             # PBPlay sprint cap (validator braking limit)
            cur = self.m[x].pos
            if (kinds or {}).get(x) == 'sprint' or (not (kinds or {}).get(x) and math.hypot(tgt[0] - cur[0], tgt[1] - cur[1]) > 6):
                vm[x] = 5.7
        vm.update(vmax or {})
        return Press221Play.press221(self, t_rel, state, side, over=over, only=only, kinds=kinds, react=react, vmax=vm, spots=spots)

    press221 = press

    def trap221(self, t_rel, ball, side=1, extra=None, **kw):
        """E2AL-010 TRAP that follows the real ball point (press221.trap_spots)"""
        return self.press(t_rel, 'TRAP', side, spots=trap_spots(ball, side, extra), **kw)

    def to_dict(self):
        d = super().to_dict()
        d['press'] = {'type': '2-2-1', 'side': 'offence'}
        roles = {'X1': 'front line right', 'X2': 'front line left', 'X3': 'second line right', 'X4': 'second line left', 'X5': 'safety'}
        for p in d['players']:
            if p['id'] in roles:
                p['role'] = roles[p['id']]
        d['concept'] = 'e2a-learn-pressbreak-221'
        return d


def setup221pb(pid, title, side=1, off=None, deff=None, ball='O4', align='balanced'):
    p = PB221Play(pid, title)
    o = start221(align, side)
    o.update({k: S2(v) for k, v in (off or {}).items()})
    dd = press221_spots('SET', side)
    dd.update(deff or {})
    p.start(o, dd, ball=ball)
    return p
