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
    p.lmove('O5', th + 0.78, [p.M((-2.6, 6.2)), p.M((-2.55, 4.1))], 'run', tag='rolls')
    p.mark('roll', th + 0.78)
    p.lmove('X5', th + 0.55, [p.M((-1.85, 6.45)), p.M((-1.75, 3.6))], 'run', tag='stays with the roller')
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


# ------------------------------------------------------------------------------------------------ ch6: switches
def switch_core(pid, title, after, x5_to, t_sw=None, mirror=False, x2_until=None):
    """X2 meets the giver, X5 jumps out on the receiver: the defense switches (X5 -> O2, X2 -> O5)"""
    th = TH
    p, c = standard(pid, title, mirror=mirror, recv_after=after, x2_until=x2_until or th + 0.45)
    p.lmove('X5', t_sw if t_sw is not None else th - 0.3, [p.M(x5_to)], 'run', tag='switches out')
    p.mark('switch', th + 0.05)
    p.guard('X5', 'O2', th + 0.05)
    p.guard('X2', 'O5', th + 0.5)
    return p, c


def switch_slip():
    th = TH
    after = [(0.45, (-2.3, 9.4)), (0.75, (-2.05, 9.35)), (1.2, (-2.05, 9.35))]
    p, c = switch_core('e2al47-slip', 'E2AL-047 switch: the giver slips before the switch is set', after, (-1.3, 8.75), t_sw=th - 0.45)
    p.m['O5'].hold(th + 0.25)
    p.lmove('O5', th + 0.28, [p.M((-2.45, 6.6)), p.M((-1.95, 4.6)), p.M((-1.1, 3.2))], 'run', tag='slips to the rim')
    p.mark('slip', th + 0.28)
    p.lmove('X2', th + 0.55, [p.M((-3.0, 6.6)), p.M((-2.6, 4.4)), p.M((-1.7, 2.75))], 'run', tag='late on the switch')
    p.lmove('X4', th + 1.0, [p.M((-3.1, 2.4))], 'run', tag='late help')
    p.lmove('X3', th + 0.9, [p.M((1.6, 2.7))], 'shuffle', tag='help side')
    p.hold_to(th + 0.6, 'O2')
    cc = p.lead_pass('O2', 'O5', p.catch_on_run('O5', th + 0.5, p.M((-0.5, 1.45)), 2.3), style='bounce', mark='p_slip')
    p.layup('O5', cc, finish=p.M((-0.5, 1.45)))
    p.claim(type='open', player='O5', at='p_slip_c', min=1.0, says='slip before the switch is set')
    return reg(p, read='slip')


def switch_seal(pid='e2al47-seal', title='E2AL-047 switch: small on the big, seal and post feed', mirror=False):
    th = TH
    after = [(0.5, (-2.1, 9.15)), (0.9, (-1.75, 9.05)), (1.25, (-1.75, 9.05)), (1.95, (-3.15, 8.5)), (2.65, (-4.75, 6.55)), (3.05, (-4.85, 6.3))]
    p, c = switch_core(pid, title, after, (-1.35, 8.35), t_sw=th - 0.35, mirror=mirror)
    p.m['O5'].hold(th + 0.45)
    p.lmove('O5', th + 0.5, [p.M((-3.2, 6.1)), p.M((-2.5, 3.05))], 'jog', tag='rolls, seals the small')
    p.mark('seal', th + 1.9)
    p.lmove('X2', th + 0.75, [p.M((-2.3, 7.95)), p.M((-2.15, 6.3)), p.M((-1.8, 3.8))], 'run', tag='small on the big')
    p.lmove('X5', th + 1.25, [p.M((-2.6, 8.0)), p.M((-4.05, 6.2))], 'shuffle', tag='big on the guard')
    p.lmove('X3', th + 1.0, [p.M((1.4, 2.8))], 'shuffle', tag='help side')
    p.dribble_to(th + 2.95, 'O2')
    p.hold_to(th + 3.2, 'O2')
    cc = p.pass_('O2', 'O5', th + 3.2, style='bounce', mark='p_post')
    p.layup('O5', r3(cc + 0.15), finish=p.M((-0.9, 1.5)))
    p.claim(type='open', player='O5', at='layup', min=1.0, says='the seal: the small is behind')
    return reg(p, read='seal')


