#!/usr/bin/env python3
"""E2A LEARN 039 - ZONE OVERLOAD OFFENSE: every play of the lesson (game speed; the edit remaps time to the voice).

Coach frame (learn/lib/playkit.py): sx = metres right of the basket line as seen from half court, y = metres from the
baseline. Zone rules UNCHANGED from the shared kits: 2-3 = playkit.zone_spots (X1 top-left, X2 top-right, X3 low-left,
X4 low-right, X5 middle), 3-2 = zone32 (X1 top, X2 left wing, X3 right wing, X4 left low, X5 right low), 1-3-1 = zone131
(X1 chaser, X2 left wing, X3 middle, X4 right wing, X5 baseline). Screens = learn/lib/zscreen.py (E2AL-029).
Every deviation from the base picture (a defender who cheats, overplays, steps up or over-shifts) is written here with
explicit spots: that deviation IS the read the lesson teaches.

THE STRONG-SIDE OVERLOAD (right side): O2 wing (ball), O4 corner, O5 short corner, O3 high post, O1 weak-side wing.
  p1        2-3 (possession 1): top -> wing (X2 closes out, X5 steps up to the high post threat), wing -> corner (X4 runs
            out), corner -> short corner behind X4: layup
  corner    2-3: X4 stays home with the short corner -> the corner three is open
  hilo      2-3: X5 drops to front the short corner -> wing -> high post -> high-low to O5 (baseline side of X5): layup
  pen       2-3: X2 overplays the corner pass -> O2 drives the gap, X1 commits -> O3 (relocated to the far elbow) shoots
  rev       2-3: the whole zone over-shifts to the overload -> skip to the weak-side wing, X3 closes out from the paint
  drive     rev, O1 attacks the long closeout: drive past it, pull-up
  o32       3-2 (possession 2): top -> wing -> corner (X5 out, X4 slides across to the ball-side post, X2 late to the
            rim) -> O3 dives behind the slide: layup
  o131      1-3-1: wing -> corner (X5 takes the corner, X3 caught between high post and post) -> short corner: layup
  trap      1-3-1 (possession 3): top -> wing, X1 + X4 trap; short pass out to O3 (high post area the chaser left);
            skip to the weak corner; X5 long baseline run, X2 closes out late: open three
  dyn       2-3: dynamic overload: wing pass, baseline cut (O4 weak corner -> strong corner), high-post flash (O3),
            relocation (O1 into the gap), O5 screens X4's path to the corner (who took the cutter): open corner three
Mistakes: lane (same passing lane), tight (wing and corner too close), cong (three in one corner), dead (dead weak side),
nothreat (a non-threat in the overload), force (forced post entry, intercepted), static (nobody moves after the zone
adjusts), norev (reversal open, ball forced into the corner).

  python3 learn/episodes/E2AL-039/plays.py        -> template/tactical/plays/e2al39-*.json  (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import Play, SPOTS, r3, zone_spots as Z23  # noqa: E402
from zone32 import Play32, zone32_spots as Z32  # noqa: E402
from zone131 import Play131, zone131_spots as Z131  # noqa: E402
from zscreen import zscreen_class, on_path, around, smooth  # noqa: E402

ALL = {}
C = 'e2a-learn-offense'


def lenient(Base):
    class L(zscreen_class(Base)):
        """episode-local: a move asked to start before the player's previous move ended starts right after it"""
        def move(self, pid, t0, pts, kind='run', dur=None, vmax=None, tag=None):
            pts = [SPOTS[q] if isinstance(q, str) else q for q in pts]
            if len(pts) >= 2 and len(pts) < 6:
                pts = smooth([self.m[pid].pos] + list(pts), it=3, step=0.35)[1:]
            return Base.move(self, pid, max(t0, self.m[pid].t + 0.01), pts, kind, dur, vmax, tag)

        def steal(self, a, x, t0, style='bounce', fl=None, mark='steal'):
            c = self.pass_(a, x, t0, style=style, fl=fl, mark=mark)
            self.ball[-1]['intercept'] = True
            self.act(x, {'type': 'catchReady', 'face': a, 'from': r3(t0 + 0.1), 'to': r3(c + 0.04)})
            self.marks['steal_c'] = c
            return c
    return L


P23, P32, P131 = lenient(Play), lenient(Play32), lenient(Play131)


def reg(p, **meta):
    p.secure_catch = 0.3
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def shooter(p, pid, c, rel):
    p.act(pid, {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(rel)})


