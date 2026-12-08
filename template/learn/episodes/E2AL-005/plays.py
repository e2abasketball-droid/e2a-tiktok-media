#!/usr/bin/env python3
"""E2A LEARN 005 - THE 1-2-1-1 DIAMOND PRESS: every play of the lesson (game speed; the edit remaps time).

Built with learn/lib/press.py (ONE rule set: SET / CORNER / BACK / SIDE / MIDDLE / SKIP / LONG / BROKEN) on
learn/lib/fullcourt.py + playkit.py. Offense O1-O5 (O4 inbounds after the made basket, O1 / O2 first receivers, O3 middle,
O5 deep outlet); defense X1-X5 = D1-D5. Inbound from the RIGHT of the basket (side +1) unless stated.
Teaching mistakes are flagged (learnMeta.flags.mistake) so the press validator reports them instead of failing them.

  python3 learn/episodes/E2AL-005/plays.py        -> template/tactical/plays/e2al5-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3  # noqa: E402
from press import setup, press_spots, hold_all  # noqa: E402

ALL = {}
BALL_CORNER = (5.7, 25.3)


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'flags': p.flags, **meta}
    p.write()
    return p


def first_trap(p, cut0=0.5, t_in=1.15, o3=(5.2, 19.2), o2=(0.8, 21.6), o4=(0.9, 26.9), o5=(2.6, 12.4)):
    """the core action of the lesson: O1 cuts to the right corner, inbound, D1 + D2 trap, the other three rotate"""
    p.move('O1', cut0, [(4.4, 24.6), BALL_CORNER], 'cut', tag='to the corner')
    p.move('X2', cut0 + 0.12, [press_spots('CORNER')['X2']], 'run', tag='shadow inside / up-court')
    c = p.inbound('O4', 'O1', t_in, style='bounce', step_in=o4)
    p.move('O3', t_in + 0.1, [o3], 'run', tag='up the line')
    p.move('O2', t_in + 0.25, [o2], 'cut', tag='flash middle')
    p.move('O5', t_in + 0.4, [o5], 'jog', tag='ball side')
    p.press(t_in, 'CORNER', 1, kinds={'X1': 'run'})
    p.trap(c, 'O1', 'X1', 'X2', until=c + 2.4)
    p.act('O1', {'type': 'face', 'face': 'rim', 'from': r3(c + 0.1), 'to': r3(c + 2.6)})
    return c


# ---------------------------------------------------------------- 1 the diamond (formation, no movement)
p = setup('e2al5-set', 'The diamond before the inbound')
hold_all(p, 6.0)
reg(p, end=6.0)

# ---------------------------------------------------------------- 2 first trap (correct)
p = setup('e2al5-trap1', 'First trap in the corner')
c = first_trap(p)
reg(p)

json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
print(len(ALL), 'plays')
