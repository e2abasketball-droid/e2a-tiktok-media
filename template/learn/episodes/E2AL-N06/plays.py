#!/usr/bin/env python3
"""E2A LEARN N06 - GUARDING THE BALL: STANCE, CUSHION AND CONTAINMENT (Level 1). V005 wave 2 (lessons2).

Reused (all PASS the generic validator, half court, 5 v 5): e2al16-stance, e2al16-footwork, e2al16-driver,
e2al16-shooter, e2al16-influence, e2al16-m-upright, e2al16-m-overrun (E2AL-016 V3, learn/lib/closeout.py).
The dm1-* clips named by the academy spec are 1-on-1 drill plays (1 O / 1-2 X, two with acceleration jerks): rejected.
New plays (helpkit + closeout, five-out, man-to-man, the E2AL-016 V3 pattern):
  learn-n06-reach   X1 starts too close (0.65 m) and reaches; O1 crosses over and drives the right gap past him; X2 must
                    leave O2 to stop the ball; the kick-out finds O2 open for three ("one reach created a problem for the
                    whole team").
  learn-n06-game    X1 at an arm's length, low, shading the middle: O1 goes toward the right sideline (slide), crosses back
                    toward the middle (X1 opens the hip - drop-step - and cuts him off), goes to the sideline again (slide),
                    picks up the ball near the sideline; X1 closes the space, hands up; a difficult pass back out to the
                    refilled top. O2 clears down to the short wing before the dribble arrives; the corners stay filled.
  python3 learn/episodes/E2AL-N06/plays.py   (from template/)
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'E2AL-N03'))
from _kit5 import Registry, reg, r3  # noqa: E402
from helpkit import setup, spots, chase  # noqa: E402
import closeout as co  # noqa: E402

R = Registry()


def place(p, pos):
    for k, v in pos.items():
        p.m[k].wp = [[0.0, v[0], v[1]]]
        p.m[k].pos = v


def reach(pid='learn-n06-reach', title='E2AL-N06 mistake: too close, he reaches - crossover, beaten, a teammate must help, kick-out three'):
    p = setup(pid, title, ball='O1', key='TOP')
    s = spots('TOP')
    s['X1'] = (0.0, 8.15)                      # too close: 0.75 m
    place(p, s)
    p.hold_to(1.0)
    p.act('X1', {'type': 'relax', 'face': 'O1', 'from': 0.0, 'to': 1.0})
    p.act('X1', {'type': 'contest', 'face': 'O1', 'from': 1.0, 'to': 1.55})   # the reach
    p.mark('reach', 1.05)
    t = 1.5
    end = p.dribble('O1', t, t + 1.75, [(1.2, 8.45), (1.95, 6.9), (1.85, 5.4)], 'jog', mark='drive')
    p.mark('beaten', r3(t + 0.35))
    chase(p, 'X1', 'O1', t + 0.2, end + 0.4, gap=1.0, side=0.55, lag=0.32)
    th = r3(t + 0.7)
    p.move('X2', th, [(2.85, 5.25)], 'run', tag='leaves his man to stop the ball')
    p.mark('help', th)
    p.move('X5', r3(th + 0.1), [(3.6, 2.6)], 'shuffle', tag='sinks, stays near the corner')
    p.move('X3', r3(th + 0.1), [(-2.6, 5.6)], 'shuffle', tag='sinks')
    p.move('O3', r3(t + 0.5), [(-3.4, 8.3), (-1.8, 8.85)], 'jog', tag='lifts behind the drive')
    p.move('X4', r3(th + 0.1), [(-1.6, 2.6)], 'shuffle', tag='sinks')
    rel = r3(end + 0.05)
    c = p.pass_('O1', 'O2', rel, mark='kick')
    p.move('X2', r3(rel + 0.35), [(3.75, 5.6)], 'shuffle', tag='recovers late')
    p.act('O2', {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.2), 'to': r3(c + 0.35)})
    p.shot('O2', r3(c + 0.35), three=True)
    p.claim(type='near', a='O1', b='X1', at='reach', max=0.85, says='he stands too close and reaches for the ball')
    p.claim(type='open', player='O2', at='shot', min=1.8, says='a teammate must leave his own man: the kick-out is open')
    return reg(R, p, lesson='E2AL-N06 guarding the ball')


def game(pid='learn-n06-game', title='E2AL-N06 game: arm\'s length, middle closed; slide, drop-step on the crossover, slide; he picks up near the sideline, hands up'):
    p = setup(pid, title, ball='O1', key='TOP')
    s = spots('TOP')
    s['X1'] = (-0.25, 7.85)                    # arm's length, shading the middle side
    place(p, s)
    p.hold_to(0.7)
    # O2 clears down to the short wing before the dribble comes his way; X2 goes with him
    p.move('O2', 0.4, [(6.1, 4.6)], 'jog', tag='clears down, the corner stays filled')
    p.move('X2', 0.55, [(4.9, 4.35)], 'shuffle', tag='with his man')
    e1 = p.dribble('O1', 0.7, 2.3, [(1.4, 8.75), (2.7, 8.45)], 'walk', mark='slide')
    co.contain(p, 'X1', 'O1', 0.8, e1, dist=1.05, shade=14, lag=0.2)
    e2 = p.dribble('O1', e1, e1 + 0.75, [(2.2, 8.05), (1.7, 7.95)], 'run', mark='cross')
    co.contain(p, 'X1', 'O1', e1 + 0.12, e2 + 0.1, dist=1.15, shade=14, lag=0.2, blend=0.2)
    p.mark('drop', r3(e1 + 0.12))
    e3 = p.dribble('O1', e2, e2 + 1.4, [(2.9, 8.2), (4.3, 8.05), (5.0, 7.75)], 'walk', mark='slide2')
    co.contain(p, 'X1', 'O1', e2 + 0.12, e3 + 0.25, dist=1.05, shade=14, lag=0.2, blend=0.3)
    p.mark('pickup', e3)
    p.move('O3', 2.2, [(-3.2, 8.4), (-1.0, 8.95)], 'jog', tag='lifts to refill the top')
    p.move('X3', 2.35, [(-0.9, 7.6)], 'shuffle', tag='with his man')
    p.move('X5', 2.6, [(5.6, 2.2)], 'shuffle', tag='ball side: closer to the corner')
    p.move('X4', 2.6, [(-2.2, 2.6)], 'shuffle', tag='help side')
    p.move('X1', r3(e3 + 0.3), [co.closeout_spot(p.pos('O1', e3), 0.85, 10)], 'adjust', tag='closes the space, hands up')
    p.act('X1', {'type': 'contest', 'face': 'O1', 'from': r3(e3 + 0.3), 'to': r3(e3 + 1.4)})
    rel = r3(e3 + 1.2)
    c = p.pass_('O1', 'O3', rel, mark='out', min_hold=1.0)
    p.claim(type='far', a='O1', b='O2', at='slide', min=3.0, says='the wing cleared: the dribbler goes toward the sideline alone')
    p.claim(type='near', a='O1', b='X1', at='pickup', max=1.4, says='the defender stays at an arm\'s length all the way')
    return reg(R, p, end=c + 1.0, lesson='E2AL-N06 guarding the ball')


def build():
    reach()
    game()
    R.dump(os.path.join(HERE, 'plays-index.json'))
    return R.ALL


if __name__ == '__main__':
    b = build()
    print(len(b), 'plays:', ', '.join(f"{k} {v['duration']:.1f}s" for k, v in b.items()))
