#!/usr/bin/env python3
"""E2A LEARN 004 - PICK AND ROLL DEFENSIVE COVERAGES: every play of the lesson (game speed; the edit remaps time).

Built with the reusable coverage system learn/lib/pnr.py (alignments HIGH / SIDE, coverages, offensive options) on
learn/lib/playkit.py. Same offensive alignment (HIGH) for drop, hedge, switch and blitz; SIDE for ICE.
Numbering: O1 ball handler, O5 screener, O2-O4 spacers; X1 on O1, X5 on O5 (the big), low man and helpers per alignment.

  python3 learn/episodes/E2AL-004/plays.py        -> template/tactical/plays/e2al4-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, PLAYS_DIR  # noqa: E402
from pnr import HIGH, SIDE, T_SET, T_GO, setup  # noqa: E402

ALL = {}
G = T_GO


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'coverage': p.cov, 'option': p.option, **meta}
    p.write()
    # V5 (owner review 15 Dec, Error 01): opt-in E2A Facing Fix of the V3.3 engine (src/t3d/realism-v3-3/compile33.ts,
    # shared with E2AL-003 V4): the ball handler keeps his chest to the rim on his slow sell / set-up steps instead of
    # turning his back to the basket at the start of every play
    f = os.path.join(PLAYS_DIR, p.pid + '.json')
    d = json.load(open(f))
    d['v33faceUp'] = {'maxSpeed': 3.2}   # 3.2 m/s: also the retreat dribble against hedge / blitz
    json.dump(d, open(f, 'w'), indent=1)
    return p


def bump(p, pid, t0, t1, face='O5'):
    p.act(pid, {'type': 'bump', 'from': r3(t0), 'to': r3(t1), 'face': face})


def weak_sink(p, t, x3=(-1.75, 2.75), x4=(-2.75, 6.0), x2=(4.75, 2.6)):
    """HIGH alignment: the ball comes off the screen to the right -> low man X3 sinks to the rim line, X4 to the gap"""
    p.move('X3', t, [x3], 'run', tag='low man sinks')
    p.move('X4', t + 0.05, [x4], 'shuffle', tag='help')
    p.move('X2', t + 0.1, [x2], 'adjust', tag='help')


def high_start(pid, title, cov, option, x5_set, x5_kind='shuffle', x5_t=0.45):
    p = setup(pid, title, HIGH, cov, option)
    # the big travels with the screener, on his rim side, and arrives with the screen
    p.move('X5', x5_t, [x5_set], x5_kind, dur=r3(T_SET + 0.1 - x5_t), tag='coverage position')
    p.screen('O5', T_SET, G + 0.55, 'X1')
    p.mark('set', T_SET)
    p.mark('go', G)
    return p


# ------------------------------------------------------------------------------------------------ DROP
DROP = {'high': (0.95, 7.35), 'normal': (0.85, 6.5), 'deep': (0.55, 5.35)}


def drop(pid, title, option, depth='normal'):
    p = high_start(pid, title, 'drop', option, DROP[depth])
    p.mark('drop', 0.45)
    bump(p, 'X1', G - 0.05, G + 0.3)
    if option == 'pullup':
        p.dribble('O1', G, G + 1.45, [(0.6, 9.7), (1.55, 9.0), (2.3, 7.35)], 'run', mark='drive')
    else:
        p.dribble('O1', G, G + 1.85, [(0.6, 9.7), (1.6, 9.05), (2.45, 7.75), (2.85, 6.85)], 'run', mark='drive')
    # X1 fights over the top and chases from behind (trails O1 by ~1.2 m)
    chase = [(-0.15, 9.35), (0.85, 9.55), (1.45, 8.95)] if option == 'pullup' else [(-0.15, 9.35), (0.85, 9.55), (1.75, 8.6), (2.2, 7.95)]
    p.move('X1', G + 0.3, chase, 'run', tag='over the top')
    if option == 'pop':
        p.move('O5', G + 1.0, [(-0.45, 8.4), (-2.25, 9.05)], 'jog', tag='pop')
    else:
        p.move('O5', G + 0.5, [(0.1, 7.5), (-0.4, 5.5), (-0.45, 3.35)], 'run', tag='roll')
    # the big: two on two, between ball and roller, backpedalling toward the paint
    x5_to = {'high': (1.35, 6.1), 'normal': (1.35, 5.65), 'deep': (1.0, 4.85)}[depth]
    p.move('X5', G + 0.45, [x5_to], 'shuffle', tag='contain')
    weak_sink(p, G + 0.35)
    if option == 'good':
        p.move('O4', G + 0.9, [(-3.3, 8.75)], 'jog', tag='lift')
        t = r3(p.m['O1'].t + 0.25)
        c = p.pass_('O1', 'O4', t, mark='p_out')
        p.move('X4', t + 0.15, [(-2.95, 7.75)], 'closeout', tag='closeout')
        p.move('X5', max(t + 0.2, p.m['X5'].t + 0.02), [(-0.05, 4.0)], 'run', tag='back to the roller')
        p.move('X3', max(t + 0.3, p.m['X3'].t + 0.02), [(-4.4, 2.5)], 'run', tag='back home')
        p.move('X1', max(t + 0.1, p.m['X1'].t + 0.02), [(2.45, 7.55)], 'adjust')
        return reg(p, end=c + 1.6)
    if option == 'pullup':
        t = r3(p.m['O1'].t + 0.12)
        p.shot('O1', t, three=False)
        p.claim(type='open', player='O1', at='shot', min=1.6, says='pull-up in front of the drop')
        return reg(p)
    if option == 'pop':
        t = r3(p.m['O1'].t + 0.2)
        c = p.pass_('O1', 'O5', t, mark='p_pop')
        p.move('X5', max(t + 0.25, p.m['X5'].t + 0.02), [(-1.55, 7.85)], 'closeout', tag='late closeout')
        p.shot('O5', r3(c + 0.55), three=True)
        p.claim(type='open', player='O5', at='shot', min=1.6, says='the pop: the big is too deep')
        return reg(p)


def drop_under(pid='e2al4-drop-under', title='E2AL-004 drop: against a non-shooter the guard goes under the screen'):
    """V3 (audit 004-01): the guard's path is a second decision. Against a player who will not shoot, the ball handler's
    defender goes UNDER the screen (between the screener and the basket) and meets him on the other side; the big stays in
    a normal drop, the ball goes back out."""
    p = high_start(pid, title, 'drop', 'under', DROP['normal'])
    p.mark('drop', 0.45)
    p.dribble('O1', G, G + 1.6, [(0.6, 9.7), (1.55, 9.4), (2.35, 8.8)], 'jog', mark='drive')
    p.move('X1', G + 0.05, [(-0.12, 8.15), (0.45, 7.8), (1.2, 7.8), (1.9, 8.1)], 'run', tag='under the screen')
    p.mark('under', G + 0.05)
    p.move('O5', G + 0.5, [(0.1, 7.5), (-0.4, 5.5), (-0.45, 3.35)], 'run', tag='roll')
    p.move('X5', G + 0.45, [(1.1, 5.9)], 'shuffle', tag='contain')
    weak_sink(p, G + 0.35)
    p.move('O4', G + 0.9, [(-3.3, 8.75)], 'jog', tag='lift')
    t = r3(p.m['O1'].t + 0.3)
    c = p.pass_('O1', 'O4', t, mark='p_out')
    p.move('X4', t + 0.15, [(-2.95, 7.75)], 'closeout', tag='closeout')
    p.move('X5', max(t + 0.2, p.m['X5'].t + 0.02), [(-0.05, 4.0)], 'run', tag='back to the roller')
    p.move('X3', max(t + 0.3, p.m['X3'].t + 0.02), [(-4.4, 2.5)], 'run', tag='back home')
    return reg(p, end=c + 1.5)


# ------------------------------------------------------------------------------------------------ HEDGE
def hedge(pid, title, option):
    """option good: hedge + recover, X3 tags; late: the hedge stays too long, pocket pass to the roller; notag: X3 stays home;
    over: overcommitted hedge (too high and wide), O1 turns the corner underneath"""
    p = high_start(pid, title, 'hedge', option, (1.1, 7.95), 'run', 0.35)
    hx = (1.5, 9.75) if option != 'over' else (2.15, 10.55)
    p.move('X5', G - 0.25, [hx], 'closeout', tag='hedge')
    p.mark('hedge', G - 0.25)
    bump(p, 'X1', G - 0.05, G + (0.35 if option == 'good' else 0.7))
    if option == 'over':
        # O1 rejects the wide show and turns the corner inside, between the hedge and the screen line
        p.dribble('O1', G, G + 1.75, [(0.7, 9.65), (1.55, 8.75), (1.5, 6.8), (1.0, 4.2)], 'run', mark='drive')
        p.move('X1', G + 0.7, [(-0.15, 9.35), (0.95, 9.3), (1.2, 7.8)], 'run', tag='chase')
        p.move('O5', G + 0.95, [(-0.35, 7.6), (-1.2, 5.9)], 'jog', tag='roll')
        p.move('X5', G + 0.8, [(1.9, 8.6)], 'run', tag='late')
        weak_sink(p, G + 0.5, x3=(-1.2, 2.9))
        p.move('X3', p.m['X3'].t + 0.02, [(-0.15, 2.5)], 'run', tag='late help')
        p.layup('O1', p.m['O1'].t, finish=(0.55, 1.45))
        return reg(p)
    # O1 is pushed away from the basket: wide, then back up
    if option == 'good':
        p.dribble('O1', G, G + 1.7, [(0.45, 9.95), (0.95, 10.55), (0.45, 10.95)], 'jog', mark='pushed')
    else:
        p.dribble('O1', G, G + 1.25, [(0.45, 9.95), (0.75, 10.45), (0.3, 10.6)], 'jog', mark='pushed')
    p.move('O5', G + 0.45, [(0.35, 7.3), (0.25, 5.3), (0.15, 3.45)], 'run', tag='roll')
    if option == 'good':
        p.move('X1', G + 0.35, [(-0.25, 9.45), (-0.25, 10.25)], 'run', tag='recover')
        p.move('X5', G + 1.05, [(1.05, 8.0), (0.55, 5.0), (0.75, 3.85)], 'run', tag='recover to the roller')
        p.mark('recover', G + 1.05)
        weak_sink(p, G + 0.35, x3=(-0.95, 3.4))     # the low man TAGS the roller
        p.mark('tag', G + 0.35)
        p.move('X3', G + 2.25, [(-4.2, 2.55)], 'run', tag='back home')
        p.move('O4', G + 1.2, [(-3.2, 9.25)], 'jog', tag='lift')
        t = r3(max(p.m['O1'].t + 0.2, G + 2.3))
        c = p.pass_('O1', 'O4', t, mark='p_out')
        p.move('X4', t + 0.12, [(-2.95, 8.15)], 'closeout', tag='closeout')
        return reg(p, end=c + 1.5)
    # late recovery: X5 still showing, X1 still on the screen -> quick pass behind the hedge to the roller
    p.move('X1', G + 0.7, [(-0.6, 9.25), (-0.4, 9.85)], 'jog', tag='slow')
    t = r3(max(G + 1.35, p.m['O1'].t + 0.05))
    p.m['X5'].hold(t + 0.35)
    p.move('X5', t + 0.35, [(1.2, 8.1), (0.85, 6.2)], 'run', tag='late recovery')
    if option == 'late':
        weak_sink(p, G + 0.9, x3=(-2.0, 3.0))
        p.move('X3', p.m['X3'].t + 0.05, [(-0.8, 2.6)], 'run', tag='late tag')
    else:  # notag: the low man stays home in the corner
        p.move('X4', G + 0.6, [(-3.0, 6.2)], 'shuffle')
        p.move('X2', G + 0.6, [(4.85, 2.45)], 'adjust')
    c = p.pass_('O1', 'O5', t, style='bounce', mark='p_roll', lead=True)
    p.layup('O5', c, finish=(0.3, 1.45))
    p.claim(type='open', player='O5', at='p_roll_c', min=1.3, says='pass behind the hedge finds the roller')
    return reg(p)


# ------------------------------------------------------------------------------------------------ AT THE LEVEL (V3)
def level(pid, title, option):
    """V3 (corrections batch 01, audit 004-04): AT THE LEVEL. The big steps up to the level of the screen (beside the
    screener, not above it), shows his body and slows the ball while staying close to the roller; the ball handler's
    defender fights over the top fast; as soon as he is back the big retreats to the roller and the low man tags.
    option good: it works, ball back out. late: the guard is slow -> pocket pass, short roll behind the big, 4 v 3."""
    p = high_start(pid, title, 'level', option, (1.1, 7.95), 'run', 0.35)
    p.move('X5', G - 0.25, [(1.3, 8.7)], 'shuffle', tag='at the level of the screen')
    p.mark('level', G - 0.25)
    if option == 'good':
        bump(p, 'X1', G - 0.05, G + 0.3)
        p.dribble('O1', G, G + 1.65, [(0.6, 9.75), (1.45, 9.6), (2.05, 9.15)], 'jog', mark='slowed')
        p.move('X1', G + 0.3, [(-0.2, 9.45), (0.3, 9.85), (0.95, 9.95), (1.6, 9.75)], 'run', tag='over the top, fast')
        p.move('O5', G + 0.45, [(0.35, 7.4), (0.2, 5.6), (0.1, 3.7)], 'run', tag='roll')
        p.move('X5', G + 1.15, [(1.0, 7.5), (0.65, 5.4), (0.75, 4.2)], 'run', tag='back to the roller')
        p.mark('back', G + 1.15)
        weak_sink(p, G + 0.35, x3=(-0.95, 3.4))     # the low man TAGS the roller
        p.mark('tag', G + 0.35)
        p.move('X3', G + 2.35, [(-4.2, 2.55)], 'run', tag='back home')
        p.move('O4', G + 1.2, [(-3.2, 9.25)], 'jog', tag='lift')
        t = r3(max(p.m['O1'].t + 0.25, G + 2.35))
        c = p.pass_('O1', 'O4', t, mark='p_out')
        p.move('X4', t + 0.12, [(-2.95, 8.15)], 'closeout', tag='closeout')
        # V7 (learn_qa V2.1 T-3SEC, owner-authorised 20 Dec): the roller is not fed, so as the ball swings out he relocates
        # to the weak-side dunker spot (outside the lane, |x| > 2.45) instead of standing in the paint for 3.1 s (was parked
        # at (0.1, 3.7) from 3.67 s to the end). Starts after the pass (t >= 4.6, the end of shot 03-level-back), so only
        # shot 03-level-why changes; X5 stays in help in the lane with the ball on the other side.
        p.move('O5', max(t + 0.1, p.m['O5'].t + 0.02), [(2.7, 1.5)], 'run', vmax=3.6, tag='relocates to the dunker spot')
        return reg(p, end=c + 1.5)
    # late: X1 is slow over the top, the big has to stay with the ball; pocket pass to the short roll behind him
    bump(p, 'X1', G - 0.05, G + 0.7)
    p.dribble('O1', G, G + 1.0, [(0.6, 9.75), (1.3, 9.6)], 'jog', mark='slowed')
    p.move('X1', G + 0.7, [(-0.5, 9.3), (-0.15, 9.95)], 'jog', tag='slow over the top')
    p.move('O5', G + 0.56, [(0.4, 7.7), (0.35, 6.75)], 'run', tag='short roll')
    p.move('O3', G + 0.3, [(-6.9, 1.35)], 'adjust', tag='corner spot behind the line')
    weak_sink(p, G + 0.35, x3=(-1.75, 2.75))
    t = r3(max(G + 1.2, p.m['O1'].t + 0.2))
    p.m['X5'].hold(t + 0.3)
    c = p.pass_('O1', 'O5', t, style='bounce', fl=0.45, lead=True, mark='p_roll')
    p.move('X5', t + 0.3, [(0.95, 7.9)], 'run', tag='turns, too late')
    p.act('O5', {'type': 'face', 'from': r3(c + 0.05), 'to': r3(c + 0.7), 'face': 'rim'})
    # 4 v 3 behind the big: the low man steps up to the short roll, the corner behind him opens
    p.move('X3', c - 0.1, [(-0.55, 4.6)], 'run', tag='steps up to the short roll')
    c2 = p.pass_('O5', 'O3', r3(c + 0.75), style='overhead', fl=0.85, arc=3.0, mark='p_kick', min_hold=0.6)
    p.move('X4', r3(c + 0.9), [(-5.1, 3.4)], 'run', tag='late rotation')
    p.shot('O3', r3(c2 + 0.5), three=True)
    p.claim(type='open', player='O5', at='p_roll_c', min=1.3, says='pocket pass: the short roll is behind the big')
    p.claim(type='open', player='O3', at='shot', min=1.5, says='4 against 3 behind it')
    return reg(p)


# ------------------------------------------------------------------------------------------------ SWITCH
def switch(pid, title, option):
    """good: early call, X5 steps up flat and takes the ball, X1 stays attached to the roller.
    bad: late call, separation, O1 drives through the gap. mixed: X5 switches, X1 also chases the ball -> roller alone"""
    x5set = (1.25, 8.05) if option in ('good', 'mixed') else (1.4, 6.65)   # V6: bad = deeper and wider (was (0.95, 6.8))
    p = high_start(pid, title, 'switch', option, x5set, 'run', 0.35)
    if option in ('good', 'mixed'):
        p.act('X5', {'type': 'call', 'from': 1.2, 'to': 1.9, 'face': 'X1'})
        p.mark('call', 1.2)
        p.move('X5', G - 0.05, [(1.65, 9.05)], 'shuffle', tag='switch: takes the ball')
        p.mark('switch', G - 0.05)
        p.dribble('O1', G, G + 1.5, [(0.55, 9.85), (1.45, 10.15), (2.4, 10.0)], 'jog', mark='contained')
        p.move('X5', p.m['X5'].t + 0.05, [(2.35, 9.15)], 'shuffle', tag='stays in front')
        if option == 'good':
            bump(p, 'X1', G - 0.05, G + 0.2)
            p.move('O5', G + 0.4, [(0.3, 7.2), (0.2, 5.0), (0.05, 3.3)], 'run', tag='roll')
            p.move('X1', G + 0.4, [(-0.45, 7.35), (-0.55, 5.2), (-0.6, 3.45)], 'run', tag='attached to the roller')
            weak_sink(p, G + 0.4, x3=(-2.2, 2.85))
            p.move('O4', G + 1.0, [(-3.2, 9.15)], 'jog', tag='lift')
            t = r3(p.m['O1'].t + 0.3)
            c = p.pass_('O1', 'O4', t, mark='p_out')
            p.move('X4', t + 0.12, [(-2.95, 8.1)], 'closeout', tag='closeout')
            return reg(p, end=c + 1.5)
        # mixed: X1 ALSO goes to the ball (he expected a hedge) -> two on the ball, nobody on the roller
        bump(p, 'X1', G - 0.05, G + 0.3)
        p.move('X1', G + 0.35, [(-0.1, 9.5), (0.35, 10.5), (1.1, 11.1)], 'run', tag='also on the ball')
        p.move('O5', G + 0.3, [(0.2, 7.2), (0.05, 5.0)], 'run', tag='roll, alone')
        weak_sink(p, G + 0.7, x3=(-2.5, 3.0))
        t = r3(max(G + 1.3, p.m['O1'].t + 0.05))
        c = p.pass_('O1', 'O5', t, style='bounce', mark='p_roll', lead=True)
        p.layup('O5', c, finish=(-0.3, 1.45))
        p.claim(type='open', player='O5', at='p_roll_c', min=1.3, says='two on the ball, nobody on the roller')
        return reg(p)
    # bad: late call (X5 sitting deep), X1 hung on the screen, gap between them
    # V6 (owner 16 Dec, Error 03): the gap is made obvious: X5 calls it late and steps OUT to the ball side (right),
    # X1 stays hung on the screen longer and then sinks with the roller to the LEFT, O1 drives straight down the middle
    bump(p, 'X1', G - 0.05, G + 0.6)
    p.move('X5', G + 0.35, [(2.15, 7.45), (2.65, 8.3)], 'run', tag='late switch')
    p.mark('late', G + 0.35)
    p.dribble('O1', G, G + 1.7, [(0.8, 9.6), (1.05, 8.55), (0.75, 6.6), (0.3, 4.6)], 'run', mark='drive')
    p.move('O5', G + 0.35, [(-0.05, 8.0), (-1.25, 5.6), (-1.65, 3.7)], 'run', tag='roll')
    p.move('X1', G + 0.75, [(-1.2, 7.4), (-2.05, 5.6)], 'run', tag='late, follows the roller')
    weak_sink(p, G + 0.6, x3=(-1.7, 3.0))
    p.move('X3', p.m['X3'].t + 0.02, [(-0.4, 2.45)], 'run', tag='late help')
    p.layup('O1', p.m['O1'].t, finish=(0.3, 1.45))
    return reg(p)


def scram(pid, title):
    """after a switch: X1 (guard) is stuck behind O5 on the right block, X5 is on O1 at the wing. Before the entry pass
    the weak-side helper X4 fronts O5 and X1 runs out to O4 (the scram)."""
    from pnr import PnRPlay
    p = PnRPlay(pid, title, HIGH, 'switch', 'scram')
    off = {'O1': (5.2, 7.3), 'O2': (6.55, 1.35), 'O3': (-6.55, 1.35), 'O4': (-5.05, 7.05), 'O5': (2.55, 2.55)}
    de = {'X1': (2.15, 1.75), 'X2': (5.4, 2.35), 'X3': (-3.4, 2.55), 'X4': (-3.55, 6.35), 'X5': (4.5, 6.55)}
    p.start(off, de)
    p.dribble('O1', 0.0, 1.6, [(5.3, 7.5)], 'walk')
    p.act('O5', {'type': 'seal', 'from': 0.2, 'to': 1.6, 'face': 'X1'})
    p.mark('mismatch', 0.2)
    p.move('X4', 0.7, [(2.6, 3.5)], 'run', tag='scram: fronts the post')
    p.mark('scram', 0.7)
    p.move('X1', 1.15, [(0.3, 3.6), (-3.65, 6.4)], 'run', tag='runs out to the open man')
    p.move('X3', 0.8, [(-2.3, 3.0)], 'shuffle')
    p.move('X5', 0.5, [(4.65, 6.75)], 'adjust')
    p.dribble('O1', 1.6, 3.4, [(5.0, 8.3), (4.2, 8.9)], 'walk', mark='no entry')
    return reg(p, end=4.6)


# ------------------------------------------------------------------------------------------------ BLITZ
def blitz(pid, title, option):
    """good: trap above the screen, O1 retreats and throws back to O4. counter: out of the trap to the short roll ->
    X3 steps up -> weak-side corner O3 open, X4 late. split: gap between the two trappers, O1 splits it"""
    p = high_start(pid, title, 'blitz', option, (1.2, 8.05), 'run', 0.35)
    if option == 'split':
        # V6 (owner 16 Dec, Error 04): X5 jumps too far to the RIGHT of the ball (was (2.15, 10.05)) and X1 arrives late on
        # the left (was (0.35, 9.75)): a clear gap opens between the two trappers, right where O1 splits
        p.move('X5', G - 0.1, [(2.7, 10.2)], 'closeout', tag='trap (too high, too wide)')
        bump(p, 'X1', G - 0.05, G + 0.45)
        p.dribble('O1', G, G + 0.6, [(0.55, 9.75), (1.25, 9.8)], 'jog', mark='trap')
        p.move('X1', G + 0.45, [(-0.35, 9.3), (-0.15, 9.6)], 'jog', tag='trap (late, gap)')
        p.mark('gap', G + 0.6)
        p.dribble('O1', p.m['O1'].t, p.m['O1'].t + 1.5, [(1.3, 8.6), (1.0, 6.6), (0.6, 4.6)], 'run', mark='split')
        p.move('O5', G + 0.6, [(-0.6, 7.9), (-1.9, 6.5)], 'jog', tag='roll away (clears the lane)')
        weak_sink(p, G + 0.6, x3=(-1.3, 3.0))
        p.move('X3', p.m['X3'].t + 0.02, [(-0.1, 2.5)], 'run', tag='late help')
        p.layup('O1', p.m['O1'].t, finish=(0.4, 1.45))
        return reg(p)
    p.move('X5', G - 0.1, [(1.75, 9.4)], 'closeout', tag='trap')
    bump(p, 'X1', G - 0.05, G + 0.2)
    p.dribble('O1', G, G + 0.6, [(0.55, 9.85), (1.05, 10.1)], 'jog', mark='trap')
    p.move('X1', G + 0.2, [(-0.05, 9.75), (0.35, 10.55)], 'run', tag='trap')
    p.mark('trap', G + 0.6)
    for x, frm in (('X1', G + 0.65), ('X5', G + 0.55)):
        p.act(x, {'type': 'blitz', 'from': r3(frm), 'to': r3(G + 2.2), 'face': 'O1'})
    # behind the trap: 3 v 4. low man X3 takes the roller, X4 zones between O4 and O3, X2 sinks
    p.move('O5', G + 0.4, [(0.6, 7.6), (0.55, 6.35)], 'jog', tag='short roll')
    p.move('X3', G + 0.45, [(-1.3, 4.1), (-0.55, 4.85)], 'run', tag='low man takes the roller')
    p.move('X4', G + 0.5, [(-4.05, 4.6)], 'run', tag='zones two')
    p.move('X2', G + 0.6, [(4.6, 3.6)], 'shuffle', tag='sinks')
    if option == 'good':
        p.dribble('O1', p.m['O1'].t, G + 1.6, [(1.0, 10.9), (0.45, 11.25)], 'walk', mark='retreat')
        p.move('O4', G + 0.7, [(-4.1, 9.35)], 'jog', tag='lift')
        t = r3(max(G + 1.75, p.m['O1'].t + 0.05))
        c = p.pass_('O1', 'O4', t, style='overhead', mark='p_back')
        p.move('X4', t + 0.15, [(-3.85, 8.2)], 'closeout', tag='closeout')
        p.move('X5', t + 0.3, [(1.45, 5.55)], 'run', tag='back to his man')
        p.move('X3', max(t + 0.35, p.m['X3'].t + 0.02), [(-4.35, 2.55)], 'run', tag='back home')
        p.move('X1', t + 0.2, [(0.6, 10.2)], 'adjust')
        return reg(p, end=c + 1.5)
    # counter: out of the trap to the short roll, 4 v 3
    t = r3(G + 1.05)
    c = p.pass_('O1', 'O5', t, style='bounce', mark='p_short')
    p.move('X3', max(c - 0.25, p.m['X3'].t + 0.02), [(-0.35, 5.3)], 'adjust', tag='steps up')
    p.mark('stepup', c - 0.25)
    t2 = r3(c + 0.7)
    # 9 Dec owner review: overhead skip from the short roll; X4's late closeout comes down from the wing ABOVE the pass
    # lane (was (-5.55, 2.45), 0.5 m from the ball line: the ball went through his arms)
    # 13 Dec audit C-004-1 (SYS-2): overhead flight capped (was 1.32 s from flight(), apex ~3.8 m in the render);
    # SYS-2: T_max = sqrt(8 (3.3 - 2.25) / g) = 0.925 s -> V3.3 apex 2.25 + g T^2 / 8 = 3.29 m (cap 3.4). X4's late closeout from above the lane is unchanged (ball arrives earlier).
    c2 = p.pass_('O5', 'O3', t2, style='overhead', fl=0.92, arc=3.3, mark='p_corner')
    p.move('X4', t2 + 0.35, [(-5.2, 3.3)], 'closeout', tag='late rotation')
    p.shot('O3', r3(c2 + 0.5), three=True)
    p.claim(type='open', player='O3', at='shot', min=1.4, says='the weak-side corner is open')
    return reg(p)


# ------------------------------------------------------------------------------------------------ ICE (side)
def ice(pid, title, option):
    """good: X1 jumps to the top side before the screen, O1 goes baseline, X5 (dropped on the baseline side) contains,
    kick out. bad: angle set late (X1 square), O1 uses the screen into the middle, layup. pop: X5 low, O5 pops open."""
    p = setup(pid, title, SIDE, 'ice', option)
    o1 = SIDE['off']['O1']
    p.screen('O5', T_SET, G + 0.5, 'X1')
    p.mark('set', T_SET)
    if option in ('good', 'pop'):
        p.move('X1', 0.7, [(4.55, 7.6), (4.75, 8.45)], 'shuffle', tag='ICE: top side')
        p.mark('ice', 0.7)
        p.act('X1', {'type': 'topLock', 'from': 1.9, 'to': G + 0.5, 'face': 'O1'})
        p.move('X5', 0.6, [(4.1, 4.65)], 'run', tag='drops baseline side')
        p.mark('x5low', 0.6)
        p.dribble('O1', G, G + 1.5, [(5.85, 6.9), (5.95, 5.4), (5.55, 4.4)], 'run', mark='baseline')
        # V6 (owner 16 Dec, Error 02): X1 recovers on O1's INSIDE hip and ends BESIDE him, level (was outside and behind,
        # (6.25, 4.9)); X5 contains in front, between the ball and the roll (was (4.85, 3.95), on top of the ball)
        p.move('X1', G + 0.05, [(5.3, 7.1), (5.3, 5.5), (4.85, 4.45)], 'run', tag='on the hip')
        p.move('X5', G + 0.55, [(4.1, 4.0)], 'shuffle', tag='contains')
        p.move('X2', G + 0.4, [(-1.6, 2.6)], 'run', tag='low man in help')
        p.move('X3', G + 0.5, [(-2.8, 5.6)], 'shuffle', tag='help')
        p.move('X4', G + 0.5, [(-0.9, 7.6)], 'adjust', tag='help')
        if option == 'good':
            p.move('O5', G + 0.4, [(3.05, 6.0), (2.2, 4.4)], 'jog', tag='roll')
            p.move('X4', p.m['X4'].t + 0.05, [(0.55, 5.4)], 'run', tag='tags the roller')
            t = r3(p.m['O1'].t + 0.2)
            c = p.pass_('O1', 'O4', t, mark='p_out')
            p.move('X4', t + 0.15, [(-1.6, 8.3)], 'closeout', tag='closeout')
            return reg(p, end=c + 1.5)
        p.move('O5', G + 0.35, [(3.4, 8.5), (2.55, 9.35)], 'jog', tag='pop')
        t = r3(p.m['O1'].t + 0.15)
        c = p.pass_('O1', 'O5', t, mark='p_pop')
        p.move('X5', max(t + 0.25, p.m['X5'].t + 0.02), [(3.75, 4.75), (3.2, 7.55)], 'closeout', tag='late closeout')
        p.shot('O5', r3(c + 0.55), three=True)
        p.claim(type='open', player='O5', at='shot', min=1.6, says='the pop against ICE')
        return reg(p)
    # bad: X1 stays square (no angle), the screen hits him, O1 turns the corner into the middle
    p.move('X5', 0.6, [(3.7, 4.7)], 'run', tag='drops baseline side')
    p.mark('square', 1.25)
    bump(p, 'X1', G - 0.05, G + 0.6)
    p.dribble('O1', G, G + 1.9, [(4.65, 8.45), (3.3, 8.35), (1.9, 6.7), (0.75, 4.6)], 'run', mark='middle')
    p.move('X1', G + 0.6, [(4.4, 8.5), (3.3, 8.65), (2.2, 7.3)], 'run', tag='chases')
    p.move('O5', G + 0.5, [(3.4, 6.3), (2.7, 4.4)], 'jog', tag='roll')
    p.move('X5', G + 0.9, [(2.0, 4.0)], 'run', tag='late')
    p.move('X2', G + 0.6, [(-1.0, 2.6)], 'run', tag='late help')
    p.move('X4', G + 0.7, [(-0.3, 6.2)], 'run', tag='late help')
    p.layup('O1', p.m['O1'].t, finish=(0.45, 1.45))
    return reg(p)


# ------------------------------------------------------------------------------------------------ MISTAKE: no call
def nocall(pid, title):
    """no communication: X5 shows at the level expecting X1 to fight over, X1 runs blind into the screen and is stuck,
    X5 drifts back to the roller -> the lane opens, layup"""
    p = high_start(pid, title, 'drop', 'nocall', (1.05, 7.6), 'run', 0.35)
    bump(p, 'X1', G - 0.15, G + 0.85)
    p.mark('blind', G - 0.15)
    p.dribble('O1', G, G + 1.75, [(0.6, 9.65), (1.55, 8.75), (1.75, 6.9), (1.1, 4.3)], 'run', mark='drive')
    p.move('O5', G + 0.4, [(-0.15, 7.3), (-0.6, 5.4)], 'run', tag='roll')
    p.move('X5', G + 0.35, [(0.55, 5.9)], 'run', tag='goes with the roller')
    p.move('X1', G + 0.85, [(0.8, 8.4)], 'run', tag='too late')
    weak_sink(p, G + 0.7, x3=(-1.6, 3.0))
    p.move('X3', p.m['X3'].t + 0.02, [(-0.25, 2.5)], 'run', tag='late help')
    p.layup('O1', p.m['O1'].t, finish=(0.5, 1.45))
    return reg(p)


def build():
    drop('e2al4-drop-good', 'E2AL-004 drop: two on two, ball goes back out', 'good')
    drop('e2al4-drop-pullup', 'E2AL-004 drop (deep): pull-up in front of the big', 'pullup', 'deep')
    drop('e2al4-drop-pop', 'E2AL-004 drop: the screener pops', 'pop')
    drop_under()
    hedge('e2al4-hedge-good', 'E2AL-004 hedge and recover, low man tags', 'good')
    hedge('e2al4-hedge-late', 'E2AL-004 hedge: late recovery, pass behind the hedge', 'late')
    hedge('e2al4-hedge-notag', 'E2AL-004 mistake: nobody tags the roller', 'notag')
    hedge('e2al4-hedge-over', 'E2AL-004 mistake: overcommitted hedge', 'over')
    level('e2al4-level-good', 'E2AL-004 at the level: big at the screen level, guard over the top fast, big back to the roller, low man tags', 'good')
    level('e2al4-level-late', 'E2AL-004 at the level: slow guard, pocket pass to the short roll behind the big, 4 v 3', 'late')
    switch('e2al4-switch-good', 'E2AL-004 switch: early call, flat step-up, attached to the roller', 'good')
    switch('e2al4-switch-bad', 'E2AL-004 switch: late call, separation, drive through the gap', 'bad')
    switch('e2al4-mixed', 'E2AL-004 mistake: two defenders, two coverages', 'mixed')
    scram('e2al4-scram', 'E2AL-004 scram switch')
    blitz('e2al4-blitz-good', 'E2AL-004 blitz: trap, retreat, ball back out', 'good')
    blitz('e2al4-blitz-short', 'E2AL-004 blitz: short roll 4 v 3, weak-side corner', 'short')
    blitz('e2al4-blitz-split', 'E2AL-004 mistake: split blitz', 'split')
    ice('e2al4-ice-good', 'E2AL-004 ICE: top side, baseline, contain', 'good')
    ice('e2al4-ice-bad', 'E2AL-004 ICE: angle set late, middle drive', 'bad')
    ice('e2al4-ice-pop', 'E2AL-004 ICE: the pop', 'pop')
    nocall('e2al4-nocall', 'E2AL-004 mistake: no communication')
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    return ALL


if __name__ == '__main__':
    b = build()
    print(len(b), 'plays:', ', '.join(f"{k} {v['duration']:.1f}s" for k, v in b.items()))