def switch_drive():
    th = TH
    # V2 (C-047-1): V1 stopped at (0.45, 5.2) INSIDE the lane and restarted from rest (O2 3.04 s in the restricted area).
    # Now the route stops just above the lane and the drive goes straight to the rim with running speed (v_gather 4.0).
    after = [(0.45, (-2.2, 9.5)), (0.95, (-1.05, 9.3)), (1.6, (0.15, 7.75)), (2.25, (0.4, 6.3))]
    p, c = switch_core('e2al47-sdrive', 'E2AL-047 switch: big on the guard, attack right away', after, (-2.05, 8.55), t_sw=th - 0.3)
    p.lmove('X5', th + 0.85, [p.M((-0.85, 7.6)), p.M((-0.55, 5.6)), p.M((-0.4, 3.1))], 'run', vmax=4.6, tag='heavy feet')
    p.m['O5'].hold(th + 0.6)
    p.lmove('O5', th + 0.65, [p.M((-3.6, 7.5))], 'jog', tag='spaces')
    p.lmove('X2', th + 0.9, [p.M((-2.85, 6.75))], 'shuffle', tag='on the big')
    p.lmove('X3', th + 1.7, [p.M((1.8, 2.75))], 'run', tag='late help')
    p.lmove('X4', th + 1.9, [p.M((-1.9, 2.4))], 'run', tag='late help')
    p.dribble_to(r3(th + 2.3), 'O2')
    p.layup('O2', r3(th + 2.3), finish=p.M((0.35, 1.45)), v_gather=4.0)
    p.claim(type='open', player='O2', at='layup', min=1.0, says='attack the big before he is set')
    return reg(p, read='sdrive')


def switch_second():
    """after the switch the giver turns and screens the NEW defender (X5): a second decision"""
    th = TH
    after = [(0.5, (-2.1, 9.15)), (0.95, (-1.3, 9.45)), (1.6, (-1.3, 9.45))]
    p, c = switch_core('e2al47-second', 'E2AL-047 switch: a second screen', after, (-1.0, 8.55), t_sw=th - 0.3)
    p.dribble_to(th + 1.65, 'O2')
    p.m['O5'].hold(th + 0.75)
    p.lmove('O5', th + 0.8, [p.M((-1.85, 8.35))], 'jog', tag='screens again')
    p.mark('second', th + 0.8)
    t_set = r3(p.m['O5'].t + 0.1)
    p.set_at('O5', t_set, t_set + 1.4, target='X5', label='second')
    p.lmove('X2', th + 0.6, [p.M((-2.5, 7.4))], 'shuffle', tag='with the giver')
    p.lmove('X5', th + 0.45, [p.M((-1.0, 8.7))], 'shuffle', tag='on the ball')
    p.route('O2', [(th + 2.05, (-2.2, 9.35)), (th + 2.45, (-2.95, 8.3)), (th + 2.95, (-2.75, 6.5)), (th + 3.3, (-2.6, 6.0)), (th + 3.45, (-2.6, 6.0))])
    p.chase('X5', 'O2', th + 1.5, th + 2.7, [(th + 1.5, 'ihip')], screens=['O5'], side='over')
    p.lmove('X5', th + 2.75, [p.M((-3.1, 8.0))], 'run', tag='trails, a big over a screen')
    p.lmove('X2', th + 2.2, [p.M((-1.45, 4.05))], 'run', tag='drops')
    p.dribble_to(th + 3.25, 'O2')
    p.hold_to(th + 3.7, 'O2')
    p.shot('O2', th + 3.7, three=False)
    p.lmove('X2', th + 3.75, [p.M((-2.3, 5.2))], 'closeout', tag='late')
    p.claim(type='open', player='O2', at='shot', min=1.8, says='second screen: a second decision')
    return reg(p, read='second')


