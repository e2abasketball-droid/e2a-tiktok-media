#!/usr/bin/env python3
"""E2A Learn new lessons (V005, 21 Dec 2026): shared play helpers for E2AL-N01.. (give and go, drive and kick, ...).

Copied from template/learn/episodes/E2AL-015/plays.py (branch claude/project-thread-co3t5b, commit 9980509a, E2AL-015 V3,
owner-reviewed off-ball rules of 20 Dec) so the new lessons use exactly the same reactive-defender kit
(learn/lib/offball.py on spacing / mankit / playkit) and the same validators. Only the registry (ALL / INDEX file) is
parameterised per episode.

Coach frame: sx metres to the right of the basket line seen from half court, y metres from the baseline, rim (0, 1.575).
FIVE_OUT: O1 top (ball), O2 right wing, O3 left wing, O4 right corner, O5 left corner. Xn guards On.
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, R4  # noqa: E402,F401
from spacing import FIVE_OUT, FOUR_ONE, man_spot, front  # noqa: E402,F401
from offball import OBPlay, stance_spot  # noqa: E402

TOP, RW, LW, RC, LC = (0.0, 9.05), (4.95, 6.9), (-4.95, 6.9), (6.7, 1.3), (-6.7, 1.3)
ROLES = {'O1': 'Point', 'O2': 'Right wing', 'O3': 'Left wing', 'O4': 'Right corner', 'O5': 'Left corner'}


class Registry:
    def __init__(self):
        self.ALL = {}

    def reg(self, p, **meta):
        p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
        self.ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
        p.write()
        return p

    def dump(self, path):
        json.dump(self.ALL, open(path, 'w'), indent=1)


def A(base, ball=None, **off):
    d = {k: (dict(v) if isinstance(v, dict) else v) for k, v in base.items()}
    d['off'].update(off)
    if ball:
        d['ball'] = ball
    return d


def place(p, pid, pt):
    """start position override (before any move)"""
    mv = p.m[pid]
    assert len(mv.wp) == 1
    mv.wp = [[0.0, R4(pt[0]), R4(pt[1])]]
    mv.pos = tuple(pt)


def P(roles=None, al=FIVE_OUT, pid='', title=''):
    r = dict(ROLES)
    r.update(roles or {})
    p = OBPlay(pid, title, al, roles=r)
    if al['ball'] == 'O1' and al['off']['O1'] == TOP:
        # the passer's defender shades his left hand side: the passing lanes to the right wing stay clear of his body
        place(p, 'X1', (-0.35, 8.12))
    return p


def deny_at(m, b):
    return tuple(r3(v) for v in stance_spot('deny', m, b))


def straight_at(m, b):
    return tuple(r3(v) for v in stance_spot('straight', m, b))


def sag_at(m, b):
    return tuple(r3(v) for v in stance_spot('sag', m, b))


def triple(p, pid, c, dur=1.3):
    """after a catch on the perimeter: chest to the rim (triple threat), ball held"""
    p.act(pid, {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + dur)})


def cut_finish(p, passer, cutter, xdef, tp, before, fin, style='bounce', contest=None, mark='p_cut', lag=0.34, says=''):
    """the end of every cut to the rim: catch on the run ~2.5 m from the finish (gather + two steps, no dribble), a pass
    that MEETS the cutter there, the layup, and the cutter's defender reacting the whole way"""
    tc = p.catch_on_run(cutter, tp, fin, getattr(p, 'catch_dist', 2.5))
    c = p.lead_pass(passer, cutter, tc, style=style, mark=mark)
    p.layup(cutter, c, finish=fin)
    ct = contest or (fin[0] + math.copysign(0.95, fin[0] or 1), fin[1] + 0.95)
    p.follow(xdef, cutter, 0.0, c + 1.3, stances=list(before) + [(tp + 0.28, 'trail'), (c + 0.15, ('help', ct))], lag=lag)
    p.claim(type='open', player=cutter, at=mark + '_c', min=0.9, says=says)
    return c
