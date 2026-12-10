#!/usr/bin/env python3
"""E2A LEARN 047 - THE DRIBBLE HANDOFF: every play of the lesson (game speed; the edit remaps time).

Kit: learn/lib/dho.py (DHOPlay on stagger / offball / spacing / mankit / playkit).
  O5 giver (the big, ball at the top) . O2 receiver (left wing) . O1 right wing . O3 right corner . O4 left corner
  X5 on the giver . X2 on the receiver . X1 / X3 / X4 in help. Games: mirror=True (handoff on the right slot).

  python3 learn/episodes/E2AL-047/plays.py        -> template/tactical/plays/e2al47-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3  # noqa: E402
from dho import DHOPlay, standard, SPOT, TOP, WING, SELL, T_HO, TAKE, lerp  # noqa: E402

ALL = {}
TH = T_HO


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def lay(p, pid, tg, finish):
    """drive ends: live dribble to tg - 0.25, then the layup law (keeps the running speed)"""
    p.dribble_to(r3(tg - 0.25), pid)
    p.layup(pid, r3(tg - 0.25), finish=p.M(finish))


def x5_drop(p, to=(-2.35, 7.25)):
    p.lmove('X5', 0.35, [p.M(to)], 'shuffle', dur=T_ARR_ - 0.25, tag='with the ball')


T_ARR_ = 1.55


# ------------------------------------------------------------------------------------------------ ch1 / ch4: the standard action
def base(pid='e2al47-base', title='E2AL-047 the dribble handoff: trail, turn the corner, layup', mirror=False):
    """X2 trails over the top and hits the giver; X5 stays with the roller; downhill to the rim"""
    p, c = standard(pid, title, mirror=mirror, x2_until=TH + 2.2)
    th = TH
    # the giver holds the screen, then rolls; X5 stays with him (the lane opens for the receiver)
    p.hold_until('O5', th + 0.75) if False else p.m['O5'].hold(th + 0.75)
    p.lmove('O5', th + 0.78, [p.M((-2.35, 6.3)), p.M((-1.85, 4.3))], 'run', tag='rolls')
    p.mark('roll', th + 0.78)
    p.lmove('X5', th + 0.55, [p.M((-1.75, 6.55)), p.M((-1.2, 3.55))], 'run', tag='stays with the roller')
    p.lmove('X4', th + 2.2, [p.M((-2.6, 2.35))], 'run', tag='late help')
    p.lmove('X3', th + 1.35, [p.M((1.6, 2.7))], 'shuffle', tag='help side')
    lay(p, 'O2', th + 2.45, (0.35, 1.45))
    p.lmove('X2', th + 2.5, [p.M((-0.3, 3.3))], 'run', tag='too late')
    p.claim(type='open', player='O2', at='layup', min=1.0, says='the trail defender is behind the play')
    return reg(p, read='trail')


def early():
    """THE WRONG WAY (ch2): the receiver arrives early, stops and waits. His defender sits on the top side, the screen
    meets nobody, no advantage."""
    th = TH
    tp = (-3.3, 8.95)
    keys = [(0.2, WING), (0.85, (-4.6, 7.75)), (1.45, tp), (th - 0.02, tp), (th + 0.11, (-3.2, 8.98))]
    p, c = standard('e2al47-early', 'E2AL-047 the wrong way: the receiver arrives early and waits', recv_before=keys,
                    recv_after=[(0.6, (-2.55, 9.15)), (0.9, (-2.55, 9.15))], x2_until=th + 2.4,
                    x2_stances=[(0.0, 'straight'), (0.7, ('lock', (-1.5, 10.2)))])
    p.dribble_to(th + 1.6, 'O2')
    p.hold_to(th + 2.4, 'O2')
    return reg(p, mistake='early')


def pullup():
    th = TH
    after = [(0.55, (-2.05, 9.05)), (1.05, (-1.25, 8.2)), (1.55, (-0.9, 7.1)), (1.7, (-0.9, 7.1))]
    p, c = standard('e2al47-pullup', 'E2AL-047 read: the big drops deep, pull-up', recv_after=after, x2_until=TH + 1.0)
    p.lmove('X2', TH + 1.05, [p.M((-1.6, 8.85))], 'run', tag='trails, too late')
    p.lmove('X5', TH + 0.35, [p.M((-1.2, 5.2)), p.M((-0.6, 4.1))], 'run', tag='drops deep')
    p.mark('drop', TH + 0.35)
    p.lmove('O5', TH + 1.0, [p.M((-3.6, 7.6))], 'jog', tag='spaces (pop)')
    p.lmove('X3', TH + 1.0, [p.M((1.9, 2.6))], 'shuffle', tag='help side')
    p.dribble_to(TH + 1.45, 'O2')
    p.hold_to(TH + 1.95, 'O2')
    p.shot('O2', TH + 1.95, three=False)
    p.lmove('X5', TH + 2.0, [p.M((-0.85, 5.5))], 'closeout', tag='late contest')
    p.claim(type='open', player='O2', at='shot', min=1.8, says='the big is deep: pull up')
    return reg(p, read='pullup')


def roll():
    th = TH
    after = [(0.55, (-2.05, 9.05)), (1.05, (-1.4, 8.4)), (1.45, (-1.3, 8.3))]
    p, c = standard('e2al47-roll', 'E2AL-047 read: the big steps up, the giver rolls', recv_after=after, x2_until=TH + 2.6)
    p.lmove('X5', th + 0.3, [p.M((-0.75, 7.55))], 'run', tag='steps up to the ball')
    p.mark('stepup', th + 0.3)
    p.guard('X5', 'O2', th + 0.4)
    p.m['O5'].hold(th + 0.45)
    p.lmove('O5', th + 0.5, [p.M((-2.7, 6.6)), p.M((-2.3, 5.0)), p.M((-1.6, 3.5))], 'run', tag='rolls')
    p.mark('roll', th + 0.5)
    p.lmove('X4', th + 1.2, [p.M((-2.7, 2.3))], 'run', tag='late help')
    p.lmove('X3', th + 1.0, [p.M((1.7, 2.7))], 'shuffle', tag='help side')
    t = r3(th + 1.6)
    p.dribble_to(t - 0.45, 'O2')
    p.hold_to(t, 'O2')
    cc = p.pass_('O2', 'O5', t, style='bounce', lead=True, mark='p_roll')
    p.layup('O5', cc, finish=p.M((-0.45, 1.4)))
    p.claim(type='open', player='O5', at='p_roll_c', min=1.2, says='the big stepped up: the roller is free')
    return reg(p, read='roll')


def kick():
    th = TH
    after = [(0.55, (-2.05, 9.05)), (1.05, (-1.1, 8.2)), (1.75, (0.05, 6.55)), (2.45, (0.55, 5.1)), (2.65, (0.6, 4.95))]
    p, c = standard('e2al47-kick', 'E2AL-047 read: the weak-side helper comes, kick-out', recv_after=after, x2_until=TH + 2.8)
    p.m['O5'].hold(th + 1.0)
    p.lmove('O5', th + 1.05, [p.M((-3.4, 7.4))], 'jog', tag='spaces')
    p.lmove('X5', th + 0.5, [p.M((-1.6, 6.2))], 'shuffle', tag='contains')
    p.lmove('X3', th + 1.75, [p.M((1.35, 4.2))], 'run', tag='helps on the drive')
    p.mark('help', th + 1.75)
    t = r3(th + 2.75)
    p.dribble_to(t - 0.4, 'O2')
    p.hold_to(t, 'O2')
    cc = p.pass_('O2', 'O3', t, style='overhead', mark='p_kick')
    p.lmove('X3', cc - 0.3, [p.M((5.35, 2.2))], 'closeout', tag='long closeout')
    p.shot('O3', r3(cc + 0.55), three=True)
    p.claim(type='open', player='O3', at='shot', min=1.8, says='kick-out: the helper left the corner')
    return reg(p, read='kick')


# ------------------------------------------------------------------------------------------------ ch5: under
def under_shoot():
    th = TH
    after = [(0.45, (-2.4, 9.2)), (0.75, (-2.3, 9.25))]
    p, c = standard('e2al47-under', 'E2AL-047 read: the defender goes under, shoot behind the handoff', recv_after=after,
                    x2_side='under', x2_until=th + 1.7, x2_stances=[(0.0, 'straight'), (0.8, ('help', p_under_spot()))], x5=x5_level)
    p.hold_to(th + 0.95, 'O2')
    p.shot('O2', th + 0.95, three=True)
    p.lmove('X2', th + 1.75, [p.M((-1.85, 8.45))], 'closeout', tag='late')
    p.claim(type='open', player='O2', at='shot', min=1.8, says='under the screen: space behind the handoff')
    return reg(p, read='under')


def p_under_spot():
    return (-1.7, 6.6)


def x5_level(p):
    p.lmove('X5', 0.35, [p.M((-2.75, 7.4))], 'shuffle', dur=1.2, tag='with the ball, up at the level')


def under_rescreen():
    """X2 goes under and meets the receiver on the far side; the giver turns and screens again (a ball screen), the
    receiver attacks back to the left side"""
    th = TH
    after = [(0.5, (-2.1, 9.15)), (0.95, (-1.3, 9.45)), (1.6, (-1.3, 9.45))]
    p, c = standard('e2al47-rescreen', 'E2AL-047 read: under, the giver screens again', recv_after=after,
                    x2_side='under', x2_until=th + 1.5, x2_stances=[(0.0, 'straight'), (0.8, ('help', (-1.0, 7.6))), (th + 0.9, 'onball')], x5=x5_level)
    p.dribble_to(th + 1.65, 'O2')
    # the giver turns and re-sets on X2's left side (stationary before the contact)
    p.m['O5'].hold(th + 0.75)
    rs = p.M((-1.95, 8.45))
    p.lmove('O5', th + 0.8, [rs], 'jog', tag='re-screen')
    p.mark('rescreen', th + 0.8)
    t_set = r3(p.m['O5'].t + 0.1)
    p.set_at('O5', t_set, t_set + 1.4, target='X2', label='rescreen')
    p.lmove('X5', th + 0.5, [p.M((-2.2, 7.1))], 'shuffle', tag='with the giver')
    # the receiver attacks back left: round the re-screen, downhill on the left side
    p.route('O2', [(th + 2.05, (-2.2, 9.35)), (th + 2.45, (-2.95, 8.3)), (th + 2.95, (-2.75, 6.5)), (th + 3.3, (-2.6, 6.0)), (th + 3.45, (-2.6, 6.0))])
    p.chase('X2', 'O2', th + 1.5, th + 2.7, [(th + 1.5, 'ihip')], screens=['O5'], side='over')
    p.lmove('X2', th + 2.75, [p.M((-3.1, 8.0))], 'run', tag='trails over the re-screen')
    p.lmove('X5', th + 2.2, [p.M((-1.45, 4.05))], 'run', tag='drops')
    p.dribble_to(th + 3.25, 'O2')
    p.hold_to(th + 3.7, 'O2')
    p.shot('O2', th + 3.7, three=False)
    p.lmove('X5', th + 3.75, [p.M((-2.3, 5.2))], 'closeout', tag='late')
    p.claim(type='open', player='O2', at='shot', min=1.8, says='re-screen: attack the other way')
    return reg(p, read='rescreen')


PLAYS = [base, early, pullup, roll, kick, under_shoot, under_rescreen]

if __name__ == '__main__':
    only = sys.argv[1:]
    for f in PLAYS:
        if only and f.__name__ not in only:
            continue
        f()
    idx = os.path.join(HERE, 'plays-index.json')
    old = json.load(open(idx)) if os.path.exists(idx) else {}
    old.update(ALL)
    json.dump(old, open(idx, 'w'), indent=1)
    print(len(ALL), 'plays')