# ------------------------------------------------------------------------------------------------ ch7: fake
def fake(pid='e2al47-fake', title='E2AL-047 the fake handoff: the giver keeps it', mirror=False):
    th = TH
    after = [(0.4, (-2.4, 9.55)), (0.9, (-1.35, 9.6)), (1.3, (-0.9, 9.45))]
    p, c = standard(pid, title, mirror=mirror, recv_after=after, handoff=False, x2_until=th + 1.3,
                    x2_stances=[(0.0, 'straight'), (0.8, 'ihip'), (th - 0.6, ('lock', (-1.6, 10.3)))])
    p.lmove('X5', th - 0.55, [p.M((-3.5, 7.2))], 'shuffle', tag='leans to the handoff')
    p.mark('lean', th - 0.55)
    p.fake('O5', 'O2', th)
    p.lmove('O5', th + 0.3, [p.M((-2.55, 6.95)), p.M((-1.6, 5.2)), p.M((-0.85, 3.85))], 'run', tag='keeps it, attacks the rim')
    p.mark('keep', th + 0.3)
    p.lmove('X5', th + 0.45, [p.M((-3.0, 6.4)), p.M((-2.0, 4.2)), p.M((-1.3, 2.75))], 'run', vmax=4.6, tag='beaten')
    p.lmove('X4', th + 1.4, [p.M((-2.7, 2.3))], 'run', tag='late help')
    p.lmove('X3', th + 1.1, [p.M((1.6, 2.7))], 'shuffle', tag='help side')
    lay(p, 'O5', th + 1.95, (-0.35, 1.45))
    p.claim(type='open', player='O5', at='layup', min=1.0, says='the fake: both defenders jumped the exchange')
    return reg(p, read='fake')


# ------------------------------------------------------------------------------------------------ ch8: backdoor
def backdoor(pid='e2al47-backdoor', title='E2AL-047 the backdoor: beat the denial behind', mirror=False):
    th = TH
    plant = (-4.8, 7.35)
    keys = [(0.15, WING), (0.6, (-5.65, 5.6)), (0.72, (-5.65, 5.6)), (1.3, (-5.0, 6.95)), (th - 0.3, plant),
            (th + 0.48, (-4.3, 5.6)), (th + 0.95, (-3.0, 3.6)), (th + 1.3, (-2.2, 2.75))]
    p, c = standard(pid, title, mirror=mirror, recv_before=keys, recv_after=[], handoff=False, x2_until=0.12)
    p.lmove('X2', 0.2, [p.M((-4.6, 5.9))], 'shuffle', dur=0.5, tag='with his man')
    p.lmove('X2', 0.75, [p.M((-3.95, 6.85)), p.M((-3.8, 8.0))], 'run', dur=1.0, tag='denies the top side')
    p.mark('plant', th - 0.3)
    p.mark('backdoor', th - 0.18)
    p.lmove('X2', th + 0.0, [p.M((-4.35, 6.55)), p.M((-3.2, 4.4)), p.M((-2.0, 2.9))], 'run', vmax=4.7, tag='beaten behind')
    p.lmove('X3', th + 0.5, [p.M((1.3, 2.7))], 'shuffle', tag='help side')
    p.lmove('X5', th + 0.4, [p.M((-2.6, 7.0))], 'shuffle', tag='with the giver')
    cc = p.lead_pass('O5', 'O2', th + 1.1, style='bounce', mark='p_bd')
    p.layup('O2', cc, finish=p.M((-1.0, 1.55)))
    p.claim(type='open', player='O2', at='p_bd_c', min=1.0, says='the backdoor: denial beaten behind')
    return reg(p, read='backdoor')


