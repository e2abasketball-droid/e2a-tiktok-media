#!/usr/bin/env python3
"""E2A LEARN 040 - THE TRIANGLE-AND-TWO DEFENSE: every play of the lesson (game speed; the edit remaps time).

Built with learn/lib/tri2.py (TriPlay on the shared hybrid kit boxone.py of E2AL-032: zone table + chasers via
stagger.chase()). Coach frame: sx metres to the right of the basket line seen from half court, y from the baseline.
  X1 chaser on target O1 . X2 chaser on target O2 . triangle: X5 top, X3 low left, X4 low right (one high, two low)
Offence: O1 point guard (target), O2 right-wing scorer (target), O3 left wing, O4 left corner, O5 big (right dunker).

  python3 learn/episodes/E2AL-040/plays.py   -> template/tactical/plays/e2al40-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, R4, SPOTS, RIM  # noqa: E402
from tri2 import TriPlay, TriInvPlay, tri_spots, deny_spot, dist  # noqa: E402
from spacing import front, unit, man_spot  # noqa: E402

ALL = {}
S = SPOTS
ALIGN = {'O1': (0.0, 8.9), 'O2': (5.0, 7.0), 'O3': (-5.0, 7.0), 'O4': (-6.7, 1.3), 'O5': (3.1, 1.15)}
ROLES = {'O1': 'Target 1 (point guard)', 'O2': 'Target 2 (scorer)', 'O3': 'Wing', 'O4': 'Corner', 'O5': 'Big'}


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def new(pid, title, off=None, ball='O1', key='TOP', d0=None, cls=TriPlay):
    a = dict(ALIGN)
    a.update(off or {})
    c0 = {x: front(a[o], 1.0) for x, o in (('X1', 'O1'), ('X2', 'O2')) if o == ball}
    return cls(pid, title, a, ball=ball, key=key, roles=ROLES, d0=d0, c0=c0)


def pass_tri(p, a, b, t, key, onball=None, style='chest', over=None, react=None, mark=None, **kw):
    """pass + the triangle reacts while the ball is in the air"""
    c = p.pass_(a, b, t, style=style, mark=mark, **kw)
    if key:
        p.box(p.ball[-1]['t0'], key, catch=c, onball=onball, over=over, react=react)
    return c


def holders(p):
    """[(t_catch, holder)] from the authored ball events"""
    out = [(0.0, p.ball[0]['player'] if p.ball and p.ball[0]['type'] == 'hold' else None)]
    for e in p.ball:
        if e['type'] == 'pass':
            out.append((e['t0'], ('air', e['to'])))
            out.append((e['t1'], e['to']))
        elif e['type'] in ('shot', 'layup'):
            out.append((e['t0'], None))
    return out


def stances(p, o, t_end, near=7.4, man=None):
    """chaser stance schedule for target o: on the ball / deny (one pass away, < near m) / sag (two passes away).
    The stance changes when the ball is released (he moves on the flight of the ball)."""
    sch = []
    for t, h in holders(p):
        if t > t_end:
            break
        if isinstance(h, tuple):
            h = h[1]
            t = t + 0.05
        if h is None:
            st = 'sag'
        elif h == o:
            st = 'onball'
        else:
            bp, op = p.m[h].at(t + 0.6), p.m[o].at(t + 0.6)
            # two passes away: a SHORT sag (30 % toward the ball-rim point): helps, still one step from denying
            st = 'deny' if dist(bp, op) < near else ('help', man_spot(op, bp, sag=0.3))
        if not sch or sch[-1][1] != st:
            sch.append((r3(t), st))
    return sch or [(0.0, 'deny')]


def chasers(p, t1, extra=None, **kw):
    for x, o in (('X1', 'O1'), ('X2', 'O2')):
        sch = (extra or {}).get(x) or stances(p, o, t1)
        kk = {'avoid': [q for q in ('X1', 'X2', 'X3', 'X4', 'X5') if q != x]}
        kk.update(kw.get(x, {}))
        p.chase(x, o, 0.0, t1, sch, **kk)


# =================================================================================================== ROTATIONS
def rotations(pid, title):
    """top -> left wing -> corner -> back to the wing -> high post (O5 flashes) -> weak-side corner (O4 relocates along
    the baseline). The triangle follows its table; X1 / X2 deny one pass away, sag two passes away."""
    p = new(pid, title)
    c = pass_tri(p, 'O1', 'O3', 1.3, 'L_WING', onball='X5', mark='p_wing')
    c = pass_tri(p, 'O3', 'O4', c + 1.3, 'L_CORNER', onball='X3', mark='p_corner')
    c = pass_tri(p, 'O4', 'O3', c + 1.3, 'L_WING', onball='X5', mark='p_back')
    # O5 flashes to the high post, O4 relocates along the baseline to the weak-side corner
    p.lmove('O5', c - 0.4, [(1.6, 3.6), (0.0, 5.35)], 'cut', tag='flashes to the high post')
    p.lmove('O4', c + 0.1, [(-4.5, 0.75), (0.0, 0.7), (4.5, 0.75), (6.7, 1.3)], 'run', tag='baseline relocation')
    c = pass_tri(p, 'O3', 'O5', p.m['O5'].t - 0.25, 'HIGH_POST', onball='X5', mark='p_hp')
    c = pass_tri(p, 'O5', 'O4', max(c + 1.1, p.m['O4'].t - 0.4), 'R_CORNER', onball='X4', mark='p_weak')
    p.hold_to(c + 1.6)
    chasers(p, c + 1.6)
    return reg(p, chapter=5)


if __name__ == '__main__':
    only = sys.argv[1:]
    for f, pid, title in [
        (rotations, 'e2al40-rot', 'Triangle rotations: top, wing, corner, high post, weak side'),
    ]:
        if not only or pid.split('-', 1)[1] in only:
            f(pid, title)
    idx = os.path.join(HERE, 'plays-index.json')
    old = json.load(open(idx)) if os.path.exists(idx) and only else {}
    old.update(ALL)
    json.dump(old, open(idx, 'w'), indent=1)
    print(len(ALL), 'plays')
