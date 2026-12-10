#!/usr/bin/env python3
"""E2A LEARN 032 - THE BOX-AND-ONE DEFENSE: every play of the lesson (game speed; the edit remaps time).

Built with the reusable hybrid kit learn/lib/boxone.py (BoxPlay: box zone table + chaser via stagger.chase()).
Coach frame: sx metres to the right of the basket line seen from half court, y metres from the baseline.
  X1 = CHASER on the target O2 . X2 top-left . X3 top-right . X4 low-left . X5 low-right

  python3 learn/episodes/E2AL-032/plays.py   -> template/tactical/plays/e2al32-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, R4, SPOTS  # noqa: E402
from boxone import BoxPlay, box_spots, deny_spot, dist  # noqa: E402

ALL = {}
S = SPOTS


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def pass_box(p, a, b, t, key, onball=None, style='chest', over=None, react=None, mark=None, **kw):
    """pass + the box reacts while the ball is in the air"""
    c = p.pass_(a, b, t, style=style, mark=mark, **kw)
    t0 = p.ball[-1]['t0']
    p.box(t0, key, catch=c, onball=onball, over=over, react=react)
    return c


# =================================================================================================== ROTATIONS
# 1-3-1-ish perimeter set: O1 top, O3 right wing, O4 right corner, O5 left wing, target O2 in the left corner
ROT = {'O1': S['TOP'], 'O3': S['R_WING'], 'O4': S['R_CORNER'], 'O5': S['L_WING'], 'O2': S['L_CORNER']}


def rotations(pid, title):
    """top -> wing -> corner -> wing -> top -> other wing. The box follows the table; the chaser denies O2 (sags when
    the ball is two passes away)."""
    p = BoxPlay(pid, title, ROT, key='TOP')
    t = 1.2
    c = pass_box(p, 'O1', 'O3', t, 'R_WING', onball='X3', mark='p_wing')
    c = pass_box(p, 'O3', 'O4', c + 1.3, 'R_CORNER', onball='X5', mark='p_corner')
    c = pass_box(p, 'O4', 'O3', c + 1.3, 'R_WING', onball='X3', mark='p_back')
    c = pass_box(p, 'O3', 'O1', c + 1.2, 'TOP', mark='p_top')
    c = pass_box(p, 'O1', 'O5', c + 1.2, 'L_WING', onball='X2', mark='p_left')
    p.hold_to(c + 1.6)
    m = p.marks
    p.chase('X1', 'O2', 0.0, c + 1.6, [(0.0, 'deny'), (m['p_wing'] + 0.2, 'straight'), (m['p_top'] + 0.2, 'deny')])
    return reg(p, chapter=4)


if __name__ == '__main__':
    rotations('e2al32-rot', 'Box rotations: top, wing, corner, other side')
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print(len(ALL), 'plays')
