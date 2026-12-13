#!/usr/bin/env python3
"""E2A LEARN 009 - HELP DEFENSE & DEFENSIVE ROTATIONS: every play of the lesson (game speed; the edit remaps time).

Rotation system: learn/lib/helpkit.py (FIVE_OUT alignment, gap / help-side spots, middle vs baseline drive rules, rotate up,
X-out, closeouts). Pick and roll pieces: learn/lib/pnr.py (HIGH alignment, drop). Coach frame (sx right, y up from the
baseline, rim (0, 1.575)).

  python3 learn/episodes/E2AL-009/plays.py   -> template/tactical/plays/e2al9-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, ball_rules, flight  # noqa: E402
from helpkit import (OFF5, spots, setup, drive_baseline, drive_middle, trap_box, sink_fill, closeout, toward, chase, step_back, smooth_tracks)  # noqa: E402
import pnr  # noqa: E402

ALL = {}

# C-009-2 (audit 13 Dec, E2AL-009-S-HIGHPASS): a half-court kick-out does not fly to 4 m. Apex 3.2 m (half-court cap 3.4 m)
# and a flight time consistent with that apex (release 2.2 m, catch 1.6 m): ~1.02 s instead of ~1.3 s. The defence that
# reacts to the pass keeps the same margin at the catch: its reactions move earlier by the same amount (they read the
# passer's eyes), see kick().
G, APEX_HALF, APEX_CAP = 9.81, 3.2, 3.4


CHEST_FL = 0.90                                        # SYS-2: 0.90 s: rendered chest apex <= 2.4 m (0.93 gave 2.44 m)


def ballistic_fl(apex, rel=2.2, catch=1.6):
    return r3(math.sqrt(2 * (apex - rel) / G) + math.sqrt(2 * (apex - catch) / G))


def kick_saving(p, a, b, t, apex=APEX_HALF):
    pa, pb = p.pos(a, t), p.pos(b, t + 0.6)
    old = flight('overhead', math.hypot(pa[0] - pb[0], pa[1] - pb[1]))
    return r3(old - min(old, ballistic_fl(min(apex, APEX_CAP))))


def kick(p, a, b, t, apex=APEX_HALF, mark='kick', **kw):
    """overhead kick-out with a half-court apex. Returns (catch time, td): td = the time the defence reacts from, i.e. the
    release minus the flight time saved, so every defender arrives with the same margin as with the old 4.2 m lob."""
    apex = min(apex, APEX_CAP)
    pa, pb = p.pos(a, t), p.pos(b, t + 0.6)
    old = flight('overhead', math.hypot(pa[0] - pb[0], pa[1] - pb[1]))
    fl = min(old, ballistic_fl(apex))
    c = p.pass_(a, b, t, style='overhead', arc=apex, fl=fl, mark=mark, **kw)
    return c, r3(t - (old - fl))
PLAYS = os.path.join(HERE, '..', '..', '..', 'tactical', 'plays')


def reg(p, end=None, **meta):
    p.finish(end=end)
    if not hasattr(p, 'guard_log'):          # pnr.PnRPlay: man-to-man metadata for the validators
        _td = p.to_dict
        def to_dict():
            d = _td()
            for q in d['players']:
                if q['team'] == 'X':
                    q['guards'] = q['id'].replace('X', 'O')
            d['learnMeta'].update({'man': {f'X{i}': f'O{i}' for i in range(1, 6)}, 'guardLog': [], 'screens': []})
            return d
        p.to_dict = to_dict
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'calls': getattr(p, 'calls', []), **meta}
    d = p.to_dict()
    keep = [e['player'] for e in d['ball'] if e['type'] == 'layup']
    smooth_tracks(d, keep=keep)
    ball_rules(d)                            # 2026-12-09 owner review: shared ball-handling rules (playkit)
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return p


# ================================================================================================ chapter 2-3: the shell
def shell():
    """ball moves top -> right wing -> right corner -> right wing -> top -> left wing; all five jump while the ball is in the air"""
    p = setup('e2al9-shell', 'E2AL-009 shell: positions change with every pass', ball='O1', key='TOP')
    p.hold_to(1.0)
    seq = [('O1', 'O2', 'R_WING', 'X2'), ('O2', 'O5', 'R_CORNER', 'X5'), ('O5', 'O2', 'R_WING', 'X2'),
           ('O2', 'O1', 'TOP', 'X1'), ('O1', 'O3', 'L_WING', 'X3')]
    t = 1.0
    for i, (a, b, key, ob) in enumerate(seq):
        c = p.pass_(a, b, t, mark=f'p{i + 1}', min_hold=1.6)
        p.shift(p.marks[f'p{i + 1}'], key, onball=ob)
        p.mark('at_' + key + str(i + 1), c)
        t = c + 1.9
    return reg(p, end=t + 0.4)


def deny():
    """ball at the top: the two one-pass-away defenders deny (hand in the lane); O1 cannot swing, holds"""
    p = setup('e2al9-deny', 'E2AL-009 denial: one pass away, hand in the passing lane', ball='O1', key='TOP', deny=True)
    p.dribble('O1', 0.3, 2.2, [(0.35, 9.0)], 'walk')
    p.move('O2', 0.4, [(5.6, 6.9)], 'walk')
    p.move('X2', 0.5, [(4.7, 7.35)], 'adjust')
    return reg(p, end=3.4)


# ================================================================================================ chapter 1 / mistakes
def iso():
    """five isolated defenders: everyone glued to his man, nobody helps the baseline drive -> layup"""
    sp = {'X1': (0.0, 7.95), 'X2': (4.55, 5.95), 'X3': (-4.45, 6.05), 'X4': (-5.85, 1.75), 'X5': (5.75, 1.85)}
    p = setup('e2al9-iso', 'E2AL-009 isolated defenders: nobody helps, layup', key='R_WING')
    for k, v in sp.items():
        p.m[k].wp = [[0.0, v[0], v[1]]]
        p.m[k].pos = v
    p.hold_to(0.8)
    end = drive_baseline(p, path=((5.6, 5.3), (5.0, 3.6), (3.6, 2.4), (2.1, 1.85)), gap=1.0, lag=0.3)
    p.layup('O2', end, finish=(0.75, 1.4))
    p.claim(type='open', player='O2', at='gather', min=0.95, says='nobody helps: only the beaten defender, behind')
    return reg(p)


# ================================================================================================ chapter 6 + 1: baseline rotation
def baseline_rot(pid='e2al9-base-rot', title='E2AL-009 baseline drive: low man, sink and fill, kick-out, rotate up'):
    p = setup(pid, title)
    p.hold_to(0.8)
    end = drive_baseline(p)
    trap_box(p, 1.05)
    p.guard('X4', 'O2', 2.0)
    sink_fill(p, 1.2)
    p.move('X5', 1.3, [(5.95, 2.0)], 'adjust', tag='stays home')
    t = r3(end + 0.2)
    c, td = kick(p, 'O2', 'O4', t)
    p.call(td, 'X3', 'GOT CORNER!')
    closeout(p, 'X3', td + 0.05, (-5.85, 1.75), chop=1.3)
    p.move('X1', td + 0.2, [(-4.35, 6.2)], 'run', tag='rotate up: takes the wing')
    p.call(td + 0.25, 'X1', 'GOT WING!')
    p.move('X2', td + 0.2, [(0.1, 7.95)], 'sprint', vmax=5.6, tag='beaten defender sprints to the top')
    for x, o in (('X3', 'O4'), ('X1', 'O3'), ('X2', 'O1')):
        p.guard(x, o, t + 0.3)
    t2 = r3(c + 1.1)
    c2 = p.pass_('O4', 'O3', t2, mark='swing')
    p.move('X3', t2 + 0.15, [(-4.6, 3.1)], 'shuffle', tag='jump to the ball')
    p.move('X1', max(t2 + 0.1, p.m['X1'].t + 0.02), [(-4.55, 5.85)], 'adjust', tag='on the ball')
    p.mark('rotated', c2)
    return reg(p, end=c2 + 1.3)


# ================================================================================================ chapter 8: X-out
def xout(pid='e2al9-xout', title='E2AL-009 X-out: high defender to the corner, low man to the wing', wrong=False):
    p = setup(pid, title)
    p.hold_to(0.8)
    end = drive_baseline(p)
    trap_box(p, 1.05)
    p.guard('X4', 'O2', 2.0)
    split = (-3.05, 5.55)
    p.move('X3', 1.2, [split], 'shuffle', tag='between two: wing and corner')
    p.move('X1', 1.25, [(0.9, 7.05)], 'adjust', tag='stays home on his shooter')
    p.move('X5', 1.3, [(5.95, 2.0)], 'adjust', tag='stays home')
    t = r3(end + 0.2)
    c, td = kick(p, 'O2', 'O4', t)
    if not wrong:
        p.call(td - 0.3, 'X4', 'X-OUT!')
        closeout(p, 'X3', td + 0.05, (-5.85, 1.75), chop=1.3)
        p.move('X2', td + 0.55, [(2.45, 3.25), (2.0, 2.6)], 'shuffle', tag='takes the driver')
        p.move('X4', td + 0.35, [(-3.95, 5.6)], 'sprint', vmax=5.6, tag='X-out: low man to the wing')
        p.guard('X3', 'O4', td + 0.3)
        p.guard('X4', 'O3', td + 1.5)
        p.guard('X2', 'O2', td + 0.4)
        t2 = r3(c + 1.1)
        c2 = p.pass_('O4', 'O3', t2, mark='swing')
        p.move('X4', max(t2 + 0.05, p.m['X4'].t + 0.02), [(-4.55, 5.95)], 'adjust', tag='closeout: chop steps')
        p.move('X3', t2 + 0.15, [(-4.6, 3.1)], 'shuffle', tag='jump to the ball')
        p.mark('covered', c2)
        return reg(p, end=c2 + 1.3)
    # wrong: both run to the corner, the wing is open
    closeout(p, 'X3', td + 0.05, (-5.85, 1.75), chop=1.3)
    p.move('X4', td + 0.3, [(-4.4, 2.75)], 'sprint', vmax=5.6, tag='also runs to the corner')
    p.move('X2', td + 0.55, [(2.45, 3.25), (2.0, 2.6)], 'shuffle')
    p.guard('X4', 'O4', td + 1.5)
    p.guard('X3', 'O4', td + 0.3)
    t2 = r3(c + 0.9)
    c2 = p.pass_('O4', 'O3', t2, mark='swing')
    p.shot('O3', r3(c2 + 0.5), three=True)
    p.claim(type='open', player='O3', at='shot', min=3.0, says='both took the corner: the wing is open')
    return reg(p)


# ================================================================================================ chapter 4 / 7: middle drive
def middle(pid, title, mode):
    """mode: commit (help, kick-out, helper recovers), stunt, early, late, norecover, deep (low man meets at the paint)"""
    p = setup(pid, title)
    if mode == 'early':
        p.hold_to(0.95)
        p.move('X1', 0.35, [(2.45, 5.95)], 'run', tag='helps too early')
        p.move('O2', 0.4, [(5.35, 6.4)], 'adjust', tag='jab')
        c = p.pass_('O2', 'O1', 0.95, mark='kick')
        closeout(p, 'X1', 1.15, (0.35, 8.0), ctrl=False)
        p.shot('O1', r3(c + 0.45), three=True)
        p.claim(type='open', player='O1', at='shot', min=1.6, says='help too early: the pass beats it')
        return reg(p)
    p.hold_to(0.8)
    if mode == 'stunt':
        p.dribble('O2', 0.8, 1.75, [(4.3, 6.9), (3.65, 6.05)], 'run', mark='drive')
        p.move('X2', 1.05, [(4.1, 5.45), (3.05, 5.35)], 'run', tag='recovers in front')
        p.move('X1', 1.0, [(2.35, 6.25)], 'shuffle', tag='stunt')
        p.mark('stunt', 1.0)
        p.move('X1', 1.75, [(1.25, 7.45)], 'shuffle', tag='back to his man')
        p.dribble('O2', 2.0, 2.9, [(4.75, 6.6)], 'jog', mark='retreat')
        p.move('X2', 2.15, [(4.15, 5.85)], 'shuffle')
        t = r3(p.m['O2'].t + 0.3)
        c = p.pass_('O2', 'O1', t, mark='back')
        p.shift(t, 'TOP', onball='X1', skip=('X2',))
        p.move('X2', t + 0.15, [(3.75, 6.05)], 'shuffle')
        return reg(p, end=c + 1.4)
    path = ((4.7, 6.95), (3.85, 6.35), (3.1, 5.4), (2.65, 4.6))
    if mode in ('late', 'deep'):
        path = ((4.7, 6.95), (3.75, 6.2), (2.8, 4.95), (1.95, 3.75))
    if mode == 'deep2':
        path = ((4.7, 6.95), (3.65, 6.15), (2.55, 4.75), (1.65, 3.45))
    end = drive_middle(p, path=path, **({'gap': 2.0 if mode == 'late' else 1.05, 'lag': 0.3} if mode in ('late', 'deep', 'deep2') else {}))
    if mode == 'late':
        p.move('X1', 2.0, [(1.45, 4.9)], 'run', tag='helps too late')
        p.move('X4', 1.2, [(-0.6, 2.45)], 'shuffle', tag='holds the rim')
        p.shot('O2', r3(end + 0.12), three=False)
        p.claim(type='open', player='O2', at='shot', min=1.0, says='help too late: pull-up in the lane')
        return reg(p)
    if mode == 'deep':
        p.move('X1', 1.7, [(1.6, 5.45)], 'run', tag='late')
        p.move('X4', 1.2, [(1.1, 3.0)], 'run', tag='low man meets the ball at the paint')
        p.guard('X4', 'O2', 2.0)
        p.call(1.2, 'X4', 'BALL!')
        p.move('X3', 1.35, [(-1.6, 2.7)], 'run', tag='rotates down')
        p.call(1.45, 'X3', 'GOT YOU!')
        p.mark('lowman', 1.2)
        t = r3(end + 0.2)
        c, td = kick(p, 'O2', 'O4', t, apex=APEX_CAP)  # X3 is still rotating down: he cannot leave earlier, the cap keeps the margin
        p.move('O2', t + 0.15, [(3.15, 4.25), (4.55, 5.75)], 'jog', tag='kicks and gets out of the lane (3 s)')
        closeout(p, 'X3', td + 0.05, (-5.85, 1.75), chop=1.3)
        p.guard('X3', 'O4', td)
        p.move('X2', td + 0.1, [(2.65, 3.0)], 'shuffle', tag='takes his man back')
        p.move('X2', t + 0.45, [(3.75, 4.85)], 'shuffle', tag='stays with his man')
        p.move('X4', td + 0.3, [(-2.9, 4.8)], 'run', tag='rotates to the open wing')
        p.guard('X4', 'O3', td + 1.2)
        return reg(p, end=c + 1.5)
    if mode == 'deep2':
        # V3 (corrections batch 01, audit 009-03): the drive BEATS the gap help and gets deep. The low man steps up and
        # protects the rim, the weak side rotates down behind him; kick-out to the weak side: the nearest defender closes
        # out under control, the next one (the low man, X-out logic) takes the next pass.
        p.move('X1', 0.95, [(2.55, 6.0)], 'shuffle', tag='gap help: steps in')
        p.mark('help', 0.95)
        p.call(0.95, 'X1', 'HELP!')
        p.move('X1', 1.55, [(1.6, 6.45)], 'run', tag='beaten by the drive, sinks to the nail')
        p.mark('beat', 1.45)
        p.move('X4', 1.3, [(0.85, 2.7)], 'run', tag='low man steps up: protects the rim')
        p.guard('X4', 'O2', 2.0)
        p.call(1.3, 'X4', 'BALL!')
        p.mark('lowman', 1.3)
        p.move('X3', 1.45, [(-1.85, 2.55)], 'run', tag='weak side rotates down behind him')
        p.call(1.55, 'X3', 'GOT BOTTOM!')
        p.mark('rotate', 1.45)
        p.move('X5', 1.3, [(5.95, 2.0)], 'adjust', tag='ball-side corner stays home')
        t = r3(end + 0.2)
        c, td = kick(p, 'O2', 'O4', t, apex=APEX_CAP)  # X3 still rotating down: cap apex keeps the margin
        # C-009-1 (audit 13 Dec, 3 seconds): the driver kicks and cuts out of the lane to the wing, X2 goes with him
        p.move('O2', t + 0.15, [(2.55, 4.65), (4.5, 5.9)], 'jog', tag='kicks and gets out of the lane (3 s)')
        closeout(p, 'X3', td + 0.05, (-5.85, 1.75), chop=1.3)
        p.guard('X3', 'O4', td)
        p.move('X2', t + 0.75, [(3.75, 4.8)], 'shuffle', tag='takes the driver back: goal side')
        p.guard('X2', 'O2', td + 0.1)
        p.move('X4', td + 0.3, [(-3.6, 5.2)], 'run', tag='next one: takes the next pass')
        p.call(td + 0.35, 'X4', 'GOT WING!')
        p.move('X1', td + 0.25, [(0.3, 7.9)], 'shuffle', tag='back to his man')
        p.guard('X4', 'O3', td + 1.2)
        t2 = r3(c + 1.15)
        c2 = p.pass_('O4', 'O3', t2, mark='swing')
        p.move('X4', max(t2 + 0.05, p.m['X4'].t + 0.02), [(-4.55, 5.95)], 'adjust', tag='closeout under control: chop steps')
        p.move('X3', t2 + 0.15, [(-4.6, 3.1)], 'shuffle', tag='jump to the ball')
        p.mark('covered', c2)
        return reg(p, end=c2 + 1.4)
    # commit / norecover
    p.move('X1', 1.0, [(1.8, 4.6)], 'run', tag='commits: stops the ball')
    p.mark('help', 1.0)
    p.call(1.0, 'X1', 'HELP!')
    p.move('X4', 1.2, [(-0.6, 2.45)], 'shuffle', tag='low man holds the rim')
    p.move('X3', 1.25, [(-0.95, 4.65)], 'shuffle', tag='weak side sinks')
    p.move('X5', 1.3, [(5.25, 2.55)], 'adjust', tag='stays home')
    t = r3(end + 0.2)
    c = p.pass_('O2', 'O1', t, mark='kick')
    p.move('X2', t - 0.05, [(3.6, 4.3), (2.35, 3.8)], 'shuffle', tag='recovers to his man')
    if mode == 'norecover':
        p.move('X1', t + 0.6, [(1.55, 4.9)], 'adjust', tag='stays in the paint')
        p.shot('O1', r3(c + 0.5), three=True)
        p.claim(type='open', player='O1', at='shot', min=3.0, says='the helper stayed: the shooter is open')
        return reg(p)
    closeout(p, 'X1', t + 0.02, (0.3, 7.95), chop=1.1)
    p.mark('recover', t)
    p.move('X3', c + 0.1, [(-3.75, 6.05)], 'shuffle', tag='back to the gap')
    p.move('X4', c + 0.15, [(-2.75, 2.75)], 'shuffle')
    p.move('X5', c + 0.15, [(2.75, 2.75)], 'shuffle')
    return reg(p, end=c + 1.6)


# ================================================================================================ chapter 9: closeouts
def closeouts(pid, title, ctrl):
    """after a drive: O2 holds at the right block (X4 on him), X3 low, O4 in the corner; kick-out and closeout"""
    s = spots('R_WING')
    s.update({'X4': (2.0, 2.85), 'X2': (3.6, 2.85), 'X3': (-1.75, 2.9), 'X1': (0.35, 5.5)})
    off = dict(OFF5)
    off['O2'] = (2.95, 2.15)
    p = setup(pid, title, off=off)
    for k, v in s.items():
        p.m[k].wp = [[0.0, v[0], v[1]]]
        p.m[k].pos = v
    p.man = {'X1': 'O1', 'X2': 'O2', 'X3': 'O3', 'X4': 'O2', 'X5': 'O5'}
    p.guard('X3', 'O4', 0.7); p.guard('X1', 'O3', 0.7); p.guard('X2', 'O1', 1.9)
    t = r3(0.6 + kick_saving(p, 'O2', 'O4', 0.6))   # C-009-2: shorter flight -> release later, same catch, same defence
    p.hold_to(t)
    c, td = kick(p, 'O2', 'O4', t)
    p.move('X1', 0.8, [(-4.35, 6.2)], 'run')
    p.move('X2', 0.8, [(0.1, 7.95)], 'sprint', vmax=5.6)
    if ctrl:
        closeout(p, 'X3', 0.65, (-5.85, 1.75), chop=1.4)
        p.act('X3', {'type': 'closeout', 'face': 'O4', 'from': r3(c - 0.2), 'to': r3(c + 1.2)})
        t2 = r3(c + 1.25)
        p.mark('fake', c + 0.35)
        c2 = p.pass_('O4', 'O3', t2, mark='swing')
        p.move('X3', t2 + 0.12, [(-4.6, 3.1)], 'shuffle', tag='jump to the ball')
        p.move('X1', max(t2, p.m['X1'].t + 0.02), [(-4.55, 5.85)], 'adjust')
        return reg(p, end=c2 + 1.3)
    closeout(p, 'X3', 0.65, (-6.15, 2.35), ctrl=False)
    p.mark('fake', c + 0.2)
    end = p.dribble('O4', c + 0.35, c + 1.4, [(-5.75, 0.85), (-4.3, 0.95), (-3.05, 1.75)], 'run', mark='drive')
    p.move('X3', max(c + 0.7, p.m['X3'].t + 0.02), [(-5.6, 1.85), (-4.3, 2.1)], 'run', tag='beaten, turns and chases')
    p.move('X1', max(c + 0.6, p.m['X1'].t + 0.1), [(-2.9, 3.6)], 'run', tag='must help again')
    t = r3(end + 0.15)
    c2 = p.pass_('O4', 'O3', t, mark='swing')
    p.shot('O3', r3(c2 + 0.45), three=True)
    p.claim(type='open', player='O3', at='shot', min=2.5, says='uncontrolled closeout: the next pass is open')
    return reg(p)


# ================================================================================================ chapter 10 mistakes
def ballwatch(pid, title, sees):
    """ball on the right wing; the left corner cuts baseline behind the low man"""
    p = setup(pid, title)
    p.m['X2'].wp, p.m['X2'].pos = [[0.0, 5.35, 5.65]], (5.35, 5.65)
    p.hold_to(0.7)
    p.move('O4', 0.5, [(-5.4, 0.95), (-3.3, 0.85)], 'run', vmax=4.6, tag='baseline cut')
    if sees:
        p.m['O4'].wp, p.m['O4'].moves = [p.m['O4'].wp[0]], []
        p.m['O4'].pos, p.m['O4'].t = (-6.55, 1.35), 0.0
        p.move('O4', 0.5, [(-5.4, 0.95), (-3.7, 0.85)], 'cut', tag='baseline cut')
        p.move('X4', 0.75, [(-2.6, 1.25)], 'shuffle', tag='sees the cut, steps in')
        p.call(0.7, 'X4', 'CUTTER!')
        p.dribble('O2', 0.7, 2.6, [(5.45, 6.75)], 'walk')
        p.move('O4', p.m['O4'].t + 0.2, [(-4.3, 1.2), (-6.3, 1.4)], 'jog', tag='back out')
        p.move('X4', p.m['O4'].t - 0.6, [(-1.0, 2.5)], 'shuffle')
        return reg(p, end=4.6)
    # C-009-2: lead pass to the cutter at the half-court cap (3.4 m, ~1.11 s instead of 1.25 s at 3.6 m; 3.0-3.2 m fly through
    # the ball-watching X4, test-play lane < 0.6 m); released later so the
    # cutter still meets it at the same spot and time
    fl = ballistic_fl(3.4)
    c = p.pass_('O2', 'O4', r3(1.3 + 1.25 - fl), style='overhead', arc=3.4, fl=fl, lead=True, mark='cutpass')
    p.act('O4', {'type': 'face', 'face': 'rim', 'from': r3(c + 0.05), 'to': r3(c + 1.2)})
    p.layup('O4', c, finish=(-0.75, 1.35))
    p.claim(type='open', player='O4', at='cutpass_c', min=1.2, says='ball-watching: the cutter is free')
    return reg(p)


def drift():
    """middle drive; X3 sinks and loses O3, who drifts to the slot behind him -> kick-out three"""
    p = setup('e2al9-m-drift', 'E2AL-009 mistake: losing your man (drift)')
    p.hold_to(0.8)
    end = drive_middle(p)
    p.move('X1', 1.0, [(1.8, 4.3)], 'run', tag='commits')
    p.move('X3', 1.1, [(-0.7, 4.4)], 'run', tag='sinks, watches only the ball')
    p.move('O3', 1.2, [(-4.6, 7.6), (-3.35, 8.5)], 'jog', tag='drifts behind')
    p.move('X4', 1.2, [(-0.6, 2.45)], 'shuffle')
    t = r3(end + 0.25)
    c = p.pass_('O2', 'O3', t, mark='kick')
    p.move('X3', t + 0.5, [(-2.6, 7.1)], 'run', tag='late')
    p.shot('O3', r3(c + 0.45), three=True)
    p.claim(type='open', player='O3', at='shot', min=2.0, says='lost his man: open three')
    return reg(p)


def corner_help():
    """baseline drive; the ball-side corner defender helps off the shooter -> kick to the corner"""
    p = setup('e2al9-m-cornerhelp', 'E2AL-009 mistake: helping off a dangerous shooter')
    p.hold_to(0.8)
    end = drive_baseline(p)
    p.move('X5', 1.05, [(3.6, 1.0)], 'run', tag='helps off the corner')
    p.move('X4', 1.2, [(-0.7, 2.3)], 'shuffle')
    t = r3(end + 0.15)
    c = p.pass_('O2', 'O5', t, mark='kick')
    p.move('X5', t + 0.45, [(5.6, 1.05)], 'run', tag='late')
    p.shot('O5', r3(c + 0.4), three=True)
    p.claim(type='open', player='O5', at='shot', min=1.4, says='helped off the corner shooter')
    return reg(p)


def static():
    """ball reversal O2 -> O1 -> O3; the right side stays where it was, nobody jumps; O3 drives baseline for a layup"""
    p = setup('e2al9-m-static', 'E2AL-009 mistake: static weak side, empty help')
    p.hold_to(0.7)
    c = p.pass_('O2', 'O1', 0.7, mark='p1')
    p.move('X1', 0.85, [(0.0, 7.95)], 'shuffle')
    c2 = p.pass_('O1', 'O3', c + 1.0, mark='p2')
    closeout(p, 'X3', c + 1.1, (-4.6, 5.95), chop=1.0)
    p.move('X1', c + 1.15, [(-0.5, 8.1)], 'adjust')
    p.move('X4', c + 1.2, [(-5.6, 1.85)], 'adjust', tag='stays in the corner')
    T3 = r3(p.m['X3'].t + 0.15)
    p.hold_to(T3)
    end = p.dribble('O3', T3, T3 + 1.5, [(-5.6, 5.3), (-4.9, 3.4), (-3.4, 2.3), (-2.2, 1.85)], 'run', mark='drive')
    chase(p, 'X3', 'O3', T3 + 0.12, end + 0.2, gap=0.5, lag=0.3, side=0.95, blend=1.6)
    p.layup('O3', end, finish=(-0.75, 1.4))
    p.claim(type='open', player='O3', at='gather', min=1.0, says='static weak side: nobody in help')
    return reg(p)


# ================================================================================================ chapter 5 / 11: pick and roll
def pnr_tag(pid='e2al9-pnr-tag', title='E2AL-009 pick and roll: drop, the low man tags the roller, weak side sinks', extra=False):
    G = pnr.T_GO
    p = pnr.setup(pid, title, pnr.HIGH, 'drop', 'tag')
    p.move('X5', 0.45, [(0.85, 6.5)], 'shuffle', dur=r3(pnr.T_SET + 0.1 - 0.45), tag='drop')
    p.screen('O5', pnr.T_SET, G + 0.55, 'X1')
    p.act('X1', {'type': 'bump', 'from': r3(G - 0.05), 'to': r3(G + 0.3), 'face': 'O5'})
    p.dribble('O1', G, G + 1.85, [(0.6, 9.7), (1.6, 9.05), (2.45, 7.75), (2.85, 6.85)], 'run', mark='drive')
    p.move('X1', G + 0.3, [(-0.15, 9.35), (0.85, 9.55), (1.75, 8.6), (2.2, 7.95)], 'run', tag='over the top')
    p.move('O5', G + 0.5, [(0.3, 7.5), (0.2, 5.5), (0.1, 3.35)], 'run', tag='roll')
    p.move('X5', G + 0.45, [(1.35, 5.65)], 'shuffle', tag='contain')
    p.move('X3', G + 0.35, [(-0.9, 3.25)], 'run', tag='low man tags the roller')
    p.mark('tag', G + 0.35)
    p.move('X4', G + 0.4, [(-3.75, 4.6)], 'shuffle', tag='sinks: splits wing and corner')
    p.move('X2', G + 0.45, [(4.75, 2.6)], 'adjust')
    p.move('O4', G + 0.9, [(-3.3, 8.75)], 'jog', tag='lift')
    t = r3(p.m['O1'].t + 0.25)
    c = p.pass_('O1', 'O4', t, mark='p_out')
    closeout(p, 'X4', t + 0.1, (-3.05, 7.85), chop=1.1)
    p.move('X5', max(t + 0.2, p.m['X5'].t + 0.02), [(0.75, 4.05)], 'run', tag='back to the roller')
    # C-009-1 (audit 13 Dec, 3 seconds): the roller does not park in the lane: after the kick-out he flashes to the high
    # post (y >= 5.95) before 2.8 s in the lane; his defender goes with him. The passes do not move.
    p.move('O5', max(t + 0.3, p.m['O5'].t + 0.05), [(-0.55, 4.6), (-0.3, 6.35)], 'jog', tag='roller flashes high: out of the lane')
    p.move('X5', p.m['X5'].t + 0.25, [(0.3, 5.35)], 'shuffle', tag='goes with the roller')
    p.move('X3', max(t + 0.3, p.m['X3'].t + 0.02), [(-3.6, 2.7)], 'run', tag='back toward his man')
    p.move('X1', max(t + 0.1, p.m['X1'].t + 0.02), [(2.45, 7.55)], 'adjust')
    if not extra:
        return reg(p, end=c + 1.6)
    t2 = r3(c + 1.15)
    c2 = p.pass_('O4', 'O3', t2, mark='extra', fl=CHEST_FL)  # SYS-2: chest pass apex <= 2.4 m in V3.3 (was 2.57 m)
    closeout(p, 'X3', t2 + 0.05, (-5.85, 2.0), chop=1.1)
    p.move('X4', t2 + 0.15, [(-2.9, 6.5)], 'shuffle', tag='jump to the ball')
    p.mark('contest', c2 + 0.75)
    return reg(p, end=c2 + 1.8)


# ================================================================================================ chapter 11 possessions
def pos1():
    """top -> right wing; middle drive; gap help; kick-out; helper recovers; swing to the left wing; controlled closeout"""
    p = setup('e2al9-pos1', 'E2AL-009 possession 1: middle drive, help and recover, controlled closeout', ball='O1', key='TOP')
    p.hold_to(0.9)
    c = p.pass_('O1', 'O2', 0.9, mark='entry')
    p.shift(0.9, 'R_WING', onball='X2')
    T = r3(c + 0.9)
    end = drive_middle(p, t=T)
    p.move('X1', T + 0.2, [(1.8, 4.6)], 'run', tag='commits')
    p.mark('help', T + 0.2)
    p.call(T + 0.2, 'X1', 'HELP!')
    p.move('X4', T + 0.4, [(-0.6, 2.45)], 'shuffle')
    p.move('X3', T + 0.45, [(-0.95, 4.65)], 'shuffle')
    t = r3(end + 0.2)
    c1 = p.pass_('O2', 'O1', t, mark='kick')
    p.move('X2', t - 0.05, [(3.6, 4.3), (2.35, 3.8)], 'shuffle')
    closeout(p, 'X1', t + 0.02, (0.3, 7.95), chop=1.1)
    p.mark('recover', t)
    p.move('X3', c1 + 0.1, [(-3.75, 6.05)], 'shuffle')
    p.move('X4', c1 + 0.15, [(-2.75, 2.75)], 'shuffle')
    p.move('X5', c1 + 0.15, [(2.75, 2.75)], 'shuffle')
    t2 = r3(c1 + 1.1)
    c2 = p.pass_('O1', 'O3', t2, mark='swing')
    closeout(p, 'X3', t2 + 0.05, (-4.55, 5.95), chop=1.0)
    p.shift(t2, 'L_WING', skip=('X3',), onball=None)
    p.mark('covered', c2)
    p.dribble('O3', c2 + 0.6, c2 + 1.6, [(-5.6, 6.95)], 'walk', mark='reset')
    return reg(p, end=p.m['O3'].t + 0.8)


def pos2():
    p = setup('e2al9-pos2', 'E2AL-009 possession 2: baseline drive, low man, X-out', ball='O1', key='TOP')
    p.hold_to(0.9)
    c = p.pass_('O1', 'O2', 0.9, mark='entry')
    p.shift(0.9, 'R_WING', onball='X2')
    T = r3(c + 0.8)
    end = drive_baseline(p, t=T)
    trap_box(p, T + 0.25)
    p.guard('X4', 'O2', T + 1.2)
    p.move('X3', T + 0.4, [(-3.05, 5.55)], 'shuffle')
    p.move('X1', T + 0.45, [(0.9, 7.05)], 'adjust')
    p.move('X5', T + 0.5, [(5.95, 2.0)], 'adjust')
    t = r3(end + 0.2)
    c1, td = kick(p, 'O2', 'O4', t)
    p.call(td - 0.3, 'X4', 'X-OUT!')
    closeout(p, 'X3', td + 0.05, (-5.85, 1.75), chop=1.3)
    p.move('X2', td + 0.55, [(2.45, 3.25), (2.0, 2.6)], 'shuffle')
    p.move('X4', td + 0.35, [(-3.95, 5.6)], 'sprint', vmax=5.6)
    for x, o, dt in (('X3', 'O4', 0.4), ('X4', 'O3', 1.9), ('X2', 'O2', 0.4)):
        p.guard(x, o, td + dt)
    t2 = r3(c1 + 1.1)
    c2 = p.pass_('O4', 'O3', t2, mark='swing')
    p.move('X4', max(t2 + 0.05, p.m['X4'].t + 0.02), [(-4.55, 5.95)], 'adjust')
    p.move('X3', t2 + 0.15, [(-4.6, 3.1)], 'shuffle')
    p.mark('covered', c2)
    return reg(p, end=c2 + 1.4)


if __name__ == '__main__':
    shell(); deny(); iso()
    baseline_rot()
    xout(); xout('e2al9-xout-wrong', 'E2AL-009 X-out mistake: both defenders take the corner', wrong=True)
    middle('e2al9-mid-commit', 'E2AL-009 middle drive: gap help commits, helper recovers', 'commit')
    middle('e2al9-mid-stunt', 'E2AL-009 middle drive: stunt and recover', 'stunt')
    middle('e2al9-mid-early', 'E2AL-009 help too early: open three', 'early')
    middle('e2al9-mid-late', 'E2AL-009 help too late: pull-up in the lane', 'late')
    middle('e2al9-mid-deep', 'E2AL-009 low man meets the middle drive, rotation down', 'deep')
    middle('e2al9-mid-deep2', 'E2AL-009 deep middle drive: beats the gap help, low man protects the rim, weak side rotates, closeout and next pass', 'deep2')
    middle('e2al9-m-norecover', 'E2AL-009 mistake: helps and stays', 'norecover')
    closeouts('e2al9-close-good', 'E2AL-009 controlled closeout', True)
    closeouts('e2al9-close-bad', 'E2AL-009 uncontrolled closeout: drive, next pass open', False)
    ballwatch('e2al9-m-ballwatch', 'E2AL-009 mistake: watching only the ball', False)
    ballwatch('e2al9-m-ballwatch-ok', 'E2AL-009 correct: sees ball and man, stops the cut', True)
    drift(); corner_help(); static()
    pnr_tag(); pnr_tag('e2al9-pos3', 'E2AL-009 possession 3: pick and roll, tag, extra pass, controlled closeout', extra=True)
    pos1(); pos2()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print(len(ALL), 'plays')
