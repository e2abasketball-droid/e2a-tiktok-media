#!/usr/bin/env python3
"""E2A LEARN 034 - THE SHORT ROLL: every play of the lesson (game speed; the edit remaps time).

Kit: learn/lib/shortroll.py (alignment SR, blitz / hedge / level coverages, short roll, trap recovery) on mankit / playkit.
  O1 ball handler (top) . O5 screener -> short roller . O2 ball-side (right) corner . O3 weak-side (left) corner
  O4 left dunker spot . X4 the low man . X3 weak-side helper . X2 ball-side corner . X1 / X5 the two on the ball

  python3 learn/episodes/E2AL-034/plays.py        -> template/tactical/plays/e2al34-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3  # noqa: E402
from shortroll import SRPlay, shortroll_base, recover, step_up, OFF0, DEF0, SCREEN, SPOT, T_SET, T_GO  # noqa: E402

ALL = {}
G = T_GO


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'coverage': p.cov, **meta}
    p.write()
    return p


def help_hold(p, t, x2=(4.9, 2.5), x3=(-4.75, 2.55)):
    """the two helpers settle (ball-side corner defender sinks a step, weak-side helper sees ball and man)"""
    p.move('X2', t, [x2], 'adjust', tag='sinks')
    p.move('X3', t + 0.05, [x3], 'adjust', tag='helper')


# ------------------------------------------------------------------------------------------- chapter 1: three choices
def full_roll():
    """drop coverage: the big stays back with the ball, the screener rolls all the way to the rim"""
    p = SRPlay('e2al34-full', 'E2AL-034 full roll to the rim', 'drop')
    p.start(dict(OFF0), dict(DEF0))
    p.move('O5', 0.25, [SCREEN], 'jog', dur=T_SET - 0.25, tag='to the screen')
    p.dribble('O1', 0.0, G - 0.05, [(-0.47, 9.6)], 'walk')
    p.screen('O5', 'X1', T_SET, G + 0.5, contact=G + 0.02, kind='ball', label='screen')
    p.mark('go', G)
    p.move('X5', 0.45, [(0.85, 6.5)], 'shuffle', dur=T_SET - 0.35, tag='drop')
    p.dribble('O1', G, G + 1.55, [(0.6, 9.7), (1.6, 9.0), (2.35, 7.8)], 'run', mark='drive')
    p.move('X1', G + 0.35, [(-0.35, 9.25), (0.3, 9.8), (1.2, 9.6), (1.75, 8.75)], 'jog', dur=1.75, tag='over the top, chases')
    p.move('X5', G + 0.45, [(1.7, 6.6)], 'shuffle', tag='contains the ball')
    p.guard('X5', 'O1', G + 0.45)
    p.move('O5', G + 0.45, [(0.15, 7.5), (-0.35, 5.4), (-0.45, 3.4)], 'run', tag='full roll')
    p.mark('roll', G + 0.45)
    p.move('X4', G + 1.6, [(-1.75, 2.45)], 'shuffle', tag='low man, late')
    help_hold(p, G + 0.6)
    t = r3(p.m['O1'].t + 0.05)
    c = p.pass_('O1', 'O5', t, style='bounce', lead=True, mark='p_roll')
    p.layup('O5', c, finish=(-0.3, 1.45))
    return reg(p)


def pop():
    p = SRPlay('e2al34-pop', 'E2AL-034 pick and pop', 'drop')
    p.start(dict(OFF0), dict(DEF0))
    p.move('O5', 0.25, [SCREEN], 'jog', dur=T_SET - 0.25, tag='to the screen')
    p.dribble('O1', 0.0, G - 0.05, [(-0.47, 9.6)], 'walk')
    p.screen('O5', 'X1', T_SET, G + 0.5, contact=G + 0.02, kind='ball', label='screen')
    p.mark('go', G)
    p.move('X5', 0.45, [(0.75, 6.3)], 'shuffle', dur=T_SET - 0.35, tag='drop')
    p.dribble('O1', G, G + 1.45, [(0.6, 9.7), (1.6, 9.0), (2.2, 7.6)], 'run', mark='drive')
    p.move('X1', G + 0.35, [(-0.35, 9.25), (0.3, 9.8), (1.15, 9.55), (1.6, 8.6)], 'jog', dur=1.7, tag='chases')
    p.move('X5', G + 0.45, [(1.55, 6.35)], 'shuffle', tag='contains the ball')
    p.guard('X5', 'O1', G + 0.45)
    p.guard('X5', 'O5', G + 1.9)
    p.move('O5', G + 0.6, [(-0.9, 8.8), (-2.45, 8.95)], 'jog', tag='pop')
    p.mark('pop', G + 0.6)
    help_hold(p, G + 0.6)
    t = r3(p.m['O1'].t + 0.1)
    c = p.pass_('O1', 'O5', t, mark='p_pop')
    p.move('X5', t + 0.25, [(-1.35, 7.75)], 'closeout', tag='late closeout')
    p.face_rim('O5', c, 0.6)
    p.shot('O5', r3(c + 0.55), three=True)
    p.claim(type='open', player='O5', at='shot', min=1.6, says='the pop: the big is deep')
    return reg(p)


# ------------------------------------------------------------------------------------------- the four reads (+ variants)
def read1(pid='e2al34-r1', title='E2AL-034 read 1: the defense stays deep, short jumper', cov='blitz', spot=SPOT, x1_to=None, **kw):
    p, c = shortroll_base(pid, title, cov, spot=spot, **kw)
    p.face_rim('O5', c, 0.9)
    recover(p, c, x5_to=(1.75, 7.65), x1_to=x1_to, delay=0.25)
    p.move('X4', c - 0.3, [(-0.75, 2.75)], 'adjust', tag='stays deep')
    help_hold(p, c - 0.3)
    p.shot('O5', r3(c + 0.6), three=False)
    p.claim(type='open', player='O5', at='shot', min=1.6, says='nobody steps up: short, open jumper')
    return reg(p, read=1)


def read2(pid='e2al34-r2', title='E2AL-034 read 2: the low man steps up, dump-off', cov='blitz', lead=0.0, **kw):
    p, c = shortroll_base(pid, title, cov, lead=lead, **kw)
    p.face_rim('O5', c, 0.7)
    recover(p, c)
    step_up(p, c - 0.45, (0.75, 4.75))
    p.mark('stepup', c - 0.45)
    p.move('O4', c - 0.25, [(-2.65, 1.25)], 'adjust', tag='dunker spot, hands ready')
    help_hold(p, c - 0.3, x3=(-4.55, 2.4))
    t = r3(c + 0.55)
    c2 = p.pass_('O5', 'O4', t, style='bounce', mark='p_dump')
    p.move('X3', t + 0.45, [(-4.0, 2.35)], 'run', tag='too late')
    p.layup('O4', c2, finish=(-0.6, 1.3))
    p.claim(type='open', player='O4', at='p_dump_c', min=1.3, says='the rim is empty: dump-off')
    return reg(p, read=2)


def read3(pid='e2al34-r3', title='E2AL-034 read 3: the weak side collapses, kick-out', cov='blitz', lead=0.0, **kw):
    p, c = shortroll_base(pid, title, cov, lead=lead, **kw)
    p.face_rim('O5', c, 0.8)
    recover(p, c)
    step_up(p, c - 0.45, (0.65, 4.8))
    p.move('X3', c - 0.4, [(-2.55, 1.85)], 'run', tag='collapses onto the dunker spot')
    p.guard('X3', 'O4', c - 0.4)
    p.mark('collapse', c - 0.4)
    p.move('X2', c - 0.3, [(3.6, 2.75)], 'shuffle', tag='sinks into the paint')
    t = r3(c + 0.6)
    c2 = p.pass_('O5', 'O3', t, style='overhead', mark='p_kick')
    p.move('X3', c2 - 0.35, [(-5.8, 2.3)], 'closeout', tag='long closeout')
    p.face_rim('O3', c2, 0.6)
    p.shot('O3', r3(c2 + 0.5), three=True)
    p.claim(type='open', player='O3', at='shot', min=1.4, says='weak-side corner open')
    return reg(p, read=3)


def read4():
    """the defense closes the first options: low man in front of the rim, helpers home, the big recovers fast ->
    pivot, pass back out to O1 (out of the trap, now the outlet), O1 swings to O2 lifting"""
    p, c = shortroll_base('e2al34-r4', 'E2AL-034 read 4: options closed, pivot and move it on', 'blitz')
    p.face_rim('O5', c, 0.7)
    recover(p, c, x5_to=(1.35, 5.5), delay=-0.1)
    p.move('X4', c - 0.4, [(-0.35, 3.55)], 'shuffle', tag='between the roller and the rim')
    help_hold(p, c - 0.3, x2=(5.6, 2.15), x3=(-5.55, 2.15))
    p.move('O1', c - 0.1, [(2.35, 9.05)], 'jog', tag='out of the trap: outlet')
    p.act('O5', {'type': 'pivot', 'from': r3(c + 0.6), 'to': r3(c + 1.1), 'face': 'O1'})
    p.mark('pivot', c + 0.6)
    t = r3(c + 1.05)
    c2 = p.pass_('O5', 'O1', t, fl=0.45, mark='p_out')
    p.move('X1', c2 + 0.05, [(1.75, 8.6)], 'closeout', tag='closeout')
    p.move('O2', c + 0.6, [(6.1, 4.0)], 'jog', tag='lifts')
    t2 = r3(c2 + 1.0)
    p.pass_('O1', 'O2', t2, mark='p_swing')
    p.move('X2', t2 + 0.15, [(5.2, 3.7)], 'closeout', tag='closeout')
    return reg(p, read=4)


# ------------------------------------------------------------------------------------------- chapter 2/3/4 variants
def hedge_kick():
    """aggressive hedge stays too long; short roll; the weak side collapses -> kick-out (also game situation 2 base)"""
    return read3('e2al34-hedge', 'E2AL-034 hedge: short roll, kick-out', 'hedge')


def level():
    return read1('e2al34-level', 'E2AL-034 high coverage at the level: short roll, open jumper', 'level', x1_to=(2.35, 9.45))


def over_top():
    return read2('e2al34-over', 'E2AL-034 over the top: overhead pass to the short roller', 'blitz', pass_style='overhead')


def recv_low():
    """the help is high (X4 already up at the free-throw line): receive lower, behind it, and finish"""
    p, c = shortroll_base('e2al34-low', 'E2AL-034 help high: receive lower', 'blitz', spot=(-0.55, 3.95), x4_early=(0.95, 5.6), pass_at=T_GO + 2.05)
    p.face_rim('O5', c, 0.4)
    recover(p, c, x5_to=(1.3, 3.4))
    help_hold(p, c - 0.3, x3=(-4.4, 2.4))
    p.move('X4', c + 0.05, [(0.25, 4.3)], 'shuffle', tag='turns, late')
    p.layup('O5', c, finish=(-0.3, 1.45))
    return reg(p)


# ------------------------------------------------------------------------------------------- chapter 7: spacing
def reloc():
    """the weak-side corner relocates into the passer's view (lift to the wing); the dunker cuts when the low man
    turns his head to the ball -> bounce pass, layup"""
    p, c = shortroll_base('e2al34-reloc', 'E2AL-034 relocate and cut', 'blitz')
    p.face_rim('O5', c, 0.7)
    recover(p, c)
    p.move('O3', G + 0.6, [(-5.85, 4.6)], 'jog', tag='relocates into view')
    p.move('X3', G + 0.8, [(-4.85, 4.05)], 'shuffle', tag='follows')
    step_up(p, c - 0.45, (0.6, 4.7), tag='low man steps up, turns his head')
    p.move('O4', c - 0.15, [(-1.9, 1.85)], 'cut', tag='cuts behind him')
    p.move('X2', c - 0.3, [(4.6, 2.6)], 'adjust')
    t = r3(c + 0.5)
    c2 = p.pass_('O5', 'O4', t, style='bounce', mark='p_cut')
    p.layup('O4', c2, finish=(-0.45, 1.35))
    return reg(p)


def crowd():
    """the wrong way: the weak-side corner and the dunker drift into the lane -> no space, the help is already there"""
    p, c = shortroll_base('e2al34-crowd', 'E2AL-034 wrong: two players drift into the lane', 'blitz')
    p.face_rim('O5', c, 0.8)
    p.move('O3', G + 0.4, [(-3.6, 3.4), (-1.95, 3.85)], 'jog', tag='drifts into the lane')
    p.move('O4', G + 0.6, [(-1.45, 2.05)], 'jog', tag='drifts under')
    p.move('X3', G + 0.6, [(-2.25, 3.0)], 'shuffle', tag='guards two')
    p.move('X4', G + 0.8, [(-0.2, 3.95)], 'shuffle', tag='already there')
    recover(p, c)
    p.move('X2', c - 0.3, [(5.0, 2.5)], 'adjust')
    p.move('O1', c - 0.1, [(2.35, 9.05)], 'jog', tag='outlet')
    t = r3(c + 1.3)
    # V2 (QA C-034-1, SYS-1): the crowding is shown, then the two drifters step back out before 2.8 s in the lane
    p.move('O4', r3(c + 0.7), [(-2.95, 1.55)], 'jog', tag='clears the lane')
    p.move('O3', r3(c + 1.0), [(-3.05, 3.7)], 'jog', tag='clears the lane')
    p.pass_('O5', 'O1', t, fl=0.45, mark='p_back')
    p.mark('stuck', c + 0.4)
    return reg(p)


# ------------------------------------------------------------------------------------------- chapter 8: playmaker
def drive_kick():
    """X4 stays home, nobody guards the roller: he drives the right gap, the ball-side corner defender helps -> kick"""
    p, c = shortroll_base('e2al34-dk', 'E2AL-034 short roller drives and kicks', 'blitz')
    p.face_rim('O5', c, 0.5)
    recover(p, c, x5_to=(1.6, 7.2))
    p.move('X4', c - 0.3, [(-1.15, 2.6)], 'adjust', tag='stays home')
    p.move('X3', c - 0.25, [(-4.9, 2.45)], 'adjust')
    p.dribble('O5', c + 0.35, c + 1.3, [(1.0, 5.1), (1.2, 4.0)], 'run', mark='drive')
    p.move('X2', c + 0.6, [(2.05, 4.6)], 'run', tag='helps on the drive')
    p.move('X5', c + 0.6, [(1.3, 5.6)], 'run', tag='chases')
    p.mark('help', c + 0.6)
    t = r3(p.m['O5'].t + 0.05)
    c2 = p.pass_('O5', 'O2', t, mark='p_kick')
    p.move('X2', t + 0.3, [(5.65, 2.05)], 'closeout', tag='late closeout')
    p.face_rim('O2', c2, 0.6)
    p.shot('O2', r3(c2 + 0.5), three=True)
    p.claim(type='open', player='O2', at='shot', min=1.4, says='drive and kick: ball-side corner')
    return reg(p)


def handoff():
    """the short roller catches, the ball-side corner lifts and runs past him: handoff, downhill"""
    p, c = shortroll_base('e2al34-dho', 'E2AL-034 short roller hands off', 'blitz')
    p.face_rim('O5', c, 0.4)
    recover(p, c, x5_to=(-0.5, 7.2))
    p.move('X4', c - 0.3, [(-0.85, 2.7)], 'adjust')
    p.move('X3', c - 0.25, [(-4.8, 2.45)], 'adjust')
    p.move('O2', G + 0.5, [(5.9, 4.4), (3.85, 6.65)], 'jog', tag='lifts')
    p.move('X2', G + 0.75, [(5.0, 3.75), (3.75, 5.65)], 'shuffle', tag='follows')
    p.move('O2', c + 0.35, [(1.85, 6.85), (1.05, 5.45)], 'jog', dur=1.7, tag='runs past the roller')
    p.mark('cut', c + 0.35)
    import math
    tt = [c + 0.35 + 0.02 * i for i in range(100)]
    tmin = min(tt, key=lambda u: math.dist(p.pos('O2', u), p.pos('O5', u)))
    t = r3(tmin - 0.12)
    c2 = p.pass_('O5', 'O2', t, fl=0.2, mark='p_dho')
    p.act('O5', {'type': 'screen', 'face': 'X2', 'from': r3(c2), 'to': r3(c2 + 0.7)})
    p.move('X2', c2 + 0.3, [(2.55, 5.75)], 'run', tag='trails, caught behind the handoff')
    e = p.dribble('O2', max(c2 + 0.3, p.m['O2'].t), c2 + 1.0, [(0.45, 4.3)], 'jog', mark='downhill')
    p.shot('O2', r3(e + 0.55), three=False)
    p.claim(type='open', player='O2', at='shot', min=1.4, says='downhill off the handoff')
    return reg(p)


def attack_closeout():
    """the low man flies out at the short roller -> one hard dribble past the closeout, finish"""
    p, c = shortroll_base('e2al34-acl', 'E2AL-034 attack a flying closeout', 'blitz')
    p.face_rim('O5', c, 0.4)
    recover(p, c, x5_to=(1.7, 7.3))
    p.move('X4', c - 0.15, [(0.35, 5.25)], 'closeout', tag='flies out')
    p.mark('fly', c - 0.15)
    help_hold(p, c - 0.3, x3=(-4.4, 2.5))
    p.dribble('O5', c + 0.45, c + 1.25, [(1.2, 5.15), (1.05, 3.6)], 'run', mark='attack')
    p.move('X4', p.m['X4'].t + 0.05, [(0.75, 4.75)], 'run', tag='beaten')
    p.move('X5', c + 0.9, [(2.15, 2.95)], 'run', tag='chases')
    p.layup('O5', p.m['O5'].t, finish=(0.55, 1.45))
    return reg(p)


def extra_pass(pid='e2al34-g3', title='E2AL-034 game 3: the defense recovers, drive, kick, extra pass', lead=2.4):
    """WING variant: the defense recovers on the short roller -> he drives the left gap, X4 helps, kick to O4 (left wing),
    X3 (the low man) closes out from the paint -> extra pass to the corner"""
    p, c = shortroll_base(pid, title, 'blitz', lead=lead, wing=True)
    p.face_rim('O5', c, 0.5)
    recover(p, c, x5_to=(1.35, 5.5), delay=-0.15)
    p.move('X3', c - 0.3, [(-2.0, 3.15)], 'shuffle', tag='low man')
    p.move('X2', c - 0.3, [(4.9, 2.5)], 'adjust')
    p.mark('recovered', c + 0.4)
    p.late_cross = True
    p.dribble('O5', c + 0.65, c + 1.6, [(-0.45, 5.6), (-1.25, 4.45)], 'run', mark='drive')
    p.move('X3', c + 0.8, [(-1.9, 3.7)], 'shuffle', tag='low man helps on the drive')
    p.guard('X3', 'O5', c + 0.8)
    p.move('X4', c + 0.85, [(-4.6, 3.6)], 'run', tag='rotates down to the corner')
    p.guard('X4', 'O3', c + 0.85)
    p.move('X5', c + 0.9, [(-0.4, 4.6)], 'run', tag='chases')
    p.mark('help', c + 0.8)
    t = r3(p.m['O5'].t + 0.05)
    c2 = p.pass_('O5', 'O4', t, mark='p_kick')
    # V2 (QA C-034-1, SYS-1): after the kick the short roller lifts out of the lane (was 3.2 s inside until the shot)
    p.move('O5', r3(t + 0.45), [(-1.5, 6.3)], 'jog', tag='lifts out of the lane')
    p.move('X4', c2 - 0.3, [(-4.45, 6.05)], 'closeout', tag='flies out to the wing')
    p.guard('X4', 'O4', c2 - 0.3)
    t2 = r3(c2 + 0.55)
    c3 = p.pass_('O4', 'O3', t2, mark='p_extra', min_hold=0.5)
    p.move('X3', t2 + 0.2, [(-5.85, 2.25)], 'closeout', tag='too late')
    p.guard('X3', 'O3', t2 + 0.2)
    p.face_rim('O3', c3, 0.6)
    p.shot('O3', r3(c3 + 0.5), three=True)
    p.claim(type='open', player='O3', at='shot', min=1.4, says='the extra pass finds the corner')
    return reg(p)


# ------------------------------------------------------------------------------------------- chapter 9: mistakes
def m_deep():
    """rolls too deep into the low man: no space behind the trap, the trap holds, the forced lob is picked off"""
    p = SRPlay('e2al34-m1', 'E2AL-034 mistake: rolling too deep', 'blitz')
    p.start(dict(OFF0), dict(DEF0))
    p.move('O5', 0.25, [SCREEN], 'jog', dur=T_SET - 0.25, tag='to the screen')
    p.dribble('O1', 0.0, G - 0.05, [(-0.47, 9.6)], 'walk')
    p.screen('O5', 'X1', T_SET, G + 0.5, contact=G + 0.02, kind='ball', label='screen')
    p.move('X5', 0.35, [(1.2, 8.05)], 'run', dur=T_SET + 0.1 - 0.35, tag='up to the screen')
    p.move('X5', G - 0.1, [(1.95, 9.55)], 'closeout', tag='trap')
    p.dribble('O1', G, G + 0.6, [(0.55, 9.85), (1.05, 10.15)], 'jog', mark='attack')
    p.move('X1', G + 0.2, [(-0.1, 9.8), (0.0, 10.95)], 'run', tag='trap')
    p.guard('X5', 'O1', G - 0.1)
    for x in ('X1', 'X5'):
        p.act(x, {'type': 'blitz', 'from': r3(G + 0.6), 'to': r3(G + 2.6), 'face': 'O1'})
    p.mark('trap', G + 0.6)
    p.move('O5', G + 0.45, [(0.35, 7.4), (0.0, 4.9), (-0.25, 3.15)], 'run', tag='rolls too deep')
    p.mark('deep', G + 1.3)
    p.move('X4', G + 0.9, [(-0.55, 2.4)], 'shuffle', tag='low man waits')
    help_hold(p, G + 0.9)
    p.dribble('O1', p.m['O1'].t, G + 1.6, [(1.0, 10.75), (0.8, 11.15)], 'walk', mark='retreat')
    t = r3(G + 2.25)
    p.move('X3', t - 0.2, [(-4.55, 4.0)], 'shuffle', tag='reads the lob')
    c = p.pass_('O1', 'X3', t, style='overhead', arc=3.4, mark='p_lob')
    p.ball[-1].update(intercept=True, overTrap=['X1', 'X5'])
    p.mark('steal', c)
    p.flags['turnover'] = True
    return reg(p, end=c + 1.3)


def m_back():
    """catches with his back to the basket: he cannot see the low man step up or the dunker spot; the trappers recover,
    he has to throw it back out"""
    p, c = shortroll_base('e2al34-m2', 'E2AL-034 mistake: catching with the back to the basket', 'blitz')
    p.shot_ready = False
    p.act('O5', {'type': 'face', 'face': 'O1', 'from': r3(c - 0.3), 'to': r3(c + 1.5)})
    recover(p, c, x5_to=(1.5, 6.05), delay=0.1)
    step_up(p, c - 0.45, (0.7, 4.8), tag='steps up')
    help_hold(p, c - 0.3)
    p.move('X3', c + 0.6, [(-3.2, 1.95)], 'shuffle', tag='back on the dunker')
    p.move('O1', c - 0.1, [(2.35, 9.05)], 'jog')
    t = r3(c + 1.55)
    c2 = p.pass_('O5', 'O1', t, fl=0.45, mark='p_back')
    p.move('X1', c2 + 0.05, [(1.75, 8.6)], 'closeout')
    return reg(p)


def m_predetermined():
    """decides the pass before the catch: throws to the weak-side corner, the helper never left -> interception"""
    p, c = shortroll_base('e2al34-m3', 'E2AL-034 mistake: predetermined pass', 'blitz')
    p.face_rim('O5', c, 0.3)
    recover(p, c)
    p.move('X4', c - 0.3, [(-0.85, 2.7)], 'adjust', tag='stays home')
    p.move('X3', c - 0.35, [(-4.5, 3.6)], 'shuffle', tag='reads the pass, jumps the lane')
    help_hold(p, c - 0.3, x3=(-4.55, 3.65))
    t = r3(c + 0.3)
    c2 = p.pass_('O5', 'X3', t, style='chest', mark='p_forced')
    p.ball[-1]['intercept'] = True
    p.mark('steal', c2)
    p.flags['turnover'] = True
    return reg(p, end=c2 + 1.3)


def m_spacing():
    """poor weak-side spacing: the corner stands on the short wing next to the dunker, one helper guards both; the low
    man steps up, the dump-off is covered by X3"""
    p, c = shortroll_base('e2al34-m4', 'E2AL-034 mistake: poor weak-side spacing', 'blitz')
    p.face_rim('O5', c, 0.8)
    p.move('O3', 0.3, [(-4.6, 3.0)], 'walk', dur=2.2, tag='short wing: too close')
    p.move('X3', 0.4, [(-3.2, 2.45)], 'walk', dur=2.2, tag='guards two')
    recover(p, c)
    step_up(p, c - 0.45, (0.75, 4.75), tag='steps up')
    p.move('X3', c - 0.3, [(-2.6, 1.95)], 'shuffle', tag='covers the dunker too')
    p.move('X2', c - 0.3, [(4.9, 2.5)], 'adjust')
    p.move('O1', c - 0.1, [(2.35, 9.05)], 'jog')
    p.mark('covered', c + 0.3)
    t = r3(c + 1.3)
    p.pass_('O5', 'O1', t, fl=0.45, mark='p_back')
    return reg(p)


def m_hold():
    """holds the ball: the two trappers get back, the low man home -> the 4 v 3 is gone"""
    p, c = shortroll_base('e2al34-m5', 'E2AL-034 mistake: holding the ball too long', 'blitz')
    p.face_rim('O5', c, 2.6)
    recover(p, c, x5_to=(1.45, 5.75), x1_to=(0.9, 9.6), delay=0.3)
    p.move('X4', c - 0.3, [(-0.75, 2.8)], 'adjust')
    help_hold(p, c - 0.3)
    p.move('X4', c + 1.0, [(-1.5, 2.35)], 'adjust', tag='back home')
    p.move('O1', c + 0.6, [(2.35, 9.35)], 'jog')
    p.mark('gone', c + 1.9)
    t = r3(c + 2.7)
    p.pass_('O5', 'O1', t, fl=0.45, mark='p_back')
    return reg(p)


def m_force():
    """forces the dump-off into a closed lane: the low man stayed in the lane between them -> interception"""
    p, c = shortroll_base('e2al34-m6', 'E2AL-034 mistake: forcing a pass into a closed lane', 'blitz')
    p.face_rim('O5', c, 0.5)
    recover(p, c)
    p.move('X4', c - 0.4, [(-1.2, 3.5)], 'shuffle', tag='in the lane')
    help_hold(p, c - 0.3)
    t = r3(c + 0.6)
    c2 = p.pass_('O5', 'X4', t, style='bounce', mark='p_forced')
    p.ball[-1]['intercept'] = True
    p.mark('steal', c2)
    p.flags['turnover'] = True
    return reg(p, end=c2 + 1.3)


# ------------------------------------------------------------------------------------------- chapter 10: game situations
def game1():
    return read2('e2al34-g1', 'E2AL-034 game 1: blitz, pocket pass, dump-off', 'blitz', lead=2.4)


def game2():
    return read3('e2al34-g2', 'E2AL-034 game 2: hedge, short roll, kick-out', 'hedge', lead=2.4)


def build():
    full_roll()
    pop()
    read1()
    read2()
    read3()
    read4()
    hedge_kick()
    level()
    over_top()
    recv_low()
    reloc()
    crowd()
    drive_kick()
    handoff()
    attack_closeout()
    m_deep()
    m_back()
    m_predetermined()
    m_spacing()
    m_hold()
    m_force()
    game1()
    game2()
    extra_pass()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    return ALL


if __name__ == '__main__':
    b = build()
    print(len(b), 'plays:', ', '.join(f"{k.replace('e2al34-', '')} {v['duration']:.1f}s" for k, v in b.items()))