def sub(d, keys):
    return {k: v for k, v in d.items() if k in keys}


# the overload, ball on the right wing
HP = (1.45, 6.05)                     # O3 high post: ball-side, just above the free-throw line (V2, SYS-1: was (1.2, 4.9), inside the lane)
OVL = {'O1': 'L_WING', 'O2': 'R_WING', 'O3': HP, 'O4': 'R_CORNER', 'O5': 'R_SHORT'}
W23 = Z23('R_WING')
W23_UP = {**W23, 'X5': (1.45, 3.75)}                  # X5 respects the high-post threat
W23_SHIFT = {'X1': (1.0, 6.85), 'X2': (4.15, 6.1), 'X3': (0.25, 2.2), 'X4': (4.55, 2.4), 'X5': (2.05, 3.0)}   # over-shift


# ================================================================================================ 2-3 POSSESSION 1
def p1():
    p = P23('e2al39-p1', 'E2AL-039 strong-side overload vs 2-3: corner pulls the low man, short corner layup', concept=C)
    p.start({**OVL, 'O1': 'TOP'}, Z23('TOP'))
    c = p.pass_('O1', 'O2', 0.9, mark='p_wing')
    p.zone(0.9, W23_UP, catch=c, onball='X2')
    p.move('O1', 0.95, [(-2.6, 8.55), (-5.05, 7.0)], 'jog', tag='relocates to the weak side')
    p.mark('set', r3(c + 0.9))
    t2 = r3(c + 1.9)
    c2 = p.pass_('O2', 'O4', t2, mark='p_corner')
    zc = sub(Z23('R_CORNER'), {'X1', 'X2', 'X3', 'X4'})
    zc['X1'] = (0.15, 5.95)
    p.zone(t2, zc, catch=c2, onball='X4')
    p.move('O5', r3(t2 + 0.2), [(3.85, 0.85)], 'adjust', tag='short corner, ready')
    t3 = r3(c2 + 1.0)
    p.move('X5', r3(t3 + 0.12), [(1.85, 2.55)], 'shuffle', tag='late from the high post')
    c3 = p.pass_('O4', 'O5', t3, style='bounce', fl=0.45, mark='p_short')
    p.layup('O5', c3, finish=(0.7, 1.3))
    p.claim(type='open', player='O5', at='p_short_c', min=1.5, says='The short corner is behind him')
    return reg(p)


# ================================================================================================ 2-3 READS
def corner():
    p = P23('e2al39-corner', 'E2AL-039 2-3: the low defender stays home with the short corner -> corner three', concept=C)
    p.start(OVL, {**W23_UP, 'X4': (4.35, 1.95)}, ball='O2')
    tp = 1.0
    c = p.pass_('O2', 'O4', tp, mark='p_corner')
    p.move('X4', r3(tp + 0.15), [(4.6, 1.6)], 'adjust', tag='stays home')
    p.move('X2', r3(tp + 0.12), [(3.3, 4.9)], 'shuffle', tag='drops')
    p.move('X1', r3(tp + 0.15), [(0.3, 5.9)], 'adjust')
    shooter(p, 'O4', c, r3(c + 0.42))
    p.claim(type='open', player='O4', at='shot', min=2.0, says='the corner shot is open')
    p.shot('O4', r3(c + 0.42))
    return reg(p)


def hilo():
    p = P23('e2al39-hilo', 'E2AL-039 2-3: the middle drops to the short corner -> high-low', concept=C)
    p.start(OVL, W23_UP, ball='O2')
    p.move('X5', 0.35, [(3.05, 1.6)], 'shuffle', tag='drops to the short corner')
    p.move('X4', 0.45, [(4.95, 2.35)], 'adjust', tag='shades the corner')
    tp = 1.4
    c = p.pass_('O2', 'O3', tp, mark='p_high')
    p.move('X1', r3(tp + 0.12), [(0.75, 5.85)], 'adjust', tag='digs')
    p.move('X2', r3(tp + 0.15), [(3.4, 6.05)], 'adjust')
    shooter(p, 'O3', c, r3(c + 0.6))
    p.move('O5', r3(tp + 0.1), [(3.5, 0.75), (2.35, 0.85), (1.55, 1.45)], 'cut', tag='slips behind the middle')
    t2 = r3(c + 1.0)
    p.move('X3', r3(t2 + 0.15), [(-0.35, 2.0)], 'shuffle', tag='late help')
    c2 = p.pass_('O3', 'O5', t2, style='bounce', mark='p_low')
    p.layup('O5', c2, finish=(0.6, 1.3))
    p.claim(type='open', player='O5', at='p_low_c', min=1.5, says='the high-low pass')
    return reg(p)


