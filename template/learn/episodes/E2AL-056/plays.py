#!/usr/bin/env python3
"""E2A LEARN 056 - DEFENDING THE DRIBBLE HANDOFF: every play of the lesson (game speed; the edit remaps time).
Defensive counterpart of E2AL-047 (same kit, same alignment, same handoff mechanics).

Kit: learn/lib/dho.py (DHOPlay on stagger / offball / spacing / mankit / playkit) + learn/lib/dhodef.py (coverages).
  O5 giver (the big, ball at the top) . O2 receiver (left wing) . O1 right wing . O3 right corner . O4 left corner
  X5 on the giver . X2 on the receiver . X1 / X3 / X4 in help (X3 = the low man). Games: mirror=True (right slot).

  python3 learn/episodes/E2AL-056/plays.py        -> template/tactical/plays/e2al56-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3  # noqa: E402
from dho import standard, WING, T_HO, TAKE, lerp  # noqa: E402
from dhodef import TH, call, x5_drop, x5_stepup, x5_hedge, x5_open, x5_level, lay  # noqa: E402

ALL = {}


ENGINE = {'v33legs': True}   # V3 (owner review 20 Dec, legs): opt-in v33 leg fix (braking cadence, reach, pivots, defender footwork)


# V3 (owner review 20 Dec, 0:38 / 0:42 "sells down"): the receiver's sell is two drop steps DOWN while he keeps watching
# the ball (backpedal footwork facing the ball), a plant, then the push UP toward the giver. Before, the engine turned his
# back to the ball to "run" the 1 m sell and turned 180 deg again at the plant (feet twisted 165-179 deg, pelvis sank).
SELLS = {'e2al56-cdouble': {'O2': [(0.1, 0.72)], 'O1': [(1.62, 3.42)]}}
SELL_DEFAULT = {'O2': [(0.1, 0.72)]}


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    fn = os.path.join(HERE, '..', '..', '..', 'tactical', 'plays', p.pid + '.json')
    d = json.load(open(fn))
    d.update(ENGINE)
    d['v33pieces'] = {k: [{'a': a, 'b': b, 'mode': 'backpedal'} for a, b in v] for k, v in SELLS.get(p.pid, SELL_DEFAULT).items()}
    json.dump(d, open(fn, 'w'), indent=1)
    return p


# ------------------------------------------------------------------------------------------------ V3 chase-over recovery
RIMP = (0.0, 1.575)


def _gs(q, gap):
    """goal-side spot: gap m from the attacker toward the rim"""
    dx, dy = RIMP[0] - q[0], RIMP[1] - q[1]
    n = (dx * dx + dy * dy) ** 0.5 or 1.0
    return (q[0] + dx / n * gap, q[1] + dy / n * gap)


def recover_front(p, x, o, t0, t1, giver='O5', gap=0.95, t_mid=0.34, t_meet=0.78, lag=0.22, mid_f=0.5):
    """V3 (owner review 20 Dec, 1:02 / 1:16 / 1:19): once the chaser is over the handoff (past the giver's body at t0) he
    runs the SHORTEST line back to a spot between his man and the rim: through the gap between the receiver and the giver
    (never through either body), goal-side at t0 + t_meet, then he stays goal-side (gap m, reaction lag) until t1.
    Before: follow() kept him behind the receiver and the body push made him loop around him to get in front."""
    mv = p.m[x]
    mv.followed = False
    tm = t0 + t_mid
    a, g = p.pos(o, tm), p.pos(giver, tm)
    mid = (a[0] + (g[0] - a[0]) * mid_f, a[1] + (g[1] - a[1]) * mid_f)
    keys = [(r3(tm), mid), (r3(t0 + t_meet), _gs(p.pos(o, t0 + t_meet - lag * 0.5), gap))]
    t = t0 + t_meet + 0.15
    while t < t1 - 1e-6:
        keys.append((r3(t), _gs(p.pos(o, max(t0, t - lag)), gap)))
        t += 0.15
    keys.append((r3(t1), _gs(p.pos(o, t1 - lag), gap)))
    p.timed(x, keys)
    p.mark('front', t0 + t_meet)
    return keys


# ------------------------------------------------------------------------------------------------ ch1: the problem (offense wins)
def problem(pid='e2al56-problem', title='E2AL-056 the defensive problem: the trail defender is behind, layup', mirror=False):
    p, c = standard(pid, title, mirror=mirror, x2_until=TH + 2.2, x5=x5_drop)
    th = TH
    p.m['O5'].hold(th + 0.75)
    p.lmove('O5', th + 0.78, [p.M((-2.6, 6.2)), p.M((-2.55, 4.1))], 'run', tag='rolls')
    p.mark('roll', th + 0.78)
    p.lmove('X5', th + 0.55, [p.M((-1.85, 6.45)), p.M((-1.75, 3.6))], 'run', tag='stays with the roller')
    p.lmove('X4', th + 2.2, [p.M((-2.6, 2.35))], 'run', tag='late help')
    p.lmove('X3', th + 1.35, [p.M((1.6, 2.7))], 'shuffle', tag='help side')
    lay(p, 'O2', th + 2.45, (0.35, 1.45))
    p.lmove('X2', th + 2.5, [p.M((-0.3, 3.3))], 'run', tag='too late')
    p.claim(type='open', player='O2', at='layup', min=1.0, says='the trail defender is behind the play')
    return reg(p, cov='problem')


# ------------------------------------------------------------------------------------------------ ch2 + ch3: chase over (contained)
CONTAIN = [(0.55, (-2.05, 9.05)), (1.05, (-1.45, 8.55)), (1.5, (-1.15, 8.55)), (2.1, (-1.35, 9.05)), (2.5, (-1.5, 9.3))]


def over(pid='e2al56-over', title='E2AL-056 coverage 1: chase over the top, the big steps up, contained', mirror=False, finish='reverse'):
    th = TH
    p, c = standard(pid, title, mirror=mirror, recv_after=CONTAIN, x2_until=th + 0.95, x5=lambda p: x5_stepup(p, hold=0.8),
                    x2_stances=[(0.0, 'straight'), (0.8, 'ihip')])
    call(p, 'X2', 'HANDOFF!', 0.7)
    call(p, 'X5', 'OVER!', 1.0)
    p.mark('squeeze', th + 0.05)
    recover_front(p, 'X2', 'O2', th + 0.95, th + 3.2)
    # the giver: holds the screen, then pops; X5 back to him
    p.m['O5'].hold(th + 1.15)
    p.lmove('O5', th + 1.2, [p.M((-4.1, 8.0))], 'jog', tag='pops')
    p.lmove('X5', th + 0.82, [p.M((-2.5, 7.35)), p.M((-3.45, 7.15))], 'run', tag='back to the giver (the chaser is over)')
    p.mark('recover', th + 0.82)
    p.lmove('X3', th + 0.9, [p.M((1.7, 2.75))], 'shuffle', tag='help side')
    p.lmove('X4', th + 0.9, [p.M((-4.6, 2.6))], 'shuffle', tag='low, connected')
    p.dribble_to(th + 2.45, 'O2')
    if finish == 'reverse':
        p.hold_to(th + 2.6, 'O2')
        cc = p.pass_('O2', 'O5', th + 2.6, style='chest', mark='p_back')
        p.hold_to(r3(cc + 0.9), 'O5')
        p.lmove('X5', cc - 0.35, [p.M((-3.75, 7.2))], 'closeout', tag='closes out')
    else:   # game: contested pull-up
        p.hold_to(th + 2.75, 'O2')
        p.shot('O2', th + 2.75, three=False, make=False) if False else p.miss('O2', th + 2.75, hit=0.16)
        p.mark('contest', th + 2.75)
    return reg(p, cov='over')


# ------------------------------------------------------------------------------------------------ ch4: under
def under_good():
    th = TH
    after = [(0.55, (-2.05, 9.05)), (1.0, (-1.55, 8.75)), (1.5, (-1.35, 8.8)), (2.1, (-1.6, 9.35))]
    p, c = standard('e2al56-under', 'E2AL-056 coverage 2: under the handoff, met on the other side', recv_after=after, x2_side='under',
                    x2_until=th + 0.85, x2_stances=[(0.0, 'straight'), (0.75, ('help', (-1.75, 7.0)))], x5=x5_open)
    call(p, 'X2', 'HANDOFF!', 0.7)
    call(p, 'X5', 'UNDER!', 1.0)
    p.follow('X2', 'O2', th + 0.85, th + 3.0, 'onball')
    p.mark('meet', th + 0.9)
    p.m['O5'].hold(th + 1.1)
    p.lmove('O5', th + 1.15, [p.M((-4.1, 8.1))], 'jog', tag='pops')
    p.lmove('X5', th + 1.1, [p.M((-3.5, 7.2))], 'shuffle', tag='with the giver')
    p.lmove('X3', th + 0.9, [p.M((1.7, 2.75))], 'shuffle', tag='help side')
    p.dribble_to(th + 2.5, 'O2')
    p.hold_to(th + 2.9, 'O2')
    return reg(p, cov='under', end=th + 3.1)


def under_shoot(pid='e2al56-ushoot', title='E2AL-056 under vs a dangerous shooter: the three behind the handoff', mirror=False):
    th = TH
    after = [(0.45, (-2.4, 9.2)), (0.75, (-2.3, 9.25))]
    p, c = standard(pid, title, mirror=mirror, recv_after=after, x2_side='under', x2_until=th + 0.95,
                    x2_stances=[(0.0, 'straight'), (0.8, ('help', (-1.7, 6.6)))], x5=x5_open)
    # V3 (owner review 20 Dec, chapter 4: X2's legs under the handoff): once he is under, he settles on the other side (one
    # path, then a set stance) instead of a follow that kept shuffling back and forth in the help spot
    p.lmove('X2', th + 0.97, [p.M((-1.95, 7.55))], 'run', dur=0.55, tag='under the handoff, waits on the other side')
    p.hold_to(th + 0.95, 'O2')
    p.shot('O2', th + 0.95, three=True)
    p.lmove('X2', th + 1.75, [p.M((-1.85, 8.45))], 'closeout', tag='late')
    p.claim(type='open', player='O2', at='shot', min=1.8, says='under the screen: space behind the handoff')
    return reg(p, cov='under-shoot')


# ------------------------------------------------------------------------------------------------ ch5: switch
DROP_X2 = (-2.85, 7.2)   # between the giver (planted at the left slot) and the rim, 0.9 m off him

def switch_core(pid, title, after, x5_to=(-1.4, 8.55), t_sw=None, mirror=False, x2_until=None):
    """X5 jumps out on the receiver, X2 takes the giver: the defense switches (X5 -> O2, X2 -> O5).
    V3 (owner review 20 Dec, chapter 5): X2 ANTICIPATES the switch. Once the call is made he stops chasing the receiver
    into the giver's body and drops a step back to the giver's rim side, so he is already between his new man and the rim
    when the giver rolls (no recovery from behind). Marks: drop (he starts the step back), dropped (in position)."""
    th = TH
    p, c = standard(pid, title, mirror=mirror, recv_after=after, x2_until=0.12, x5=lambda p: x5_drop(p, dur=1.05))
    p.lmove('X2', 0.2, [p.M((-4.75, 5.75))], 'shuffle', dur=0.5, tag='with his man (the sell)')
    p.route('X2', [(1.2, (-4.6, 6.1)), (1.55, (-3.8, 6.7)), (th + 0.05, DROP_X2), (th + 0.45, DROP_X2)])
    p.mark('drop', 1.2)
    p.mark('dropped', th + 0.05)
    p.lmove('X5', t_sw if t_sw is not None else th - 0.45, [p.M(x5_to)], 'run', tag='switches out')
    p.mark('switch', th + 0.05)
    p.guard('X5', 'O2', th + 0.05)
    p.guard('X2', 'O5', th + 0.5)
    call(p, 'X5', 'SWITCH!', 0.95)
    return p, c


def switch_good(pid='e2al56-switch', title='E2AL-056 coverage 3: switch the handoff, contain the first step', mirror=False, finish='hold'):
    th = TH
    after = [(0.5, (-2.15, 9.1)), (1.0, (-1.7, 8.95)), (1.5, (-1.55, 9.2)), (2.2, (-1.2, 9.6)), (2.7, (-0.9, 9.7))]
    p, c = switch_core(pid, title, after, mirror=mirror)
    call(p, 'X2', 'HANDOFF!', 0.7)
    p.follow('X5', 'O2', th + 0.4, th + 3.4, 'onball')
    p.mark('contain', th + 0.6)
    p.m['O5'].hold(th + 0.55)
    p.lmove('O5', th + 0.6, [p.M((-2.85, 6.4)), p.M((-2.6, 5.1))], 'jog', tag='rolls')
    p.follow('X2', 'O5', th + 0.5, th + 3.4, 'onball')
    p.lmove('X3', th + 0.9, [p.M((1.5, 2.8))], 'shuffle', tag='help side')
    p.dribble_to(th + 2.75, 'O2')
    if finish == 'hold':
        p.hold_to(th + 3.2, 'O2')
        return reg(p, cov='switch', end=th + 3.4)
    p.hold_to(th + 2.95, 'O2')    # game: a tough contested jumper
    p.miss('O2', th + 2.95, hit=0.18)
    p.mark('contest', th + 2.95)
    return reg(p, cov='switch')


def switch_post():
    """after the switch the giver rolls to post up the small; X2 fronts, the low man (X3) sits behind: no entry"""
    th = TH
    after = [(0.5, (-2.15, 9.1)), (1.0, (-2.4, 9.25)), (1.6, (-2.9, 9.35)), (2.6, (-3.6, 9.1)), (3.2, (-3.75, 9.0))]
    p, c = switch_core('e2al56-spost', 'E2AL-056 switch risk: small on the big, front the post, help behind', after)
    p.follow('X5', 'O2', th + 0.4, th + 4.0, 'onball')
    p.m['O5'].hold(th + 0.5)
    p.lmove('O5', th + 0.55, [p.M((-3.1, 6.3)), p.M((-2.75, 3.5))], 'jog', tag='rolls to post the small')
    p.mark('post', th + 2.0)
    p.follow('X2', 'O5', th + 0.5, th + 4.0, stances=[(th + 0.5, 'onball'), (th + 1.5, 'deny')])
    p.mark('front', th + 1.9)
    p.lmove('X3', th + 1.3, [p.M((0.55, 2.45))], 'run', tag='low man behind the post')
    p.mark('help', th + 1.3)
    p.lmove('X1', th + 1.5, [p.M((2.6, 5.1))], 'shuffle', tag='splits')
    p.dribble_to(th + 3.0, 'O2')
    p.hold_to(th + 3.6, 'O2')
    return reg(p, cov='switch-post', end=th + 4.0)


# ------------------------------------------------------------------------------------------------ ch6: show / hedge
def hedge(pid='e2al56-hedge', title='E2AL-056 coverage 4: hedge, recover, the low man tags the roller', mirror=False, recover=True):
    th = TH
    after = [(0.55, (-3.05, 9.5)), (1.05, (-2.55, 10.3)), (1.55, (-1.85, 10.65)), (2.1, (-1.4, 10.6)), (2.7, (-1.05, 10.3))]
    p, c = standard(pid, title, mirror=mirror, recv_after=after, x2_until=th + 0.8, x5=x5_hedge)
    call(p, 'X2', 'HANDOFF!', 0.7)
    call(p, 'X5', 'SHOW!', 1.0)
    p.mark('show', th - 0.1)
    if recover:
        p.follow('X2', 'O2', th + 0.8, th + 3.6, 'onball')
    else:
        p.lmove('X2', th + 0.85, [p.M((-2.9, 10.35))], 'shuffle', tag='trails behind')
    p.mark('front', th + 1.1)
    p.m['O5'].hold(th + 0.55)
    p.lmove('O5', th + 0.6, [p.M((-2.85, 6.2)), p.M((-2.0, 4.1)), p.M((-1.3, 3.0))], 'run', tag='rolls')
    p.mark('roll', th + 0.6)
    if recover:
        p.lmove('X5', th + 0.75, [p.M((-2.3, 7.4)), p.M((-1.9, 4.6)), p.M((-1.45, 3.75))], 'run', vmax=5.6, tag='recovers to the roller')
        p.mark('recover', th + 0.75)
        p.lmove('X3', th + 0.4, [p.M((0.8, 2.7))], 'run', tag='tags the roller')
        p.mark('tag', th + 0.9)
        p.lmove('X3', th + 1.2, [p.M((4.5, 2.3))], 'run', tag='back home')
        p.mark('home', th + 1.9)
        p.lmove('X1', th + 0.6, [p.M((2.3, 5.1))], 'shuffle', tag='sinks')
        p.lmove('X1', th + 2.0, [p.M((3.9, 5.7))], 'shuffle', tag='back home')
        p.dribble_to(th + 2.9, 'O2')
        p.hold_to(th + 3.3, 'O2')
        return reg(p, cov='hedge', end=th + 3.5)
    # MISTAKE: the hedge stays out, nobody tags: the roller is free
    p.lmove('X5', th + 0.9, [p.M((-1.25, 9.75))], 'shuffle', tag='stays out')
    p.lmove('X5', th + 1.9, [p.M((-1.9, 7.6))], 'run', tag='too late')
    p.lmove('X3', th + 1.2, [p.M((2.6, 2.4))], 'shuffle', tag='stays home')
    p.mark('error', th + 1.2)
    p.dribble_to(th + 1.45, 'O2')
    p.hold_to(th + 1.6, 'O2')
    cc = p.pass_('O2', 'O5', th + 1.6, style='overhead', lead=True, mark='p_roll')
    p.layup('O5', cc, finish=p.M((-0.45, 1.4)))
    p.claim(type='open', player='O5', at='p_roll_c', min=1.2, says='nobody recovered to the roller')
    return reg(p, cov='hedge-norecover')


def g3_slip(pid='e2al56-g3', title='E2AL-056 game 3: hedge, the giver slips behind it, the low man is late', mirror=True):
    th = TH
    after = [(0.55, (-3.05, 9.5)), (1.05, (-2.6, 10.25)), (1.35, (-2.45, 10.35)), (1.6, (-2.45, 10.35))]
    p, c = standard(pid, title, mirror=mirror, recv_after=after, x2_until=th + 0.8, x5=x5_hedge)
    call(p, 'X5', 'SHOW!', 1.0)
    p.mark('show', th - 0.1)
    p.follow('X2', 'O2', th + 0.8, th + 3.0, 'onball')
    p.m['O5'].hold(th + 0.3)
    p.lmove('O5', th + 0.33, [p.M((-2.6, 6.4)), p.M((-1.9, 4.6)), p.M((-1.0, 3.1))], 'run', tag='slips early')
    p.mark('slip', th + 0.33)
    p.lmove('X5', th + 0.8, [p.M((-2.6, 7.5)), p.M((-2.65, 5.0)), p.M((-2.3, 3.9)), p.M((-2.0, 3.2))], 'run', vmax=5.6, tag='recovers, late')
    p.lmove('X3', th + 1.15, [p.M((0.6, 2.5))], 'run', tag='low man, late')
    p.mark('late', th + 1.15)
    p.hold_to(th + 1.25, 'O2')
    cc = p.lead_pass('O2', 'O5', p.catch_on_run('O5', th + 1.0, p.M((-0.5, 1.45)), 2.3), style='overhead', mark='p_slip')
    p.layup('O5', cc, finish=p.M((-0.5, 1.45)))
    p.claim(type='open', player='O5', at='p_slip_c', min=1.0, says='slip behind the hedge: the low man is late')
    return reg(p, cov='g-hedge')


# ------------------------------------------------------------------------------------------------ ch7: deny
def deny(pid='e2al56-deny', title='E2AL-056 coverage 5: deny the handoff, the low man takes the backdoor', mirror=False):
    """empty ball-side corner (O4 in the weak-side dunker spot, X4 = the low man in the lane). X2 denies the top side,
    the receiver cuts backdoor, X4 steps in front of the cutter; X5 pressures the ball: no pass, the giver resets"""
    th = TH
    plant = (-4.8, 7.35)
    keys = [(0.15, WING), (0.6, (-5.65, 5.6)), (0.72, (-5.65, 5.6)), (1.3, (-5.0, 6.95)), (th - 0.3, plant),
            (th + 0.48, (-4.3, 5.6)), (th + 0.95, (-3.1, 3.75)), (th + 1.35, (-2.75, 3.25)), (th + 1.7, (-2.95, 3.0)),
            (th + 2.5, (-4.7, 2.2)), (th + 3.1, (-5.6, 1.8))]
    off = {'O4': (2.9, 0.95)}
    d0 = {'X4': (1.45, 2.05)}
    p, c = standard(pid, title, mirror=mirror, recv_before=keys, recv_after=[], handoff=False, x2_until=0.12, off=off, d0=d0,
                    roles={'O4': 'Weak-side dunker', 'X4': 'Low man'},
                    x5=lambda p: p.lmove('X5', 0.35, [p.M((-2.6, 7.3))], 'shuffle', dur=1.2, tag='pressures the ball'))
    p.lmove('X2', 0.2, [p.M((-4.6, 5.9))], 'shuffle', dur=0.5, tag='with his man')
    p.lmove('X2', 0.75, [p.M((-3.95, 6.85)), p.M((-3.8, 8.0))], 'run', dur=1.0, tag='denies the top side')
    p.mark('deny', 1.0)
    call(p, 'X2', 'DENY!', 0.9)
    p.lmove('X4', 0.4, [p.M((0.95, 2.35))], 'shuffle', dur=0.9, tag='low man in the lane')
    p.mark('lowman', 1.0)
    p.mark('backdoor', th - 0.18)
    p.lmove('X2', th + 0.0, [p.M((-4.35, 6.55)), p.M((-3.35, 4.6)), p.M((-3.2, 3.9))], 'run', vmax=4.7, tag='trails the cut')
    p.lmove('X4', th + 0.35, [p.M((-1.85, 2.75))], 'run', tag='steps in front of the cutter')
    p.mark('stepin', th + 1.0)
    call(p, 'X4', 'BACKDOOR!', th + 0.15, dur=1.2)
    p.lmove('X4', th + 2.0, [p.M((0.9, 2.2))], 'shuffle', tag='back to the lane')
    p.lmove('X2', th + 1.7, [p.M((-4.2, 2.9))], 'shuffle', tag='with his man')
    p.hold_to(th + 1.3, 'O5')
    p.dribble_to(th + 3.0, 'O5')
    p.lmove('O5', th + 1.35, [p.M((-1.6, 8.9))], 'jog', tag='resets')
    p.follow('X5', 'O5', th + 1.4, th + 3.2, 'onball')
    return reg(p, cov='deny', end=th + 3.3)


def g4_deny():
    p = deny('e2al56-g4', 'E2AL-056 game 4: deny, backdoor, the low man steps in front', mirror=True)
    return p


# ------------------------------------------------------------------------------------------------ ch8: fake
def fake_bad(pid='e2al56-fakebad', title='E2AL-056 the defenders jump the exchange: the giver keeps it', mirror=False):
    th = TH
    after = [(0.4, (-2.4, 9.55)), (0.9, (-1.35, 9.6)), (1.3, (-0.9, 9.45))]
    p, c = standard(pid, title, mirror=mirror, recv_after=after, handoff=False, x2_until=th + 1.3, x5=lambda p: x5_drop(p, dur=0.95),
                    x2_stances=[(0.0, 'straight'), (0.8, 'ihip'), (th - 0.6, ('lock', (-1.6, 10.3)))])
    # V3 (owner review 20 Dec, 2:50): the giver's defender GUESSES THE SWITCH. He calls it and jumps out toward the receiver's
    # path above the giver (where a switch meets the receiver), so he is committed when the giver pulls the ball back; the giver
    # keeps it and attacks the space X5 left (down the lane side, away from X5: no body goes through another).
    p.route('X5', [(th - 0.12, (-1.8, 7.95)), (th + 0.18, (-1.85, 8.65)), (th + 0.42, (-1.9, 8.8))])
    call(p, 'X5', 'SWITCH!', th - 0.5, dur=0.9)
    p.mark('lean', th - 0.45)
    p.mark('jump', th - 0.6)
    p.fake('O5', 'O2', th)
    p.lmove('O5', th + 0.25, [p.M((-2.6, 6.95)), p.M((-1.7, 5.2)), p.M((-0.85, 3.85))], 'run', tag='keeps it, attacks the space')
    p.mark('keep', th + 0.25)
    p.lmove('X5', th + 0.5, [p.M((-1.7, 7.9)), p.M((-1.45, 5.7)), p.M((-1.3, 3.6))], 'run', vmax=4.0, tag='committed to the switch: beaten')
    p.lmove('X4', th + 1.4, [p.M((-2.7, 2.3))], 'run', tag='late help')
    p.lmove('X3', th + 1.1, [p.M((1.6, 2.7))], 'shuffle', tag='help side')
    lay(p, 'O5', th + 1.95, (-0.35, 1.45))
    p.claim(type='open', player='O5', at='layup', min=1.0, says='the fake: both defenders jumped the exchange')
    return reg(p, cov='fake-bad')


def fake_good():
    """X2 stays a step off (no guess), X5 between the giver and the rim: the fake gains nothing, the drive is contained"""
    th = TH
    after = [(0.45, (-2.75, 9.6)), (0.95, (-2.6, 10.05)), (1.6, (-3.0, 10.1)), (2.3, (-3.6, 9.7)), (2.7, (-3.75, 9.55))]
    p, c = standard('e2al56-fakegood', 'E2AL-056 the fake handoff, defended: react to the ball', recv_after=after, handoff=False,
                    x2_until=0.12, x5=lambda p: p.lmove('X5', 0.35, [p.M((-2.45, 7.2))], 'shuffle', dur=1.2, tag='between the giver and the rim'))
    p.lmove('X2', 0.2, [p.M((-4.6, 5.9))], 'shuffle', dur=0.5, tag='with his man')
    p.route('X2', [(1.3, (-4.35, 6.4)), (th - 0.2, (-4.1, 7.45)), (th + 0.3, (-4.0, 8.05)), (th + 0.5, (-4.0, 8.05))])
    p.mark('stepoff', th - 0.2)
    call(p, 'X2', 'HANDOFF!', 0.7)
    p.fake('O5', 'O2', th)
    p.mark('read', th)
    p.follow('X2', 'O2', th + 0.5, th + 3.3, 'straight')
    p.dribble_to(th + 2.2, 'O5')
    p.lmove('O5', th + 0.3, [p.M((-2.45, 7.05)), p.M((-2.0, 6.25))], 'run', tag='keeps it, drives')
    p.mark('keep', th + 0.3)
    p.follow('X5', 'O5', th + 0.25, th + 3.3, 'onball')
    p.mark('contain', th + 1.0)
    p.lmove('O5', th + 1.35, [p.M((-2.6, 6.75))], 'shuffle', tag='stopped, backs out')
    p.lmove('X3', th + 0.6, [p.M((1.4, 2.8))], 'shuffle', tag='help side')
    p.lmove('X4', th + 0.6, [p.M((-4.4, 2.7))], 'shuffle', tag='low, connected')
    p.hold_to(th + 2.45, 'O5')
    cc = p.pass_('O5', 'O2', th + 2.45, style='chest', mark='p_out')
    p.hold_to(r3(cc + 0.6), 'O2')
    return reg(p, cov='fake-good')


# ------------------------------------------------------------------------------------------------ ch9: consecutive actions
def c_rescreen():
    """handoff -> the giver screens again the other way (pick and roll): X2 stays high both times, X5 stays level"""
    th = TH
    after = [(0.5, (-2.1, 9.15)), (0.95, (-1.3, 9.45)), (1.9, (-1.3, 9.45))]
    p, c = standard('e2al56-crescreen', 'E2AL-056 consecutive: handoff into a re-screen, call it again', recv_after=after,
                    x2_until=th + 1.5, x2_stances=[(0.0, 'straight'), (0.8, 'ihip'), (th + 0.9, 'onball')], x5=x5_stepup)
    call(p, 'X2', 'HANDOFF!', 0.7)
    p.dribble_to(th + 1.95, 'O2')
    p.m['O5'].hold(th + 1.15)
    rs = p.M((-2.05, 8.7))
    p.lmove('O5', th + 1.2, [rs], 'jog', tag='screens again')
    p.mark('rescreen', th + 1.2)
    t_set = r3(p.m['O5'].t + 0.1)
    p.set_at('O5', t_set, t_set + 1.4, target='X2', label='rescreen')
    call(p, 'X5', 'SCREEN AGAIN!', t_set - 0.3)
    p.lmove('X5', th + 1.2, [p.M((-2.45, 7.35))], 'shuffle', tag='level with the screen')
    p.route('O2', [(th + 2.35, (-2.0, 9.6)), (th + 2.75, (-2.8, 9.4)), (th + 3.2, (-3.25, 9.15)), (th + 3.8, (-3.65, 9.4))])
    p.chase('X2', 'O2', th + 1.5, th + 2.9, [(th + 1.5, 'ihip')], screens=['O5'], side='over')
    p.mark('level', th + 2.6)
    p.lmove('X5', th + 2.3, [p.M((-3.05, 7.75))], 'shuffle', tag='at the level, contains')
    p.follow('X2', 'O2', th + 2.9, th + 4.2, 'onball')
    p.lmove('O5', th + 2.9, [p.M((-1.7, 6.6)), p.M((-1.45, 4.7))], 'run', tag='rolls')
    p.lmove('X5', th + 3.0, [p.M((-2.55, 6.5)), p.M((-2.2, 4.55))], 'run', tag='back to the roller')
    p.lmove('X3', th + 2.8, [p.M((0.7, 2.8))], 'run', tag='tags')
    p.dribble_to(th + 3.8, 'O2')
    p.hold_to(th + 4.2, 'O2')
    return reg(p, cov='rescreen', end=th + 4.4)


def c_backdoor():
    """handoff and drive; the ball-side corner (O4) cuts backdoor on the baseline: X4 keeps vision and beats him to the
    spot, the low man X3 steps up to the rim side; no pass, the cutter clears back out"""
    th = TH
    p, c = standard('e2al56-cbackdoor', 'E2AL-056 consecutive: backdoor after the handoff, keep vision', recv_after=CONTAIN,
                    x2_until=th + 0.95, x5=lambda p: x5_stepup(p, hold=0.8))
    recover_front(p, 'X2', 'O2', th + 0.95, th + 3.6)
    p.m['O5'].hold(th + 1.15)
    p.lmove('O5', th + 1.2, [p.M((-4.1, 8.0))], 'jog', tag='pops')
    p.lmove('X5', th + 0.82, [p.M((-2.5, 7.35)), p.M((-3.45, 7.15))], 'run', tag='back to the giver (the chaser is over)')
    p.route('O4', [(th + 0.3, (-6.75, 1.35)), (th + 1.0, (-6.35, 2.75)), (th + 1.2, (-6.35, 2.75)), (th + 1.9, (-4.6, 1.45)),
                   (th + 2.5, (-2.9, 1.1)), (th + 2.75, (-2.85, 1.1)), (th + 3.5, (-4.9, 1.0)), (th + 3.9, (-5.6, 1.0))])
    p.mark('cut', th + 1.3)
    p.follow('X4', 'O4', th + 0.3, th + 4.0, 'straight')
    p.lmove('X3', th + 1.3, [p.M((0.55, 2.1))], 'run', tag='low man steps in')
    p.mark('stepin', th + 2.1)
    call(p, 'X4', 'CUTTER!', th + 1.35)
    p.dribble_to(th + 2.9, 'O2')
    p.hold_to(th + 3.6, 'O2')
    return reg(p, cov='c-backdoor', end=th + 3.9)


def c_double():
    """one handoff into a second on the other side: X1 calls it and chases over, X2 steps up like the giver's defender"""
    th = TH
    spot2 = (2.75, 8.15)
    t2 = th + 2.9
    p, c = standard('e2al56-cdouble', 'E2AL-056 consecutive: a second handoff, talk again', x2_until=th + 0.85, x5=x5_stepup,
                    recv_after=[(0.5, (-2.05, 9.05)), (1.2, (-0.6, 9.3)), (1.95, (1.4, 8.85)), (2.55, spot2), (3.05, spot2)])
    p.dribble_to(r3(t2 - 0.35), 'O2')
    tp2 = p.take_point(spot2, (3.3, 9.1), 0.88)
    keys = [(th - 0.3, (5.25, 6.55)), (t2 - 1.4, (5.75, 5.35)), (t2 - 1.25, (5.75, 5.35)), (t2 - 0.7, (4.95, 6.95)), (t2 - 0.15, lerp((4.95, 6.95), tp2, 0.72)),
            (t2 + TAKE / 2, tp2), (t2 + 0.55, (2.0, 9.05)), (t2 + 1.05, (1.35, 8.55)), (t2 + 1.6, (1.15, 8.6)), (t2 + 2.2, (1.35, 9.1))]
    p.route('O1', keys)
    p.handoff('O2', 'O1', t2, mark='ho2')
    call(p, 'X1', 'HANDOFF!', t2 - 1.0)
    p.route('X2', [(th + 1.6, (-0.3, 8.3)), (th + 2.4, (1.6, 7.45)), (t2 - 0.05, (1.75, 7.4)), (t2 + 0.4, (1.95, 7.55)), (t2 + 0.8, (1.95, 7.55))])
    p.mark('stepup2', t2 + 0.2)
    p.ball_side_hip('X1', 'O1', 0.0, t2 + 0.8, screens=['O2'], stances=[(0.0, 'straight'), (t2 - 1.0, 'ihip')])
    p.follow('X1', 'O1', t2 + 0.8, t2 + 2.5, 'onball')
    p.m['O2'].hold(t2 + 1.0)
    p.lmove('O2', t2 + 1.05, [p.M((3.9, 8.1))], 'jog', tag='pops')
    p.route('X2', [(t2 + 1.4, (3.05, 7.3)), (t2 + 2.6, (3.15, 7.25))])
    p.m['O5'].hold(th + 0.6)
    p.lmove('O5', th + 0.65, [p.M((-3.7, 7.5))], 'jog', tag='spaces')
    p.lmove('X5', th + 0.6, [p.M((-2.8, 6.8))], 'shuffle', tag='with the big')
    p.dribble_to(t2 + 2.1, 'O1')
    p.hold_to(t2 + 2.4, 'O1')
    return reg(p, cov='c-double', end=t2 + 2.5)


# ------------------------------------------------------------------------------------------------ ch11: mistakes
def m_nocall():
    """no call: both defenders go to the ball, the giver rolls free"""
    th = TH
    after = [(0.5, (-2.15, 9.1)), (1.0, (-1.7, 8.95)), (1.3, (-1.65, 8.95)), (1.6, (-1.65, 9.0))]
    p, c = standard('e2al56-mnocall', 'E2AL-056 mistake: switching without a call', recv_after=after, x2_until=th + 1.0, x5=x5_drop)
    p.lmove('X5', th - 0.35, [p.M((-1.25, 8.25))], 'run', tag='jumps out, no call')
    p.mark('error', th + 0.4)
    p.m['O5'].hold(th + 0.4)
    p.lmove('O5', th + 0.45, [p.M((-2.7, 6.5)), p.M((-2.2, 4.7)), p.M((-1.4, 3.3))], 'run', tag='rolls, alone')
    p.lmove('X3', th + 1.3, [p.M((1.5, 2.8))], 'shuffle', tag='help side')
    p.lmove('X4', th + 1.5, [p.M((-3.4, 2.5))], 'run', tag='late')
    p.hold_to(th + 1.45, 'O2')
    cc = p.pass_('O2', 'O5', th + 1.45, style='bounce', lead=True, mark='p_roll')
    p.layup('O5', cc, finish=p.M((-0.45, 1.4)))
    p.claim(type='open', player='O5', at='p_roll_c', min=1.2, says='two on the ball: the roller is alone')
    return reg(p, mistake='nocall')


def m_early():
    """the receiver's defender jumps the route before the transfer: the giver keeps it (fake) and hits the backdoor"""
    th = TH
    plant = (-4.8, 7.35)
    keys = [(0.15, WING), (0.6, (-5.65, 5.6)), (0.72, (-5.65, 5.6)), (1.3, (-5.0, 6.95)), (th - 0.3, plant),
            (th + 0.48, (-4.3, 5.6)), (th + 0.95, (-3.0, 3.6)), (th + 1.3, (-2.2, 2.75))]
    p, c = standard('e2al56-mearly', 'E2AL-056 mistake: reacting before the transfer', recv_before=keys, recv_after=[], handoff=False,
                    x2_until=0.12)
    p.lmove('X2', 0.2, [p.M((-4.6, 5.9))], 'shuffle', dur=0.5, tag='with his man')
    p.lmove('X2', 0.75, [p.M((-3.95, 6.85)), p.M((-3.8, 8.0))], 'run', dur=1.0, tag='jumps the route early')
    p.mark('error', th - 0.35)
    p.fake('O5', 'O2', th - 0.35)
    p.lmove('X2', th + 0.0, [p.M((-4.35, 6.55)), p.M((-3.2, 4.4)), p.M((-2.0, 2.9))], 'run', vmax=4.7, tag='beaten behind')
    p.lmove('X3', th + 0.5, [p.M((1.3, 2.7))], 'shuffle', tag='help side')
    p.lmove('X5', th + 0.4, [p.M((-2.6, 7.0))], 'shuffle', tag='with the giver')
    cc = p.lead_pass('O5', 'O2', th + 1.1, style='bounce', mark='p_bd')
    p.layup('O2', cc, finish=p.M((-1.0, 1.55)))
    p.claim(type='open', player='O2', at='p_bd_c', min=1.0, says='he jumped before the transfer')
    return reg(p, mistake='early')


def m_weak():
    """the weak-side corner defender watches the ball; his man cuts behind him on the baseline"""
    th = TH
    after = [(0.55, (-2.05, 9.05)), (1.05, (-1.2, 8.25)), (1.75, (-0.6, 6.7)), (2.05, (-0.55, 6.5)), (2.4, (-0.55, 6.5))]
    p, c = standard('e2al56-mweak', 'E2AL-056 mistake: losing the weak side', recv_after=after, x2_until=th + 1.9, x5=x5_drop)
    p.m['O5'].hold(th + 1.0)
    p.lmove('O5', th + 1.05, [p.M((-3.6, 7.6))], 'jog', tag='pops')
    p.lmove('X5', th + 0.6, [p.M((-1.7, 5.9))], 'shuffle', tag='contains')
    p.lmove('X3', th + 1.0, [p.M((1.1, 3.6))], 'shuffle', tag='watches the ball')
    p.mark('error', th + 1.3)
    p.route('O3', [(th + 0.75, (6.75, 1.35)), (th + 1.5, (5.6, 1.2)), (th + 2.0, (3.2, 1.15)), (th + 2.55, (1.55, 1.3))])
    p.hold_to(th + 2.05, 'O2')
    cc = p.lead_pass('O2', 'O3', th + 2.15, style='bounce', mark='p_cut')
    p.layup('O3', cc, finish=(0.6, 1.4))
    p.lmove('X3', th + 2.2, [p.M((0.8, 2.3))], 'run', tag='too late')
    p.claim(type='open', player='O3', at='p_cut_c', min=1.0, says='the helper lost his man')
    return reg(p, mistake='weak')


def m_hold():
    """illegal contact: the chaser grabs the receiver coming off the handoff"""
    th = TH
    after = [(0.55, (-2.1, 9.1)), (0.95, (-1.75, 8.95)), (1.25, (-1.7, 8.95)), (1.9, (-1.7, 8.95))]
    p, c = standard('e2al56-mhold', 'E2AL-056 mistake: illegal contact, the chaser holds', recv_after=after, x2_until=th + 1.9,
                    x2_stances=[(0.0, 'straight'), (0.8, 'ihip'), (th + 0.35, 'hip')], x5=x5_stepup)
    p.mark('error', th + 0.7)
    p.mark('foul', th + 1.0)
    p.dribble_to(th + 1.0, 'O2')
    p.hold_to(th + 1.9, 'O2')
    p.m['O5'].hold(th + 1.15)
    p.lmove('O5', th + 1.2, [p.M((-4.1, 8.0))], 'jog', tag='pops')
    p.lmove('X5', th + 1.0, [p.M((-2.45, 7.45)), p.M((-3.45, 7.15))], 'run', tag='back to the giver')
    return reg(p, mistake='hold', end=th + 2.1)


def m_norecover():
    return hedge('e2al56-mnorecover', 'E2AL-056 mistake: no recovery after the hedge', recover=False)


# ------------------------------------------------------------------------------------------------ ch12: four game possessions (right slot)
def g1():
    return over('e2al56-g1', 'E2AL-056 game 1: chase over, contained, contested pull-up', mirror=True, finish='pullup')


def g2():
    return switch_good('e2al56-g2', 'E2AL-056 game 2: switch, every call made, a tough jumper', mirror=True, finish='shot')


PLAYS = [problem, over, under_good, under_shoot, switch_good, switch_post, hedge, deny, fake_bad, fake_good, c_rescreen, c_backdoor,
         c_double, m_nocall, m_early, m_weak, m_hold, m_norecover, g1, g2, g3_slip, g4_deny]


if __name__ == '__main__':
    only = sys.argv[1:]
    for f in PLAYS:
        if only and f.__name__ not in only:
            continue
        f()
    idx = os.path.join(HERE, 'plays-index.json')
    old = json.load(open(idx)) if os.path.exists(idx) and only else {}
    old.update(ALL)
    json.dump(old, open(idx, 'w'), indent=1)
    print(len(ALL), 'plays')
