#!/usr/bin/env python3
"""E2A LEARN N01 - GIVE AND GO: PASS AND CUT (Level 1 Foundation). Every play of the lesson at game speed (the edit
remaps time). Kit: _kit.py (copied from E2AL-015 V3) on learn/lib/offball.py. Five-out, ball at the top (O1).

Reads taught (one passer O1, one receiver O2 on the right wing):
  front   X1 relaxes: turns his head to the ball and stays flat -> O1 cuts IN FRONT of him (ball side) -> return pass
  back    X1 jumps to the ball side to take the return pass away -> O1 cuts BEHIND him (backdoor) -> bounce pass
  thru    X1 drops and stays between -> no pass: O1 keeps going, exits to the empty corner, the floor refills
Mistakes: stand (pass and watch), slow (no change of pace: the defender stays attached), wrong (front cut into a defender
who jumped to the ball).
Game: thru -> refill -> swing -> second give and go on the left side (X3 turns his head -> front cut -> layup).

  python3 learn/episodes/E2AL-N01/plays.py     (from template/) -> tactical/plays/learn-n01-*.json + plays-index.json
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _kit import (Registry, P, place, r3, triple, cut_finish, front, man_spot, deny_at, TOP, RW, LW, RC, LC)  # noqa: E402

R = Registry()
FIN_R = (0.45, 1.35)      # layup finish, right of the rim
FIN_L = (-0.45, 1.35)


def entry(p, t=0.7):
    """O1 passes to the right wing; everyone else sees the ball on the wing"""
    c = p.pass_('O1', 'O2', t, style='chest', mark='p1')
    p.settle(t, RW, onball='O2', skip=['X1'])
    triple(p, 'O2', c, 1.0)
    return c


def gng(pid, title, read):
    p = P(pid=pid, title=title, roles={'O1': 'Passer / cutter', 'O2': 'Receiver (right wing)'})
    p.catch_dist = 2.3
    c = entry(p)
    t = r3(0.7 + 0.14)
    if read == 'front':
        # X1 relaxes: turns to watch the ball, drifts flat toward the gap (no jump to the ball side)
        p.lmove('X1', t, [(-0.05, 7.85)], 'shuffle', tag='turns his head to the ball, stays flat')
        p.mark('headturn', t + 0.1)
        # the sell: one step away from the ball (opposite way), then plant and cut in front, ball side
        p.lmove('O1', r3(c + 0.05), [(-0.75, 9.25)], 'walk', tag='a step away: sells')
        p.mark('jab', r3(c + 0.05))
        tp = p.plant('O1', p.m['O1'].t, 0.1)
        p.mark('plant', tp)
        path = [(0.55, 8.7), (1.45, 7.6), (1.55, 5.6), (0.95, 3.4)]
        p.cut('O1', tp, path, 'cut', name='front cut', tag='cuts in front of him, ball side')
        p.mark('cut', tp)
        cut_finish(p, 'O2', 'O1', 'X1', tp, [(0.0, ('help', (-0.05, 7.85)))], FIN_R, 'bounce', mark='p_back',
                   contest=(1.35, 2.35), says='front cut: between the defender and the ball')
        p.lmove('X5', tp + 0.75, [(-1.05, 2.25)], 'run', tag='low help, late')
        p.teach('X5', tp + 0.7, tp + 5.0, 'low help on the cutter, late')
        p.teach('X1', tp + 0.3, p.END if hasattr(p, 'END') else tp + 4.0, 'beaten by the front cut: trails the play')
        p.lmove('O3', tp + 0.6, [(-2.6, 8.6)], 'jog', tag='slides toward the top: the floor stays balanced')
        p.mark('fill', tp + 0.6)
        return R.reg(p)
    if read == 'back':
        # X1 jumps to the ball side and up: the return pass is taken away
        p.lmove('X1', t, [(1.35, 8.45)], 'shuffle', tag='jumps to the ball: takes the return pass away')
        p.mark('headturn', t + 0.05)
        p.hold_to(r3(c + 0.25))
        tp = p.plant('O1', r3(c + 0.25), 0.1)
        p.mark('plant', tp)
        path = [(-0.35, 8.0), (-0.2, 5.7), (0.25, 3.3)]
        p.cut('O1', tp, path, 'cut', name='backdoor', tag='cuts behind him')
        p.mark('cut', tp)
        cut_finish(p, 'O2', 'O1', 'X1', tp, [(0.0, ('help', (1.35, 8.45)))], FIN_R, 'bounce', mark='p_back',
                   contest=(1.4, 2.3), says='backdoor: behind the defender who jumped to the ball')
        p.lmove('X3', tp + 0.2, [(-1.95, 5.6)], 'shuffle', tag='opens up, sees ball and man')
        p.lmove('X5', tp + 0.1, [(-1.75, 2.6)], 'shuffle', tag='low man: watching the corner, late')
        p.lmove('O3', tp + 0.6, [(-2.6, 8.6)], 'jog', tag='slides toward the top')
        p.mark('fill', tp + 0.6)
        return R.reg(p)
    # thru: X1 drops between O1 and the ball / rim: no pass -> keep going, exit to the empty corner, refill
    p.lmove('X1', t, [(0.75, 7.55)], 'shuffle', tag='drops and stays between')
    p.mark('headturn', t + 0.05)
    tc0 = r3(c + 0.2)
    end = p.cut('O1', tc0, [(-0.4, 7.3), (-0.35, 4.4), (-1.4, 2.0), (-3.9, 1.2), (-6.65, 1.25)], 'run', name='cut through',
                tag='no pass: keeps going, fills the empty corner')
    p.mark('cut', tc0)
    p.follow('X1', 'O1', p.m['X1'].t, end + 0.9, stance='straight', lag=0.3)
    p.lmove('O3', tc0 + 0.55, [(-2.6, 8.55), (-0.2, 9.05)], 'jog', tag='fills the top')
    p.mark('fill', tc0 + 0.55)
    p.lmove('O5', tc0 + 0.95, [(-6.4, 3.4), (-4.95, 6.9)], 'jog', tag='lifts to the wing')
    p.follow('X3', 'O3', tc0 + 0.6, end + 0.9, stance='straight', lag=0.3)
    p.follow('X5', 'O5', tc0 + 1.0, end + 0.9, stance='straight', lag=0.3)
    p.hold_to(end + 0.9)
    return R.reg(p, end=end + 1.3)


def mistake(pid, title, kind):
    p = P(pid=pid, title=title, roles={'O1': 'Passer', 'O2': 'Receiver (right wing)'})
    c = entry(p)
    t = r3(0.7 + 0.14)
    if kind == 'stand':
        # pass and watch: X1 is free to help, sags into the gap and closes O2's drive
        p.lmove('X1', t, [(1.25, 7.2)], 'shuffle', tag='free to help: sags into the gap')
        p.mark('stand', c)
        p.hold_to(c + 0.6)
        end = p.drive('O2', r3(c + 0.6), [(3.7, 6.3), (2.65, 5.55)], r3(c + 1.5), 'run', mark='drive')
        p.lmove('X2', c + 0.75, [(3.7, 5.2), (3.15, 4.4)], 'run', tag='chases')
        p.lmove('X1', c + 0.65, [(2.0, 6.05)], 'shuffle', tag='steps in: the drive is closed')
        p.mark('stuck', end)
        p.hold_to(end + 1.2)
        return R.reg(p, end=end + 1.5)
    if kind == 'slow':
        # no sell, no change of pace: a jog to the rim; X1 stays attached on the ball side, the pass is never there
        p.lmove('X1', t, [(0.55, 8.2)], 'shuffle', tag='sees the ball and the man')
        t0 = r3(c + 0.3)
        end = p.lmove('O1', t0, [(0.75, 7.6), (1.0, 5.6), (1.0, 4.3)], 'jog', tag='jogs to the rim: same speed, no sell')
        p.mark('cut', t0)
        p.follow('X1', 'O1', p.m['X1'].t, end + 0.5, stance='deny', lag=0.18)
        p.mark('stuck', end)
        p.lmove('X5', t0 + 0.9, [(-1.6, 2.6)], 'shuffle', tag='help waits')
        # nothing created: he has to clear out to the empty side
        e2 = p.lmove('O1', end + 0.2, [(2.3, 3.0), (3.35, 1.45)], 'jog', tag='clears out to the short corner: nothing created')
        p.follow('X1', 'O1', end + 0.5, e2 + 0.4, stance='straight', lag=0.3)
        p.hold_to(e2 + 0.5)
        return R.reg(p, end=e2 + 0.9)
    # wrong: X1 jumped to the ball but O1 cuts in front anyway: straight into him, no pass
    p.lmove('X1', t, [(1.35, 8.45)], 'shuffle', tag='jumps to the ball')
    p.mark('headturn', t + 0.05)
    tp = p.plant('O1', r3(c + 0.3), 0.05)
    end = p.cut('O1', tp, [(0.85, 8.3)], 'run', name='front cut into the defender', tag='front cut anyway: runs into him')
    p.mark('cut', tp)
    p.lmove('X1', tp + 0.2, [(1.6, 7.75)], 'shuffle', tag='already there: body in the lane')
    p.mark('stuck', end)
    p.lmove('O1', end + 0.3, [(0.4, 8.9), (-0.2, 9.1)], 'jog', tag='back out: nothing created')
    p.lmove('X1', end + 0.55, [(0.7, 8.3)], 'shuffle')
    p.hold_to(end + 1.6)
    return R.reg(p, end=end + 2.0)


def game(pid, title):
    """thru read (X1 stays between) -> exit to the left corner, refill (O3 top, O5 left wing) -> swing O2 -> O3 ->
    O3 passes to O5 on the left wing -> X3 turns his head to the ball -> O3 front cut (ball side) -> return pass -> layup"""
    p = P(pid=pid, title=title)
    p.catch_dist = 2.3
    c = p.pass_('O1', 'O2', 0.7, style='chest', mark='p1')
    p.settle(0.7, RW, onball='O2', skip=['X1'])
    p.lmove('X1', 0.84, [(0.75, 7.55)], 'shuffle', tag='drops and stays between')
    tc0 = r3(c + 0.2)
    end = p.cut('O1', tc0, [(-0.4, 7.3), (-0.35, 4.4), (-1.4, 2.0), (-3.9, 1.2), (-6.6, 1.3)], 'run', name='cut through', tag='cut through, exit')
    p.mark('cut', tc0)
    p.follow('X1', 'O1', p.m['X1'].t, end + 0.6, stance='straight', lag=0.3)
    p.lmove('O3', tc0 + 0.55, [(-2.6, 8.55), (-0.2, 9.05)], 'jog', tag='fills the top')
    p.mark('fill', tc0 + 0.55)
    p.lmove('O5', tc0 + 0.95, [(-6.4, 3.4), (-4.95, 6.9)], 'jog', tag='fills the wing')
    p.follow('X3', 'O3', tc0 + 0.6, end + 0.6, stance='sag', lag=0.3)
    p.follow('X5', 'O5', tc0 + 1.0, end + 0.6, stance='straight', lag=0.3)
    t = r3(max(end - 0.2, c + 1.4))
    p.hold_to(t)
    c2 = p.pass_('O2', 'O3', t, style='chest', mark='p_swing')
    p.closeout('X3', c2 - 0.35, (-0.1, 8.15))
    p.lmove('X2', c2 - 0.2, [man_spot(RW, (-0.2, 9.05))], 'shuffle', tag='help line')
    p.lmove('X4', c2 - 0.1, [man_spot(RC, (-0.2, 9.05))], 'shuffle', tag='help line')
    p.lmove('X5', c2 - 0.3, [(-4.25, 5.55)], 'shuffle', tag='guards the wing, one pass away')
    p.lmove('X1', c2 - 0.3, [(-4.9, 2.2)], 'shuffle', tag='help side')
    p.mark('swing', c2)
    # O3 passes on to O5 on the left wing
    t3 = r3(c2 + 1.0)
    p.hold_to(t3)
    c3 = p.pass_('O3', 'O5', t3, style='chest', mark='p_wing')
    p.lmove('X5', c3 - 0.05, [front(LW, 1.15)], 'shuffle', tag='on the ball')
    p.lmove('X3', r3(t3 + 0.14), [(-0.2, 7.75)], 'shuffle', tag='turns his head to the ball, stays flat')
    p.mark('headturn', r3(t3 + 0.25))
    triple(p, 'O5', c3, 1.0)
    p.lmove('O3', r3(c3 + 0.05), [(0.6, 9.3)], 'walk', tag='a step away: sells')
    p.mark('jab', r3(c3 + 0.05))
    tp = p.plant('O3', p.m['O3'].t, 0.1)
    p.mark('plant', tp)
    p.cut('O3', tp, [(-0.5, 8.7), (-1.45, 7.6), (-1.55, 5.6), (-0.95, 3.4)], 'cut', name='front cut', tag='give and go: in front of him')
    p.mark('cut2', tp)
    cut_finish(p, 'O5', 'O3', 'X3', tp, [(0.0, ('help', (-0.2, 7.75)))], FIN_L, 'bounce', mark='p_back',
               contest=(0.55, 2.4), lag=0.5, says='give and go on the other side')
    p.lmove('X4', tp + 0.7, [(1.9, 2.6)], 'run', tag='help, late')
    p.teach('X3', tp + 0.3, tp + 5.0, 'beaten by the front cut: trails the play')
    p.lmove('O2', tp + 0.5, [(2.6, 8.6)], 'jog', tag='slides to the top: balance')
    return R.reg(p)


def build():
    gng('learn-n01-front', 'E2AL-N01 give and go: he turns his head -> front cut, return pass, layup', 'front')
    gng('learn-n01-back', 'E2AL-N01 give and go: he jumps to the ball -> backdoor, bounce pass, layup', 'back')
    gng('learn-n01-thru', 'E2AL-N01 give and go: he stays between -> keep going, fill the empty corner, refill', 'thru')
    mistake('learn-n01-stand', 'E2AL-N01 mistake: pass and stand, the defender helps', 'stand')
    mistake('learn-n01-slow', 'E2AL-N01 mistake: no change of pace, the defender stays attached', 'slow')
    mistake('learn-n01-wrong', 'E2AL-N01 mistake: front cut into a defender who jumped to the ball', 'wrong')
    game('learn-n01-game', 'E2AL-N01 game: cut through, refill, swing, give and go on the left side')
    R.dump(os.path.join(HERE, 'plays-index.json'))
    return R.ALL


if __name__ == '__main__':
    b = build()
    print(len(b), 'plays:', ', '.join(f"{k} {v['duration']:.1f}s" for k, v in b.items()))