def pen():
    p = P23('e2al39-pen', 'E2AL-039 2-3: the top defender overplays the corner pass -> drive the gap', concept=C)
    p.start(OVL, {**W23_UP, 'X2': (4.95, 5.95)}, ball='O2')
    end = p.dribble('O2', 0.6, 1.7, [(4.1, 6.6), (2.95, 5.75)], kind='jog', mark='drive')
    p.move('X1', 0.85, [(2.25, 6.55)], 'shuffle', tag='commits to the ball')
    p.move('X5', 1.0, [(1.95, 3.9)], 'shuffle', tag='steps up')
    p.move('X2', 1.3, [(3.85, 6.8)], 'run', tag='beaten')
    p.move('O3', 0.15, [(1.25, 6.95), (0.6, 7.5), (-0.35, 7.2), (-1.0, 6.2)], 'jog', tag='relocates to the far elbow')
    c = p.pass_('O2', 'O3', r3(end + 0.1), mark='p_kick')
    shooter(p, 'O3', c, r3(c + 0.42))
    p.move('X1', r3(c + 0.05), [(0.1, 6.0)], 'closeout', tag='late')
    p.claim(type='open', player='O3', at='shot', min=1.9, says='make the next defender commit')
    p.shot('O3', r3(c + 0.42))
    return reg(p)


def rev(variant='shot'):
    pid = {'shot': 'e2al39-rev', 'drive': 'e2al39-drive'}[variant]
    p = P23(pid, f'E2AL-039 2-3 over-shifts to the overload -> skip to the weak side [{variant}]', concept=C)
    p.start(OVL, W23_UP, ball='O2')
    p.zone(0.3, W23_SHIFT, react={x: 0.0 for x in W23_SHIFT})
    p.mark('shifted', 1.6)
    tp = 2.0
    c = p.pass_('O2', 'O1', tp, style='overhead', arc=3.6, mark='p_skip')
    zl = {'X3': (-3.55, 5.2), 'X1': (-1.3, 6.45), 'X2': (0.6, 7.1), 'X4': (1.1, 2.3), 'X5': (-1.55, 2.4)}
    p.zone(tp, zl, catch=c, onball='X3', react={'X1': 0.15, 'X2': 0.2, 'X3': 0.2, 'X4': 0.2, 'X5': 0.15})
    if variant == 'shot':
        shooter(p, 'O1', c, r3(c + 0.42))
        p.claim(type='open', player='O1', at='p_skip_c', min=2.2, says='a long way to go')
        p.shot('O1', r3(c + 0.42))
        return reg(p)
    # attack the long closeout: rip and drive past it, pull-up
    end = p.dribble('O1', r3(c + 0.7), r3(c + 1.6), [(-5.3, 5.5), (-4.75, 3.9)], kind='run', mark='drive')
    p.move('X5', r3(c + 1.0), [(-2.65, 2.95)], 'shuffle', tag='steps up late')
    p.move('X3', r3(max(c + 1.2, p.m['X3'].t + 0.02)), [(-3.85, 5.75)], 'run', tag='beaten, chases')
    p.claim(type='open', player='O1', at='shot', min=1.3, says='drive past it')
    shooter(p, 'O1', r3(end + 0.05), r3(end + 0.55))
    p.shot('O1', r3(end + 0.55))
    return reg(p)