# ------------------------------------------------------------------------------------------------ ch9: combinations
def combo_pin():
    """pin-down into the handoff: O2 starts low, comes off O4's pin-down and straight into the handoff"""
    lead = 0.75
    th = lead + TH
    tp = (-3.29, 8.91)
    off = {'O2': (-4.1, 1.75), 'O4': (-4.4, 3.2)}
    d0 = {'X2': (-3.55, 2.3), 'X4': (-3.65, 3.85)}
    keys = [(0.2, (-4.1, 1.75)), (1.0, (-5.35, 3.2)), (1.65, (-5.5, 5.45)), (2.1, (-5.1, 6.8)), (th - 0.15, lerp((-5.1, 6.8), tp, 0.7)), (th + TAKE / 2, tp)]
    p, c = standard('e2al47-pin', 'E2AL-047 combination: pin-down into the handoff', lead=lead, off=off, d0=d0, recv_before=keys,
                    x2_until=th + 2.2, x2_screens=('O4', 'O5'), x2_stances=[(0.0, 'straight'), (0.5, 'ihip')],
                    pre_chase=lambda p, th: p.set_at('O4', 0.4, 1.75, target='X2', label='pindown'))
    p.mark('pin', 0.95)
    p.lmove('O4', 1.85, [p.M((-6.95, 1.4))], 'jog', tag='pops to the corner')
    p.lmove('X4', 2.0, [p.M((-4.55, 2.6)), p.M((-5.25, 2.2))], 'shuffle', tag='with the screener')
    p.m['O5'].hold(th + 0.75)
    p.lmove('O5', th + 0.78, [p.M((-2.35, 6.3)), p.M((-1.85, 4.3))], 'run', tag='rolls')
    p.lmove('X5', th + 0.55, [p.M((-1.75, 6.55)), p.M((-1.2, 3.55))], 'run', tag='stays with the roller')
    p.lmove('X4', th + 2.2, [p.M((-2.6, 2.35))], 'run', tag='late help')
    p.lmove('X3', th + 1.35, [p.M((1.6, 2.7))], 'shuffle', tag='help side')
    lay(p, 'O2', th + 2.45, (0.35, 1.45))
    p.lmove('X2', th + 2.5, [p.M((-0.3, 3.3))], 'run', tag='two screens behind')
    p.claim(type='open', player='O2', at='layup', min=1.0, says='two screens in a row: the defender is behind')
    return reg(p, read='pin')


def combo_iverson():
    """Iverson cut across the top (over O4 at the right elbow) into the handoff on the left slot; the big drops: pull-up"""
    lead = 1.5
    th = lead + TH
    tp = (-3.29, 8.91)
    off = {'O2': (4.6, 6.4), 'O1': (-6.95, 1.4), 'O4': (1.95, 6.15)}   # V2 (SYS-1): elbow screener just above the lane (V1 (1.9, 5.85) = in the restricted area 4.8 s)
    d0 = {'X2': (3.95, 5.85), 'X1': (-5.15, 2.45), 'X4': (1.55, 4.95)}
    keys = [(0.35, (4.6, 6.4)), (1.0, (2.65, 6.95)), (1.6, (0.25, 7.0)), (2.3, (-2.45, 6.95)), (3.0, (-4.3, 7.6)), (th - 0.15, lerp((-4.3, 7.6), tp, 0.66)),
            (th + TAKE / 2, tp)]
    after = [(0.55, (-2.05, 9.05)), (1.05, (-1.25, 8.2)), (1.55, (-0.9, 7.1)), (1.7, (-0.9, 7.1))]
    p, c = standard('e2al47-iverson', 'E2AL-047 combination: Iverson cut into the handoff', lead=lead, off=off, d0=d0, recv_before=keys,
                    recv_after=after, x2_until=th + 1.0, x2_screens=('O4', 'O5'), x2_stances=[(0.0, 'straight'), (0.5, 'ihip')], x2_kw={'vmax': 5.6, 'amax': 7.5},
                    x5=lambda p: p.lmove('X5', 0.6, [p.M((-1.9, 6.0))], 'shuffle', dur=1.3, tag='sags below the cut'),
                    pre_chase=lambda p, th: p.set_at('O4', 0.6, 1.9, target='X2', label='iverson'))
    p.mark('iverson', 1.0)
    p.lmove('X2', th + 1.05, [p.M((-1.85, 9.05))], 'shuffle', tag='trails, too late')
    p.lmove('X5', th + 0.35, [p.M((-1.2, 5.2)), p.M((-0.6, 4.1))], 'run', tag='drops deep')
    p.lmove('O5', th + 1.0, [p.M((-3.6, 7.6))], 'jog', tag='spaces (pop)')
    p.lmove('X1', th + 0.6, [p.M((-4.9, 2.9))], 'shuffle', tag='help side')
    p.dribble_to(th + 1.45, 'O2')
    p.hold_to(th + 1.95, 'O2')
    p.shot('O2', th + 1.95, three=False)
    p.lmove('X5', th + 2.0, [p.M((-0.85, 5.5))], 'closeout', tag='late contest')
    p.claim(type='open', player='O2', at='shot', min=1.8, says='two screens: Iverson cut, then the handoff')
    return reg(p, read='iverson')


