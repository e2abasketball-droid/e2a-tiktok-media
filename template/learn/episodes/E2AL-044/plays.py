#!/usr/bin/env python3
"""E2A LEARN 044 - DEFENDING THE SPAIN PICK AND ROLL: every play of the lesson (game speed; the edit remaps time to the voice).

Kit: learn/lib/spaindef.py (Spain offence of E2AL-003 + the defensive coverages) on mankit / playkit.
Coach frame: sx = metres right of the basket line seen from half court, y = metres from the baseline, rim (0, 1.575).
O1 ball handler, O5 ball screener / roller, O2 back screener (weak-side block -> pop to the left slot), O3 ball-side
corner, O4 weak-side corner. X1 ball defender, X5 big's defender, X2 back screener's defender, X3 corner, X4 LOW MAN.

  python3 learn/episodes/E2AL-044/plays.py   -> template/tactical/plays/e2al44-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from spaindef import (T_, new, reg, call, ballscreen, drop_x5, backscreen, roll_start, pop, x2_home, corners,  # noqa: E402
                      hedge_offence, START_DEF)
from mankit import r3  # noqa: E402

ALL = {}
R = lambda p, **kw: reg(p, ALL, **kw)


# ============================================================================================ 1 the problem (no talk)
def problem(pid='e2al44-problem'):
    """E2AL-003 read 1 seen by the defence: nobody calls the back screen, X5 is hit blind, X2 stays home, roller layup"""
    p = new(pid, 'E2AL-044: the problem - the back screen surprises X5, nobody takes the roll, lob to the roller')
    ballscreen(p); drop_x5(p); backscreen(p); roll_start(p)
    T_(p, 'O1', 0, [(1.95, (2.85, 7.3)), (2.25, (3.15, 6.55)), (2.48, (3.27, 6.0)), (2.62, (3.3, 5.84)), (2.9, (3.3, 5.82))])
    T_(p, 'X1', 0, [(1.95, (2.05, 8.45)), (2.3, (2.85, 7.4)), (2.7, (3.0, 6.75)), (3.0, (3.02, 6.62))])
    T_(p, 'O5', 0, [(2.37, (-0.34, 5.95)), (2.64, (-0.38, 5.27)), (2.92, (-0.42, 4.6)), (3.19, (-0.46, 3.92)), (3.46, (-0.5, 3.25))])
    T_(p, 'X5', 0, [(2.2, (1.5, 6.0)), (2.6, (1.6, 5.85)), (2.9, (1.6, 5.45)), (3.35, (1.5, 4.7)), (3.65, (1.2, 4.0)), (4.0, (0.8, 3.3)), (4.35, (0.55, 3.0))])
    pop(p); x2_home(p); corners(p)
    p.dribble_to(2.55)
    c = p.pass_('O1', 'O5', 2.55, style='overhead', lead=True, fl=0.72, arc=3.0, mark='p_roll')
    p.layup('O5', c, finish=(-0.6, 1.4))
    p.claim(type='open', player='O5', at='p_roll_c', min=1.3, says='nobody takes the roll')
    return R(p)


# ============================================================================================ 2-3 coordinated drop
def drop(pid='e2al44-drop', mirror=False):
    """Drop rules: X5 drops early BELOW the back screen (it hits nothing) and keeps the roller in front; X1 over the top,
    pressure from behind; X2 attached to O2 for the closeout. The offence takes the pull-up (contested, missed, X5 rebound)."""
    p = new(pid, 'E2AL-044 ch3: coordinated drop - roll and pop covered, contested pull-up', start_def=dict(START_DEF, X5=(1.4, 5.45)))
    ballscreen(p)
    call(p, 'X2', 0.3, text='back screen'); call(p, 'X1', 0.6, text='screen'); call(p, 'X5', 0.75, text='drop')
    backscreen(p, hit=False, x2=False)
    T_(p, 'X5', 0, [(0.55, (1.45, 5.0)), (1.1, (1.5, 4.5)), (1.6, (1.45, 4.35)), (2.0, (1.2, 4.25)), (2.4, (0.5, 4.05)), (2.8, (-0.1, 3.8)),
                    (3.2, (-0.32, 3.58)), (3.6, (-0.38, 3.45))])
    T_(p, 'X2', 0, [(0.3, (-1.95, 3.5)), (0.75, (-1.55, 3.7)), (1.15, (-0.75, 4.15)), (1.55, (0.1, 4.6)), (2.05, (0.42, 4.8)), (2.4, (0.42, 5.15)),
                    (2.7, (0.38, 5.85)), (3.0, (-0.1, 6.65)), (3.35, (-0.7, 7.35)), (3.7, (-1.02, 7.7))])
    p.act('X2', {'type': 'closeout', 'face': 'O2', 'from': 3.25, 'to': 3.95})
    roll_start(p)
    T_(p, 'O5', 0, [(2.4, (-0.4, 5.8)), (2.75, (-0.5, 4.95)), (3.1, (-0.55, 4.5)), (3.4, (-0.55, 4.42))])
    pop(p)
    T_(p, 'O1', 0, [(1.95, (2.85, 7.3)), (2.3, (3.1, 6.6)), (2.75, (2.75, 5.75)), (3.1, (2.2, 4.85)), (3.3, (2.15, 4.75))])
    T_(p, 'X1', 0, [(1.95, (1.95, 8.5)), (2.3, (2.45, 7.65)), (2.75, (2.62, 6.65)), (3.1, (2.55, 5.65)), (3.4, (2.4, 5.4))])
    p.act('X1', {'type': 'contest', 'face': 'O1', 'from': 3.35, 'to': 3.9})
    T_(p, 'X3', 0, [(2.5, (4.75, 2.75)), (3.3, (5.1, 2.45))])                 # one step to help, back to the corner
    T_(p, 'X4', 0, [(1.8, (-4.0, 2.75)), (2.6, (-3.3, 2.9)), (3.6, (-3.4, 2.85))])  # low man: sees ball and rim
    p.dribble_to(3.05)
    p.mark('pullup', 3.38)
    p.shot('O1', 3.38, three=False)
    p.ball[-1]['contested'] = True   # X1 contests from behind: the shot the drop accepts
    p.claim(type='open', player='O1', at='pullup', min=0.5, says='the pull-up is the shot the drop gives up')
    return R(p, mirror=mirror)


# ============================================================================================ 4 switch the back screen
def swback_base(p):
    ballscreen(p); drop_x5(p); backscreen(p); roll_start(p)
    call(p, 'X2', 1.15, text='switch'); call(p, 'X5', 1.45)
    p.guard('X2', 'O5', 1.85); p.guard('X5', 'O2', 1.85)
    pop(p); corners(p)
    T_(p, 'O1', 0, [(1.95, (2.85, 7.3)), (2.3, (3.15, 6.8)), (2.7, (3.25, 6.55))])
    T_(p, 'X1', 0, [(1.95, (2.0, 8.45)), (2.3, (2.45, 7.45)), (2.6, (2.45, 6.8)), (3.0, (2.6, 6.0))])
    p.mark('switch', 1.85)


def swback(pid='e2al44-swback'):
    p = new(pid, 'E2AL-044 ch4: switch the back screen - X2 takes the roller, X5 out to the pop with high hands')
    swback_base(p)
    T_(p, 'X2', 0, [(2.05, (0.15, 4.55)), (2.35, (-0.2, 4.3)), (2.7, (-0.5, 3.95)), (3.05, (-0.6, 3.55)), (3.4, (-0.6, 3.42))])
    T_(p, 'O5', 0, [(2.4, (-0.38, 5.6)), (2.75, (-0.5, 4.75)), (3.1, (-0.55, 4.35)), (3.4, (-0.55, 4.3))])
    # V2 (C-044-1): covered roll -> clears to the left short corner before 3 s, X2 goes with him
    T_(p, 'O5', 0, [(3.7, (-0.7, 3.95)), (4.2, (-1.8, 3.35)), (4.7, (-2.8, 2.7))])
    T_(p, 'X2', 0, [(3.8, (-1.0, 3.0)), (4.3, (-1.6, 2.4)), (4.8, (-2.05, 2.1))])
    T_(p, 'X5', 0, [(2.15, (1.45, 6.35)), (2.5, (1.15, 7.0)), (2.85, (0.55, 7.75)), (3.2, (-0.35, 8.1)), (3.6, (-0.95, 7.75))])
    p.act('X5', {'type': 'closeout', 'face': 'O2', 'from': 3.3, 'to': 4.4})
    p.dribble_to(4.6)
    return R(p, end=5.0)


def swback_mm(pid='e2al44-swback-mm', mirror=False):
    """the price of the back-screen switch: O5 seals the smaller X2, the low man helps late, lob, layup"""
    p = new(pid, 'E2AL-044 ch4/game 4: back-screen switch, the roller seals the small defender, help late, layup')
    swback_base(p)
    T_(p, 'X2', 0, [(2.1, (0.0, 4.55)), (2.45, (-0.5, 4.4)), (2.8, (-0.65, 4.1)), (3.1, (-0.55, 3.8)), (3.5, (-0.4, 3.65))])
    T_(p, 'O5', 0, [(2.4, (-0.3, 5.65)), (2.75, (0.0, 4.6)), (3.05, (0.15, 3.6)), (3.35, (0.25, 3.0)), (3.6, (0.25, 2.9))])
    p.act('O5', {'type': 'seal', 'face': 'O1', 'from': 3.3, 'to': 4.2})
    T_(p, 'X5', 0, [(2.15, (1.45, 6.35)), (2.5, (1.15, 7.0)), (2.85, (0.55, 7.75)), (3.2, (-0.35, 8.1)), (3.6, (-0.95, 7.75))])
    T_(p, 'X4', 0, [(3.4, (-4.25, 2.72)), (3.9, (-3.2, 2.65)), (4.4, (-2.0, 2.3)), (4.8, (-1.55, 2.1))])
    p.mark('seal', 3.3)
    p.mark('help_late', 3.9)
    p.dribble_to(3.45)
    c = p.pass_('O1', 'O5', 3.45, style='overhead', fl=0.7, arc=3.3, mark='p_seal')
    p.layup('O5', c, finish=(0.4, 1.4))
    p.claim(type='open', player='O5', at='p_seal_c', min=0.6, says='sealed under the basket, help late')
    return R(p, mirror=mirror)


# ============================================================================================ 5 switch everything
def swall(pid='e2al44-swall', mirror=False):
    p = new(pid, 'E2AL-044 ch5: switch the entire action - ball screen switched, back screen switched, no advantage')
    T_(p, 'O5', 0, [(0.30, (1.8, 6.8)), (0.60, (1.22, 7.55)), (0.78, (0.92, 7.92)), (0.94, (0.78, 8.06)), (1.40, (0.78, 8.06))])
    p.screen('O5', 'X1', 0.94, 1.40, contact=1.22, kind='ball')
    T_(p, 'O1', 0, [(0.35, (-0.28, 9.1)), (0.72, (-0.22, 9.12)), (1.02, (0.55, 9.2)), (1.30, (1.45, 8.98)), (1.62, (2.3, 8.6)), (1.95, (2.9, 8.3)),
                    (2.3, (3.25, 8.05)), (2.6, (3.3, 8.0))])
    T_(p, 'X1', 0, [(0.38, (-0.24, 8.22)), (0.80, (-0.1, 8.3)), (1.10, (0.32, 8.52)), (1.32, (0.48, 8.7)), (1.6, (0.75, 8.55)), (1.85, (0.95, 7.75)),
                    (2.2, (1.0, 6.85)), (2.6, (0.75, 7.2)), (3.0, (0.3, 7.55)), (3.4, (-0.2, 8.05)), (3.8, (-0.45, 8.0)), (4.3, (-0.75, 7.25)), (5.0, (-0.8, 7.3)), (5.5, (-1.05, 7.7))])
    T_(p, 'X5', 0, [(0.55, (1.5, 5.8)), (1.0, (1.65, 6.5)), (1.3, (1.9, 7.25)), (1.62, (2.15, 7.7)), (1.95, (2.25, 7.6)), (2.4, (2.65, 7.35)), (2.8, (2.95, 7.25))])
    call(p, 'X5', 0.6, text='switch'); call(p, 'X1', 0.75); call(p, 'X2', 1.5, text='switch back')
    p.guard('X5', 'O1', 1.25); p.guard('X1', 'O5', 1.25)
    T_(p, 'O5', 0, [(1.58, (0.62, 7.86)), (1.85, (0.3, 7.2)), (2.2, (-0.1, 6.2)), (2.6, (-0.3, 5.1)), (2.95, (-0.4, 4.5)), (3.2, (-0.45, 4.35))])
    p.roll('O5', 1.42, 2.9)
    T_(p, 'O2', 0, [(0.4, (-1.2, 3.4)), (0.9, (-0.3, 4.6)), (1.4, (0.45, 5.6)), (1.75, (0.75, 6.0)), (2.6, (0.75, 6.0)), (2.95, (0.35, 6.2)),
                    (3.3, (-0.3, 6.75)), (3.65, (-0.95, 7.5)), (4.0, (-1.35, 8.1)), (4.3, (-1.5, 8.35))])
    p.screen('O2', 'X1', 1.75, 2.6, contact=2.2, kind='back')
    T_(p, 'X2', 0, [(1.0, (-1.7, 4.4)), (1.8, (-1.5, 4.8)), (2.2, (-0.9, 4.5)), (2.6, (-0.6, 4.05)), (3.0, (-0.55, 3.65)), (3.4, (-0.5, 3.55))])
    # V2 (C-044-1): the switched roll is covered -> O5 clears to the left short corner before 3 s, X2 goes with him
    T_(p, 'O5', 0, [(3.6, (-0.6, 4.05)), (4.1, (-1.8, 3.4)), (4.6, (-2.8, 2.75))])
    T_(p, 'X2', 0, [(3.8, (-0.95, 3.15)), (4.3, (-1.6, 2.5)), (4.8, (-2.05, 2.15))])
    p.guard('X2', 'O5', 2.3); p.guard('X1', 'O2', 2.3)
    p.act('X1', {'type': 'closeout', 'face': 'O2', 'from': 5.0, 'to': 5.6})
    corners(p)
    p.mark('switch', 1.25)
    p.mark('switch2', 2.3)
    p.mark('roll', 1.40)
    p.dribble_to(4.35)
    c = p.pass_('O1', 'O2', 4.35, style='chest', mark='p_pop')
    p.hold_to(r3(c + 1.0))
    return R(p, mirror=mirror)


# ============================================================================================ 6 hedge / blitz
def blitz_lift(p):
    """O2 lifts to the back-screen spot but X5 is gone (trapping): the screen hits nobody; O2 pops to the left slot"""
    T_(p, 'O2', 0, [(0.3, (-1.4, 2.9)), (0.8, (-0.6, 3.9)), (1.3, (0.3, 5.0)), (1.5, (0.52, 5.45)), (1.7, (0.6, 5.6)), (1.85, (0.6, 5.6)), (2.3, (-0.25, 5.8)),
                    (2.55, (-0.9, 6.6)), (2.85, (-1.3, 7.45)), (3.15, (-1.5, 8.1)), (3.4, (-1.55, 8.35))])
    p.screen('O2', 'X5', 1.7, 1.85, contact=None, kind='back', hit=False)


def blitz(pid='e2al44-blitz'):
    p = new(pid, 'E2AL-044 ch6: blitz - trap, X2 sinks to the short roll, pass out over the top, the defence recovers')
    hedge_offence(p, back=False)
    call(p, 'X5', 0.7, text='blitz'); call(p, 'X2', 1.2, text='I have the roll')
    blitz_lift(p)
    T_(p, 'X2', 0, [(0.4, (-2.05, 3.5)), (0.9, (-1.45, 4.1)), (1.4, (-0.55, 4.45)), (1.9, (-0.05, 4.7)), (2.3, (0.25, 4.85)), (2.7, (0.4, 4.95)),
                    (3.0, (0.05, 5.6)), (3.4, (-0.65, 6.85)), (3.8, (-1.1, 7.6)), (4.1, (-1.15, 7.7))])
    p.act('X2', {'type': 'closeout', 'face': 'O2', 'from': 3.5, 'to': 4.4})
    T_(p, 'X5', 0, [(2.1, (1.95, 8.55)), (2.5, (1.75, 7.5)), (2.9, (1.55, 6.3)), (3.3, (1.4, 5.2)), (3.6, (1.0, 4.85))])
    T_(p, 'X1', 0, [(2.9, (2.4, 9.5)), (3.3, (2.4, 9.1))])
    T_(p, 'X4', 0, [(1.6, (-3.6, 2.9)), (2.6, (-2.4, 3.1)), (3.6, (-3.6, 2.75)), (4.2, (-4.3, 2.65))])
    T_(p, 'X3', 0, [(2.0, (4.6, 2.8)), (3.6, (5.1, 2.4))])
    p.mark('sink', 1.4)
    T_(p, 'O5', 0, [(3.5, (0.76, 5.75)), (4.0, (0.85, 6.3))])   # V2 (C-044-1): out of the lane after the pass out
    p.dribble_to(2.25)
    p.hold_to(2.55)
    c = p.pass_('O1', 'O2', 2.6, style='overhead', fl=0.7, arc=3.2, mark='p_out')
    p.ball[-1]['overTrap'] = ['X1', 'X5']
    p.hold_to(r3(c + 1.3))
    p.mark('recover', 2.9)
    return R(p)


def blitz_sr(pid='e2al44-blitz-sr', mirror=False):
    """E2AL-003 g3 seen by the defence: X2 goes with the pop, quick pass to the short roll, X4 steps up, corner three"""
    p = new(pid, 'E2AL-044 ch6/game 3: blitz beaten by the short roll, the low man steps up, corner three')
    hedge_offence(p, back=True)
    call(p, 'X5', 0.7, text='blitz')
    T_(p, 'O2', 0, [(3.25, (1.6, 6.92)), (3.5, (0.95, 7.5)), (3.8, (0.0, 8.15)), (4.15, (-0.9, 8.42)), (4.5, (-1.4, 8.42)), (4.8, (-1.55, 8.4))])
    T_(p, 'X2', 0, [(0.6, (-1.75, 4.0)), (1.0, (-1.3, 4.3)), (1.8, (-1.35, 4.95)), (2.6, (-1.4, 5.3)), (3.1, (-1.25, 6.4)), (3.6, (-1.1, 7.4)), (4.0, (-1.2, 7.7))])
    T_(p, 'X3', 0, [(3.0, (5.2, 2.4))])
    T_(p, 'X4', 0, [(2.45, (-4.45, 2.68)), (2.8, (-4.05, 2.82)), (3.1, (-3.2, 3.05)), (3.4, (-2.0, 3.35)), (3.65, (-1.3, 3.48)), (3.9, (-1.0, 3.5)),
                    (4.15, (-1.15, 3.4)), (4.5, (-1.85, 3.1)), (4.8, (-2.8, 2.7)), (5.1, (-3.95, 2.3)), (5.4, (-4.85, 2.0)), (5.75, (-5.3, 1.84)), (6.05, (-5.42, 1.8))])
    p.act('X4', {'type': 'closeout', 'face': 'O4', 'from': 4.4, 'to': 5.0})
    p.dribble_to(2.05)
    c = p.pass_('O1', 'O5', 2.05, style='overhead', fl=0.62, arc=3.4, mark='p_short')
    p.hold_to(3.45)   # catch, face the rim, read the step-up (no drive: no travel)
    c2 = p.pass_('O5', 'O4', 3.5, style='overhead', arc=3.0, mark='p_corner')
    p.hold_to(r3(c2 + 0.45))
    p.shot('O4', r3(c2 + 0.45), three=True)
    p.mark('stepup', 3.25)
    p.claim(type='open', player='O4', at='p_corner_c', min=1.8, says='corner three after the low man steps up')
    return R(p, mirror=mirror)


def notag(pid='e2al44-notag'):
    """MISTAKE: after the hedge nobody tags the roller (X2 follows the pop, X4 stays in the corner) -> lob, layup"""
    p = new(pid, 'E2AL-044 mistake: blitz, nobody tags the roller, lob to the rim')
    hedge_offence(p, back=False, roll='full')
    T_(p, 'O5', 0, [(3.8, (0.45, 2.45))])
    blitz_lift(p)
    T_(p, 'X2', 0, [(0.4, (-2.05, 3.5)), (0.9, (-1.45, 4.1)), (1.4, (-0.6, 4.45)), (1.9, (-0.5, 4.75)), (2.3, (-0.95, 5.3)), (2.7, (-1.5, 6.3)),
                    (3.1, (-1.65, 7.3)), (3.5, (-1.4, 7.7))])
    T_(p, 'X5', 0, [(2.1, (1.95, 8.55)), (2.4, (1.85, 7.65)), (2.9, (1.6, 6.4)), (3.4, (1.35, 5.0)), (3.8, (1.15, 4.0)), (4.2, (1.05, 3.3))])
    T_(p, 'X1', 0, [(2.9, (2.4, 9.5)), (3.3, (2.4, 9.1))])
    T_(p, 'X4', 0, [(2.6, (-4.4, 2.65))])
    p.dribble_to(2.25)
    p.hold_to(2.7)
    c = p.pass_('O1', 'O5', 2.75, style='overhead', lead=True, fl=0.72, arc=3.3, mark='p_roll')
    p.layup('O5', c, finish=(0.45, 1.45))
    p.claim(type='open', player='O5', at='p_roll_c', min=1.2, says='nobody tags the roller')
    return R(p)


# ============================================================================================ 7 low man
def lowman_base(p, late=False):
    ballscreen(p); drop_x5(p); backscreen(p); roll_start(p)
    pop(p); x2_home(p)
    T_(p, 'X3', 0, [(3.1, (5.1, 2.4))])
    T_(p, 'O1', 0, [(1.95, (2.85, 7.3)), (2.25, (3.15, 6.55)), (2.48, (3.27, 6.0)), (2.62, (3.3, 5.84)), (2.9, (3.3, 5.82))])
    T_(p, 'X1', 0, [(1.95, (2.05, 8.45)), (2.3, (2.85, 7.4)), (2.7, (3.0, 6.75)), (3.0, (3.02, 6.62))])


def lowman(pid='e2al44-lowman', fly=False):
    p = new(pid, 'E2AL-044 ch7: the low man leaves early, meets the roller outside the restricted area, controlled closeout'
            if not fly else 'E2AL-044 mistake: uncontrolled closeout by the low man, shot fake, baseline drive')
    lowman_base(p)
    call(p, 'X4', 1.9, text='I have the roll')
    T_(p, 'O5', 0, [(2.37, (-0.34, 5.95)), (2.64, (-0.38, 5.27)), (2.92, (-0.42, 4.65)), (3.2, (-0.45, 4.38)), (3.6, (-0.45, 4.35))])
    T_(p, 'X4', 0, [(1.7, (-4.35, 2.68)), (2.0, (-3.95, 2.85)), (2.3, (-3.1, 3.15)), (2.6, (-2.0, 3.4)), (2.85, (-1.3, 3.55)), (3.1, (-0.95, 3.6)), (3.5, (-0.88, 3.52))])
    T_(p, 'X5', 0, [(2.2, (1.5, 6.0)), (2.6, (1.45, 5.5)), (3.0, (1.05, 4.85)), (3.4, (0.55, 4.4)), (3.8, (0.3, 3.95))])
    # V2 (C-044-1): tagged roll -> O5 lifts to the free-throw line before 3 s (the left short corner is X4's closeout / O4's drive lane)
    T_(p, 'O5', 0, [(3.9, (-0.5, 4.5)), (4.4, (-0.85, 5.35)), (4.9, (-1.0, 6.2))])
    T_(p, 'X5', 0, [(4.2, (0.1, 4.2)), (4.8, (-0.5, 5.3))])
    p.mark('tag', 2.2)
    p.dribble_to(3.05)
    # V2 (C-044-2): the skip is capped (apex 4.48 -> 2.73 m, flight 1.54 -> 0.97 s); released 0.5 s later so the catch and
    # X4's closeout keep their V1 timing (catch 4.82 vs 4.89 s): O1 reads the tag before he throws
    c = p.pass_('O1', 'O4', 3.85, style='overhead', arc=3.6, mark='p_skip')
    if not fly:
        T_(p, 'X4', 0, [(3.75, (-1.3, 3.4)), (4.1, (-2.6, 3.4)), (4.45, (-3.8, 3.2)), (4.8, (-4.8, 2.7)), (5.1, (-5.35, 2.25)), (5.35, (-5.5, 2.05))])
        p.act('X4', {'type': 'closeout', 'face': 'O4', 'from': 4.55, 'to': 5.6})
        p.hold_to(r3(c + 1.4))
        p.mark('closeout', 4.55)
        return R(p)
    # MISTAKE: X4 sprints at the shooter's top foot and flies past; O4 fakes, drives the baseline, pull-up
    T_(p, 'X4', 0, [(3.8, (-1.6, 3.4)), (4.1, (-2.85, 3.4)), (4.4, (-4.2, 3.1)), (4.7, (-5.5, 2.75)), (5.0, (-6.45, 2.5)), (5.4, (-6.85, 2.58)), (5.8, (-6.85, 2.65))])
    p.act('X4', {'type': 'contest', 'face': 'O4', 'from': 4.75, 'to': 5.25})
    p.flags['shotFake'] = True
    p.hold_to(r3(c + 0.4))
    p.act('O4', {'type': 'fake', 'face': 'rim', 'from': r3(c + 0.05), 'to': r3(c + 0.38)})   # V2: ends before the dribble key (else the ball stays held)
    T_(p, 'O4', 0, [(r3(c + 0.45), (-6.95, 1.3)), (r3(c + 0.9), (-6.1, 1.4)), (r3(c + 1.35), (-4.7, 1.7)), (r3(c + 1.8), (-3.3, 2.0)), (r3(c + 2.05), (-3.05, 2.05))])
    p.dribble_to(r3(c + 1.8))
    p.act('O4', {'type': 'shotready', 'face': 'rim', 'from': r3(c + 1.75), 'to': r3(c + 2.3)})
    p.shot('O4', r3(c + 2.3), three=False)
    p.mark('fake', r3(c + 0.05))
    p.mark('drive', r3(c + 0.45))
    p.claim(type='open', player='O4', at='drive', min=1.0, says='the closeout flies past')
    return R(p)


def late(pid='e2al44-late'):
    """MISTAKE: the low man leaves after the catch: the roller is already at the rim"""
    p = new(pid, 'E2AL-044 mistake: late weak-side help, the roller scores')
    lowman_base(p)
    T_(p, 'O5', 0, [(2.37, (-0.34, 5.95)), (2.64, (-0.38, 5.27)), (2.92, (-0.42, 4.6)), (3.19, (-0.46, 3.92)), (3.46, (-0.5, 3.25))])
    T_(p, 'X5', 0, [(2.2, (1.5, 6.0)), (2.6, (1.6, 5.85)), (2.9, (1.6, 5.45)), (3.35, (1.5, 4.7)), (3.65, (1.2, 4.0)), (4.0, (0.8, 3.3)), (4.35, (0.55, 3.0))])
    T_(p, 'X4', 0, [(2.8, (-4.45, 2.65)), (3.2, (-3.6, 2.85)), (3.55, (-2.45, 2.75)), (3.9, (-1.65, 2.45)), (4.25, (-1.45, 2.35))])
    p.mark('late', 3.2)
    p.dribble_to(2.55)
    c = p.pass_('O1', 'O5', 2.55, style='overhead', lead=True, fl=0.72, arc=3.0, mark='p_roll')
    p.layup('O5', c, finish=(-0.6, 1.4))
    p.claim(type='open', player='O5', at='p_roll_c', min=1.3, says='the help arrives late')
    return R(p)


# ============================================================================================ 8 secondary actions
def slip(pid='e2al44-slip'):
    p = new(pid, 'E2AL-044 ch8: the screener slips early, X5 (already low in the drop) stays in front', start_def=dict(START_DEF, X5=(1.4, 5.45)))
    T_(p, 'O5', 0, [(0.30, (1.7, 6.8)), (0.60, (1.25, 7.5)), (0.85, (1.0, 7.72)), (1.1, (0.7, 7.3)), (1.4, (0.35, 6.35)), (1.75, (0.1, 5.2)),
                    (2.1, (-0.1, 4.6)), (2.4, (-0.2, 4.45))])
    p.roll('O5', 0.85, 2.2)
    T_(p, 'X5', 0, [(0.5, (1.3, 5.3)), (0.9, (1.0, 4.9)), (1.3, (0.65, 4.45)), (1.7, (0.35, 4.2)), (2.1, (0.1, 3.75)), (2.5, (0.0, 3.62))])
    # V2 (C-044-1): X5 stayed in front -> O5 clears to the short corner before 3 s
    T_(p, 'O5', 0, [(2.8, (0.7, 3.9)), (3.3, (1.7, 3.2)), (3.8, (2.75, 2.7))])
    T_(p, 'X5', 0, [(3.0, (0.75, 3.0)), (3.5, (1.4, 2.55)), (4.0, (1.95, 2.3))])
    call(p, 'X5', 0.55, text='drop'); call(p, 'X1', 0.7)
    T_(p, 'O1', 0, [(0.35, (-0.28, 9.1)), (0.72, (-0.22, 9.12)), (1.1, (0.5, 9.2)), (1.5, (1.4, 8.9)), (1.9, (2.2, 8.3)), (2.3, (2.6, 7.8)), (2.6, (2.7, 7.7))])
    T_(p, 'X1', 0, [(0.4, (-0.24, 8.22)), (0.8, (-0.1, 8.3)), (1.2, (0.55, 8.35)), (1.6, (1.3, 8.0)), (2.0, (1.95, 7.5)), (2.4, (2.2, 7.1)), (2.7, (2.25, 7.0))])
    T_(p, 'O2', 0, [(0.3, (-1.6, 2.6)), (0.7, (-2.4, 2.9)), (1.2, (-3.0, 4.2)), (1.8, (-3.0, 5.8)), (2.4, (-2.6, 7.3)), (2.8, (-2.25, 7.95))])
    T_(p, 'X2', 0, [(0.6, (-2.3, 3.75)), (1.2, (-2.4, 4.6)), (1.8, (-2.3, 5.7)), (2.4, (-2.0, 6.85)), (2.8, (-1.8, 7.4))])
    corners(p, 0, t=2.0)
    p.mark('slip', 0.85)
    p.dribble_to(3.2)
    return R(p, end=3.6)


def delay(pid='e2al44-delay'):
    """E2AL-003 'late back screen' seen by the defence: X2 talks, X5 already with the roller steps around it, no contact"""
    p = new(pid, 'E2AL-044 ch8: changed timing - a late back screen, X2 talks, X5 steps around it')
    ballscreen(p)
    T_(p, 'X5', 0, [(0.55, (1.48, 5.75)), (1.40, (1.66, 6.08)), (1.62, (1.45, 5.85)), (2.1, (0.95, 5.05)), (2.45, (0.4, 4.4)), (2.8, (0.15, 3.9)),
                    (3.3, (0.12, 3.45)), (3.7, (0.15, 3.1))])
    roll_start(p)
    T_(p, 'O5', 0, [(2.45, (-0.42, 5.5)), (2.8, (-0.5, 4.6)), (3.3, (-0.55, 3.5)), (3.7, (-0.55, 3.15))])
    T_(p, 'O2', 0, [(0.7, (-2.75, 2.5)), (1.2, (-2.75, 2.6)), (1.7, (-1.9, 3.1)), (2.1, (-1.95, 3.95)), (2.5, (-1.5, 5.0)), (2.9, (-0.5, 5.9)), (3.3, (0.3, 6.2)), (3.6, (0.45, 6.25)), (4.2, (0.45, 6.25))])
    p.screen('O2', 'X5', 3.6, 4.2, contact=None, kind='back', hit=False)
    # V2 (C-044-1): X5 is with the roller -> O5 clears to the left short corner before 3 s
    T_(p, 'O5', 0, [(3.9, (-0.85, 3.05)), (4.3, (-1.85, 2.65)), (4.8, (-2.8, 2.4))])
    T_(p, 'X5', 0, [(4.1, (-0.2, 2.85)), (4.5, (-0.95, 2.45)), (5.0, (-1.95, 2.1))])
    T_(p, 'X2', 0, [(1.4, (-2.0, 3.6)), (2.0, (-2.4, 4.2)), (2.5, (-2.0, 5.4)), (2.9, (-1.0, 6.4)), (3.3, (-0.3, 6.85))])
    call(p, 'X2', 2.6, text='back screen')
    T_(p, 'O1', 0, [(1.95, (2.85, 7.3)), (2.3, (3.1, 6.62)), (2.6, (3.18, 6.42)), (2.95, (3.2, 6.38))])
    T_(p, 'X1', 0, [(1.95, (2.05, 8.45)), (2.3, (2.72, 7.95)), (2.7, (3.0, 7.4)), (3.0, (3.1, 7.25))])
    corners(p)
    p.dribble_to(4.2)
    p.mark('late', 3.6)
    return R(p, end=4.6)


def front(pid='e2al44-front'):
    """after the back-screen switch O5 posts the small X2: X2 fronts, X5 digs from the top, X4 stays home: no entry"""
    p = new(pid, 'E2AL-044 ch8: mismatch post-up - front the post, help from the top, no entry')
    swback_base(p)
    # V2 (C-044-1): the post-up is set on the block OUTSIDE the lane (|x| >= 2.6), X2 fronts him there
    T_(p, 'X2', 0, [(2.05, (0.15, 4.55)), (2.35, (-0.2, 4.3)), (2.7, (-0.5, 3.85)), (3.05, (-1.2, 3.45)), (3.4, (-1.9, 3.35)), (3.7, (-2.15, 3.6))])
    T_(p, 'O5', 0, [(2.4, (-0.38, 5.6)), (2.75, (-1.1, 4.55)), (3.1, (-2.1, 3.6)), (3.45, (-2.65, 3.2)), (3.7, (-2.75, 3.15))])
    p.act('O5', {'type': 'seal', 'face': 'O1', 'from': 3.2, 'to': 4.4})
    p.act('X2', {'type': 'deny', 'face': 'O1', 'from': 3.2, 'to': 4.4})
    T_(p, 'X5', 0, [(2.15, (1.45, 6.35)), (2.5, (1.15, 7.0)), (2.85, (0.55, 7.75)), (3.2, (-0.35, 8.1)), (3.6, (-0.95, 7.6)), (4.0, (-1.1, 6.6)),
                    (4.3, (-1.1, 6.3))])
    p.mark('front', 3.1)
    p.mark('dig', 3.6)
    p.dribble_to(4.6)
    return R(p, end=5.0)


# ============================================================================================ 9 mistakes
def tworoll(pid='e2al44-tworoll'):
    """MISTAKE: X2 tags the roller AND X5 chases him too: the pop is alone (E2AL-003 read 2)"""
    p = new(pid, 'E2AL-044 mistake: two defenders on the roller, the shooter is alone')
    ballscreen(p); drop_x5(p); backscreen(p); roll_start(p)
    T_(p, 'O1', 0, [(1.95, (2.85, 7.3)), (2.3, (3.1, 6.62)), (2.6, (3.18, 6.42)), (2.95, (3.2, 6.38))])
    T_(p, 'X1', 0, [(1.95, (2.05, 8.45)), (2.3, (2.72, 7.95)), (2.7, (3.05, 7.58)), (3.0, (3.25, 7.42))])
    T_(p, 'O5', 0, [(2.45, (-0.72, 5.45)), (2.8, (-0.86, 4.98)), (3.1, (-0.95, 4.95))])
    T_(p, 'X2', 0, [(1.95, (0.4, 4.75)), (2.3, (0.05, 4.65)), (2.7, (-0.3, 4.5)), (3.1, (-0.45, 4.35))])
    T_(p, 'X5', 0, [(2.1, (1.55, 5.95)), (2.4, (1.6, 5.6)), (2.75, (1.2, 5.0)), (3.1, (0.65, 4.9)), (3.45, (0.35, 4.95)), (3.8, (0.35, 5.0))])
    pop(p); corners(p)
    p.dribble_to(3.35)
    c = p.pass_('O1', 'O2', 3.35, style='chest', fl=0.5, mark='p_pop')
    p.hold_to(r3(c + 0.45))
    p.shot('O2', r3(c + 0.45), three=True)
    p.claim(type='open', player='O2', at='p_pop_c', min=2.0, says='the back screener is alone on the pop')
    return R(p)


def forget(pid='e2al44-forget'):
    """MISTAKE: X3 helps too far on O1's drive: kick to the ball-side corner, three"""
    p = new(pid, 'E2AL-044 mistake: the corner defender helps too far, corner three', start_def=dict(START_DEF, X5=(1.4, 5.45)))
    ballscreen(p)
    backscreen(p, hit=False, x2=False)
    T_(p, 'X5', 0, [(0.55, (1.45, 5.0)), (1.1, (1.5, 4.5)), (1.6, (1.45, 4.35)), (2.0, (1.2, 4.25)), (2.4, (0.5, 4.05)), (2.8, (-0.1, 3.8)), (3.2, (-0.32, 3.58))])
    T_(p, 'X2', 0, [(0.3, (-1.95, 3.5)), (0.75, (-1.55, 3.7)), (1.15, (-0.75, 4.15)), (1.55, (0.1, 4.6)), (2.05, (0.42, 4.8)), (2.4, (0.42, 5.15)),
                    (2.7, (0.38, 5.85)), (3.0, (-0.1, 6.65)), (3.35, (-0.7, 7.35)), (3.7, (-1.02, 7.7))])
    roll_start(p)
    T_(p, 'O5', 0, [(2.4, (-0.4, 5.8)), (2.75, (-0.5, 4.95)), (3.1, (-0.55, 4.5)), (3.4, (-0.55, 4.42))])
    pop(p)
    T_(p, 'O1', 0, [(1.95, (2.85, 7.3)), (2.3, (3.15, 6.55)), (2.7, (3.05, 5.45)), (3.05, (2.75, 4.5)), (3.25, (2.65, 4.4))])
    T_(p, 'X1', 0, [(1.95, (1.95, 8.5)), (2.3, (2.45, 7.65)), (2.7, (2.6, 6.45)), (3.05, (2.25, 5.35)), (3.35, (2.1, 5.1))])
    T_(p, 'X3', 0, [(2.2, (5.1, 2.5)), (2.6, (4.5, 3.0)), (3.0, (3.65, 3.6)), (3.3, (3.4, 3.75)), (3.6, (3.55, 3.55)), (4.0, (4.1, 3.0)), (4.4, (4.6, 2.6)), (4.7, (5.0, 2.3))])
    p.act('X3', {'type': 'closeout', 'face': 'O3', 'from': 3.6, 'to': 4.4})
    T_(p, 'X4', 0, [(1.8, (-4.0, 2.75)), (2.6, (-3.3, 2.9))])
    p.dribble_to(3.0)
    c = p.pass_('O1', 'O3', 3.25, style='overhead', fl=0.75, arc=3.4, mark='p_kick')
    p.hold_to(r3(c + 0.45))
    p.shot('O3', r3(c + 0.45), three=True)
    p.mark('help', 2.6)
    p.claim(type='open', player='O3', at='p_kick_c', min=1.6, says='the corner is left alone')
    return R(p)