# ================================================================================================ 3-2 POSSESSION 2
def o32():
    p = P32('e2al39-o32', 'E2AL-039 baseline overload vs 3-2: corner + short corner pull the bottom line, high post dives', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': (0.0, 6.05), 'O4': 'R_CORNER', 'O5': 'R_SHORT'}, Z32('TOP'))
    c = p.pass_('O1', 'O2', 0.9, mark='p_wing')
    p.zone(0.9, 'R_WING', catch=c, onball='X3')
    p.move('O1', 0.95, [(-2.6, 8.55), (-5.05, 7.0)], 'jog', tag='relocates to the weak side')
    p.mark('set', r3(c + 0.9))
    t2 = r3(c + 1.7)
    c2 = p.pass_('O2', 'O4', t2, mark='p_corner')
    zc = Z32('R_CORNER')
    zc['X2'] = (-1.15, 4.0)           # the weak wing is still on his way down to the rim
    p.zone(t2, zc, catch=c2, onball='X5')
    p.move('O3', r3(t2 + 0.95), [(0.9, 3.3)], 'cut', tag='dives behind the slide')   # V2: waits outside the lane first
    t3 = r3(c2 + 1.0)
    c3 = p.pass_('O4', 'O3', t3, style='overhead', arc=2.9, fl=0.95, mark='p_dive')
    p.move('X2', r3(t3 + 0.55), [(-0.75, 2.45)], 'run', tag='late to the rim')
    p.layup('O3', c3, finish=(0.3, 1.35))
    p.claim(type='open', player='O3', at='p_dive_c', min=1.4, says='dives behind the slide')
    return reg(p)


# ================================================================================================ 1-3-1
def o131():
    p = P131('e2al39-o131', 'E2AL-039 1-3-1: corner takes the baseline defender, short corner behind him', concept=C)
    p.start({'O1': 'L_WING', 'O2': 'R_WING', 'O3': (0.0, 6.05), 'O4': 'R_CORNER', 'O5': 'R_SHORT'}, Z131('R_WING'), ball='O2')
    tp = 1.0
    c = p.pass_('O2', 'O4', tp, mark='p_corner')
    zc = Z131('R_CORNER')
    zc['X3'] = (1.45, 3.6)              # caught between the high post and the ball-side post
    zc['X5'] = (5.85, 2.05)             # closes out from the block, high hands
    p.zone(tp, zc, catch=c, onball='X5')
    p.move('O5', r3(tp + 0.2), [(3.85, 0.85)], 'adjust', tag='short corner, ready')
    t2 = r3(c + 1.0)
    c2 = p.pass_('O4', 'O5', t2, style='bounce', fl=0.45, mark='p_short')
    p.move('X3', r3(t2 + 0.15), [(1.75, 2.45)], 'shuffle', tag='late')
    p.layup('O5', c2, finish=(0.7, 1.3))
    p.claim(type='open', player='O5', at='p_short_c', min=1.5, says='the short corner is behind him')
    return reg(p)


def trap():
    p = P131('e2al39-trap', 'E2AL-039 1-3-1 traps the overload: short pass out, skip to the weak corner', concept=C)
    p.start({'O1': 'L_CORNER', 'O2': 'R_WING', 'O3': 'TOP', 'O4': 'R_CORNER', 'O5': 'R_SHORT'}, Z131('TOP'), ball='O3')
    c = p.pass_('O3', 'O2', 0.9, mark='p_wing')
    zt = Z131('R_WING_TRAP')
    p.zone(0.9, sub(zt, {'X2', 'X3', 'X5'}), catch=c, only={'X2', 'X3', 'X5'})
    p.trap(0.98, 'X1', 'O2', (-0.636, 0.772), 1.1)
    p.trap(1.0, 'X4', 'O2', (-0.543, -0.84), 1.0)
    p.mark('trap', r3(c + 0.6))
    p.move('O3', 1.0, [(0.1, 6.45)], 'jog', tag='to the high post the chaser left')
    t2 = r3(c + 1.35)
    c2 = p.pass_('O2', 'O3', t2, mark='p_out')
    shooter(p, 'O3', c2, r3(c2 + 0.5))
    p.move('X3', r3(c2 + 0.02), [(1.15, 5.75)], 'shuffle', tag='steps up')
    p.move('X1', r3(t2 + 0.2), [(1.85, 7.45)], 'run', tag='recovers')
    p.move('X4', r3(t2 + 0.25), [(4.2, 6.2)], 'shuffle')
    p.move('X5', r3(t2 + 0.3), [(2.6, 2.1)], 'shuffle')
    t3 = r3(c2 + 1.0)
    c3 = p.pass_('O3', 'O1', t3, style='overhead', arc=3.5, mark='p_skip')
    p.move('X5', r3(t3 + 0.15), [(0.6, 1.0), (-2.0, 1.1), (-3.2, 1.35)], 'run', tag='long baseline run')
    p.move('X2', r3(t3 + 0.62), [(-3.6, 2.3), (-5.5, 1.9)], 'closeout', tag='closes out short, late')
    p.move('X3', r3(t3 + 0.2), [(-0.3, 3.1)], 'run', tag='to the rim')
    shooter(p, 'O1', c3, r3(c3 + 0.42))
    p.claim(type='open', player='O1', at='shot', min=2.0, says='Open three')
    p.shot('O1', r3(c3 + 0.42))
    return reg(p)


# ================================================================================================ DYNAMIC OVERLOAD (2-3)
def dyn():
    p = P23('e2al39-dyn', 'E2AL-039 dynamic overload vs 2-3: baseline cut, flash, relocation, screen the low man', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'L_CORNER', 'O5': (2.85, 1.15)}, Z23('TOP'))
    c = p.pass_('O1', 'O2', 0.9, mark='p_wing')
    p.zone(0.9, 'R_WING', catch=c, onball='X2')
    # baseline cut: weak corner -> ball-side corner, under the zone
    p.move('O4', 1.15, [(-4.6, 0.75), (-1.6, 0.6), (1.4, 0.55), (4.7, 0.75), (6.85, 1.25)], 'run', tag='baseline cut')
    p.mark('cut', 1.15)
    # high-post flash from the weak wing; X1 sinks to it
    p.move('O3', 1.5, [(-2.6, 6.3), (-0.65, 6.05)], 'cut', tag='high-post flash')
    p.mark('flash', 1.5)
    p.move('X1', 1.75, [(-0.45, 5.15)], 'shuffle', tag='helps on the flash')
    p.move('X5', 1.8, [(1.2, 2.8)], 'adjust')
    # relocation: O1 slides into the gap X1 left
    p.move('O1', 1.9, [(-2.7, 8.35)], 'jog', tag='relocates into the gap')
    p.mark('reloc', 1.9)
    # X4 takes the cutter (matchup) as he arrives on his side
    p.move('X4', 2.9, [(4.85, 2.4)], 'shuffle', tag='takes the cutter')
    x4 = (4.85, 2.4)
    zc = Z23('R_CORNER')
    at = on_path(x4, zc['X4'], 0.8)
    p.move('O5', 1.5, [(4.3, 1.05)], 'jog', tag='short corner')
    ev = p.set_screen('O5', 'X4', at, 3.0, None, 5.6, purpose='screen the low defender as the zone shifts')
    tp = r3(max(p.m['O4'].t + 0.15, ev['t_set'] + 0.3))
    c2 = p.pass_('O2', 'O4', tp, mark='p_corner')
    p.zone(tp, sub(zc, {'X2', 'X3'}), catch=c2, only={'X2', 'X3'})
    p.meet(ev, r3(tp + 0.12), on_path(x4, zc['X4'], 0.22))
    p.x5_rotate_at = tp
    p.move('X5', r3(tp + 0.45), [(3.3, 1.0), (5.3, 0.9), (5.95, 1.05)], 'closeout', tag='from the paint, under the screen, too far')
    p.screened('X4', r3(p.marks['screen_hit'] + 0.36), around(p.m['X4'].pos, at, (6.2, 2.75), -1), 'run', vmax=3.0)
    shooter(p, 'O4', c2, r3(c2 + 0.42))
    p.claim(type='open', player='O4', at='shot', min=1.9, says='open corner three')
    p.shot('O4', r3(c2 + 0.42))
    return reg(p)


