#!/usr/bin/env python3
"""E2A LEARN 007 - EUROPEAN SPACING PRINCIPLES: every play of the lesson (game speed; the edit remaps time).

Built with the reusable spacing kit learn/lib/spacing.py (alignments + rule-based man-to-man defence) on mankit / playkit,
and the pick and roll system learn/lib/pnr.py (HIGH alignment) for chapter 8 and possession 3.
Coach frame: sx metres to the right of the basket line seen from half court, y metres from the baseline.

  python3 learn/episodes/E2AL-007/plays.py        -> template/tactical/plays/e2al7-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3  # noqa: E402
from spacing import SPlay, FOUR_ONE, FIVE_OUT, THREE_TWO, WING_41, man_spot, front  # noqa: E402
import pnr  # noqa: E402

ALL = {}


ONLY = set(filter(None, os.environ.get('ONLY', '').split(',')))   # V6: rewrite only these play ids (the others drift a little)


# V6 (rules gate §08, owner point 12 "any other case"): off-ball defenders of the older plays that stood still on a pass
REACT_AUTO = {'mid-x5': [('X1', 'O5')], 'mid-x2': [('X4', 'O2')], 'bl-along': [('X1', 'O2')], 'mid-short': [('X4', 'O2')],
              'mid-fly': [('X4', 'O2')], 'mid-reloc': [('X4', 'O2')], 'bl-corner': [('X4', 'O4')],
              'pr-good': [('X3', 'O5'), ('X4', 'O5')], 'pr-dunker': [('X3', 'O5')], 'ws-close': [('X5', 'O2')]}


def reg(p, **meta):
    for x, to in REACT_AUTO.get(p.pid.replace('e2al7-', ''), []):
        ps = [e for e in p.ball if e.get('type') == 'pass' and e.get('to') == to]
        if ps:
            react(p, x, ps[-1]['t1'] - 0.3, to)
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    if not ONLY or p.pid in ONLY or p.pid.replace('e2al7-', '') in ONLY:
        p.write()
    return p



def react(p, pid, t, to, d=0.5, kind='adjust'):
    """V6 (rules gate §08): an off-ball defender takes a short step toward the new ball after a pass (no frozen defender)"""
    t = max(t, p.m[pid].t + 0.02)
    a, b = p.pos(pid, t), p.pos(to, t + 0.6)
    L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    d = min(d, max(0.0, L - 1.3))
    if d < 0.2:
        return t
    pt = (r3(a[0] + (b[0] - a[0]) / L * d), r3(a[1] + (b[1] - a[1]) / L * d))
    return (p.lmove if hasattr(p, 'lmove') else p.move)(pid, t, [pt], kind, tag='reacts to the pass')

def stuck_pivot(p, pid, t, dur, away=1):
    """V6 (owner 28 Dec, point 8): the driver is trapped: he stops, keeps the ball and protects it with a legal pivot
    (one foot planted, the chest turns away from the help), no dribble back out, no circle"""
    me = p.pos(pid, t)
    p.act(pid, {'type': 'pivot', 'face': 'rim', 'from': r3(t), 'to': r3(t + 0.35)})
    # engine angle: atan2 in ENGINE x (= -sx); rim is at engine (0, 1.575): turn ~100 deg to his outside (away from the middle)
    ex, ey = -me[0], me[1]
    base = math.atan2(1.575 - ey, 0 - ex)
    p.act(pid, {'type': 'pivot', 'face': round(base + away * 1.75, 3), 'from': r3(t + 0.45), 'to': r3(t + dur)})


def A(base, **off):
    """alignment copy with some attackers moved"""
    d = {k: (dict(v) if isinstance(v, dict) else v) for k, v in base.items()}
    d['off'].update(off)
    return d


# =================================================================================================== V3 helpers (SYS-1)
def driver_clears(p, end):
    """V3 2026-12-13 (audit E2AL-007-S-3SEC): after the kick-out the driver does not stand under the rim; he empties the
    paint to the ball-side short corner (both feet out of the lane well before 2.8 s), keeping the lane open for the next
    drive / cut - the European principle the lesson teaches"""
    p.lmove('O1', r3(end + 0.2), [(1.25, 2.55), (3.25, 2.0)], 'jog', tag='clears the paint (short corner)')


def retreat_dribble(p, end):
    """V3: mistake examples where the drive is stopped: the driver dribbles back out of the lane instead of staying in it"""
    p.dribble('O1', r3(end + 0.4), r3(end + 1.2), [(1.35, 3.2), (2.85, 3.0)], 'jog')  # out to the short corner (away from X1 / X2)


# =================================================================================================== MIDDLE PENETRATION
# FOUR_ONE: O1 right slot (ball), O2 left slot, O3 right corner, O4 left corner, O5 left dunker spot.
MID_PATH = [(1.3, 7.55), (0.9, 5.55), (0.7, 3.75)]
WING45 = (-4.95, 6.75)   # left 45 (wing)
X1_CHASE = [(2.45, 7.0), (2.05, 5.4), (1.65, 4.35)]


def mid(pid, title, variant, entry=False):
    """variant: x5 (the big's defender steps up -> drop-off), x2 (the wing's defender helps -> kick-out),
    none (nobody helps -> finish), bad (the far wing runs toward the ball and brings his defender into the lane),
    short / fly / extra (chapter 6: kick-out then the closeout read), reloc / static (chapter 7 / mistake: relocation)"""
    al = FOUR_ONE if not entry else dict(FOUR_ONE, ball='O2')
    p = SPlay(pid, title, al, roles={'O2': 'Far wing', 'O3': 'Right corner', 'O4': 'Left corner', 'O5': 'Big'})
    t_go = 0.55
    if entry:
        # the ball starts on the left slot: one swing pass, the defence moves with the ball, then the drive
        c0 = p.pass_('O2', 'O1', 0.7, mark='p_entry')
        p.settle(0.7, 'O1', skip=['X4'])
        t_go = r3(c0 + 0.75)
    # X4 shades a step toward his corner (two passes away, but the corner is a shooter)
    p.lmove('X4', 0.05, [(-2.55, 3.4)], 'adjust', tag='shade')
    p.dribble_to(t_go)
    end = p.drive('O1', t_go, MID_PATH, t_go + 1.55, 'run')
    p.mark('drive', t_go)
    p.lmove('X1', t_go + 0.14, X1_CHASE, 'run', tag='beaten, chases')
    # corners stay wide and deep (tiny adjustment = alive, not static)
    p.lmove('O3', t_go + 0.35, [(6.85, 1.05)], 'adjust', tag='stay deep')
    p.lmove('O4', t_go + 0.35, [(-6.85, 1.05)], 'adjust', tag='stay deep')
    if variant in ('x5', 'x2', 'none', 'corner'):
        # V4 (owner 16 Dec, 0:33 / 1:57): the drive goes middle with the LEFT hand, so the perimeter adjusts to the left: the
        # slot player slides down to the 45 (wing), in a clear passing line - not up and behind the drive (too high, behind
        # the defence). Same movement as chapter 7 (weak-side relocation, 'reloc').
        p.lmove('O2', t_go + 0.3, [(-3.7, 7.85), WING45], 'jog', tag='slides to the 45')
        if variant in ('x5', 'none'):
            p.lmove('X2', t_go + 0.55, [(-3.75, 6.55)], 'shuffle', tag='follows to the 45 (gap side)')
    if variant in ('short', 'fly', 'extra'):
        p.lmove('O2', t_go + 0.3, [(-3.45, 8.25)], 'jog', tag='widen')
    if variant == 'reloc':
        p.lmove('O2', t_go + 0.55, [(-3.6, 7.9), (-5.25, 6.25)], 'jog', tag='relocate to the blind side')
    if variant == 'bad':
        # MISTAKE: the far wing runs toward the ball, his defender comes with him into the lane
        p.lmove('O2', t_go + 0.25, [(-0.35, 6.95), (0.05, 6.05)], 'run', tag='runs toward the ball')  # V3: stops above the FT line
        p.lmove('X2', t_go + 0.4, [(-0.35, 6.0), (0.15, 5.0)], 'run', tag='comes with him')
        p.lmove('X5', t_go + 0.7, [(-0.4, 3.0)], 'shuffle', tag='help')
        # the drive is cut short: O1 stops, picks up, the lane is closed
        p.m['O1'].wp = [w for w in p.m['O1'].wp]  # (drive already authored; stop happens at its end)
        t = r3(end + 0.05)
        # V6 (owner 28 Dec, point 8 / QC 'no circular paths'): the lane is closed: he stops and protects the ball with a pivot
        stuck_pivot(p, 'O1', t, 1.3, away=1)
        p.hold_to(t + 1.3)
        p.mark('stuck', end)
        p.settle(end + 0.2, 'O1', only=['X3', 'X4'])
        return reg(p, end=t + 1.6)
    if variant == 'corner':
        # V4 (owner 0:33): the defence is packed; the weak-side corner defender (already shading) steps up to stop the drive,
        # the clearest advantage is the corner. The 45 is filled (O2 slid there), so the corner has a next pass.
        p.help('X4', t_go + 0.6, (-0.55, 2.7), 'run')
        p.lmove('X2', t_go + 0.55, [(-2.4, 5.75)], 'shuffle', tag='sinks into the gap')
        p.lmove('X5', t_go + 0.7, [(-1.85, 1.75)], 'adjust', tag='holds the big')
        c = p.pass_('O1', 'O4', r3(end + 0.05), style='overhead', arc=3.0, fl=1.0, mark='p_corner')
        driver_clears(p, end)
        # V6 (owner 28 Dec, point 2): the corner defender helped and STAYS in the paint (cannot recover); the 45's defender
        # rotates down to the corner; the receiver reads the rotation and makes the extra pass at once; the 45 is alone
        p.lmove('X4', c - 0.7, [(-1.35, 2.75)], 'shuffle', tag='stays in the paint (cannot recover)')
        p.guard('X4', 'O5', c - 0.7)
        p.teach('X4', t_go + 0.6, c + 0.6, 'the corner defender helps on the drive: the corner is the advantage')
        p.lmove('X2', c - 0.85, [(-3.9, 4.05), front(p.pos('O4', c + 0.3), 1.7)], 'run', tag='rotates down to the corner')
        p.guard('X2', 'O4', c - 0.85)
        p.mark('rotate', r3(c - 0.85))
        c2 = p.pass_('O4', 'O2', r3(c + 0.42), style='chest', mark='p_45', min_hold=0.42)
        p.lmove('X2', c2 - 0.2, [(-4.85, 3.3)], 'run', tag='turns back, too far')
        p.shot('O2', r3(c2 + 0.45), three=True)
        p.claim(type='open', player='O4', at='p_corner_c', min=1.6, says='kick-out to the corner: the help came from there')
        p.claim(type='open', player='O2', at='shot', min=3.0, says='the 45 defender rotated: the extra pass finds the 45 alone')
        return reg(p)
    if variant == 'x5':
        p.help('X5', t_go + 0.75, (0.85, 2.85), 'run')
        p.lmove('O5', t_go + 0.85, [(-1.85, 0.95)], 'shuffle', tag='into the space X5 leaves')
        p.lmove('X4', t_go + 1.3, [(-2.75, 2.6)], 'adjust', tag='stays home (late)')
        c = p.pass_('O1', 'O5', r3(end + 0.02), style='bounce', mark='p_drop')
        p.claim(type='open', player='O5', at='p_drop_c', min=1.3, says='drop-off: the big is free behind the help')
        p.lmove('X5', c - 0.25, [(-0.7, 2.0)], 'run', tag='late recovery')
        p.layup('O5', c, finish=(-0.6, 1.4))
        return reg(p)
    if variant == 'none':
        p.lmove('X5', t_go + 0.6, [(-2.3, 1.75)], 'adjust', tag='stays home on the big')
        # V6 (owner 28 Dec, point 3): no stop before the layup: the drive runs on through the gather (the run is cut while he
        # still has his speed, the approach keeps the run's tangent: last dribble -> gather -> steps -> take-off -> finish)
        tc = r3(end - 0.55)
        e = p.ball[-1]
        assert e['type'] == 'hold' and e.get('dribble') and e['player'] == 'O1'
        e['to'] = tc
        p.tb = tc
        p.dribbles[-1] = ('O1', p.dribbles[-1][1], tc)
        p.secure_catch = 1
        p.layup('O1', tc, finish=(0.5, 1.45), v_gather=3.2)
        p.lmove('X1', end + 0.1, [(1.25, 2.75)], 'run', tag='too late')
        return reg(p)
    # x2 / short / fly / extra / reloc / static: the wing's defender helps in the gap
    p.help('X2', t_go + 0.55, (-0.2, 5.3) if variant in ('reloc', 'x2') else (-0.6, 4.5), 'run')  # V4: x2 kick-out goes to the 45 (help above the pass line)  # reloc: 9 Dec, help higher so the kick-out passes behind him (was 0.66 m from the ball)
    p.lmove('X5', t_go + 0.7, [(-1.35, 2.25)], 'adjust', tag='holds the big')
    if variant == 'static':
        # MISTAKE: the weak-side wing stays still behind his defender: X2 helps AND stays in the passing lane
        t = r3(end + 0.05)
        # V6 (owner 28 Dec, point 8): no circle. He drives, his teammates stand still, the defence closes the passing lanes,
        # he is trapped with the ball: he stops and protects it with a legal pivot
        p.lmove('X1', end - 0.25, [(1.35, 4.25)], 'shuffle', tag='recovers onto the ball')
        p.lmove('X3', t_go + 1.0, [(4.6, 2.6)], 'shuffle', tag='in the passing lane to the corner')
        p.lmove('X4', t_go + 1.0, [(-4.25, 2.55)], 'shuffle', tag='in the passing lane to the corner')
        stuck_pivot(p, 'O1', t, 1.6, away=1)
        p.hold_to(t + 1.6)
        p.mark('stuck', end)
        return reg(p, end=t + 1.9)
    rec = 'O2'
    c = p.pass_('O1', rec, r3(end + 0.05), style='chest', mark='p_kick')
    driver_clears(p, end)  # V3 (SYS-1): after the kick the driver empties the paint (short corner), no 3 s
    if variant in ('x2', 'reloc'):
        q = p.pos('O2', c)
        p.closeout('X2', c - 0.2, front(q, 1.55))
        p.shot('O2', r3(c + 0.45), three=True)
        p.claim(type='open', player='O2', at='shot', min=1.5, says='kick-out: the helper is late')
        return reg(p)
    q = p.pos('O2', c)
    if variant == 'short':
        p.closeout('X2', c - 0.2, front(q, 1.7))
        p.shot('O2', r3(c + 0.45), three=True)
        p.claim(type='open', player='O2', at='shot', min=1.5, says='late / short closeout: shoot')
        return reg(p)
    if variant == 'fly':
        # the defender flies at him (high hands, too fast) -> one hard dribble past him, then the next help -> kick to the corner
        p.closeout('X2', c - 0.25, front(q, 0.75))
        e2 = p.drive('O2', r3(c + 0.3), [(-4.25, 6.4), (-4.1, 4.75)], r3(c + 1.55), 'run', mark='attack')
        p.lmove('X2', c + 0.5, [(-2.85, 7.3), (-3.3, 5.8)], 'run', tag='beaten, chases')
        p.help('X4', c + 0.75, (-4.35, 3.35), 'run')
        c2 = p.pass_('O2', 'O4', r3(e2 + 0.05), style='bounce', mark='p_corner')
        p.closeout('X4', c2 - 0.2, front(p.pos('O4', c2), 1.6))
        p.shot('O4', r3(c2 + 0.45), three=True)
        p.claim(type='open', player='O4', at='shot', min=1.5, says='attack the closeout, the corner is open')
        return reg(p)
    if variant == 'extra':
        # X4 rotates up to the kick-out, X2 stays in the paint -> the extra pass to the corner
        p.lmove('X4', c - 0.55, [(-3.0, 6.8)], 'closeout', tag='rotates up (X-out)')
        p.guard('X4', 'O2', c - 0.55)
        p.guard('X2', 'O5', c + 0.1)
        p.lmove('X2', c + 0.1, [(-1.3, 3.3)], 'shuffle', tag='stays in the paint')
        c2 = p.pass_('O2', 'O4', r3(c + 0.55), style='chest', mark='p_extra', min_hold=0.5)
        p.lmove('X5', c2 - 0.55, [front(p.pos('O4', c2), 2.2)], 'closeout', tag='late rotation')
        p.guard('X5', 'O4', c2 - 0.55)
        p.shot('O4', r3(c2 + 0.45), three=True)
        p.claim(type='open', player='O4', at='shot', min=1.5, says='extra pass: the corner is open')
        return reg(p)


# =================================================================================================== CROWDED (chapter 1)
def crowd(pid, title):
    """same defensive rules, crowded offense: O2 and O3 two metres apart on the right, X3 free to help"""
    al = A(FIVE_OUT, O1=(0.0, 9.05), O2=(4.6, 7.1), O3=(3.4, 5.45), O4=(-4.95, 6.9), O5=(-2.75, 2.35))  # V3: O5 on the block, outside the lane (was -2.2, 2.55: 4.7 s in the lane)
    p = SPlay(pid, title, al, roles={'O2': 'Right wing', 'O3': 'Crowding the wing', 'O4': 'Left wing', 'O5': 'Big'})
    t_go = 0.6
    p.dribble_to(t_go)
    end = p.drive('O1', t_go, [(1.1, 7.95), (1.25, 6.3)], t_go + 1.2, 'run')
    p.mark('drive', t_go)
    p.lmove('X1', t_go + 0.14, [(-0.15, 7.35), (0.3, 6.35)], 'run', tag='chases')
    # X3 guards O3 AND is already in the lane: one step and the drive is closed, while X2 stays between O2 and O3
    p.help('X3', t_go + 0.35, (1.35, 4.85), 'shuffle')
    p.lmove('X2', t_go + 0.4, [(3.75, 6.25)], 'adjust', tag='guards two')
    p.lmove('X5', t_go + 0.5, [(-0.6, 3.5)], 'shuffle', tag='help')
    t = r3(end + 0.05)
    p.hold_to(t + 0.9)
    p.mark('stuck', end)
    c = p.pass_('O1', 'O2', r3(t + 0.9), style='chest', mark='p_out')
    p.claim(type='open', player='O2', at='p_out_c', min=0.6, says='(contested: X2 is close to O2 and O3)')
    return reg(p, end=c + 1.2)


# =================================================================================================== ALIGNMENTS (chapter 2)
def align5(pid, title):
    p = SPlay(pid, title, FIVE_OUT, roles={'O2': 'Right wing', 'O3': 'Left wing', 'O4': 'Right corner', 'O5': 'Left corner'})
    c = p.pass_('O1', 'O2', 0.9, mark='p1')
    p.settle(0.9, (4.95, 6.9), onball='O2')
    p.lmove('O1', 1.2, [(0.6, 9.25)], 'adjust', tag='keeps the passing line')
    p.hold_to(c + 2.0)
    return reg(p, end=c + 2.4)


def align41(pid, title):
    al = A(FOUR_ONE)
    p = SPlay(pid, title, al, roles={'O2': 'Left slot', 'O3': 'Right corner', 'O4': 'Left corner', 'O5': 'Big (dunker spot)'})
    c = p.pass_('O1', 'O3', 0.9, mark='p1')
    p.settle(0.9, (6.7, 1.3), onball='O3', sag={'X5': 0.2}, skip=['X4'])
    p.lmove('X4', 1.05, [(-3.75, 2.85)], 'shuffle', tag='help line, above the big')
    p.lmove('O5', 1.0, [(-2.85, 1.15)], 'adjust', tag='dunker spot')
    p.hold_to(c + 1.8)
    return reg(p, end=c + 2.2)


def align32(pid, title):
    # V3 (SYS-1): high post starts above the free-throw line, low post starts on the block outside the lane
    p = SPlay(pid, title, A(THREE_TWO, O4=(0.35, 6.1), O5=(-2.8, 1.9)), roles={'O2': 'Right wing', 'O3': 'Left wing', 'O4': 'High post', 'O5': 'Low post'})
    c = p.pass_('O1', 'O2', 0.9, mark='p1')
    p.lmove('O4', 1.0, [(2.2, 6.05)], 'jog', tag='high post, ball side')  # V3: y 6.05 (was 5.75 = inside the lane, 4.9 s)
    p.lmove('O5', 1.05, [(2.85, 2.05)], 'jog', tag='low post, ball side')
    p.settle(0.9, (4.95, 6.9), onball='O2')
    p.lmove('X5', 1.4, [(2.25, 2.75)], 'shuffle', tag='fronts the post')
    p.lmove('X4', 1.4, [(1.65, 5.2)], 'shuffle', tag='high post')
    p.hold_to(c + 2.0)
    return reg(p, end=c + 2.4)


# =================================================================================================== DYNAMIC (chapter 3)
def dynamic(pid, title):
    """five-out: ball moves (everyone adjusts), pass and cut (fill the spots), ball screen (the others hold room),
    help from the weak side -> relocation into the open window -> shot"""
    p = SPlay(pid, title, FIVE_OUT, roles={'O2': 'Right wing', 'O3': 'Left wing', 'O4': 'Right corner', 'O5': 'Left corner'})
    c = p.pass_('O1', 'O2', 0.8, mark='p1')
    p.settle(0.8, (4.95, 6.9), onball='O2')
    # pass and cut: O1 basket cut, exits to the left corner; O3 fills the top, O5 lifts to the left wing
    t = c + 0.35
    p.lmove('O1', t, [(0.05, 7.1), (0.35, 3.6), (-2.2, 1.35), (-6.7, 1.3)], 'cut', tag='basket cut, exit')
    p.lmove('X1', t + 0.3, [(1.2, 6.6), (1.35, 3.8), (-0.5, 2.3), (-2.9, 1.95), (-4.15, 2.1)], 'run', tag='follows the cutter')
    p.mark('cut', t)
    p.lmove('O3', t + 0.8, [(-2.6, 8.55), (-0.2, 9.1)], 'jog', tag='fills the top')
    p.lmove('O5', t + 1.3, [(-6.4, 3.5), (-4.95, 6.9)], 'jog', tag='fills the wing')
    p.mark('fill', t + 0.8)
    p.lmove('X3', t + 0.95, [(-1.2, 7.4), (0.65, 7.25)], 'shuffle', tag='follows')
    p.lmove('X5', t + 1.45, [(-5.4, 4.2), (-3.3, 5.75)], 'run', tag='follows')  # V4 (owner 0:12): run, not a 4 m stance shuffle on a curve
    # the ball screen: O3 sets it on X2's top side; O1 / O5 / O4 hold wide (make room)
    ts = r3(max(p.m['O3'].t, p.m['X3'].t) + 0.05)
    p.lmove('O3', ts, [(3.5, 6.85)], 'jog', tag='to the ball screen')
    p.lmove('X3', ts + 0.1, [(2.65, 5.7)], 'shuffle', tag='drops below the screen')
    tset = r3(p.m['O3'].t + 0.05)
    p.hold_until('O3', tset + 1.0)
    p.screen('O3', 'X2', tset, tset + 1.0, contact=tset + 0.45, kind='ball', label='bscreen')
    p.hold_to(tset + 0.25)
    d = p.drive('O2', r3(tset + 0.25), [(4.75, 7.6), (4.15, 8.05), (3.3, 7.85), (2.4, 6.8), (1.8, 5.65)], r3(tset + 1.75), 'run', mark='drive')
    p.lmove('X2', tset + 0.85, [(4.55, 7.5), (4.05, 8.05), (3.45, 7.95), (2.95, 7.5)], 'run', tag='over the screen, trails')
    p.lmove('X3', tset + 0.55, [(1.45, 4.4)], 'shuffle', tag='contains the drive')
    p.lmove('O3', tset + 1.1, [(5.3, 7.35)], 'jog', tag='replaces the wing')
    # weak-side help: X5 (O5's defender, left wing) sinks; O5 relocates into his blind side
    p.help('X5', tset + 0.7, (-1.05, 4.9), 'run')
    p.lmove('O5', tset + 0.95, [(-4.3, 8.0), (-3.05, 8.85)], 'jog', tag='relocates into the window')
    p.lmove('X1', tset + 0.8, [(-3.9, 2.6)], 'adjust')
    c2 = p.pass_('O2', 'O5', r3(d + 0.05), style='chest', mark='p_kick')
    p.lmove('O2', r3(d + 0.25), [(2.35, 6.1), (3.1, 5.6)], 'jog', dur=1.3, tag='out of the lane')  # V3 (SYS-1)
    p.closeout('X5', c2 - 0.4, front(p.pos('O5', c2), 1.6))
    p.shot('O5', r3(c2 + 0.45), three=True)
    p.claim(type='open', player='O5', at='shot', min=1.5, says='relocation into the open window')
    return reg(p)


# =================================================================================================== BASELINE PENETRATION
# WING_41: O1 right wing (ball), O2 right corner, O3 left slot, O4 left corner, O5 right (ball-side) dunker spot.
BL_PATH = [(5.25, 5.55), (4.85, 3.45), (3.65, 1.6)]


def baseline(pid, title, variant, entry=False, al=None):
    """variant: drop (X5 steps up, nobody rotates -> drop-off), corner (X4 rotates onto the big -> pass across the
    baseline to the deep corner), bad (the weak-side corner comes up toward the ball -> the pass is gone, ball back out to
    the lifted corner), close (weak side too close together: one helper guards two -> ball back out)"""
    al = al or (WING_41 if not entry else dict(WING_41, ball='O3'))
    p = SPlay(pid, title, al, roles={'O2': 'Corner in the drive path', 'O3': 'Weak-side slot', 'O4': 'Weak-side corner', 'O5': 'Big'})
    t_go = 0.55
    if entry:
        c0 = p.pass_('O3', 'O1', 0.6, mark='p_entry')
        p.settle(0.6, 'O1')
        t_go = r3(c0 + 0.8)
    p.dribble_to(t_go)
    end = p.drive('O1', t_go, BL_PATH, t_go + 1.55, 'run')
    p.mark('drive', t_go)
    p.lmove('X1', t_go + 0.14, [(4.55, 5.75), (4.3, 3.95), (4.1, 2.75)], 'run', tag='beaten baseline, chases')
    # V4 (owner 16 Dec, possession 2): the ball-side corner STAYS in the corner (available if his defender helps); his
    # defender stunts one step and goes back (no lift, the corner is never emptied)
    p.lmove('O2', t_go + 0.3, [(6.85, 1.15)], 'adjust', tag='stays in the corner')
    p.mark('lift', t_go + 0.05)
    p.lmove('X2', t_go + 0.35, [(5.35, 2.05)], 'adjust', tag='stunts')
    p.lmove('X2', t_go + 1.0, [(5.75, 1.85)], 'adjust', tag='back to his man')
    # the big clears to the far side of the rim
    if variant == 'drop':   # catches and finishes at once (the shot exception covers it): V2 path kept
        p.lmove('O5', t_go + 0.25, [(1.55, 0.75), (-0.4, 0.75), (-1.75, 0.95)], 'jog', tag='far side of the rim')
    else:                   # V3 (SYS-1): far dunker spot, outside the lane (was -1.75: 3.5 s in the lane)
        p.lmove('O5', t_go + 0.25, [(1.55, 0.75), (-0.4, 0.75), (-2.85, 1.05)], 'run', tag='far side of the rim (far dunker spot)')
    p.mark('bigaway', t_go + 0.25)
    p.help('X5', t_go + 0.75, (2.75, 2.25), 'run')
    p.guard('X5', 'O1', t_go + 0.75)
    if variant == 'drop':
        p.lmove('X4', t_go + 0.6, [(-2.4, 2.9)], 'adjust', tag='stays home (corner)')
        c = p.pass_('O1', 'O5', r3(end + 0.05), style='bounce', mark='p_drop')
        p.lmove('X5', c - 0.3, [(1.05, 1.85)], 'run', tag='late recovery')
        p.layup('O5', c, finish=(-0.6, 1.4))
        p.claim(type='open', player='O5', at='p_drop_c', min=1.3, says='drop-off on the far side')
        return reg(p)
    # X4 rotates onto the big
    p.help('X4', t_go + 0.85, (-1.75, 1.9), 'run')  # V3: onto the big at the far dunker spot
    p.guard('X4', 'O5', t_go + 0.85)
    p.mark('rotate', t_go + 0.85)
    p.lmove('X3', t_go + 0.7, [(-1.9, 4.6)], 'shuffle', tag='sinks')
    if variant == 'great':
        # V7 (owner 29 Dec, possession 2): the weak-side corner catches and SHOOTS (no extra pass); the slot defender is
        # deep in help and closes out late
        p.lmove('X5', end - 0.3, [(2.3, 2.05)], 'adjust')
        p.lmove('X3', t_go + 1.1, [(-0.95, 3.95)], 'shuffle', tag='deep in help (protects the paint)')
        p.lmove('X4', t_go + 1.6, [(-2.25, 1.6)], 'adjust', tag='stays on the big')
        c = p.pass_('O1', 'O4', r3(end + 0.05), style='overhead', arc=3.0, fl=1.0, mark='p_corner')
        p.lmove('X3', c - 0.5, [front(p.pos('O4', c), 2.2)], 'closeout', tag='late closeout')
        p.guard('X3', 'O4', c - 0.5)
        p.shot('O4', r3(c + 0.45), three=True)
        p.claim(type='open', player='O4', at='shot', min=1.6, says='weak-side corner stays deep: catch and shoot')
        return reg(p)
    if variant == 'corner':
        # V4 (owner 0:33): the defence is packed; the weak-side corner defender (already shading) steps up to stop the drive,
        # the clearest advantage is the corner. The 45 is filled (O2 slid there), so the corner has a next pass.
        p.help('X4', t_go + 0.6, (-0.55, 2.7), 'run')
        p.lmove('X2', t_go + 0.55, [(-2.4, 5.75)], 'shuffle', tag='sinks into the gap')
        p.lmove('X5', t_go + 0.7, [(-1.85, 1.75)], 'adjust', tag='holds the big')
        c = p.pass_('O1', 'O4', r3(end + 0.05), style='overhead', arc=3.0, fl=1.0, mark='p_corner')
        driver_clears(p, end)
        # V6 (owner 28 Dec, point 2): the corner defender helped and STAYS in the paint (cannot recover); the 45's defender
        # rotates down to the corner; the receiver reads the rotation and makes the extra pass at once; the 45 is alone
        p.lmove('X4', c - 0.7, [(-1.35, 2.75)], 'shuffle', tag='stays in the paint (cannot recover)')
        p.guard('X4', 'O5', c - 0.7)
        p.teach('X4', t_go + 0.6, c + 0.6, 'the corner defender helps on the drive: the corner is the advantage')
        p.lmove('X2', c - 0.85, [(-3.9, 4.05), front(p.pos('O4', c + 0.3), 1.7)], 'run', tag='rotates down to the corner')
        p.guard('X2', 'O4', c - 0.85)
        p.mark('rotate', r3(c - 0.85))
        c2 = p.pass_('O4', 'O2', r3(c + 0.42), style='chest', mark='p_45', min_hold=0.42)
        p.lmove('X2', c2 - 0.2, [(-4.85, 3.3)], 'run', tag='turns back, too far')
        p.shot('O2', r3(c2 + 0.45), three=True)
        p.claim(type='open', player='O4', at='p_corner_c', min=1.6, says='kick-out to the corner: the help came from there')
        p.claim(type='open', player='O2', at='shot', min=3.0, says='the 45 defender rotated: the extra pass finds the 45 alone')
        return reg(p)
    if variant == 'x5':
        p.help('X5', t_go + 0.75, (0.85, 2.85), 'run')
        p.lmove('O5', t_go + 0.85, [(-1.85, 0.95)], 'shuffle', tag='into the space X5 leaves')
        p.lmove('X4', t_go + 1.3, [(-2.75, 2.6)], 'adjust', tag='stays home (late)')
        c = p.pass_('O1', 'O5', r3(end + 0.02), style='bounce', mark='p_drop')
        p.claim(type='open', player='O5', at='p_drop_c', min=1.3, says='drop-off: the big is free behind the help')
        p.lmove('X5', c - 0.25, [(-0.7, 2.0)], 'run', tag='late recovery')
        p.layup('O5', c, finish=(-0.6, 1.4))
        return reg(p)
    if variant == 'none':
        p.lmove('X5', t_go + 0.6, [(-2.3, 1.75)], 'adjust', tag='stays home on the big')
        # V6 (owner 28 Dec, point 3): no stop before the layup: the drive runs on through the gather (the run is cut while he
        # still has his speed, the approach keeps the run's tangent: last dribble -> gather -> steps -> take-off -> finish)
        tc = r3(end - 0.55)
        e = p.ball[-1]
        assert e['type'] == 'hold' and e.get('dribble') and e['player'] == 'O1'
        e['to'] = tc
        p.tb = tc
        p.dribbles[-1] = ('O1', p.dribbles[-1][1], tc)
        p.secure_catch = 1
        p.layup('O1', tc, finish=(0.5, 1.45), v_gather=3.2)
        p.lmove('X1', end + 0.1, [(1.25, 2.75)], 'run', tag='too late')
        return reg(p)
    # x2 / short / fly / extra / reloc / static: the wing's defender helps in the gap
    p.help('X2', t_go + 0.55, (-0.2, 5.3) if variant in ('reloc', 'x2') else (-0.6, 4.5), 'run')  # V4: x2 kick-out goes to the 45 (help above the pass line)  # reloc: 9 Dec, help higher so the kick-out passes behind him (was 0.66 m from the ball)
    p.lmove('X5', t_go + 0.7, [(-1.35, 2.25)], 'adjust', tag='holds the big')
    if variant == 'static':
        # MISTAKE: the weak-side wing stays still behind his defender: X2 helps AND stays in the passing lane
        t = r3(end + 0.05)
        # V6 (owner 28 Dec, point 8): no circle. He drives, his teammates stand still, the defence closes the passing lanes,
        # he is trapped with the ball: he stops and protects it with a legal pivot
        p.lmove('X1', end - 0.25, [(1.35, 4.25)], 'shuffle', tag='recovers onto the ball')
        p.lmove('X3', t_go + 1.0, [(4.6, 2.6)], 'shuffle', tag='in the passing lane to the corner')
        p.lmove('X4', t_go + 1.0, [(-4.25, 2.55)], 'shuffle', tag='in the passing lane to the corner')
        stuck_pivot(p, 'O1', t, 1.6, away=1)
        p.hold_to(t + 1.6)
        p.mark('stuck', end)
        return reg(p, end=t + 1.9)
    rec = 'O2'
    c = p.pass_('O1', rec, r3(end + 0.05), style='chest', mark='p_kick')
    driver_clears(p, end)  # V3 (SYS-1): after the kick the driver empties the paint (short corner), no 3 s
    if variant in ('x2', 'reloc'):
        q = p.pos('O2', c)
        p.closeout('X2', c - 0.2, front(q, 1.55))
        p.shot('O2', r3(c + 0.45), three=True)
        p.claim(type='open', player='O2', at='shot', min=1.5, says='kick-out: the helper is late')
        return reg(p)
    q = p.pos('O2', c)
    if variant == 'short':
        p.closeout('X2', c - 0.2, front(q, 1.7))
        p.shot('O2', r3(c + 0.45), three=True)
        p.claim(type='open', player='O2', at='shot', min=1.5, says='late / short closeout: shoot')
        return reg(p)
    if variant == 'fly':
        # the defender flies at him (high hands, too fast) -> one hard dribble past him, then the next help -> kick to the corner
        p.closeout('X2', c - 0.25, front(q, 0.75))
        e2 = p.drive('O2', r3(c + 0.3), [(-4.25, 6.4), (-4.1, 4.75)], r3(c + 1.55), 'run', mark='attack')
        p.lmove('X2', c + 0.5, [(-2.85, 7.3), (-3.3, 5.8)], 'run', tag='beaten, chases')
        p.help('X4', c + 0.75, (-4.35, 3.35), 'run')
        c2 = p.pass_('O2', 'O4', r3(e2 + 0.05), style='bounce', mark='p_corner')
        p.closeout('X4', c2 - 0.2, front(p.pos('O4', c2), 1.6))
        p.shot('O4', r3(c2 + 0.45), three=True)
        p.claim(type='open', player='O4', at='shot', min=1.5, says='attack the closeout, the corner is open')
        return reg(p)
    if variant == 'extra':
        # X4 rotates up to the kick-out, X2 stays in the paint -> the extra pass to the corner
        p.lmove('X4', c - 0.55, [(-3.0, 6.8)], 'closeout', tag='rotates up (X-out)')
        p.guard('X4', 'O2', c - 0.55)
        p.guard('X2', 'O5', c + 0.1)
        p.lmove('X2', c + 0.1, [(-1.3, 3.3)], 'shuffle', tag='stays in the paint')
        c2 = p.pass_('O2', 'O4', r3(c + 0.55), style='chest', mark='p_extra', min_hold=0.5)
        p.lmove('X5', c2 - 0.55, [front(p.pos('O4', c2), 2.2)], 'closeout', tag='late rotation')
        p.guard('X5', 'O4', c2 - 0.55)
        p.shot('O4', r3(c2 + 0.45), three=True)
        p.claim(type='open', player='O4', at='shot', min=1.5, says='extra pass: the corner is open')
        return reg(p)


# =================================================================================================== CROWDED (chapter 1)
def crowd(pid, title):
    """same defensive rules, crowded offense: O2 and O3 two metres apart on the right, X3 free to help"""
    al = A(FIVE_OUT, O1=(0.0, 9.05), O2=(4.6, 7.1), O3=(3.4, 5.45), O4=(-4.95, 6.9), O5=(-2.75, 2.35))  # V3: O5 on the block, outside the lane (was -2.2, 2.55: 4.7 s in the lane)
    p = SPlay(pid, title, al, roles={'O2': 'Right wing', 'O3': 'Crowding the wing', 'O4': 'Left wing', 'O5': 'Big'})
    t_go = 0.6
    p.dribble_to(t_go)
    end = p.drive('O1', t_go, [(1.1, 7.95), (1.25, 6.3)], t_go + 1.2, 'run')
    p.mark('drive', t_go)
    p.lmove('X1', t_go + 0.14, [(-0.15, 7.35), (0.3, 6.35)], 'run', tag='chases')
    # X3 guards O3 AND is already in the lane: one step and the drive is closed, while X2 stays between O2 and O3
    p.help('X3', t_go + 0.35, (1.35, 4.85), 'shuffle')
    p.lmove('X2', t_go + 0.4, [(3.75, 6.25)], 'adjust', tag='guards two')
    p.lmove('X5', t_go + 0.5, [(-0.6, 3.5)], 'shuffle', tag='help')
    t = r3(end + 0.05)
    p.hold_to(t + 0.9)
    p.mark('stuck', end)
    c = p.pass_('O1', 'O2', r3(t + 0.9), style='chest', mark='p_out')
    p.claim(type='open', player='O2', at='p_out_c', min=0.6, says='(contested: X2 is close to O2 and O3)')
    return reg(p, end=c + 1.2)


# =================================================================================================== ALIGNMENTS (chapter 2)
def align5(pid, title):
    p = SPlay(pid, title, FIVE_OUT, roles={'O2': 'Right wing', 'O3': 'Left wing', 'O4': 'Right corner', 'O5': 'Left corner'})
    c = p.pass_('O1', 'O2', 0.9, mark='p1')
    p.settle(0.9, (4.95, 6.9), onball='O2')
    p.lmove('O1', 1.2, [(0.6, 9.25)], 'adjust', tag='keeps the passing line')
    p.hold_to(c + 2.0)
    return reg(p, end=c + 2.4)


def align41(pid, title):
    al = A(FOUR_ONE)
    p = SPlay(pid, title, al, roles={'O2': 'Left slot', 'O3': 'Right corner', 'O4': 'Left corner', 'O5': 'Big (dunker spot)'})
    c = p.pass_('O1', 'O3', 0.9, mark='p1')
    p.settle(0.9, (6.7, 1.3), onball='O3', sag={'X5': 0.2}, skip=['X4'])
    p.lmove('X4', 1.05, [(-3.75, 2.85)], 'shuffle', tag='help line, above the big')
    p.lmove('O5', 1.0, [(-2.85, 1.15)], 'adjust', tag='dunker spot')
    p.hold_to(c + 1.8)
    return reg(p, end=c + 2.2)


def align32(pid, title):
    # V3 (SYS-1): high post starts above the free-throw line, low post starts on the block outside the lane
    p = SPlay(pid, title, A(THREE_TWO, O4=(0.35, 6.1), O5=(-2.8, 1.9)), roles={'O2': 'Right wing', 'O3': 'Left wing', 'O4': 'High post', 'O5': 'Low post'})
    c = p.pass_('O1', 'O2', 0.9, mark='p1')
    p.lmove('O4', 1.0, [(2.2, 6.05)], 'jog', tag='high post, ball side')  # V3: y 6.05 (was 5.75 = inside the lane, 4.9 s)
    p.lmove('O5', 1.05, [(2.85, 2.05)], 'jog', tag='low post, ball side')
    p.settle(0.9, (4.95, 6.9), onball='O2')
    p.lmove('X5', 1.4, [(2.25, 2.75)], 'shuffle', tag='fronts the post')
    p.lmove('X4', 1.4, [(1.65, 5.2)], 'shuffle', tag='high post')
    p.hold_to(c + 2.0)
    return reg(p, end=c + 2.4)


# =================================================================================================== DYNAMIC (chapter 3)
def dynamic(pid, title):
    """five-out: ball moves (everyone adjusts), pass and cut (fill the spots), ball screen (the others hold room),
    help from the weak side -> relocation into the open window -> shot"""
    p = SPlay(pid, title, FIVE_OUT, roles={'O2': 'Right wing', 'O3': 'Left wing', 'O4': 'Right corner', 'O5': 'Left corner'})
    c = p.pass_('O1', 'O2', 0.8, mark='p1')
    p.settle(0.8, (4.95, 6.9), onball='O2')
    # pass and cut: O1 basket cut, exits to the left corner; O3 fills the top, O5 lifts to the left wing
    t = c + 0.35
    p.lmove('O1', t, [(0.05, 7.1), (0.35, 3.6), (-2.2, 1.35), (-6.7, 1.3)], 'cut', tag='basket cut, exit')
    p.lmove('X1', t + 0.3, [(1.2, 6.6), (1.35, 3.8), (-0.5, 2.3), (-2.9, 1.95), (-4.15, 2.1)], 'run', tag='follows the cutter')
    p.mark('cut', t)
    p.lmove('O3', t + 0.8, [(-2.6, 8.55), (-0.2, 9.1)], 'jog', tag='fills the top')
    p.lmove('O5', t + 1.3, [(-6.4, 3.5), (-4.95, 6.9)], 'jog', tag='fills the wing')
    p.mark('fill', t + 0.8)
    p.lmove('X3', t + 0.95, [(-1.2, 7.4), (0.65, 7.25)], 'shuffle', tag='follows')
    p.lmove('X5', t + 1.45, [(-5.4, 4.2), (-3.3, 5.75)], 'run', tag='follows')  # V4 (owner 0:12): run, not a 4 m stance shuffle on a curve
    # the ball screen: O3 sets it on X2's top side; O1 / O5 / O4 hold wide (make room)
    ts = r3(max(p.m['O3'].t, p.m['X3'].t) + 0.05)
    p.lmove('O3', ts, [(3.5, 6.85)], 'jog', tag='to the ball screen')
    p.lmove('X3', ts + 0.1, [(2.65, 5.7)], 'shuffle', tag='drops below the screen')
    tset = r3(p.m['O3'].t + 0.05)
    p.hold_until('O3', tset + 1.0)
    p.screen('O3', 'X2', tset, tset + 1.0, contact=tset + 0.45, kind='ball', label='bscreen')
    p.hold_to(tset + 0.25)
    d = p.drive('O2', r3(tset + 0.25), [(4.75, 7.6), (4.15, 8.05), (3.3, 7.85), (2.4, 6.8), (1.8, 5.65)], r3(tset + 1.75), 'run', mark='drive')
    p.lmove('X2', tset + 0.85, [(4.55, 7.5), (4.05, 8.05), (3.45, 7.95), (2.95, 7.5)], 'run', tag='over the screen, trails')
    p.lmove('X3', tset + 0.55, [(1.45, 4.4)], 'shuffle', tag='contains the drive')
    p.lmove('O3', tset + 1.1, [(5.3, 7.35)], 'jog', tag='replaces the wing')
    # weak-side help: X5 (O5's defender, left wing) sinks; O5 relocates into his blind side
    p.help('X5', tset + 0.7, (-1.05, 4.9), 'run')
    p.lmove('O5', tset + 0.95, [(-4.3, 8.0), (-3.05, 8.85)], 'jog', tag='relocates into the window')
    p.lmove('X1', tset + 0.8, [(-3.9, 2.6)], 'adjust')
    c2 = p.pass_('O2', 'O5', r3(d + 0.05), style='chest', mark='p_kick')
    p.lmove('O2', r3(d + 0.25), [(2.35, 6.1), (3.1, 5.6)], 'jog', dur=1.3, tag='out of the lane')  # V3 (SYS-1)
    p.closeout('X5', c2 - 0.4, front(p.pos('O5', c2), 1.6))
    p.shot('O5', r3(c2 + 0.45), three=True)
    p.claim(type='open', player='O5', at='shot', min=1.5, says='relocation into the open window')
    return reg(p)


# =================================================================================================== BASELINE PENETRATION
# WING_41: O1 right wing (ball), O2 right corner, O3 left slot, O4 left corner, O5 right (ball-side) dunker spot.
BL_PATH = [(5.25, 5.55), (4.85, 3.45), (3.65, 1.6)]


def baseline(pid, title, variant, entry=False, al=None):
    """variant: drop (X5 steps up, nobody rotates -> drop-off), corner (X4 rotates onto the big -> pass across the
    baseline to the deep corner), bad (the weak-side corner comes up toward the ball -> the pass is gone, ball back out to
    the lifted corner), close (weak side too close together: one helper guards two -> ball back out)"""
    al = al or (WING_41 if not entry else dict(WING_41, ball='O3'))
    p = SPlay(pid, title, al, roles={'O2': 'Corner in the drive path', 'O3': 'Weak-side slot', 'O4': 'Weak-side corner', 'O5': 'Big'})
    t_go = 0.55
    if entry:
        c0 = p.pass_('O3', 'O1', 0.6, mark='p_entry')
        p.settle(0.6, 'O1')
        t_go = r3(c0 + 0.8)
    p.dribble_to(t_go)
    end = p.drive('O1', t_go, BL_PATH, t_go + 1.55, 'run')
    p.mark('drive', t_go)
    p.lmove('X1', t_go + 0.14, [(4.55, 5.75), (4.3, 3.95), (4.1, 2.75)], 'run', tag='beaten baseline, chases')
    # V4 (owner 16 Dec, possession 2): the ball-side corner STAYS in the corner (available if his defender helps); his
    # defender stunts one step and goes back (no lift, the corner is never emptied)
    p.lmove('O2', t_go + 0.3, [(6.85, 1.15)], 'adjust', tag='stays in the corner')
    p.mark('lift', t_go + 0.05)
    p.lmove('X2', t_go + 0.35, [(5.35, 2.05)], 'adjust', tag='stunts')
    p.lmove('X2', t_go + 1.0, [(5.75, 1.85)], 'adjust', tag='back to his man')
    # the big clears to the far side of the rim
    if variant == 'drop':   # catches and finishes at once (the shot exception covers it): V2 path kept
        p.lmove('O5', t_go + 0.25, [(1.55, 0.75), (-0.4, 0.75), (-1.75, 0.95)], 'jog', tag='far side of the rim')
    else:                   # V3 (SYS-1): far dunker spot, outside the lane (was -1.75: 3.5 s in the lane)
        p.lmove('O5', t_go + 0.25, [(1.55, 0.75), (-0.4, 0.75), (-2.85, 1.05)], 'run', tag='far side of the rim (far dunker spot)')
    p.mark('bigaway', t_go + 0.25)
    p.help('X5', t_go + 0.75, (2.75, 2.25), 'run')
    p.guard('X5', 'O1', t_go + 0.75)
    if variant == 'drop':
        p.lmove('X4', t_go + 0.6, [(-2.4, 2.9)], 'adjust', tag='stays home (corner)')
        c = p.pass_('O1', 'O5', r3(end + 0.05), style='bounce', mark='p_drop')
        p.lmove('X5', c - 0.3, [(1.05, 1.85)], 'run', tag='late recovery')
        p.layup('O5', c, finish=(-0.6, 1.4))
        p.claim(type='open', player='O5', at='p_drop_c', min=1.3, says='drop-off on the far side')
        return reg(p)
    # X4 rotates onto the big
    p.help('X4', t_go + 0.85, (-1.75, 1.9), 'run')  # V3: onto the big at the far dunker spot
    p.guard('X4', 'O5', t_go + 0.85)
    p.mark('rotate', t_go + 0.85)
    p.lmove('X3', t_go + 0.7, [(-1.9, 4.6)], 'shuffle', tag='sinks')
    if variant == 'great':
        # V7 (owner 29 Dec, possession 2): the weak-side corner catches and SHOOTS (no extra pass); the slot defender is
        # deep in help and closes out late
        p.lmove('X5', end - 0.3, [(2.3, 2.05)], 'adjust')
        p.lmove('X3', t_go + 1.1, [(-0.95, 3.95)], 'shuffle', tag='deep in help (protects the paint)')
        p.lmove('X4', t_go + 1.6, [(-2.25, 1.6)], 'adjust', tag='stays on the big')
        c = p.pass_('O1', 'O4', r3(end + 0.05), style='overhead', arc=3.0, fl=1.0, mark='p_corner')
        p.lmove('X3', c - 0.5, [front(p.pos('O4', c), 2.2)], 'closeout', tag='late closeout')
        p.guard('X3', 'O4', c - 0.5)
        p.shot('O4', r3(c + 0.45), three=True)
        p.claim(type='open', player='O4', at='shot', min=1.6, says='weak-side corner stays deep: catch and shoot')
        return reg(p)
    if variant == 'corner':
        p.lmove('X5', end - 0.3, [(2.3, 2.05)], 'adjust')
        c = p.pass_('O1', 'O4', r3(end + 0.05), style='overhead', arc=3.0, fl=1.0, mark='p_corner')  # V3 SYS-2: was 1.49 s (physical apex 4.3 m)
        p.lmove('X3', c - 0.6, [front(p.pos('O4', c), 2.3)], 'closeout', tag='late closeout')
        p.guard('X3', 'O4', c - 0.6)
        p.shot('O4', r3(c + 0.45), three=True)
        p.claim(type='open', player='O4', at='shot', min=1.6, says='weak-side corner stays deep: open three')
        return reg(p)
    if variant == 'bad':
        p.lmove('O4', t_go + 0.6, [(-5.6, 2.6), (-3.95, 3.75)], 'jog', tag='comes up toward the ball (mistake)')
    # bad / close: the pass across is gone; the ball goes back out to the lifted corner
    t = r3(end + 0.3)
    p.hold_to(t)
    c = p.pass_('O1', 'O2', t, style='overhead', mark='p_back')
    p.lmove('X2', c - 0.5, [front(p.pos('O2', c), 1.2)], 'shuffle', tag='recovers')
    p.lmove('X1', end + 0.2, [(4.6, 3.4)], 'adjust')
    return reg(p, end=c + 1.3)


# =================================================================================================== BASELINE SCENARIOS (V4)
# V4 (owner 16 Dec, items 4-6): the drive starts on the right SLOT and goes down the right side to the baseline, so the
# right side has three players: slot (driver), 45 (wing) and corner. The rule we teach (not a universal one): keep the
# BALL-SIDE corner filled. A corner may leave only if someone fills it (coordinated rotation).
SLOT_BL = {'name': 'four-out one-in (slot drive, right side)', 'ball': 'O1',
           'off': {'O1': (1.9, 8.75), 'O2': (6.7, 1.3), 'O3': (5.8, 6.45), 'O4': (-4.95, 6.9), 'O5': (2.95, 1.05)}}   # V7 (owner 29 Dec): 45 wider, more room for the drive
SLOT_PATH = [(2.55, 7.3), (3.15, 5.2), (3.25, 3.4), (2.85, 2.2)]
X1_SLOT = [(1.75, 7.0), (2.3, 5.3), (2.45, 3.8), (2.15, 2.85)]
LIFT = [(6.85, 2.7), (6.8, 4.4), (6.5, 5.8)]           # corner -> free-throw line extended (outside lane of the exchange)
DROP = [(5.35, 5.0), (5.9, 3.0), (6.7, 1.35)]           # 45 -> corner (inside lane of the exchange, no shared space)
CIRCLE = [(-2.75, 2.7), (-1.9, 4.55), (-0.2, 5.85), (0.45, 6.15)]   # weak-side big circles up the lane to the high post
# V6 (owner 28 Dec, point 4, scenario A): the corner lifts and SETS AN OFF-BALL SCREEN on the 45's defender (set and still),
# the 45 drops off it into the corner with more separation, then the screener pops to the free-throw line extended
SCR_SPOT = (5.95, 3.75)
LIFT_SCR = [(6.55, 2.6), SCR_SPOT]
POP = [(6.5, 5.8)]
DROP_SCR = [(5.85, 5.6), (6.8, 3.9), (6.95, 2.6), (6.7, 1.35)]   # outside the screener
WEAK_FILL = [(-5.9, 4.6), (-6.7, 1.35)]                           # scenario B: the left 45 fills the empty left corner


def bl2(pid, title, variant):
    """variant: along (the corner defender helps -> pass along the baseline to the corner, big on the weak side),
    a-drop (scenario A, big on the drive side clears far side; his defender steps up -> drop-off; the corner lifts, the
    45 fills the corner), a-rot (scenario A rotation: the help must choose middle or corner -> corner three),
    empty (the corner lifts and nobody fills it: one defender guards two, no outlet - the real mistake),
    b-stay (scenario B, big on the weak side circles to the high post, the corner stays home),
    b-swap (scenario B, the corner and the 45 exchange; the corner is filled when the pass comes)"""
    weak_big = variant in ('along', 'b-stay', 'b-swap')
    off = dict(SLOT_BL['off'])
    if weak_big:
        off['O5'] = (-2.95, 1.05)
    al = dict(SLOT_BL, off=off)
    p = SPlay(pid, title, al, roles={'O2': 'Ball-side corner', 'O3': 'Ball-side 45', 'O4': 'Weak-side 45', 'O5': 'Big'})
    t_go = 0.55
    p.dribble_to(t_go)
    end = p.drive('O1', t_go, SLOT_PATH, t_go + 1.75, 'run')
    p.mark('drive', t_go)
    p.lmove('X1', t_go + 0.2, X1_SLOT, 'run', tag='beaten, chases (inside hip)')
    p.lmove('X4', t_go + 0.5, [(-3.0, 5.2)], 'shuffle', tag='sinks (help line)')
    if not weak_big:
        # scenario A: the big on the drive side clears along the baseline to the far side (the drive needs his space)
        p.lmove('O5', t_go + 0.2, [(1.55, 0.75), (-0.4, 0.75), (-2.85, 1.05)], 'run', tag='clears to the far side of the rim')
        p.mark('bigaway', t_go + 0.2)
    if variant in ('a-drop', 'a-rot'):
        p.lmove('O2', 0.2, LIFT_SCR, 'run', tag='lifts and sets an off-ball screen for the 45')
        p.mark('lift', 0.2)
        ts = r3(p.m['O2'].t + 0.04)
        p.lmove('O3', r3(ts - 0.3), DROP_SCR, 'run', tag='drops off the screen into the corner')
        p.mark('fill', r3(ts - 0.3))
        p.lmove('X3', r3(ts - 0.15), [(5.3, 4.9), (5.45, 4.25)], 'run', tag='chases the 45 inside, runs into the screen')
        tc = r3(p.m['X3'].t - 0.05)
        toff = r3(tc + 0.45)
        p.m['X3'].hold(r3(tc + 0.3))
        p.m['O2'].hold(toff)
        p.screen('O2', 'X3', ts, toff, contact=tc, kind='off', label='offscreen')
        p.lmove('O2', toff, POP, 'jog', tag='pops to the free-throw line extended')
    if variant in ('empty', 'b-swap'):
        p.lmove('O2', t_go + 0.25, LIFT, 'jog', tag='lifts to the free-throw line extended')
        p.mark('lift', t_go + 0.25)
        if variant == 'empty':   # V7: the 45 is wider now; he drifts up so the lifted corner does not land on him
            p.lmove('O3', t_go + 0.45, [(5.35, 7.45)], 'jog', tag='drifts up as the corner lifts')
        if variant != 'empty':
            p.lmove('O3', t_go + 0.55, DROP, 'run', tag='drops into the corner')
            p.mark('fill', t_go + 0.55)
    if variant in ('b-stay', 'b-swap'):
        # V6 (owner 28 Dec, point 5): the big leaves the weak-side baseline, so the left 45 drops and fills the left corner
        p.lmove('O4', t_go + 0.75, WEAK_FILL, 'jog', tag='fills the empty weak-side corner')
        p.mark('wfill', t_go + 0.75)
    if variant == 'along':
        # passing along the baseline: the help comes from the BALL-SIDE corner (right), the corner is free
        p.lmove('X5', t_go + 0.7, [(-1.9, 1.6)], 'adjust', tag='holds the big')
        p.lmove('X3', t_go + 0.6, [(4.0, 5.6)], 'shuffle', tag='sinks')
        p.lmove('X2', t_go + 0.05, [(5.55, 1.85)], 'shuffle', tag='plugs the baseline side')
        p.help('X2', t_go + 1.0, (2.4, 1.2), 'run', tag='jumps to stop the baseline drive')
        p.mark('help', t_go + 1.0)
        p.teach('X2', t_go + 1.0, 9, 'the ball-side corner defender helps: the corner is open')
        c = p.pass_('O1', 'O2', r3(end + 0.05), style='chest', mark='p_corner')
        p.lmove('O1', r3(end + 0.3), [(3.55, 3.05)], 'jog', tag='steps out, away from the closeout')
        p.closeout('X2', c - 0.3, front(p.pos('O2', c), 1.75))
        p.guard('X2', 'O2', c - 0.3)
        p.shot('O2', r3(c + 0.45), three=True)
        p.claim(type='open', player='O2', at='shot', min=1.6, says='the ball-side corner defender helped: corner three')
        return reg(p)
    if variant == 'a-drop':
        p.lmove('X2', t_go + 0.5, [(3.95, 3.0)], 'adjust', tag='stays in help')
        p.lmove('X3', p.m['X3'].t, [(5.0, 3.6), (5.5, 2.4)], 'run', tag='screened, trails the 45 late')
        p.help('X5', t_go + 0.95, (2.15, 1.6), 'run', tag='steps up')
        p.guard('X5', 'O1', t_go + 0.95)
        c = p.pass_('O1', 'O5', r3(end + 0.05), style='bounce', mark='p_drop')
        p.lmove('X5', c - 0.3, [(0.9, 1.75)], 'run', tag='late recovery')
        p.layup('O5', c, finish=(-0.6, 1.4))
        p.claim(type='open', player='O5', at='p_drop_c', min=1.3, says='drop-off on the far side')
        react(p, 'X4', c - 0.3, 'O5')
        return reg(p)
    if variant in ('a-rot', 'empty'):
        p.lmove('X5', t_go + 0.3, [(0.4, 1.9), (-1.85, 1.85)], 'run', tag='stays with the big')
        if variant == 'a-rot':
            # one helper between the lifted corner (middle) and the new corner: X2 stays with the lift (protects the
            # middle), X3 trails the 45 down but helps on the drive -> the new corner is open
            # X2 (his man lifted) is the decision: protect the middle (help on the drive) or follow to the corner? He helps;
            # X3 trails the 45 down, late -> the filled corner is open
            p.lmove('X2', t_go + 0.5, [(4.05, 3.05)], 'adjust', tag='between the lift and the drive')
            p.help('X2', t_go + 1.3, (3.85, 2.05), 'run', tag='protects the middle: helps on the drive')
            p.teach('X2', t_go + 1.3, 9, 'the help chooses the middle: the filled corner is open')
            p.lmove('X3', p.m['X3'].t, [(5.05, 3.85), (5.35, 3.2)], 'run', tag='screened, trails the 45 down, late')
            p.mark('choose', t_go + 1.35)
            c = p.pass_('O1', 'O3', r3(end + 0.05), style='chest', mark='p_corner')
            p.lmove('O1', r3(end + 0.3), [(3.55, 3.05)], 'jog', tag='steps out, away from the closeout')
            p.closeout('X3', c - 0.2, front(p.pos('O3', c), 1.75))
            p.guard('X3', 'O3', c - 0.2)
            p.shot('O3', r3(c + 0.45), three=True)
            p.claim(type='open', player='O3', at='shot', min=1.6, says='the corner was filled: the help had to choose')
            react(p, 'X1', c - 0.3, 'O3')
            return reg(p)
        # empty: nobody fills the corner. X2 sags between the drive and the lifted corner: one defender guards two
        p.lmove('X2', t_go + 0.6, [(4.6, 3.6), (4.75, 3.85)], 'shuffle', tag='guards the drive AND the lift')
        p.lmove('X3', t_go + 0.7, [(4.35, 6.1)], 'adjust', tag='stays on the 45')
        p.mark('stuck', end)
        t = r3(end + 0.05)
        p.dribble('O1', r3(end + 0.4), r3(end + 1.2), [(3.4, 2.9), (4.1, 3.15)], 'jog')   # no outlet: dribbles back out
        p.hold_to(t + 1.5)
        return reg(p, end=t + 1.8)
    # scenario B: the big starts on the weak side and circles up the lane to the high post
    p.lmove('O5', t_go + 0.55, CIRCLE, 'run', tag='circle move to the high post')
    p.mark('circle', t_go + 0.55)
    p.help('X5', t_go + 0.9, (1.8, 1.55), 'run', tag='rotates to the rim')
    p.mark('help', t_go + 0.9)
    p.teach('X5', t_go + 0.9, 9, 'the weak-side big defender rotates to the rim')
    if variant == 'b-stay':
        p.lmove('O2', t_go + 0.3, [(6.85, 1.15)], 'adjust', tag='stays in the corner')
        p.lmove('X2', t_go + 0.6, [(5.3, 1.95)], 'adjust', tag='stunts, stays home')
        p.lmove('X3', t_go + 0.6, [(4.1, 5.55)], 'shuffle', tag='sinks')
        c = p.pass_('O1', 'O5', r3(end + 0.1), style='chest', mark='p_post')
        p.lmove('O1', r3(end + 0.35), [(3.55, 3.05)], 'jog', tag='steps out')
        p.lmove('X4', c - 0.2, [(-1.1, 5.0)], 'run', tag='late')
        p.teach('X4', c - 0.2, c + 4.0, 'the weak-side defender helps on the high post: the filled corner is the next pass')
        p.shot('O5', r3(c + 0.45), three=False)
        p.claim(type='open', player='O5', at='shot', min=1.4, says='the circle move: open at the high post behind the help')
        react(p, 'X3', c - 0.3, 'O5')
        return reg(p)
    # b-swap: quick exchange; X3 picks up the lift, X2 jumps to help -> the corner (now O3) is open
    p.lmove('X3', t_go + 0.5, [(4.6, 5.5)], 'shuffle', tag='switches onto the lift')
    p.guard('X3', 'O2', t_go + 1.4)
    p.lmove('X2', t_go + 0.55, [(5.55, 2.05)], 'adjust', tag='stays low')
    p.help('X2', t_go + 1.3, (2.4, 1.2), 'run', tag='jumps to stop the baseline drive')
    p.guard('X2', 'O3', t_go + 1.3)
    p.teach('X2', t_go + 1.3, 9, 'the corner defender helps after the exchange: the corner is open')
    c = p.pass_('O1', 'O3', r3(max(end + 0.05, p.m['O3'].t - 0.1)), style='chest', mark='p_corner')
    p.lmove('O1', r3(end + 0.3), [(3.55, 3.05)], 'jog', tag='steps out, away from the closeout')
    p.closeout('X2', c - 0.3, front(p.pos('O3', c), 1.75))
    p.shot('O3', r3(c + 0.45), three=True)
    p.claim(type='open', player='O3', at='shot', min=1.6, says='the exchange keeps the corner filled')
    for x in ('X1', 'X3'):
        react(p, x, c - 0.3, 'O3')
    react(p, 'X5', c - 0.3, 'O1', 0.4)
    return reg(p)


# =================================================================================================== WEAK-SIDE CUT
def wscut(pid, title):
    """five-out: drive into the right gap; the left-corner defender turns his head and steps into help ->
    baseline cut behind him, arriving as the driver looks"""
    p = SPlay(pid, title, FIVE_OUT, roles={'O2': 'Right wing', 'O3': 'Left wing', 'O4': 'Right corner', 'O5': 'Weak-side corner (cutter)'})
    t_go = 0.6
    p.dribble_to(t_go)
    end = p.drive('O1', t_go, [(1.15, 8.5), (1.75, 6.6), (1.35, 4.55)], t_go + 1.6, 'run')
    p.mark('drive', t_go)
    p.lmove('X1', t_go + 0.14, [(0.2, 7.9), (0.95, 6.85), (0.75, 5.35)], 'run', tag='beaten, chases')
    p.help('X5', t_go + 0.6, (-1.0, 3.75), 'run')
    p.mark('headturn', t_go + 0.6)
    p.lmove('X3', t_go + 0.7, [(-3.0, 6.0)], 'shuffle', tag='sinks')
    p.lmove('O5', t_go + 0.95, [(-5.6, 0.95), (-3.2, 0.75), (-1.55, 0.85)], 'cut', tag='baseline cut')
    p.mark('cut', t_go + 0.95)
    # V6 (owner 28 Dec, point 6): the moment the corner cuts, the 45 drops and fills the corner he leaves
    p.lmove('O3', t_go + 1.1, [(-5.9, 3.9), (-6.7, 1.3)], 'run', tag='fills the corner the cutter leaves')
    p.mark('wfill', t_go + 1.1)
    p.lmove('X3', t_go + 1.3, [(-3.7, 3.8)], 'shuffle', tag='sinks with him (help side)')
    c = p.pass_('O1', 'O5', r3(max(end + 0.05, p.m['O5'].t - 0.35)), style='bounce', lead=True, mark='p_cut')
    p.lmove('X5', c - 0.35, [(-0.7, 2.35)], 'run', tag='turns back, too late')
    p.layup('O5', c, finish=(-0.6, 1.4))
    p.claim(type='open', player='O5', at='p_cut_c', min=1.1, says='baseline cut behind the helper')
    return reg(p)


# =================================================================================================== PICK AND ROLL (ch 8)
H = pnr.HIGH
G = pnr.T_GO


def pr(pid, title, variant):
    """HIGH alignment (pnr.py): O1 top, O5 screener, O2 right corner, O3 left corner, O4 left wing (or inside).
    Hedge (show) coverage pushes O1 wide; the roller is open unless the low man / a helper tags him.
    variant: good (corner deep -> low man stays home -> lob to the roller), poor (corner too close -> low man tags and
    still guards him), clog (interior player in the middle of the paint), dunker (interior player at the dunker spot pins
    his defender), reloc (the wing's defender helps on the roller -> the wing relocates -> open shot)"""
    off, de = dict(H['off']), dict(H['def'])
    if variant == 'poor':
        off['O3'], de['X3'] = (-4.35, 1.05), (-3.25, 2.25)
    if variant == 'clog':
        off['O4'], de['X4'] = (-2.9, 3.4), (-2.15, 2.75)   # V3: starts on the block, steps into the middle at the roll
    if variant in ('dunker', 'short'):
        off['O4'], de['X4'] = (-2.95, 1.05), (-2.05, 1.95)
    al = dict(H, off=off, **{'def': de})
    p = pnr.setup(pid, title, al, 'hedge', variant)
    roles = {'O2': 'Right corner', 'O3': 'Left corner', 'O4': 'Left wing' if variant not in ('clog', 'dunker', 'short') else 'Interior player'}
    p.move('X5', 0.35, [(1.1, 7.95)], 'run', dur=r3(pnr.T_SET + 0.1 - 0.35), tag='coverage position')
    p.screen('O5', pnr.T_SET, G + 0.55, 'X1')
    p.mark('set', pnr.T_SET)
    p.mark('go', G)
    p.move('X5', G - 0.25, [(1.5, 9.75)], 'closeout', tag='hedge')
    p.mark('hedge', G - 0.25)
    p.act('X1', {'type': 'bump', 'from': r3(G - 0.05), 'to': r3(G + 0.6), 'face': 'O5'})
    p.dribble('O1', G, G + 1.25, [(-0.05, 9.95), (0.2, 10.35), (0.22, 10.5)], 'shuffle', mark='pushed')  # V4: retreat dribble facing the rim (was a 3.1 m/s jog curl: 340 deg spin)
    p.move('X1', G + 0.7, [(-0.6, 9.25), (-0.4, 9.85)], 'jog', tag='recover')
    t_pass = r3(G + 1.45)
    if variant == 'clog':
        # the roll lane is occupied: O5 has to stop at the free-throw line, X4 sits in the lane
        p.move('O4', G + 0.3, [(-0.75, 3.55)], 'jog', tag='steps into the roll lane (mistake)')  # V3 SYS-1 (was there all play)
        p.move('X4', G + 0.35, [(-0.55, 2.6)], 'jog', tag='goes with him')
        p.move('O5', G + 0.45, [(0.35, 7.3), (0.15, 5.35)], 'run', tag='roll, blocked')
        p.move('X4', G + 0.6, [(0.2, 3.1)], 'adjust', tag='already there')
        p.move('X3', G + 0.6, [(-3.9, 2.3)], 'adjust')
        p.move('X5', G + 1.0, [(1.0, 8.0), (0.75, 6.4)], 'run', tag='recover')
        p.mark('blocked', G + 1.2)
        p._hold_to(t_pass)  # V3: the play ends ~1 s earlier (the edit freezes on the blocked roll)
        return reg(p, end=t_pass + 1.2)
    if variant == 'short':
        # V7 (owner 29 Dec): the roller (#15) SHORT-rolls to the free-throw line and catches; the dunker's defender has to
        # step up to help; the roller dumps it off to the dunker, who finishes
        p.move('O5', G + 0.45, [(0.35, 7.3), (0.3, 5.75)], 'run', tag='short roll')
        p.move('X5', t_pass + 0.35, [(1.15, 8.1), (0.95, 6.9)], 'run', tag='late recovery (behind)')
        p.move('X3', G + 0.5, [(-4.05, 2.15)], 'adjust', tag='stays home')
        p.move('X4', G + 0.55, [(-1.95, 2.15)], 'adjust', tag='with the dunker')
        p.move('X2', G + 0.5, [(4.75, 2.55)], 'adjust')
        c = p.pass_('O1', 'O5', t_pass, style='chest', mark='p_short')
        p.move('X4', c - 0.35, [(-0.75, 3.9)], 'run', tag='steps up to stop the short roll')
        p.mark('help', r3(c - 0.35))
        p.move('O4', c - 0.1, [(-2.35, 1.4)], 'adjust', tag='sliding into the open space behind the help')
        c2 = p.pass_('O5', 'O4', r3(c + 0.6), style='bounce', mark='p_drop', min_hold=0.55)
        p.layup('O4', c2, finish=(-0.6, 1.4))
        p.claim(type='open', player='O5', at='p_short_c', min=1.3, says='the short roll is open')
        p.claim(type='open', player='O4', at='p_drop_c', min=1.0, says='the dunker is open behind the help')
        react(p, 'X1', c - 0.3, 'O5', 0.45)
        react(p, 'X4', c2 - 0.25, 'O4', 0.6, 'run')
        react(p, 'X3', c2 - 0.25, 'O4', 0.5, 'run')
        return reg(p)
    roll = [(0.35, 7.3), (0.25, 5.3), (0.1, 3.4)] if variant != 'dunker' else [(0.35, 7.3), (0.2, 5.2), (0.05, 3.35)]
    p.move('O5', G + 0.45, roll, 'run', tag='roll')
    p.move('X5', t_pass + 0.35, [(1.15, 8.1), (0.85, 6.4)], 'run', tag='late recovery')
    if variant == 'dunker':
        p.move('O4', G + 0.5, [(-2.75, 1.25)], 'adjust', tag='pins his defender')
        p.move('X4', G + 0.55, [(-1.95, 2.15)], 'adjust', tag='pinned')
    if variant == 'poor':
        # low man tags the roller and is still within reach of the corner
        p.move('X3', G + 0.5, [(-1.15, 2.95)], 'run', tag='tags the roller')
        p.mark('tag', G + 0.5)
        p.move('X4', G + 0.6, [(-3.0, 6.2)], 'shuffle')
        p._hold_to(t_pass + 1.0)
        p.mark('nopass', t_pass)
        return reg(p, end=t_pass + 1.6)
    if variant in ('good', 'dunker'):
        p.move('X3', G + 0.5, [(-4.05, 2.15)], 'adjust', tag='stays home (too far to tag)')
        p.move('X4', G + 0.6, [(-3.15, 6.25)], 'shuffle')
        c = p.pass_('O1', 'O5', t_pass, style='overhead', arc=3.0, fl=1.0, mark='p_roll')  # V3 SYS-2: was 1.16 s (3.27 m)
        p.layup('O5', c, finish=(-0.6, 1.4))
        p.claim(type='open', player='O5', at='p_roll_c', min=1.3, says='the roller is free')
        return reg(p)
    # reloc: X4 (the wing's defender) helps on the roller, O4 relocates up into the window
    p.move('X3', G + 0.5, [(-4.05, 2.15)], 'adjust', tag='stays home')
    p.move('X4', G + 0.45, [(-1.25, 4.6)], 'run', tag='helps on the roller')
    p.mark('help', G + 0.45)
    if variant == 'reloc':
        # V6 (owner 28 Dec, point 7): the wing STAYS AT THE 45 (outside passing line of the triangle, paint left free for
        # the roll): a short relocation along the arc opens the angle to the roller
        p.move('O4', G + 0.7, [(-5.55, 6.2)], 'jog', tag='relocates along the arc, stays at the 45')
    else:
        p.move('O4', G + 0.7, [(-4.6, 8.0), (-3.35, 8.85)], 'jog', tag='relocates into the window')
    c = p.pass_('O1', 'O4', r3(t_pass + 0.2), style='chest', mark='p_kick')
    if variant == 'reloc-shot':
        p.move('X4', c - 0.35, [(-2.75, 7.85)], 'closeout', tag='late closeout')
        p.shot('O4', r3(c + 0.45), three=True)
        p.claim(type='open', player='O4', at='shot', min=1.5, says='relocation after the help')
        return reg(p)
    # V4 (owner 16 Dec, item 7): TRIANGULATION. The relocation also improves the passing angle to the roller: the helper
    # closes out on the wing, the roller keeps rolling to the rim (behind him), the wing hits him, the big finishes.
    p.move('X4', c - 0.4, [(-4.6, 6.6)], 'closeout', tag='closes out on the wing (top side)')
    p.mark('closeout', c - 0.4)
    p.move('O5', c - 0.55, [(-1.2, 2.6), (-1.9, 1.8)], 'jog', tag='keeps rolling, seals on the ball-side block')
    p.move('X3', c + 0.05, [(-4.6, 1.95)], 'adjust', tag='stays with the corner')
    p.move('X5', c - 0.1, [(0.15, 5.15)], 'run', tag='too late')
    c2 = p.pass_('O4', 'O5', r3(c + 0.55), style='bounce', mark='p_tri', min_hold=0.5)
    p.layup('O5', c2, finish=(-0.55, 1.35))
    p.claim(type='open', player='O5', at='p_tri_c', min=1.3, says='triangulation: the relocated wing finds the roller')
    react(p, 'X3', c2 - 0.3, 'O5', 0.6)
    return reg(p)


def pr_game(pid, title):
    """possession 3: drop coverage, the low man tags the roller, kick to the corner, closeout, extra pass to the wing"""
    p = pnr.setup(pid, title, H, 'drop', 'tag-kick-extra')
    p.move('X5', 0.45, [(0.85, 6.5)], 'shuffle', dur=r3(pnr.T_SET + 0.1 - 0.45), tag='drop')
    p.screen('O5', pnr.T_SET, G + 0.55, 'X1')
    p.mark('set', pnr.T_SET)
    p.act('X1', {'type': 'bump', 'from': r3(G - 0.05), 'to': r3(G + 0.3), 'face': 'O5'})
    end = p.dribble('O1', G, G + 1.85, [(0.6, 9.7), (1.6, 9.05), (2.45, 7.75), (2.85, 6.85)], 'run', mark='drive')
    p.move('X1', G + 0.3, [(0.15, 9.2), (0.75, 9.55), (1.35, 9.3), (1.85, 8.55), (2.2, 7.95)], 'run', vmax=4.6, tag='over the top')
    p.move('O5', G + 0.5, [(0.1, 7.5), (-0.4, 5.5), (-0.45, 3.35)], 'run', tag='roll')
    p.move('X5', G + 0.45, [(1.35, 5.65)], 'shuffle', tag='contain')
    p.move('X3', G + 0.35, [(-1.6, 2.7)], 'run', tag='low man tags the roller')
    p.mark('tag', G + 0.35)
    p.move('X4', G + 0.4, [(-2.75, 6.0)], 'shuffle', tag='help')
    p.move('X2', G + 0.45, [(4.75, 2.6)], 'adjust')
    c = p.pass_('O1', 'O3', r3(end + 0.1), style='overhead', arc=3.0, fl=1.0, mark='p_corner')  # V3 SYS-2: was 1.54 s (4.5 m)
    p.move('O5', r3(c - 0.4), [(1.2, 2.65), (2.8, 2.35)], 'jog', tag='clears the paint')  # V3 SYS-1 (was 3.5 s in the lane)
    p.move('X3', c - 0.75, [(-5.4, 1.85)], 'closeout', tag='closes out')
    p.move('X4', c - 0.3, [(-1.6, 4.3)], 'run', tag='rotates down to the roller')
    p.move('X5', c - 0.2, [(0.6, 4.6)], 'run', tag='back to the paint')
    c2 = p.pass_('O3', 'O4', r3(c + 0.6), style='chest', mark='p_extra', min_hold=0.5)
    p.move('X4', c2 - 0.35, [(-4.0, 6.55)], 'closeout', tag='late closeout')
    p.shot('O4', r3(c2 + 0.45), three=True)
    p.claim(type='open', player='O4', at='shot', min=1.5, says='one more pass: open shot')
    return reg(p)


HIGH_L = {'name': 'high (screen on the left)', 'off': {'O1': (0.35, 9.55), 'O2': (6.55, 1.35), 'O3': (-6.55, 1.35), 'O4': (-5.05, 7.05), 'O5': (-2.35, 5.6)},
          'def': {'X1': (0.3, 8.6), 'X2': (5.15, 2.35), 'X3': (-4.75, 2.45), 'X4': (-3.75, 6.55), 'X5': (-1.75, 4.85)},
          'screen': (-0.45, 8.78), 'low': 'X3', 'help': ['X4', 'X2'], 'side': -1}
# V7 (owner 29 Dec, possession 3): the same pick and roll ~1.2 m further to the right of the screen
HIGH_L7 = {**HIGH_L, 'off': {**HIGH_L['off'], 'O1': (1.55, 9.55), 'O5': (-1.15, 5.6)}, 'def': {**HIGH_L['def'], 'X1': (1.5, 8.6), 'X5': (-0.55, 4.85)},
           'screen': (0.75, 8.78)}


def pr_triangle(pid, title):
    """V6 (owner 28 Dec, point 11) possession 3 = PICK AND ROLL TRIANGULATION. Drop coverage: the big's defender retreats in
    front of the roller and the 45's defender sinks into the passing lane, so the DIRECT pass is really closed; the third
    player gives the angle at the 45; handler -> 45 (his defender has to close out); the roller seals the big's defender on
    the middle side; the 45 finds him with the new angle; finish at the rim."""
    p = pnr.setup(pid, title, HIGH_L7, 'drop', 'triangle')
    p.move('X5', 0.45, [(0.3, 6.25)], 'shuffle', dur=r3(pnr.T_SET + 0.1 - 0.45), tag='drop')
    p.screen('O5', pnr.T_SET, G + 0.55, 'X1')
    p.mark('set', pnr.T_SET)
    p.act('X1', {'type': 'bump', 'from': r3(G - 0.05), 'to': r3(G + 0.3), 'face': 'O5'})
    end = p.dribble('O1', G, G + 1.5, [(0.2, 9.5), (-0.4, 8.6), (-0.85, 7.9)], 'run', mark='drive')
    p.move('X1', G + 0.3, [(1.2, 9.3), (0.4, 9.6), (-0.3, 9.1), (-0.65, 8.6)], 'run', vmax=4.6, tag='over the top, trails')
    p.move('O5', G + 0.45, [(0.45, 7.0), (0.2, 5.3), (0.05, 4.3)], 'run', tag='roll')
    p.mark('roll', G + 0.45)
    p.move('X5', G + 0.35, [(0.5, 5.3), (0.6, 3.75)], 'shuffle', tag='drop: retreats in front of the roller')
    p.move('X4', G + 0.55, [(-0.65, 6.3)], 'run', tag='sinks into the passing lane to the roller')
    p.mark('closed', r3(G + 1.3))
    p.move('O4', G + 0.55, [(-5.6, 6.05)], 'jog', tag='gives the angle at the 45')
    p.move('X3', G + 0.5, [(-4.7, 2.3)], 'adjust', tag='stays home on the corner')
    p.move('X2', G + 0.5, [(4.7, 2.6)], 'adjust', tag='sinks')
    c = p.pass_('O1', 'O4', r3(end + 0.05), style='chest', mark='p_45')
    p.move('X4', c - 0.45, [(-4.65, 6.6)], 'closeout', tag='closes out (top side)')
    p.move('O5', c - 0.3, [(-0.7, 3.3), (-1.35, 2.0)], 'jog', tag='keeps sealing on the ball-side block')
    p.mark('seal', r3(c - 0.3))
    p.move('X5', c - 0.2, [(0.35, 3.35)], 'adjust', tag='sealed on the middle side')
    c2 = p.pass_('O4', 'O5', r3(c + 0.55), style='bounce', mark='p_tri', min_hold=0.5)
    p.layup('O5', c2, finish=(-0.4, 1.35))
    p.claim(type='open', player='O4', at='p_45_c', min=1.2, says='the 45 gives the angle the handler did not have')
    p.claim(type='open', player='O5', at='p_tri_c', min=0.9, says='triangulation: the new angle finds the roller')
    p.move('X1', c - 0.3, [(-0.1, 8.2)], 'adjust', tag='sags to the middle after the pass')
    react(p, 'X3', c - 0.3, 'O4', 0.35)
    react(p, 'X3', c2 - 0.3, 'O5', 0.5)
    react(p, 'X5', c2 - 0.15, 'O5', 0.45, 'run')
    return reg(p)


# =================================================================================================== MISTAKES (ch 9)
def m_close(pid, title):
    al = A(FOUR_ONE, O2=(0.3, 9.0))
    p = SPlay(pid, title, al, roles={'O2': 'Too close to the ball'})
    t_go = 0.6
    p.dribble_to(t_go)
    end = p.drive('O1', t_go, [(1.55, 7.65)], t_go + 0.8, 'run')
    p.mark('drive', t_go)
    p.help('X2', t_go + 0.12, (0.95, 7.15), 'shuffle')
    p.lmove('X1', t_go + 0.14, [(2.35, 7.0)], 'shuffle', tag='stays attached')
    p.hold_to(end + 1.3)
    p.mark('stuck', end)
    return reg(p, end=end + 1.6)


def m_cutlane(pid, title):
    p = SPlay(pid, title, FOUR_ONE, roles={'O2': 'Cuts into the lane (mistake)'})
    t_go = 0.6
    p.dribble_to(t_go)
    end = p.drive('O1', t_go, [(1.45, 7.35), (1.25, 6.55)], t_go + 1.0, 'run')
    p.mark('drive', t_go)
    p.lmove('X1', t_go + 0.14, [(2.45, 6.8), (2.1, 5.95)], 'run', tag='chases')
    p.lmove('O2', t_go + 0.2, [(-1.4, 8.65), (-0.05, 7.5), (0.45, 5.4), (0.6, 3.5)], 'cut', tag='cuts into the driving lane')
    p.mark('cut', t_go + 0.2)
    p.lmove('X2', t_go + 0.6, [(-1.05, 6.75), (-0.4, 5.3), (-0.05, 4.2)], 'run', tag='follows into the lane')
    p.hold_to(end + 1.2)
    p.mark('stuck', end)
    return reg(p, end=end + 1.5)


def m_swing(pid, title):
    """passing without purpose: four perimeter passes, no penetration, every defender simply slides"""
    p = SPlay(pid, title, FIVE_OUT, roles={'O2': 'Right wing', 'O3': 'Left wing', 'O4': 'Right corner', 'O5': 'Left corner'})
    t = 0.6
    for a, b in (('O1', 'O2'), ('O2', 'O1'), ('O1', 'O3'), ('O3', 'O5')):
        c = p.pass_(a, b, t, mark='p_' + b.lower())
        p.settle(t, b, onball=b)
        t = r3(c + 1.05)
    p.hold_to(t + 0.6)
    return reg(p, end=t + 0.9)


def build():
    crowd('e2al7-crowd', 'E2AL-007 crowded offense: one defender guards two')
    align5('e2al7-al5', 'E2AL-007 five-out')
    align41('e2al7-al41', 'E2AL-007 four-out one-in')
    align32('e2al7-al32', 'E2AL-007 three-out two-in')
    dynamic('e2al7-dyn', 'E2AL-007 dynamic spacing: ball, cut, screen, help')
    for v, t in [('corner', 'help from the corner: kick to the corner, 45 filled'), ('x5', 'the big steps up: drop-off'), ('x2', 'the wing defender helps: kick-out'), ('none', 'nobody helps: finish'),
                 ('bad', 'mistake: the far wing runs to the ball'), ('short', 'kick, late closeout: shoot'),
                 ('fly', 'kick, flying closeout: attack it'), ('extra', 'kick, rotation: extra pass'),
                 ('reloc', 'weak side relocates into the blind side'), ('static', 'mistake: standing still behind the help')]:
        mid(f'e2al7-mid-{v}', f'E2AL-007 middle drive, {t}', v)
    baseline('e2al7-bl-corner', 'E2AL-007 baseline drive, rotation onto the big: weak-side corner open', 'corner')
    for v, t in [('along', 'help from the ball-side corner: pass along the baseline'), ('a-drop', 'scenario A: big clears, drop-off; corner lift + 45 fill'),
                 ('a-rot', 'scenario A rotation: the help must choose'), ('empty', 'mistake: the corner is left empty'),
                 ('b-stay', 'scenario B: circle move, the corner stays'), ('b-swap', 'scenario B: corner / 45 exchange')]:
        bl2(f'e2al7-bl-{v}', f'E2AL-007 baseline drive, {t}', v)
    baseline('e2al7-ws-close', 'E2AL-007 mistake: weak side too close together', 'close',
             al=A(WING_41, O3=(-3.35, 5.75), O4=(-4.55, 3.05)))
    wscut('e2al7-ws-cut', 'E2AL-007 weak-side baseline cut')
    for v, t in [('good', 'corner deep: roller free'), ('poor', 'mistake: corner too close'), ('clog', 'mistake: interior player in the roll lane'),
                 ('dunker', 'interior player at the dunker spot'), ('short', 'short roll, the dunker\'s defender helps: drop-off'), ('reloc', 'help from the wing: relocation')]:
        pr(f'e2al7-pr-{v}', f'E2AL-007 pick and roll spacing, {t}', v)
    m_close('e2al7-m-close', 'E2AL-007 mistake: too close to the ball handler')
    m_cutlane('e2al7-m-cutlane', 'E2AL-007 mistake: cutting into the driving lane')
    m_swing('e2al7-m-swing', 'E2AL-007 mistake: passing without purpose')
    mid('e2al7-g1', 'E2AL-007 possession 1: middle drive, kick, extra pass', 'extra', entry=True)
    baseline('e2al7-g2', 'E2AL-007 possession 2: baseline drive, weak-side corner catch and shoot', 'great', entry=True)
    pr_triangle('e2al7-g3', 'E2AL-007 possession 3: pick and roll triangulation')
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    return ALL


if __name__ == '__main__':
    b = build()
    print(len(b), 'plays:', ', '.join(f"{k} {v['duration']:.1f}s" for k, v in b.items()))