def combo_double():
    """handoff into a second handoff: O2 takes it, dribbles to the right slot and hands it to O1 coming from the right wing"""
    th = TH
    spot2 = (2.75, 8.15)
    t2 = th + 2.9
    p, c = standard('e2al47-double', 'E2AL-047 combination: one handoff into a second', x2_until=th + 0.85,
                    recv_after=[(0.5, (-2.05, 9.05)), (1.2, (-0.6, 9.3)), (1.95, (1.4, 8.85)), (2.55, spot2), (3.05, spot2)])
    p.dribble_to(r3(t2 - 0.35), 'O2')
    tp2 = p.take_point(spot2, (3.3, 9.1), 0.88)
    keys = [(th - 0.3, (5.25, 6.55)), (t2 - 1.4, (5.75, 5.35)), (t2 - 1.25, (5.75, 5.35)), (t2 - 0.7, (4.95, 6.95)), (t2 - 0.15, lerp((4.95, 6.95), tp2, 0.72)),
            (t2 + TAKE / 2, tp2), (t2 + 0.55, (2.0, 9.05)), (t2 + 1.05, (1.15, 8.25)), (t2 + 1.75, (0.5, 6.4)), (t2 + 2.45, (0.3, 4.45))]
    p.route('O1', keys)
    c2 = p.handoff('O2', 'O1', t2, mark='ho2')
    p.lmove('X2', th + 0.9, [p.M((-0.4, 8.6)), p.M((2.2, 7.3))], 'shuffle', tag='back in front')
    p.ball_side_hip('X1', 'O1', 0.0, t2 + 2.1, screens=['O2'], stances=[(0.0, 'straight'), (t2 - 1.0, 'ihip')])
    p.m['O5'].hold(th + 0.6)
    p.lmove('O5', th + 0.65, [p.M((-3.7, 7.5))], 'jog', tag='spaces')
    p.lmove('X5', th + 0.6, [p.M((-2.6, 6.8))], 'shuffle', tag='with the big')
    p.lmove('X3', t2 + 1.2, [p.M((1.7, 2.75))], 'run', tag='late help')
    p.lmove('X4', t2 + 1.2, [p.M((-2.2, 2.4))], 'run', tag='late help')
    lay(p, 'O1', t2 + 2.75, (-0.35, 1.45))
    p.lmove('X1', t2 + 2.2, [p.M((0.85, 3.35))], 'run', tag='trails')
    p.claim(type='open', player='O1', at='layup', min=1.0, says='second handoff: the advantage gets bigger')
    return reg(p, read='double')