# ================================================================================================ MISTAKES (2-3)
def lane():
    p = P23('e2al39-lane', 'E2AL-039 MISTAKE: two attackers in the same passing lane', concept=C)
    p.start({'O1': 'L_WING', 'O2': 'R_WING', 'O3': (3.75, 4.6), 'O4': 'R_CORNER', 'O5': (2.85, 2.45)},
            {**W23, 'X5': (2.85, 3.75), 'X4': (4.75, 2.05)}, ball='O2')
    p.move('X5', 0.5, [(3.05, 3.6)], 'adjust', tag='sits in the lane')
    p.mark('stuck', 1.6)
    return reg(p, end=3.4)


def tight():
    p = P23('e2al39-tight', 'E2AL-039 MISTAKE: wing and corner too close, one closeout covers both', concept=C)
    p.start({'O1': 'TOP', 'O2': (6.25, 4.35), 'O3': HP, 'O4': 'R_CORNER', 'O5': (-2.85, 1.35)}, Z23('TOP'))
    c = p.pass_('O1', 'O2', 0.9, mark='p_wing')
    zw = dict(Z23('R_WING'))
    zw['X4'] = (5.45, 3.55)            # one closeout from the low man: between the wing and the corner
    zw['X2'] = (3.6, 6.2)
    p.zone(0.9, zw, catch=c, onball='X4')
    p.move('O1', 0.95, [(-2.6, 8.55), (-5.05, 7.0)], 'jog')
    t2 = r3(c + 1.3)
    c2 = p.pass_('O2', 'O4', t2, fl=0.5, mark='p_corner')
    p.move('X4', r3(t2 + 0.1), [(6.15, 1.95)], 'shuffle', tag='short slide')
    p.mark('stuck', r3(c2 + 0.4))
    return reg(p, end=c2 + 1.6)