def badswitch(pid='e2al44-badswitch'):
    """MISTAKE: X2 and X5 both jump out to the pop: the roller is alone"""
    p = new(pid, 'E2AL-044 mistake: wrong switch, both defenders go to the shooter, lob to the roller')
    ballscreen(p); drop_x5(p); backscreen(p); roll_start(p)
    T_(p, 'O1', 0, [(1.95, (2.85, 7.3)), (2.25, (3.15, 6.55)), (2.48, (3.27, 6.0)), (2.62, (3.3, 5.84)), (2.9, (3.3, 5.82))])
    T_(p, 'X1', 0, [(1.95, (2.05, 8.45)), (2.3, (2.85, 7.4)), (2.7, (3.0, 6.75)), (3.0, (3.02, 6.62))])
    T_(p, 'O5', 0, [(2.37, (-0.34, 5.95)), (2.64, (-0.38, 5.27)), (2.92, (-0.42, 4.6)), (3.19, (-0.46, 3.92)), (3.46, (-0.5, 3.25))])
    T_(p, 'X2', 0, [(2.4, (0.4, 4.75)), (2.8, (0.45, 5.6)), (3.15, (-0.15, 6.6)), (3.5, (-0.85, 7.3)), (3.8, (-1.25, 7.5))])
    T_(p, 'X5', 0, [(2.15, (1.45, 6.35)), (2.5, (1.15, 7.0)), (2.85, (0.55, 7.75)), (3.2, (-0.3, 8.15)), (3.6, (-0.55, 8.15))])
    call(p, 'X2', 1.3, text='switch')
    pop(p); corners(p)
    p.dribble_to(2.55)
    c = p.pass_('O1', 'O5', 2.55, style='overhead', lead=True, fl=0.72, arc=3.0, mark='p_roll')
    p.layup('O5', c, finish=(-0.6, 1.4))
    p.claim(type='open', player='O5', at='p_roll_c', min=1.3, says='the roller is alone')
    return R(p)


# ============================================================================================ 11 game possessions (mirrored)
def games():
    drop('e2al44-g1', mirror=True)
    swall('e2al44-g2', mirror=True)
    blitz_sr('e2al44-g3', mirror=True)
    swback_mm('e2al44-g4', mirror=True)


if __name__ == '__main__':
    only = sys.argv[1:]
    for f in (problem, drop, swback, swback_mm, swall, blitz, blitz_sr, notag, lowman, lambda: lowman('e2al44-fly', fly=True), late,
              slip, delay, front, tworoll, forget, badswitch, games):
        f()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print(len(ALL), 'plays')
