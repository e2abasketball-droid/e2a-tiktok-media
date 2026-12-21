#!/usr/bin/env python3
"""E2A LEARN N03 - READING THE GAME: SPACE, TIME AND ADVANTAGE (Level 1). V005 wave 2 (lessons2).

New play (helpkit, five-out, man-to-man, the E2AL-016 V3 pattern):
  learn-n03-game   ball at the top, the right-corner defender X5 has drifted into the paint (help side). Swing pass to
                   the right wing: O2 is ready before the catch, X2 closes out; X5 is ~4.8 m from the corner -> catch and
                   pass at once to the corner (space = the corner, time = the long closeout, free = O5) -> open three.
                   Also the check question picture (freeze at O2's catch).
NEW -v005 copies (originals untouched, still used by their masters):
  learn-n03-predet-v005   e2al20-m-predet: the rebound flew 2.0 s and the hand-off into X4's chin pose made the ball jump
                          (18.4 m/s, generic validator FAIL) -> rebound flight 1.48 s, chin pose moved to the new catch.
  learn-n03-force-v005    e2al17-drv-force: the shot IS the taught mistake (forced into two defenders): the shot event is
                          marked contested = true (the validator's opt-in for a deliberately contested shot) instead of
                          failing "O1 is open".
  python3 learn/episodes/E2AL-N03/plays.py   (from template/)
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _kit5 import Registry, reg, copy5, r3  # noqa: E402
from helpkit import setup, spots  # noqa: E402
import closeout as co  # noqa: E402

R = Registry()


def place(p, pos):
    for k, v in pos.items():
        p.m[k].wp = [[0.0, v[0], v[1]]]
        p.m[k].pos = v


def game(pid='learn-n03-game', title='E2AL-N03 read before the catch: the corner defender drifted into the paint -> swing, catch and pass to the corner, open three'):
    p = setup(pid, title, ball='O1', key='TOP')
    s = spots('TOP')
    s['X5'] = (2.2, 3.05)          # drifted into the paint (help side, ball at the top)
    place(p, s)
    p.mark('scan', 0.35)           # O2 gets ready before the pass (catchReady is added by the kit around the catch)
    t_sw = 1.1
    c = p.pass_('O1', 'O2', t_sw, mark='swing')
    p.shift(t_sw, 'R_WING', skip=('X5', 'X2'))
    p.move('X2', r3(t_sw + 0.1), [(4.3, 6.2)], 'closeout', tag='closes out from the middle side')
    p.act('X2', {'type': 'closeout', 'face': 'O2', 'from': r3(t_sw + 0.1), 'to': r3(t_sw + 1.3)})
    p.act('O2', {'type': 'catchReady', 'face': 'O1', 'from': r3(t_sw - 0.6), 'to': r3(c + 0.05)})
    p.mark('catch', c)
    rel = r3(c + 0.5)
    c2 = p.pass_('O2', 'O5', rel, mark='corner', min_hold=0.5)
    p.move('X5', r3(rel + 0.2), [(4.6, 2.35), (5.45, 1.95)], 'run', tag='long closeout from the paint: late')
    p.act('X5', {'type': 'closeout', 'face': 'O5', 'from': r3(rel + 0.2), 'to': r3(c2 + 1.2)})
    p.act('O5', {'type': 'shotready', 'face': 'rim', 'from': r3(c2 - 0.3), 'to': r3(c2 + 0.3)})
    p.shot('O5', r3(c2 + 0.3), three=True)
    p.claim(type='open', player='O5', at='shot', min=1.8, says='space in the corner, time from the long closeout: the corner player is free')
    p.claim(type='far', a='O5', b='X5', at='corner', min=3.8, says='the corner defender has dropped into the paint')
    return reg(R, p, lesson='E2AL-N03 reading the game')


def predet(d):
    t1 = 5.9
    for e in d['ball']:
        if e['type'] == 'reb':
            e['t1'] = t1
        if e['type'] == 'hold' and e['player'] == 'X4' and e['from'] > 6.0:
            e['from'] = t1
    d['actions']['X4'] = [{'type': 'stance', 'face': 'ball', 'from': 0.0, 'to': 2.58}, {'type': 'face', 'face': 'ball', 'from': 2.58, 'to': 4.0},
                          {'type': 'stance', 'face': 'ball', 'from': 4.0, 'to': t1}, {'type': 'chin', 'face': 'ball', 'from': t1, 'to': r3(t1 + 0.9)},
                          {'type': 'stance', 'face': 'ball', 'from': r3(t1 + 0.9), 'to': d['duration']}]
    d['marks']['reb'] = t1


def force(d):
    for e in d['ball']:
        if e['type'] == 'shot':
            e['contested'] = True
    d.setdefault('claims', []).append({'type': 'near', 'a': 'O1', 'b': 'X1', 'at': 'force', 'max': 1.4,
                                       'says': 'forcing a play when there is no advantage: the shot is contested'})


def build():
    game()
    copy5(R, 'e2al20-m-predet', 'learn-n03-predet-v005', 'E2AL-N03 mistake: the planned shot - decided before the catch, the closeout was already there',
          predet, 'ball speed 18.4 m/s at the rebound hand-off -> rebound flight 1.48 s and chin pose at the new catch (generic validator PASS)')
    copy5(R, 'e2al17-drv-force', 'learn-n03-force-v005', 'E2AL-N03 mistake: forcing the shot when there is no advantage',
          force, 'the forced shot is the taught mistake: shot marked contested (validator opt-in) + a claim that it is contested')
    R.dump(os.path.join(HERE, 'plays-index.json'))
    return R.ALL


if __name__ == '__main__':
    b = build()
    print(len(b), 'plays:', ', '.join(f"{k} {v['duration']:.1f}s" for k, v in b.items()))