def cong():
    p = P23('e2al39-cong', 'E2AL-039 MISTAKE: three players in one corner (congestion)', concept=C)
    p.start({'O1': 'L_WING', 'O2': 'R_WING', 'O3': (5.55, 2.8), 'O4': 'R_CORNER', 'O5': (5.0, 0.8)},
            {**W23, 'X4': (5.55, 2.0), 'X5': (2.0, 2.0)}, ball='O2')
    tp = 1.2
    c = p.pass_('O2', 'O4', tp, mark='p_corner')
    p.move('X4', r3(tp + 0.1), [(6.05, 1.75)], 'adjust', tag='one defender, three attackers')
    p.move('X2', r3(tp + 0.12), [(4.0, 5.4)], 'adjust')
    p.mark('stuck', r3(c + 0.5))
    return reg(p, end=c + 1.8)


def dead():
    p = P23('e2al39-dead', 'E2AL-039 MISTAKE: a dead weak side', concept=C)
    p.start({**OVL, 'O1': (-3.4, 9.7)}, W23_UP, ball='O2')
    p.zone(0.3, W23_SHIFT, react={x: 0.0 for x in W23_SHIFT})
    p.mark('stuck', 2.0)
    return reg(p, end=3.6)


def static():
    p = P23('e2al39-static', 'E2AL-039 MISTAKE: nobody moves after the zone adjusts', concept=C)
    p.start(OVL, W23, ball='O2')
    adj = {'X1': (0.85, 6.8), 'X2': (4.2, 6.15), 'X3': (-1.6, 2.7), 'X4': (4.95, 1.9), 'X5': (2.95, 1.75)}
    p.zone(0.4, adj, react={x: 0.0 for x in adj})
    p.mark('adjusted', 1.6)
    p.mark('stuck', 2.6)
    return reg(p, end=4.0)


def nothreat():
    p = P23('e2al39-nothreat', 'E2AL-039 MISTAKE: a player in the overload who is no threat', concept=C)
    p.start({**OVL, 'O3': (2.3, 8.95)}, W23_UP, ball='O2')
    # nobody guards O3 out there: X1 sinks into the lane, X5 doubles the short corner
    p.move('X1', 0.4, [(1.0, 5.0)], 'shuffle', tag='leaves him')
    p.move('X5', 0.5, [(2.95, 1.75)], 'shuffle', tag='onto the short corner')
    p.mark('stuck', 2.0)
    return reg(p, end=3.4)


def force():
    p = P23('e2al39-force', 'E2AL-039 MISTAKE: forcing the pass inside, intercepted', concept=C)
    p.start(OVL, {**W23, 'X5': (2.95, 1.8), 'X4': (4.8, 2.2), 'X2': (3.85, 6.35)}, ball='O2')
    tp = 1.2
    p.move('X5', r3(tp + 0.05), [(3.6, 1.55)], 'shuffle', tag='steps into the lane')
    p.steal('O2', 'X5', tp, style='bounce', fl=0.62)
    p.mark('stuck', r3(p.marks['steal_c'] + 0.2))
    return reg(p, end=p.marks['steal_c'] + 1.4)


def norev():
    p = P23('e2al39-norev', 'E2AL-039 MISTAKE: the reversal is open, the ball is forced into the corner', concept=C)
    p.start(OVL, W23_UP, ball='O2')
    p.zone(0.3, W23_SHIFT, react={x: 0.0 for x in W23_SHIFT})
    tp = 2.0
    c = p.pass_('O2', 'O4', tp, mark='p_corner')
    p.move('X4', r3(tp + 0.1), [(6.05, 1.75)], 'closeout', tag='closes out in time')
    p.move('X5', r3(tp + 0.15), [(2.9, 1.6)], 'shuffle', tag='onto the short corner')
    p.mark('stuck', r3(c + 0.6))
    return reg(p, end=c + 1.8)


if __name__ == '__main__':
    p1(); corner(); hilo(); pen(); rev('shot'); rev('drive')
    o32(); o131(); trap(); dyn()
    lane(); tight(); cong(); dead(); static(); nothreat(); force(); norev()
    json.dump(sorted(ALL), open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print(len(ALL), 'plays')