# ------------------------------------------------------------------------------------------------ ch10: mistakes (the right ways reuse the reads)
def rip(p, giver, x, t, toward='O2', mark='steal', fl=0.22):
    """the ball offered loosely toward the receiver (away from the body) and ripped by defender x (hand to hand)"""
    p._pocket_offer(giver, toward, t, fl, 0.2)
    c = p.pass_(giver, x, t, style='handoff', fl=fl, mark=mark)
    p.ball[-1]['intercept'] = True
    return c


def m_ball():
    th = TH
    p, c = standard('e2al47-mball', 'E2AL-047 mistake: poor ball protection', handoff=False, x2_until=th + 1.0,
                    pre_chase=lambda p, th: p.set_at('O5', r3(th - 0.3), r3(th + 1.2), target='X2'),
                    recv_after=[(0.35, (-3.05, 9.2)), (0.7, (-2.75, 9.4)), (1.4, (-2.75, 9.4))],
                    x5=lambda p: p.lmove('X5', 0.35, [p.M((-2.42, 7.42))], 'shuffle', dur=1.2, tag='reaches'))
    p.act('O5', {'type': 'face', 'face': 'O2', 'from': r3(th - 0.8), 'to': r3(th)})
    cc = rip(p, 'O5', 'X5', th, toward='X5', fl=0.26)
    p.mark('error', th)
    p.hold_to(th + 1.1, 'X5')
    return reg(p, mistake='ball', end=th + 1.3)


def m_angle():
    th = TH
    tp = (-3.38, 7.5)
    keys = [(0.15, WING), (0.6, (-5.7, 5.5)), (0.7, (-5.7, 5.5)), (1.3, (-4.7, 7.05)), (th - 0.15, lerp((-4.7, 7.05), tp, 0.75)), (th + TAKE / 2, tp)]
    after = [(0.55, (-2.5, 6.95)), (1.05, (-1.6, 6.9)), (1.4, (-1.4, 6.85)), (1.8, (-1.4, 6.85))]
    p, c = standard('e2al47-mangle', 'E2AL-047 mistake: the flat receiving angle', recv_before=keys, recv_after=after,
                    x2_until=th + 1.8, x2_screens=(), x2_stances=[(0.0, 'straight')],
                    x5=lambda p: p.lmove('X5', 0.35, [p.M((-2.4, 5.3))], 'shuffle', dur=1.2, tag='in the drop'))
    p.mark('error', th)
    p.dribble_to(th + 1.4, 'O2', hand=1)
    p.hold_to(th + 1.8, 'O2')
    return reg(p, mistake='angle', end=th + 2.2)


def m_moving():
    th = TH
    def lean(p, th):
        p.lmove('O5', th + 0.3, [p.M((-3.05, 8.22))], 'shuffle', dur=0.19, tag='moves into the defender')
    p, c = standard('e2al47-mmoving', 'E2AL-047 mistake: the moving screen', ho_legal=False, pre_chase=lean,
                    recv_after=[(0.55, (-2.05, 9.05)), (1.0, (-1.5, 8.7)), (1.3, (-1.45, 8.65))], x2_until=th + 1.2)
    p.mark('error', th + 0.25)
    p.mark('foul', th + 0.45)
    p.hold_to(th + 1.4, 'O2')
    return reg(p, mistake='moving', end=th + 1.9)


def m_spacing():
    th = TH
    off = {'O4': (-3.3, 3.4), 'O1': (2.1, 7.4)}
    d0 = {'X4': (-2.6, 3.05), 'X1': (1.6, 6.75)}
    after = [(0.55, (-2.05, 9.05)), (1.05, (-1.2, 8.25)), (1.65, (-0.75, 6.85)), (1.95, (-0.75, 6.8)), (2.6, (-0.75, 6.8))]
    p, c = standard('e2al47-mspacing', 'E2AL-047 mistake: no weak-side spacing', off=off, d0=d0, recv_after=after, x2_until=th + 2.4)
    p.lmove('X4', th + 0.9, [p.M((-1.25, 5.3))], 'run', tag='one helper guards two')
    p.lmove('X1', th + 0.9, [p.M((0.65, 6.2))], 'shuffle', tag='helps')
    p.mark('error', th + 1.1)
    p.dribble_to(th + 1.9, 'O2')
    p.hold_to(th + 2.6, 'O2')
    return reg(p, mistake='spacing', end=th + 2.9)


