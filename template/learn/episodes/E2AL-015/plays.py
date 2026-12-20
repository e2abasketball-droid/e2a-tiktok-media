#!/usr/bin/env python3
"""E2A LEARN 015 - THE ART OF OFF-BALL MOVEMENT: every play of the lesson (game speed; the edit remaps time).

Built with the reusable off-ball kit learn/lib/offball.py (cuts + defenders that REACT through a reaction delay and a
physical body: follow()) on spacing / mankit / playkit. Five-out unless noted.
Coach frame: sx metres to the right of the basket line seen from half court, y metres from the baseline.

FIVE_OUT: O1 top (ball), O2 right wing, O3 left wing, O4 right corner, O5 left corner.

  python3 learn/episodes/E2AL-015/plays.py        -> template/tactical/plays/e2al15-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, R4  # noqa: E402
from spacing import FIVE_OUT, FOUR_ONE, man_spot, front  # noqa: E402
from offball import OBPlay, stance_spot  # noqa: E402

ALL = {}
TOP, RW, LW, RC, LC = (0.0, 9.05), (4.95, 6.9), (-4.95, 6.9), (6.7, 1.3), (-6.7, 1.3)
ROLES = {'O1': 'Passer', 'O2': 'Right wing', 'O3': 'Left wing', 'O4': 'Right corner', 'O5': 'Left corner'}


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def A(base, ball=None, **off):
    d = {k: (dict(v) if isinstance(v, dict) else v) for k, v in base.items()}
    d['off'].update(off)
    if ball:
        d['ball'] = ball
    return d


def place(p, pid, pt):
    """start position override (before any move)"""
    mv = p.m[pid]
    assert len(mv.wp) == 1
    mv.wp = [[0.0, R4(pt[0]), R4(pt[1])]]
    mv.pos = tuple(pt)


def P(roles=None, al=FIVE_OUT, pid='', title=''):
    r = dict(ROLES)
    r.update(roles or {})
    p = OBPlay(pid, title, al, roles=r)
    if al['ball'] == 'O1' and al['off']['O1'] == TOP:
        # the passer's defender shades his left hand side: the passing lanes to the right wing stay clear of his body
        place(p, 'X1', (-0.35, 8.12))
    return p


def deny_at(m, b):
    return tuple(r3(v) for v in stance_spot('deny', m, b))


def straight_at(m, b):
    return tuple(r3(v) for v in stance_spot('straight', m, b))


def sag_at(m, b):
    return tuple(r3(v) for v in stance_spot('sag', m, b))


def triple(p, pid, c, dur=1.3):
    """after a catch on the perimeter: chest to the rim (triple threat), ball held"""
    p.act(pid, {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + dur)})


def cut_finish(p, passer, cutter, xdef, tp, before, fin, style='bounce', contest=None, mark='p_cut', lag=0.34, says=''):
    """the end of every cut to the rim: catch on the run 2.9 m from the finish (gather + two steps, no dribble), a pass that
    MEETS the cutter there, the layup, and the cutter's defender reacting the whole way (stances `before` until the plant,
    then chasing, then the contest at the rim)"""
    tc = p.catch_on_run(cutter, tp, fin, getattr(p, 'catch_dist', 2.5))
    c = p.lead_pass(passer, cutter, tc, style=style, mark=mark)
    p.layup(cutter, c, finish=fin)
    ct = contest or (fin[0] + math.copysign(0.95, fin[0] or 1), fin[1] + 0.95)
    p.follow(xdef, cutter, 0.0, c + 1.3, stances=list(before) + [(tp + 0.28, 'trail'), (c + 0.15, ('help', ct))], lag=lag)
    p.claim(type='open', player=cutter, at=mark + '_c', min=0.9, says=says)
    return c


# =================================================================================================== V-CUT (ch 3, ch 2)
def vcut(pid, title):
    """X2 plays O2 straight up (close, no denial). O2 walks him toward the block, plants the inside foot and explodes back
    out to the wing; the pass leaves on the push-off and meets him at the spot; catch facing the rim."""
    p = P(pid=pid, title=title)
    place(p, 'X2', straight_at(RW, TOP))
    place(p, 'X4', (4.6, 2.55))
    p.walk('O2', 0.5, [(4.4, 5.6), (3.95, 4.6)], tag='sells: walks him in')
    p.mark('walk', 0.5)
    tp = p.plant('O2', p.m['O2'].t)
    p.mark('plant', tp - 0.12)
    out = (5.15, 6.75)
    end = p.cut('O2', tp, [out], 'cut', name='v-cut', tag='explodes out')
    p.mark('out', tp)
    p.follow('X2', 'O2', 0.0, end + 1.4, stance='straight', lag=0.3)
    fl = 0.25 + math.dist(TOP, out) / 11.0
    rel = r3(max(tp + 0.08, end - fl))
    p.hold_to(rel)
    c = p.pass_('O1', 'O2', rel, style='chest', mark='p_wing')
    triple(p, 'O2', c)
    p.claim(type='open', player='O2', at='p_wing_c', min=1.1, says='V-cut: separation on the way out')
    # the rest of the defence plays its rules for the ball on the wing
    p.settle(rel, out, skip=['X2', 'X4'])
    p.lmove('X4', rel + 0.2, [(4.5, 2.9)], 'adjust', tag='help line')
    p.lmove('O1', c + 0.3, [(0.6, 9.3)], 'adjust', tag='keeps the passing line')
    p.hold_to(c + 1.6)
    return reg(p, end=c + 1.9)


# =================================================================================================== BACKDOOR (ch 4, 2)
BD_RIM = [(3.15, 4.9), (2.05, 3.25), (1.05, 2.3)]


def backdoor(pid, title, al=FIVE_OUT, passer='O1', cutter='O2', start=None):
    """X2 denies (hand in the lane). O2 takes a step up so he commits, plants and cuts behind him to the rim; the passer
    reads the same denial: bounce pass away from the defender, caught on the run, two steps, layup."""
    p = P(pid=pid, title=title, al=al)
    s = start or RW
    xb = 'X' + cutter[1]
    place(p, xb, deny_at(s, p.pos(passer, 0)))
    place(p, 'X4', (4.75, 2.45))      # the corner defender stays home on the shooter: the paint is empty
    up = (s[0] - 0.55, s[1] + 0.75)
    p.lmove(cutter, 0.5, [up], 'jog', tag='a step up: sells the catch')
    p.mark('stepup', 0.5)
    tp = p.plant(cutter, p.m[cutter].t, 0.1)
    p.mark('plant', tp - 0.1)
    end = p.cut(cutter, tp, BD_RIM, 'cut', name='backdoor', tag='backdoor cut')
    p.mark('cut', tp)
    c = cut_finish(p, passer, cutter, xb, tp, [(0.0, 'deny')], (0.55, 1.35), 'bounce', mark='p_bd', says='backdoor: behind the denial')
    # weak side: X3 / X5 two passes away hold the help line but the paint is empty -> they arrive late
    p.lmove('X5', tp + 0.4, [(-1.7, 2.6)], 'run', tag='help, late')
    return reg(p)


# =================================================================================================== SAG (ch 2, right way 1)
def sag(pid, title):
    """X2 sags off toward the paint (help). O2 stays wide; the catch is already there: pass, short closeout, shot."""
    p = P(pid=pid, title=title)
    place(p, 'X2', sag_at(RW, TOP))
    p.lmove('O2', 0.4, [(5.1, 7.0)], 'adjust', tag='stays wide, shows the hands')
    p.hold_to(0.9)
    c = p.pass_('O1', 'O2', 0.9, style='chest', mark='p_wing')
    p.closeout('X2', c - 0.25, front(RW, 1.65))
    p.settle(0.9, RW, skip=['X2'])
    p.shot('O2', r3(c + 0.5), three=True)
    p.claim(type='open', player='O2', at='shot', min=1.4, says='the defender sagged: the catch was already there')
    return reg(p)


def blind(pid, title):
    """MISTAKE: X2 is sagging in help; O2 cuts backdoor anyway, straight into him and the help. No pass; he must leave."""
    p = P(pid=pid, title=title)
    place(p, 'X2', sag_at(RW, TOP))
    tp = p.plant('O2', 0.6, 0.0)
    end = p.cut('O2', tp, [(4.35, 5.75), (3.75, 4.85)], 'run', name='blind cut', tag='cuts without reading')
    p.mark('cut', tp)
    p.lmove('X2', tp + 0.25, [(3.05, 4.4)], 'shuffle', tag='already there: steps into the lane')
    p.lmove('X5', tp + 0.35, [(-1.5, 2.8)], 'shuffle', tag='help')
    p.lmove('X4', tp + 0.3, [(3.6, 3.25)], 'adjust', tag='help')
    p.mark('stuck', end)
    p.lmove('O2', end + 0.35, [(4.55, 5.9), (5.05, 6.85)], 'jog', tag='goes back out: nothing created')
    p.lmove('X2', end + 0.5, [(3.55, 5.75)], 'shuffle')
    p.hold_to(end + 2.0)
    return reg(p, end=end + 2.3)


# =================================================================================================== L-CUT (ch 5)
LC_AL = A(FIVE_OUT, O2=(2.75, 1.75))     # V2 SYS-1: on the block mark, outside the lane line


def lcut(pid, title, deny=False):
    """O2 starts near the right block, X2 on his top side. He walks up the lane line to the elbow (X2 follows on his
    back), then cuts sharply out to the wing (90 degrees) -> pass. deny=True: X2 jumps over the top to deny at the
    elbow -> plant, back to the rim, bounce pass, layup."""
    p = P(pid=pid, title=title, al=LC_AL, roles={'O2': 'Cutter (block)'})
    # V2 (SYS-1): the lane lines belong to the restricted area: O2 starts on the block mark and walks up just OUTSIDE the
    # lane line (|x| >= 2.75), not on it (V1 was 4.9-5.7 s inside)
    place(p, 'X2', straight_at((2.75, 1.75), TOP))
    place(p, 'X4', (4.75, 2.45))
    p.walk('O2', 0.5, [(2.8, 3.4), (2.85, 5.2)], tag='walks up the lane line')
    p.mark('up', 0.5)
    te = p.m['O2'].t
    p.mark('elbow', te)
    tp = p.plant('O2', te, 0.12)
    if not deny:
        end = p.cut('O2', tp, [(4.0, 5.9), (5.1, 6.4)], 'cut', name='L-cut', tag='out to the wing')
        p.mark('out', tp)
        p.follow('X2', 'O2', 0.0, end + 1.3, stances=[(0.0, 'straight')], lag=0.3)
        fl = 0.25 + math.dist(TOP, (5.1, 6.4)) / 11.0
        rel = r3(max(tp + 0.1, end - fl))
        p.hold_to(rel)
        c = p.pass_('O1', 'O2', rel, style='chest', mark='p_wing')
        triple(p, 'O2', c)
        p.settle(rel, (5.1, 6.4), skip=['X2'])
        p.claim(type='open', player='O2', at='p_wing_c', min=1.1, says='L-cut: the right angle creates the space')
        p.hold_to(c + 1.5)
        return reg(p, end=c + 1.8)
    # X2 jumps over the top to deny the wing catch at the elbow
    end = p.cut('O2', tp + 0.25, [(1.9, 3.4), (1.0, 2.3)], 'cut', name='back to the rim', tag='back to the rim')
    p.mark('cut', tp + 0.25)
    p.catch_dist = 2.4
    cut_finish(p, 'O1', 'O2', 'X2', tp + 0.25, [(0.0, 'straight'), (te - 0.35, ('help', (3.7, 6.2)))], (0.5, 1.35), 'bounce',
               mark='p_bd', says='he jumped over the top: back to the rim')
    return reg(p)


# =================================================================================================== 45-DEGREE CUT (ch 6)
def cut45(pid, title):
    """X2 plays behind / relaxed (sag). O2 steps out, then cuts at 45 degrees in front of him to the rim: now he is
    between his defender and the ball. Target hand, lead pass, two steps, layup."""
    p = P(pid=pid, title=title)
    place(p, 'X2', (3.75, 5.85))
    place(p, 'X4', (4.75, 2.45))
    p.lmove('O2', 0.4, [(5.35, 7.45)], 'adjust', tag='steps out')
    p.mark('out', 0.4)
    tp = p.plant('O2', p.m['O2'].t, 0.1)
    path = [(4.0, 6.65), (2.35, 4.65), (1.15, 3.0)]
    end = p.cut('O2', tp, path, 'cut', name='45-degree cut', tag='45-degree cut, in front')
    p.mark('cut', tp)
    tc = p.catch_on_run('O2', tp, (0.5, 1.35), 2.5)
    p.act('O2', {'type': 'catchready', 'face': 'ball', 'from': r3(tc - 0.9), 'to': r3(tc)})
    cut_finish(p, 'O1', 'O2', 'X2', tp, [(0.0, ('help', (3.75, 5.85)))], (0.5, 1.35), 'chest', mark='p_45', lag=0.32,
               says='front cut: between his defender and the ball')
    p.lmove('X5', tp + 0.5, [(-1.6, 2.7)], 'run', tag='help, late')
    return reg(p)


# =================================================================================================== BASELINE CUT (ch 7)
# V3 (owner review 20 Dec, items 4 and 9): the weak-side baseline cut is taught on a MIDDLE drive from the 45 (never on a
# baseline drive, where the same cut would run into the driver's path): O2 drives middle from the right wing, X5 steps up
# from the left corner to stop the drive, O5 attacks his back along the baseline, O3 drops into the corner O5 left, the
# driver has a passing line to the cutter. Strong side: O4 stays in the right corner (the corner stays filled), O1 slides
# from the top to the left slot (fills behind the drive, stays in the driver's vision).
MID45 = [(4.15, 6.15), (2.75, 5.05), (1.35, 4.05)]


def blcut(pid, title, early=False):
    """early=True (MISTAKE #2, poor timing): O5 cuts before X5 has committed to the drive: X5 is still home and goes with
    him, the help never leaves the paint, O3 stays on the wing (the left corner is left empty), no pass: the drive dies and
    O2 dribbles back out."""
    al = dict(FIVE_OUT, ball='O2')
    p = P(pid=pid, title=title, al=al, roles={'O2': 'Driver (45)', 'O5': 'Weak-side corner (cutter)', 'O3': 'Left wing (fills the corner)'})
    t_go = 0.6
    p.dribble_to(t_go)
    p.mark('drive', t_go)
    p.lmove('X1', t_go + 0.45, [(0.4, 6.6)], 'shuffle', tag='sinks into the gap')
    if not early:
        end = p.drive('O2', t_go, MID45, t_go + 1.75, 'run')
        p.follow('X2', 'O2', t_go + 0.1, end + 0.5, stance='trail', lag=0.3)
        p.lmove('O1', t_go + 0.3, [(-1.4, 8.95), (-2.75, 8.45)], 'jog', tag='slides away to the left slot')
        p.mark('slide', t_go + 0.3)
        p.lmove('X4', t_go + 0.5, [(5.75, 2.0)], 'adjust', tag='stays home: the right corner is filled')
        # X5 leaves the corner and steps up into the driver's path
        th = t_go + 0.7
        p.help('X5', th, (-0.35, 3.55), 'run')
        p.mark('headturn', th)
        p.mark('help', th)
        p.lmove('X3', th + 0.1, [(-3.2, 5.7)], 'shuffle', tag='sinks')
        tcut = th + 0.3
        p.lmove('O5', tcut, [(-5.7, 0.95), (-3.3, 0.72), (-1.05, 1.0)], 'cut', tag='baseline cut, behind his back')
        p.mark('cut', tcut)
        # O3 drops from the left wing into the corner O5 has just left
        p.lmove('O3', tcut + 0.25, [(-5.9, 4.6), (-6.65, 1.5)], 'jog', tag='drops into the empty corner')
        p.mark('fill', tcut + 0.25)
        p.lmove('X3', tcut + 0.6, [(-4.8, 3.1)], 'shuffle', tag='between the ball and the corner')
        tc = max(p.catch_on_run('O5', tcut, (-0.55, 1.4), 2.4), end + 0.55)
        c = p.lead_pass('O2', 'O5', tc, style='bounce', mark='p_cut')
        p.lmove('X5', c - 0.2, [(-0.75, 2.35)], 'run', tag='turns back, too late')
        p.layup('O5', c, finish=(-0.55, 1.4))
        p.claim(type='open', player='O5', at='p_cut_c', min=0.9, says='baseline cut behind the helper, the corner refilled')
        return reg(p)
    # early: O5 cuts while the drive is only starting; X5 is still home and goes with him; O3 stays on the wing
    end = p.drive('O2', t_go, MID45[:2] + [(1.75, 4.55)], t_go + 1.6, 'run')
    p.follow('X2', 'O2', t_go + 0.1, end + 0.1, stance='trail', lag=0.3)
    p.lmove('O1', t_go + 0.3, [(-1.4, 8.95), (-2.75, 8.45)], 'jog', tag='slides away to the left slot')
    p.lmove('X4', t_go + 0.5, [(5.75, 2.0)], 'adjust', tag='stays home')
    p.lmove('O5', 0.25, [(-5.7, 0.95), (-3.3, 0.75), (-1.3, 0.9)], 'cut', tag='cuts too early')
    p.mark('cut', 0.25)
    p.follow('X5', 'O5', 0.0, 3.0, stances=[(0.0, 'straight'), (0.45, 'trail'), (1.45, ('help', (-1.4, 2.4))), (2.3, ('help', (-0.6, 3.1)))], lag=0.25)
    p.mark('early', p.m['O5'].t)
    p.lmove('X3', t_go + 0.8, [(-3.4, 5.5)], 'shuffle', tag='sinks: nobody behind him')
    p.lmove('O3', t_go + 0.9, [(-5.05, 7.05)], 'adjust', tag='stays on the wing: the corner is empty')
    p.lmove('O5', p.m['O5'].t + 0.25, [(-3.05, 0.95)], 'jog', tag='stuck, back out to the short corner')
    p.mark('stuck', end)
    t_out = r3(end + 0.15)
    p.dribble_to(t_out)
    d_end = p.dribble('O2', t_out, r3(t_out + 0.9), [(3.1, 6.2)], 'jog', mark='o2_out')
    p.follow('X2', 'O2', r3(t_out + 0.2), r3(d_end + 0.6), stance='straight', lag=0.3)
    p.hold_to(r3(d_end + 0.8))
    return reg(p, end=r3(d_end + 1.2))


# =================================================================================================== RELOCATION (ch 8)
def reloc(pid, title, variant):
    """O1 passes to the right wing and reads X1. variant:
      gng   X1 turns to the ball (jumps toward the pass) -> O1 cuts in front of him: give and go, return pass, layup
      thru  X1 jumps to the ball side and stays between -> O1 cuts through to the rim and exits to the empty corner;
            the floor refills behind him (O3 to the top, O5 to the left wing, O1 to the left corner)
      occ   MISTAKE: O1 cuts through and exits into the RIGHT corner, where O4 already is: two attackers in one spot
      stand MISTAKE: O1 passes and stands; X1 sags into the gap and stops O2's drive"""
    p = P(pid=pid, title=title)
    c = p.pass_('O1', 'O2', 0.7, style='chest', mark='p1')
    p.settle(0.7, RW, onball='O2', skip=['X1'])
    t = r3(0.7 + 0.12)
    if variant == 'gng':
        p.lmove('X1', t, [(1.35, 8.0)], 'shuffle', tag='turns and jumps to the ball')
        p.mark('headturn', t)
        tc0 = r3(c + 0.1)
        end = p.cut('O1', tc0, [(0.45, 7.6), (0.85, 5.4), (0.9, 3.4)], 'cut', name='give and go', tag='cuts in front of him')
        p.mark('cut', tc0)
        tc = p.catch_on_run('O1', tc0, (0.45, 1.35), 2.5)
        tc = max(tc, c + 1.0 + 0.6)
        c2 = p.lead_pass('O2', 'O1', tc, style='bounce', mark='p_back')
        p.layup('O1', c2, finish=(0.45, 1.35))
        p.follow('X1', 'O1', p.m['X1'].t, c2 + 1.3, stances=[(0.0, 'trail'), (c2 + 0.15, ('help', (1.35, 2.3)))], lag=0.3)
        p.claim(type='open', player='O1', at='p_back_c', min=0.9, says='give and go: in front of the defender')
        return reg(p)
    if variant == 'stand':
        p.lmove('X1', t, [(1.25, 7.2)], 'shuffle', tag='free to help: sags into the gap')
        p.mark('stand', c)
        p.hold_to(c + 0.6)
        end = p.drive('O2', r3(c + 0.6), [(3.7, 6.3), (2.65, 5.55)], r3(c + 1.5), 'run', mark='drive')
        p.lmove('X2', c + 0.75, [(3.7, 5.2), (3.15, 4.4)], 'run', tag='chases')
        p.lmove('X1', c + 0.65, [(2.0, 6.05)], 'shuffle', tag='steps in: the drive is closed')
        p.mark('stuck', end)
        p.hold_to(end + 1.2)
        return reg(p, end=end + 1.5)
    # thru / occ: X1 jumps to the ball side and stays between O1 and the ball
    p.lmove('X1', t, [(1.25, 8.35)], 'shuffle', tag='jumps to the ball, stays between')
    tc0 = r3(c + 0.15)
    if variant == 'thru':
        end = p.cut('O1', tc0, [(-0.35, 7.0), (-0.3, 4.3), (-1.4, 2.0), (-3.9, 1.2), (-6.65, 1.25)], 'run', name='cut through', tag='cuts through, fills the empty corner')
        p.mark('cut', tc0)
        p.follow('X1', 'O1', p.m['X1'].t, end + 0.9, stance='straight', lag=0.3)
        # the floor refills: O3 to the top, O5 lifts to the left wing (before O1 arrives in the corner)
        p.lmove('O3', tc0 + 0.55, [(-2.6, 8.55), (-0.2, 9.05)], 'jog', tag='fills the top')
        p.mark('fill', tc0 + 0.55)
        p.lmove('O5', tc0 + 0.95, [(-6.4, 3.4), (-4.95, 6.9)], 'jog', tag='fills the wing')
        p.follow('X3', 'O3', tc0 + 0.6, end + 0.9, stance='straight', lag=0.3)
        p.follow('X5', 'O5', tc0 + 1.0, end + 0.9, stance='straight', lag=0.3)
        p.hold_to(end + 0.9)
        return reg(p, end=end + 1.3)
    # occ (MISTAKE)
    end = p.cut('O1', tc0, [(0.55, 7.0), (0.85, 4.3), (2.4, 2.0), (5.6, 1.45)], 'run', name='cut into occupied space', tag='cuts into the occupied corner')
    p.mark('cut', tc0)
    p.follow('X1', 'O1', p.m['X1'].t, end - 0.2, stance='straight', lag=0.3)
    p.lmove('X4', end - 0.6, [(5.2, 3.0)], 'shuffle', tag='between both: guards two')
    p.lmove('X1', p.m['X1'].t + 0.02, [(3.9, 1.75), (2.4, 2.9)], 'jog', tag='free to help')
    p.mark('crowd', end)
    p.hold_to(end + 1.4)
    return reg(p, end=end + 1.7)


# =================================================================================================== PENETRATION (ch 9)
BL = [(5.0, 5.4), (4.55, 3.4), (3.4, 1.85)]
# V3 (owner review 20 Dec, items 3, 6, 7, 8): on a BASELINE drive the corners stay filled. The strong-side corner (O4) stays
# home: if his defender helps, the pass back to the corner is an open three. The weak-side corner never cuts along the
# baseline (that is the driver's path): if his defender helps at the rim, he rises into the middle, into the space between
# the restricted-area arc and the free-throw line, behind the helper, and the left wing (O3) drops into the corner he left.
RISE = [(-5.75, 1.75), (-3.6, 2.95), (-1.2, 3.95)]


def pen_bl(pid, title, entry=False, variant='rise'):
    """five-out, ball on the right wing (O2), baseline drive.
      corner  X4 leaves the corner to stop the drive -> O4 stayed deep in the corner -> pass back to the corner, open three.
              Weak side: X5 stays home, so O5 holds the corner (already correct); O1 slides behind the drive to the right
              slot, O3 lifts to the top behind him.
      rise    X5 helps at the rim -> O5 rises into the middle behind him (between the arc and the free-throw line), O3
              drops into the left corner, O2 passes to O5 -> short jumper. X4 stays home: O4 holds the right corner;
              O1 slides behind the drive to the right slot."""
    al = FIVE_OUT if entry else dict(FIVE_OUT, ball='O2')
    roles = {'O4': 'Right corner (stays)', 'O5': 'Weak-side corner', 'O3': 'Left wing'}
    p = P(pid=pid, title=title, al=al, roles=roles)
    t_go = 0.55
    if entry:
        c0 = p.pass_('O1', 'O2', 0.6, mark='p_entry')
        p.settle(0.6, 'O2', onball='O2')
        t_go = r3(c0 + 0.85)
    p.dribble_to(t_go)
    # corner variant: X4 steps up and meets the drive higher, so the driver stops sooner (no body-through-body)
    path = BL if variant != 'corner' else [(5.0, 5.4), (4.6, 3.6), (4.2, 2.75)]
    end = p.drive('O2', t_go, path, t_go + (2.0 if variant != 'corner' else 1.75), 'run')
    p.mark('drive', t_go)
    p.lmove('X2', t_go + 0.14, [(4.05, 5.75), (3.75, 3.9), (3.4, 2.95) if variant != 'corner' else (3.75, 3.35)], 'run', tag='beaten baseline, chases')
    p.lmove('O1', t_go + 0.25, [(1.7, 8.9), (2.6, 8.45)], 'jog', tag='slides behind the drive')
    p.mark('slide', t_go + 0.25)
    p.lmove('X1', t_go + 0.45, [(1.5, 7.3)], 'shuffle', tag='sinks')
    if variant == 'corner':
        p.lmove('O4', t_go + 0.3, [(6.85, 1.05)], 'adjust', tag='stays deep in the corner')
        p.mark('stay', t_go + 0.3)
        th = r3(t_go + 0.75)
        p.lmove('X4', th, [(4.9, 1.75), (3.35, 2.05)], 'run', tag='help'); p.ev('help', th, who='X4')
        p.mark('help', th)
        p.lmove('O3', t_go + 0.55, [(-3.2, 8.2), (-1.6, 8.85)], 'jog', tag='lifts to the top behind the slide')
        p.lmove('X3', t_go + 0.7, [(-2.4, 6.6)], 'shuffle', tag='sinks')
        p.lmove('X5', t_go + 0.7, [(-4.85, 2.2)], 'adjust', tag='sinks, stays near his man')
        p.lmove('O5', t_go + 0.6, [(-6.8, 1.15)], 'adjust', tag='holds the corner: already the right spot')
        rel = r3(max(end + 0.02, th + 0.75))
        c = p.pass_('O2', 'O4', rel, style='chest', mark='p_corner')
        p.closeout('X4', r3(rel + 0.15), front((6.85, 1.05), 1.6))
        p.shot('O4', r3(c + 0.5), three=True)
        p.claim(type='open', player='O4', at='shot', min=1.4, says='the corner stayed home: the helper left an open three')
        return reg(p)
    # rise: X4 stays home on the corner, X5 helps at the rim
    p.lmove('O4', t_go + 0.3, [(6.85, 1.1)], 'adjust', tag='stays in the corner')
    p.mark('stay', t_go + 0.3)
    p.lmove('X4', t_go + 0.35, [(5.6, 1.95)], 'adjust', tag='stays home on the corner')
    th = r3(t_go + 0.65)
    p.help('X5', th, (1.3, 1.85), 'run')
    p.mark('help', th)
    tcut = r3(th + 0.15)
    p.lmove('O5', tcut, RISE, 'cut', tag='rises into the middle, behind the help')
    p.mark('cut', tcut)
    # O3 drops into the corner O5 has just left; X3 sinks between the ball and the new corner
    p.lmove('O3', tcut + 0.2, [(-5.95, 4.6), (-6.65, 1.45)], 'jog', tag='drops into the empty corner')
    p.mark('fill', tcut + 0.2)
    p.lmove('X3', tcut + 0.35, [(-3.3, 4.4)], 'shuffle', tag='sinks between the ball and the corner')
    rel = r3(max(end - 0.05, p.m['O5'].t - 0.55))
    c = p.pass_('O2', 'O5', rel, style='chest', mark='p_cut')
    p.lmove('X5', r3(c - 0.1), [(0.05, 3.15)], 'run', tag='turns, recovers late')
    p.act('O5', {'type': 'shotready', 'face': 'rim', 'from': r3(c), 'to': r3(c + 0.45)})
    p.shot('O5', r3(c + 0.45), three=False)
    p.claim(type='open', player='O5', at='p_cut_c', min=0.9, says='the weak-side corner rises into the middle behind his helper')
    return reg(p)


MID_AL = {'name': 'four-out one-in (right corner empty)', 'ball': 'O1',
          'off': {'O1': (0.0, 9.05), 'O2': (4.95, 6.9), 'O3': (-4.95, 6.9), 'O4': (-6.7, 1.3), 'O5': (-2.95, 1.05)}}


def pen_mid(pid, title, variant='drift'):
    """O1 drives the right gap. drift: the wing in front of the driver (O2) drifts away to the empty right corner and stays
    in the driver's vision; X2 helps -> kick-out to the corner, long closeout, shot.
    lane (MISTAKE): O2 cuts into the driving lane and brings X2 into it: the drive is dead."""
    p = P(pid=pid, title=title, al=MID_AL, roles={'O2': 'Wing in front of the drive', 'O4': 'Left corner', 'O5': 'Big (dunker spot)'})
    t_go = 0.6
    p.dribble_to(t_go)
    if variant == 'drift':
        end = p.drive('O1', t_go, [(1.2, 7.8), (1.85, 5.9), (1.9, 4.5)], t_go + 1.55, 'run')
        p.mark('drive', t_go)
        p.lmove('X1', t_go + 0.14, [(0.4, 7.6), (1.0, 6.2), (1.15, 5.15)], 'run', tag='beaten, chases')
        p.help('X2', t_go + 0.5, (2.95, 4.75), 'run')
        p.lmove('O2', t_go + 0.45, [(5.9, 5.0), (6.65, 2.6), (6.75, 1.4)], 'jog', tag='drifts away to the corner')
        p.mark('drift', t_go + 0.45)
        p.lmove('X5', t_go + 0.6, [(-1.6, 2.45)], 'adjust', tag='holds the big')
        p.lmove('X3', t_go + 0.7, [(-2.6, 5.7)], 'shuffle', tag='sinks')
        # V3 (global audit): the weak-side wing does not stand still: he slides up behind the drive into the slot O1 left
        p.lmove('O3', t_go + 0.6, [(-4.3, 7.9)], 'jog', tag='slides up behind the drive, keeps the passing line')
        rel = r3(max(end + 0.05, p.m['O2'].t - 0.2))
        # V2 (SYS-1): the help has stopped the drive: O1 keeps his dribble and slides back up toward the elbow while he waits
        # for the kick-out window (passes off a short gather at the same release time as V1), then steps out to the wing
        p.dribble('O1', r3(end + 0.25), r3(rel - 0.3), [(2.5, 5.8)], 'jog')
        c = p.pass_('O1', 'O2', rel, style='chest', mark='p_kick')
        p.closeout('X2', r3(rel + 0.2), front(p.pos('O2', c), 1.6))     # V2: reacts on the release (was c - 0.15)
        # V2 (C-015-1, three seconds): the passer does not stay in the lane after the kick-out: he steps out on the
        # release and refills the right wing that O2 emptied (|x| >= 2.6); X1 sinks toward him
        p.lmove('O1', r3(rel + 0.06), [(2.9, 6.0), (4.45, 6.6)], 'run', tag='steps out, refills the wing')
        p.mark('o1_out', r3(rel + 0.06))
        p.lmove('X1', r3(c + 0.05), [(2.15, 5.25)], 'shuffle', tag='sinks into the gap, stays in help')
        p.shot('O2', r3(c + 0.5), three=True)
        p.claim(type='open', player='O2', at='shot', min=1.4, says='drift: in the driver\'s vision, long closeout')
        return reg(p)
    end = p.drive('O1', t_go, [(1.3, 7.5), (1.25, 6.4)], t_go + 1.0, 'run')
    p.mark('drive', t_go)
    p.lmove('X1', t_go + 0.14, [(0.55, 6.3)], 'run', tag='chases')
    p.lmove('O2', t_go + 0.15, [(3.7, 6.3), (2.2, 5.1), (1.3, 4.1)], 'cut', tag='cuts into the driving lane')
    p.mark('cut', t_go + 0.15)
    p.follow('X2', 'O2', 0.0, end + 1.3, stance='sag', lag=0.24)
    p.mark('stuck', end)
    p.hold_to(end + 1.3)
    return reg(p, end=end + 1.6)


# =================================================================================================== GAME POSSESSION 1 (ch 10)
def game1(pid, title):
    """pass and cut (X1 stays between: no give and go) -> the cutter keeps going and exits to the left corner while the
    floor refills (O3 top, O5 left wing) -> swing O2 -> O3 -> X5 denies O5 on the left wing -> backdoor -> X1 (the corner
    defender) helps -> kick-out to O1, who stayed deep in the corner -> catch and shoot."""
    p = P(pid=pid, title=title)
    c = p.pass_('O1', 'O2', 0.7, style='chest', mark='p1')
    p.settle(0.7, RW, onball='O2', skip=['X1'])
    p.lmove('X1', 0.82, [(1.25, 8.35)], 'shuffle', tag='jumps to the ball, stays between')
    tc0 = r3(c + 0.15)
    end = p.cut('O1', tc0, [(-0.35, 7.0), (-0.3, 4.3), (-1.4, 2.0), (-3.9, 1.2), (-6.6, 1.3)], 'run', name='pass and cut', tag='cut through, exit')
    p.mark('cut', tc0)
    p.follow('X1', 'O1', p.m['X1'].t, end + 0.6, stance='straight', lag=0.3)
    p.lmove('O3', tc0 + 0.55, [(-2.6, 8.55), (-0.2, 9.05)], 'jog', tag='fills the top')
    p.mark('fill', tc0 + 0.55)
    p.lmove('O5', tc0 + 0.95, [(-6.4, 3.4), (-4.95, 6.9)], 'jog', tag='fills the wing')
    p.follow('X3', 'O3', tc0 + 0.6, end + 0.6, stance='sag', lag=0.3)
    p.follow('X5', 'O5', tc0 + 1.0, end + 0.6, stance='straight', lag=0.3)
    # swing back to the top
    t = r3(max(end - 0.2, c + 1.4))
    p.hold_to(t)
    c2 = p.pass_('O2', 'O3', t, style='chest', mark='p_swing')
    p.closeout('X3', c2 - 0.35, (0.3, 8.2))
    p.lmove('X2', c2 - 0.2, [man_spot(RW, (-0.2, 9.05))], 'shuffle', tag='help line')
    p.lmove('X4', c2 - 0.1, [man_spot(RC, (-0.2, 9.05))], 'shuffle', tag='help line')
    # X5 denies O5 on the left wing; X1 in the left corner sits in help (two passes away)
    p.lmove('X5', c2 - 0.3, [deny_at((-4.95, 6.9), (-0.2, 9.05))], 'shuffle', tag='denies the wing')
    p.lmove('X1', c2 - 0.3, [(-4.6, 2.35)], 'shuffle', tag='help side')
    p.mark('deny', c2)
    up = (-4.4, 7.65)
    t_up = r3(c2 + 0.25)
    p.lmove('O5', t_up, [up], 'jog', tag='a step up')
    p.mark('stepup', t_up)
    tp = p.plant('O5', p.m['O5'].t, 0.1)
    end2 = p.cut('O5', tp, [(-3.2, 4.9), (-2.25, 3.35)], 'cut', name='backdoor', tag='backdoor, jump stop')
    p.mark('bd', tp)
    p.follow('X5', 'O5', p.m['X5'].t, end2 + 0.6, stances=[(0.0, 'deny'), (tp + 0.28, 'trail'), (end2 - 0.45, ('help', (-2.85, 4.25)))], lag=0.3, vmax=5.4)
    tc = r3(end2 - 0.3)
    rel = r3(max(c2 + 1.0, tc - 0.62))
    p.hold_to(rel)
    c3 = p.pass_('O3', 'O5', rel, style='bounce', lead=True, mark='p_bd')
    # X1 leaves the corner to help on the cutter; O5 catches, jump-stops (end of his run) and kicks out to O1, who stayed deep
    p.lmove('X1', rel - 0.15, [(-2.05, 2.35)], 'run', tag='helps on the cutter')
    p.mark('help', rel - 0.15)
    k = r3(end2 + 0.3)
    p.hold_to(k)
    c4 = p.pass_('O5', 'O1', k, style='chest', mark='p_kick', min_hold=0.5)
    p.lmove('X1', c4 - 0.35, [front((-6.6, 1.3), 1.7)], 'closeout', tag='late closeout')
    p.shot('O1', r3(c4 + 0.5), three=True)
    p.claim(type='open', player='O1', at='shot', min=1.4, says='the corner stayed deep: open kick-out')
    return reg(p)


def build():
    vcut('e2al15-vcut', 'E2AL-015 V-cut: walk him in, explode out')
    backdoor('e2al15-bd', 'E2AL-015 backdoor against denial')
    sag('e2al15-sag', 'E2AL-015 the defender sags: stay wide and catch')
    blind('e2al15-blind', 'E2AL-015 mistake: cutting without reading the defender')
    lcut('e2al15-lcut', 'E2AL-015 L-cut: up the lane line, out to the wing')
    lcut('e2al15-lcut-bd', 'E2AL-015 L-cut, he jumps over the top: back to the rim', deny=True)
    cut45('e2al15-cut45', 'E2AL-015 45-degree cut in front of the defender')
    blcut('e2al15-blcut', 'E2AL-015 middle drive from the 45: weak-side baseline cut behind the helper, the wing fills the corner')
    blcut('e2al15-blearly', 'E2AL-015 mistake: the baseline cut comes before the help, the corner is left empty', early=True)
    for v, t in [('gng', 'give and go'), ('thru', 'cut through, fill the empty corner'),
                 ('occ', 'mistake: cutting into occupied space'), ('stand', 'mistake: standing still after passing')]:
        reloc(f'e2al15-rel-{v}', f'E2AL-015 relocation after a pass: {t}', v)
    pen_bl('e2al15-penbl', 'E2AL-015 baseline drive: the weak-side corner rises into the middle, the wing fills the corner', variant='rise')
    pen_bl('e2al15-pencorner', 'E2AL-015 baseline drive: the corner stays home, the helper leaves an open three', variant='corner')
    pen_mid('e2al15-drift', 'E2AL-015 middle drive: the wing drifts away', 'drift')
    pen_mid('e2al15-lane', 'E2AL-015 mistake: moving into the driving lane', 'lane')
    game1('e2al15-g1', 'E2AL-015 possession 1: pass and cut, refill, swing, backdoor, help, kick-out')
    pen_bl('e2al15-g2', 'E2AL-015 possession 2: entry, baseline drive, corner stays, rise into the middle, wing fills the corner', entry=True, variant='rise')
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    return ALL


if __name__ == '__main__':
    b = build()
    print(len(b), 'plays:', ', '.join(f"{k} {v['duration']:.1f}s" for k, v in b.items()))