def m_force():
    th = TH
    keys = [(0.15, WING), (0.6, (-5.7, 5.5)), (0.7, (-5.7, 5.5)), (1.3, (-5.0, 6.95)), (th - 0.05, (-4.0, 7.6)), (th + 0.3, (-3.8, 7.75)), (th + 1.0, (-3.8, 7.75))]
    p, c = standard('e2al47-mforce', 'E2AL-047 mistake: forcing the handoff against a denial', recv_before=keys, recv_after=[], handoff=False, x2_until=0.12)
    p.lmove('X2', 0.2, [p.M((-4.6, 5.9))], 'shuffle', dur=0.5, tag='with his man')
    p.lmove('X2', 0.55, [p.M((-3.6, 6.9)), p.M((-3.5, 8.8))], 'run', dur=1.25, tag='denies the top side')
    p.act('O5', {'type': 'face', 'face': 'O2', 'from': r3(th - 0.8), 'to': r3(th)})
    cc = rip(p, 'O5', 'X2', th, toward='X2', fl=0.25)
    p.mark('error', th)
    p.hold_to(th + 1.1, 'X2')
    return reg(p, mistake='force', end=th + 1.3)


def m_predet():
    th = TH
    after = [(0.55, (-2.05, 9.05)), (1.05, (-1.5, 8.2)), (1.5, (-1.5, 7.85)), (2.3, (-1.5, 7.85))]
    p, c = standard('e2al47-mpredet', 'E2AL-047 mistake: the predetermined drive', recv_after=after, x2_until=th + 1.5)
    p.lmove('X2', th + 1.55, [p.M((-2.25, 8.55))], 'shuffle', tag='trails')
    p.lmove('X5', th + 0.3, [p.M((-0.75, 7.3))], 'run', tag='steps up to the ball')
    p.guard('X5', 'O2', th + 0.4)
    p.m['O5'].hold(th + 0.45)
    p.lmove('O5', th + 0.5, [p.M((-2.7, 6.6)), p.M((-2.3, 5.0)), p.M((-1.6, 3.5))], 'run', tag='rolls, open')
    p.lmove('X4', th + 1.4, [p.M((-2.9, 2.4))], 'run', tag='late')
    p.mark('error', th + 1.1)
    p.dribble_to(th + 1.6, 'O2', hand=-1)
    p.hold_to(th + 2.3, 'O2')
    p.claim(type='open', player='O5', at='error', min=1.8, says='the roller was open')
    return reg(p, mistake='predet', end=th + 2.6)


# ------------------------------------------------------------------------------------------------ ch11: four game possessions (right slot)
def g1():
    return base('e2al47-g1', 'E2AL-047 game 1: the standard handoff', mirror=True)


def g2():
    return switch_seal('e2al47-g2', 'E2AL-047 game 2: against a switch, seal', mirror=True)


def g3():
    return fake('e2al47-g3', 'E2AL-047 game 3: the fake handoff', mirror=True)


def g4():
    return backdoor('e2al47-g4', 'E2AL-047 game 4: the backdoor', mirror=True)


PLAYS = [base, early, pullup, roll, kick, under_shoot, under_rescreen, switch_slip, switch_seal, switch_drive, switch_second, fake, backdoor,
         combo_pin, combo_iverson, combo_double, m_ball, m_angle, m_moving, m_spacing, m_force, m_predet, g1, g2, g3, g4]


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
