#!/usr/bin/env python3
"""E2A LEARN 002 - THE 2-3 ZONE DEFENSE: every NEW play of the lesson (game speed; the edit remaps time to the voice).
E2AL-001 plays that already show the right thing are reused by the edit as they are (never modified):
  e2al-c1-shift (structure, every pass moves all five), e2al-c6-c-highpost (mistake: empty high post),
  e2al-c6-b-drive (mistake: closeout out of control), e2al-c6-f-skip (mistake: the weak side sinks / late on the skip).

Coach frame (learn/lib/playkit.py): sx = metres right of the basket line as seen from half court, y = metres from the
baseline. Zone numbering: X1 top-left, X2 top-right, X3 low-left, X4 low-right, X5 middle.

THE E2A LEARN 2-3 ROTATION RULES (one system, every play of this lesson; checked by rules.py):
  ball top      X1/X2 show on the ball and keep it out of the middle; X3/X4 lane edges; X5 in front of the rim.
  ball wing     nearest top defender closes out; the other top drops to the free-throw line; X5 ball-side block;
                ball-side low defender low wing (between the wing and the short corner); weak-side low defender = rim.
  ball corner   ball-side low defender takes the corner; X5 fronts the ball-side post; ball-side top sinks to the elbow;
                other top covers the high post; weak-side low = rim.
  reversal      everybody moves on the pass (while the ball is in the air); the low defenders swap jobs.
  skip          weak-side low defender closes out short and under control; everybody slides one spot to the ball.
  high post     X5 steps up to the ball; both low defenders pinch toward the rim; top defenders dig.
  short corner  ball-side low plays the ball; X5 takes the ball-side post; weak-side low = rim.
  shot          every defender finds the nearest attacker in its area and boxes out; top defenders = long rebounds.

  python3 learn/episodes/E2AL-002/plays.py        -> template/tactical/plays/e2al2-*.json  (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import Play, SPOTS, zone_spots, r3  # noqa: E402

ALL = {}


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    extra = meta.pop('extra', None)
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    d = p.write()
    if extra:                                   # V4: play-level validator options (e.g. x5StepUpMax)
        d.update(extra)
        json.dump(d, open(os.path.join(HERE, '..', '..', '..', 'tactical', 'plays', p.pid + '.json'), 'w'), indent=1)
    return p


def catch_x(p, x, frm, t0, t1):
    """a defender catching a pass (outlet): ready hands, eyes on the passer"""
    p.act(x, {'type': 'catchReady', 'face': frm, 'from': r3(t0 - 0.3), 'to': r3(t1 + 0.04)})


LINEUP_5OUT = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': 'L_CORNER'}
# ball at the top: both top defenders SHOW on the ball (closer than the shared kit's neutral TOP picture)
TOP2 = {**zone_spots('TOP'), 'X1': (-1.0, 7.3), 'X2': (1.0, 7.3)}   # 9 Dec: 1 m off the top->wing pass lanes (ball-contact audit)
# V4 (13 Dec audit E2AL-002-S-3SEC, SYS-1): the weak-side elbow attacker waits OUTSIDE the restricted area (lane |x| 2.45,
# FT line y 5.8); the shared kit's L_ELBOW (-2.3, 5.6) is inside it. Local spot, the shared playkit SPOTS stay as they are.
L_EL = (-2.75, 6.0)
WING_SET = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': L_EL, 'O5': 'R_SHORT'}


# ------------------------------------------------------------------------------------- CH2 + CH3: rotations (one system)
def rot():
    """top -> wing -> corner -> wing -> top -> other wing (reversal) -> skip to the far corner"""
    p = Play('e2al2-rot', 'E2AL-002 ch3: 2-3 rotations (top, wing, corner, reversal, skip)', concept='e2a-learn-defense')
    p.start(LINEUP_5OUT, TOP2)
    p.mark('top', 0.0)
    c = p.pass_('O1', 'O2', 1.6, mark='p_wing'); p.zone(1.6, 'R_WING', catch=c, onball='X2')
    c = p.pass_('O2', 'O4', r3(c + 2.2), mark='p_corner'); p.zone(p.marks['p_corner'], 'R_CORNER', catch=c, onball='X4')
    c = p.pass_('O4', 'O2', r3(c + 2.0), mark='p_back'); p.zone(p.marks['p_back'], 'R_WING', catch=c, onball='X2')
    c = p.pass_('O2', 'O1', r3(c + 1.4), mark='p_rev1'); p.zone(p.marks['p_rev1'], TOP2, catch=c)
    c = p.pass_('O1', 'O3', r3(c + 1.0), mark='p_rev2'); p.zone(p.marks['p_rev2'], 'L_WING', catch=c, onball='X1')
    # skip over the top to the far (right) corner: the weak-side low defender (X4, at the rim) closes out short
    t_skip = r3(c + 1.9)
    c2 = p.pass_('O3', 'O4', t_skip, style='overhead', fl=1.0, arc=3.4, mark='p_skip')   # V4 SYS-2: apex <= 3.4 m, ~1.0 s flight
    p.zone(t_skip, {**zone_spots('R_CORNER'), 'X4': (5.95, 1.0)}, catch=c2, onball='X4',
           react={'X4': -0.3, 'X5': 0.16, 'X3': 0.2, 'X1': 0.18, 'X2': 0.14})   # V4: 1.0 s skip -> X4 leaves as the passer loads (still a short, late closeout)
    return reg(p, end=c2 + 2.0)


# ------------------------------------------------------------------------------------- CH4: high post + short corner
def hp_sc():
    """ball on the wing; four flashes to the high post: X5 steps up, the lows pinch, the tops dig. Then high post ->
    short corner: X4 meets the catch, X5 recovers to the post/rim, X3 to the rim."""
    p = Play('e2al2-hp', 'E2AL-002 ch4: high post catch, then high post -> short corner', concept='e2a-learn-defense')
    p.start(WING_SET, zone_spots('R_WING'), ball='O2')
    p.move('O4', 0.5, [(-1.0, 5.3), (0.5, 5.5), (1.3, 6.0)], 'cut', tag='flash')   # V4: under X1, catch at the FT line (y >= 5.95) on the ball side
    p.mark('flash', 0.5)
    c = p.pass_('O2', 'O4', r3(p.m['O4'].t - 0.3), mark='p_hp')
    t = p.marks['p_hp']
    p.zone(t, {'X5': (1.2, 5.15), 'X3': (-1.15, 2.05), 'X4': (1.85, 2.1), 'X1': (0.3, 6.55), 'X2': (2.6, 6.65)},   # V4: catch at the FT line
           catch=c, onball='X5', kinds={'X5': 'closeout'}, react={'X5': 0.14, 'X3': 0.14, 'X4': 0.14})
    p.mark('stepup', t)
    # short corner: O5 slides into the space the pinch left (the price of pinching)
    p.move('O5', r3(c + 0.2), [(4.45, 1.05)], 'adjust')
    t2 = r3(c + 1.5)
    c2 = p.pass_('O4', 'O5', t2, style='bounce', mark='p_sc')
    p.zone(t2, {**zone_spots('R_SHORT'), 'X4': (3.6, 1.65), 'X2': (2.9, 5.45), 'X1': (0.0, 6.8)}, catch=c2, onball='X4',
           react={'X4': 0.08, 'X5': 0.12})
    p.move('O4', r3(c2 + 0.2), [(1.6, 6.05)], 'adjust')
    return reg(p, end=c2 + 2.2, extra={'x5StepUpMax': 5.3})


def sc():
    """the short corner: ball side low plays the ball, X5 the post, weak side to the rim"""
    p = Play('e2al2-sc', 'E2AL-002 ch4: pass to the short corner', concept='e2a-learn-defense')
    p.start(WING_SET, zone_spots('R_WING'), ball='O2')
    c = p.pass_('O2', 'O5', 0.9, style='bounce', mark='p_sc')
    p.zone(0.9, 'R_SHORT', catch=c, onball='X4')
    return reg(p, end=c + 2.4)


def overload():
    """overload: the weak-side wing cuts along the baseline to the ball-side corner (3 attackers on one side). The
    weak-side low defender passes the cutter on and comes to the rim, the zone stretches; then the corner pass."""
    p = Play('e2al2-overload', 'E2AL-002 ch4: defending the overload', concept='e2a-learn-defense')
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': L_EL, 'O5': (4.1, 1.6)}, TOP2)
    p.move('O3', 0.3, [(-5.2, 3.6), (-3.4, 0.7), (0.0, 0.55), (3.0, 0.5), (5.4, 0.6), (6.85, 1.25)], 'run', tag='cut through')
    p.mark('cut', 0.3)
    # X3 follows the cutter to the lane, then lets X5 / X4 take it (talk)
    p.zone(0.7, {'X3': (-2.4, 2.0), 'X5': (0.4, 2.45)}, only={'X3', 'X5'})
    t = r3(p.m['O3'].t - 0.55)
    c = p.pass_('O1', 'O2', t, mark='p_wing')
    OV = {'X2': (4.15, 6.1), 'X1': (0.35, 5.75), 'X4': (5.55, 2.25), 'X5': (3.05, 1.85), 'X3': (0.35, 2.3)}
    p.zone(t, OV, catch=c, onball='X2')
    p.mark('stretch', c)
    t2 = r3(c + 1.4)
    c2 = p.pass_('O2', 'O3', t2, mark='p_corner')
    p.zone(t2, {'X4': (6.0, 1.75), 'X5': (3.05, 1.5), 'X2': (3.4, 5.2), 'X1': (0.4, 5.5), 'X3': (0.1, 2.15)}, catch=c2, onball='X4')
    p.claim(type='open', player='O4', at='p_corner_c', min=2.0, says='the price: the weak side (skip) is open')
    return reg(p, end=c2 + 2.0)


# ------------------------------------------------------------------------------------- CH5: discipline (same action x2)
def action(pid, title, good):
    """reversal + baseline cutter + a screen on the top defender's closeout path. Bad: ball-watching, cutter free,
    closeout hits the screen and then flies past. Good: cutter called and bumped, screen called, controlled closeout."""
    p = Play(pid, title, concept='e2a-learn-defense')
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': (-1.0, 5.4), 'O5': 'R_SHORT'}, zone_spots('R_WING'), ball='O2')
    c = p.pass_('O2', 'O1', 0.6, mark='p_rev1')
    p.zone(0.6, {**TOP2, 'X5': (0.4, 2.7)}, catch=c)
    # the screener steps into the top defender's path to the left wing
    p.move('O4', 0.9, [(-2.85, 6.2)], 'jog', tag='screen')
    p.mark('screen', 1.3)
    # the cutter runs the baseline from the right short corner to the left block
    tcut = 1.0 if good else 2.75
    p.move('O5', tcut, [(2.6, 0.8), (-0.4, 0.7), (-2.0, 1.05)], 'run', tag='baseline')
    p.mark('cut', tcut)
    t = r3(c + 0.55)
    c2 = p.pass_('O1', 'O3', t, mark='p_rev2')
    if good:
        # X1 goes over the screen and arrives short, hands high; X3 low wing; X5 bumps the cutter; X4 to the rim
        p.move('X1', r3(max(t + 0.25, p.m['X1'].t + 0.002)), [(-2.4, 7.05), (-3.5, 6.72), (-4.2, 6.3)], 'run', tag='zone')   # 9 Dec: under the reversal lane
        p.zone(t, {'X2': (-0.55, 6.3), 'X3': (-4.1, 2.8), 'X4': (1.2, 2.35)}, catch=c2, only={'X2', 'X3', 'X4'})
        p.zone(t - 0.05, {'X5': (-1.55, 1.75)}, only={'X5'}, react={'X5': 0.0}, kinds={'X5': 'run'})
        p.act('X1', {'type': 'closeout', 'face': 'O3', 'from': r3(p.m['X1'].t - 0.45), 'to': r3(p.m['X1'].t + 1.2)})
        p.move('O5', r3(p.m['O5'].t + 0.05), [(-3.4, 0.85)], 'adjust')      # bumped: pushed off his line to the short corner
        p.mark('bump', p.m['O5'].t - 0.3)
        tb = r3(c2 + 1.3)
        p.move('O4', r3(tb - 0.5), [(-2.2, 5.3)], 'adjust')                      # the screener pops back
        c3 = p.pass_('O3', 'O1', tb, mark='p_back')
        p.zone(tb, TOP2, catch=c3, only={'X1', 'X2'})
        return reg(p, end=c3 + 1.4)
    # bad: X1 runs into the screen, stops, then sprints and flies past the shooter; X5 / X3 watch the ball
    p.move('X1', r3(max(t + 0.08, p.m['X1'].t + 0.002)), [(-2.3, 6.98)], 'run', tag='zone')
    p.m['X1'].hold(r3(c2 + 0.25))
    p.move('X1', r3(c2 + 0.25), [(-4.5, 7.75), (-5.7, 8.45)], 'run', tag='flyby')
    p.zone(t, {'X2': (-0.55, 6.3), 'X3': (-4.1, 2.95), 'X4': (1.0, 2.6), 'X5': (-0.85, 3.1)}, catch=c2, only={'X2', 'X3', 'X4', 'X5'},
           react={'X3': 0.3, 'X4': 0.4, 'X5': 0.3})
    p.act('O3', {'type': 'face', 'from': r3(c2 + 0.04), 'to': r3(c2 + 0.8), 'face': 'rim'})
    p.mark('fake', c2 + 0.1)
    tp = r3(c2 + 0.95)
    c3 = p.pass_('O3', 'O5', tp, style='bounce', mark='p_cut')
    p.claim(type='open', player='O5', at='p_cut_c', min=1.0, says='nobody called the cutter')
    p.layup('O5', c3, finish=(-0.7, 1.35), v_gather=1.9)
    return reg(p)


# ------------------------------------------------------------------------------------- CH6: rebounding
def rebound(pid, title, good):
    p = Play(pid, title, concept='e2a-learn-defense')
    p.start(WING_SET, zone_spots('R_WING'), ball='O2')
    rel = 0.9
    rim = p.miss('O2', rel, hit=0.1, hitLat=0.3, three=True)
    # attackers crash at the release: weak-side wing, high post, short corner; the guard stays back for balance
    p.move('O3', r3(rel + 0.05), [(-3.7, 4.6), (-3.05, 3.65)], 'cut', tag='crash')
    p.move('O4', r3(rel + 0.05), [(-1.4, 4.6), (-0.4, 3.9)], 'run', tag='crash')
    p.move('O5', r3(rel + 0.25), [(2.95, 1.05)], 'jog', tag='crash')
    for o in ('O3', 'O4', 'O5'):
        p.act(o, {'type': 'crash', 'face': 'rim', 'from': r3(rel + 0.2), 'to': r3(rim + 0.5)})
    if good:
        t0 = r3(rel + 0.12)
        p.boxout('X3', 'O3', t0, r3(rim + 0.35))
        p.boxout('X5', 'O4', t0, r3(rim + 0.35))
        p.boxout('X4', 'O5', t0, r3(rim + 0.35))
        p.move('X1', r3(rel + 0.2), [(-0.9, 5.25)], 'shuffle', tag='long')     # long rebound / free-throw line
        p.move('X2', r3(rel + 0.55), [(3.7, 5.6)], 'adjust', tag='long')
        catch = r3(rim + 0.8)
        p.mark('find', t0)
        # the miss comes off to the weak side: X3 releases the seal and attacks the ball
        p.move('X3', r3(max(p.m['X3'].t + 0.01, rim + 0.25)), [(-1.55, 2.05)], 'shuffle')
        catch = p.rebound('X3', catch, H=0.42)
        # outlet and run
        p.move('X1', r3(catch + 0.1), [(-4.4, 7.6)], 'run', tag='outlet')
        t_out = r3(max(catch + 1.0, p.m['X1'].t - 0.2))
        # 9 Dec (ball-contact audit): chin, pivot to the outside, two-hand OVERHEAD outlet over the crashers' heads
        c = p.pass_('X3', 'X1', t_out, style='overhead', arc=3.4, mark='p_outlet')   # V4 SYS-2: author arc 3.4 -> flight capped at 0.968 s (apex <= 3.4 m)
        catch_x(p, 'X1', 'X3', t_out, c)
        p.dribble('X1', r3(c + 0.15), r3(c + 2.1), [(-3.6, 10.2), (-2.6, 12.9)], kind='jog', mark='run')
        # the crashers sprint back through the middle (the weak-side wing runs inside the outlet lane, not across it)
        p.move('O3', r3(catch + 0.3), [(-2.2, 5.0), (-1.6, 7.4)], 'jog', tag='back')
        for o, q in (('O4', (-0.4, 7.9)), ('O5', (4.6, 5.0)), ('O1', (0.0, 11.6)), ('O2', (3.8, 9.4))):
            p.move(o, r3(catch + 0.3), [q], 'jog', tag='back')
        for x, q in (('X3', (-2.4, 6.0)), ('X5', (-0.4, 6.4)), ('X4', (1.6, 6.6)), ('X2', (3.0, 9.8))):
            p.move(x, r3(max(p.m[x].t, c + 0.2)), [q], 'jog', tag='run')
        return reg(p)
    # no box-out: everybody watches the ball, the weak-side wing crashes past X3 and takes the rebound
    for x in ('X1', 'X2', 'X3', 'X4', 'X5'):
        p.act(x, {'type': 'face', 'face': 'ball', 'from': r3(rel), 'to': r3(rim + 0.4)})
    p.move('O3', r3(p.m['O3'].t + 0.002), [(-1.95, 1.6)], 'cut', tag='crash past')
    catch = r3(rim + 0.6)
    catch = p.rebound('O3', catch, H=0.45)
    p.claim(type='open', player='O3', at='reb', min=0.75, says='nobody boxed out the weak side')
    return reg(p, end=catch + 1.8)


# ------------------------------------------------------------------------------------- CH7: mistakes (new ones)
def static():
    """mistake: the zone stands still when the ball moves; the wing catches with time and space, shoots"""
    p = Play('e2al2-m-static', 'E2AL-002 ch7 mistake: standing still when the ball moves', concept='e2a-learn-defense')
    p.start(LINEUP_5OUT, TOP2)
    c = p.pass_('O1', 'O2', 0.7, mark='p_wing')
    p.zone(0.7, {'X2': (2.05, 7.1), 'X4': (3.4, 2.6)}, catch=c, only={'X2', 'X4'}, react={'X2': 0.5, 'X4': 0.6})
    p.claim(type='open', player='O2', at='p_wing_c', min=2.5, says='nobody moved on the pass')
    p.shot('O2', r3(c + 0.7), three=True)
    return reg(p)


def double():
    """mistake: two defenders chase the wing; the corner is left open"""
    p = Play('e2al2-m-double', 'E2AL-002 ch7 mistake: two defenders on the same player', concept='e2a-learn-defense')
    p.start(LINEUP_5OUT, TOP2)
    c = p.pass_('O1', 'O2', 0.7, mark='p_wing')
    p.zone(0.7, {**zone_spots('R_WING'), 'X4': (4.5, 5.2)}, catch=c, onball='X2', kinds={'X4': 'run'})   # 9 Dec: off the wing->corner lane
    p.mark('double', c + 0.6)
    t = r3(c + 1.1)
    c2 = p.pass_('O2', 'O4', t, mark='p_corner')
    p.zone(t, {'X4': (5.6, 2.3)}, catch=c2, only={'X4'}, react={'X4': 0.45}, kinds={'X4': 'sprint'})
    p.claim(type='open', player='O4', at='p_corner_c', min=2.4, says='the corner is empty')
    p.shot('O4', r3(c2 + 0.55), three=True)
    return reg(p)


def hp_good():
    """correct: the far top defender drops to the free-throw line, the flash is taken away, the ball goes back out"""
    p = Play('e2al2-m-hp-good', 'E2AL-002 ch7 correct: the high post is occupied', concept='e2a-learn-defense')
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': L_EL, 'O5': 'R_SHORT'}, TOP2)
    c = p.pass_('O1', 'O2', 0.5, mark='p_wing')
    p.zone(0.5, {**zone_spots('R_WING'), 'X1': (0.15, 5.75)}, catch=c, onball='X2')
    p.move('O4', 0.95, [(-0.95, 6.0)], 'cut', tag='flash')
    p.mark('flash', 0.95)
    t = r3(c + 1.6)
    c2 = p.pass_('O2', 'O1', t, mark='p_back')
    p.zone(t, TOP2, catch=c2)
    p.move('O4', r3(t + 0.2), [L_EL], 'adjust')
    return reg(p, end=c2 + 1.4)


# ------------------------------------------------------------------------------------- CH8: complete possession
def full():
    p = Play('e2al2-full', 'E2AL-002 ch8: complete possession vs the 2-3 zone (contested shot, defensive rebound)',
             concept='e2a-learn-defense')
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': L_EL, 'O5': 'R_SHORT'}, TOP2)
    c = p.pass_('O1', 'O2', 0.6, mark='p_entry'); p.zone(0.6, 'R_WING', catch=c, onball='X2')
    # reversal (top, then left wing); five runs the baseline to the left short corner during it
    c = p.pass_('O2', 'O1', r3(c + 0.75), mark='p_rev1'); p.zone(p.marks['p_rev1'], TOP2, catch=c)
    p.move('O5', r3(p.marks['p_rev1']), [(2.4, 0.75), (-2.0, 0.7), (-4.25, 0.95)], 'run', tag='baseline')
    p.mark('baseline', p.marks['p_rev1'])
    c = p.pass_('O1', 'O3', r3(c + 0.45), mark='p_rev2')
    p.zone(p.marks['p_rev2'], {**zone_spots('L_WING'), 'X3': (-3.9, 2.55), 'X1': (-4.3, 6.4)}, catch=c, onball='X1')   # V4: over O4 at the elbow
    # high post flash and catch: X5 steps up, the lows pinch, the tops dig
    p.move('O4', r3(c + 0.2), [(-1.3, 6.0)], 'cut', tag='flash')   # V4: catch at the FT line on the ball side of X2
    t = r3(p.m['O4'].t - 0.3)
    c = p.pass_('O3', 'O4', t, mark='p_hp')
    p.zone(t, {'X5': (-1.2, 5.15), 'X3': (-1.85, 2.0), 'X4': (0.95, 2.05), 'X2': (-0.3, 6.6), 'X1': (-3.55, 6.25)},   # V4
           catch=c, onball='X5', kinds={'X5': 'closeout'}, react={'X5': 0.08})
    p.mark('stepup', t)
    # high post -> short corner: X3 meets the catch, X5 recovers, X4 to the rim; the right wing drifts to the corner
    t = r3(c + 1.15)
    c = p.pass_('O4', 'O5', t, style='bounce', mark='p_sc')
    p.zone(t, {**zone_spots('L_SHORT'), 'X3': (-3.2, 0.6), 'X2': (1.0, 6.9), 'X1': (-3.1, 5.6)}, catch=c, onball='X3', react={'X3': 0.1, 'X5': 0.1})
    p.move('O4', r3(t + 0.25), [(2.0, 6.3)], 'jog')
    p.move('O2', r3(t + 0.1), [(6.2, 3.6), (6.85, 1.3)], 'jog', tag='drift')
    # kick out to the left wing
    t = r3(c + 1.1)
    c = p.pass_('O5', 'O3', t, mark='p_kick')
    p.zone(t, {**zone_spots('L_WING'), 'X3': (-3.7, 2.75), 'X2': (0.45, 6.0)}, catch=c, onball='X1')
    # skip to the far corner: the weak-side low defender (X4) closes out short, everybody slides
    t = r3(c + 0.95)
    c = p.pass_('O3', 'O2', t, style='overhead', fl=1.0, arc=3.4, mark='p_skip')   # V4 SYS-2: apex <= 3.4 m, ~1.0 s flight
    p.zone(t, {**zone_spots('R_CORNER'), 'X4': (5.95, 1.05), 'X2': (3.25, 4.75), 'X1': (0.0, 5.4)}, catch=c, onball='X4',
           react={'X4': -0.3, 'X5': 0.14, 'X3': 0.18, 'X1': 0.18, 'X2': 0.14})   # V4: 1.0 s skip
    # the corner drives middle: X4 stays in front, X5 slides over (the wall), pull-up jumper contested -> miss
    d0 = r3(c + 0.55)
    d1 = p.dribble('O2', d0, r3(d0 + 0.85), [(5.9, 2.25), (4.6, 3.25)], mark='drive', hand=-1)   # owner 9 Dec: left hand (X4 on his right)
    p.zone(d0 + 0.1, {'X4': (3.65, 2.85), 'X5': (3.05, 3.8), 'X2': (3.5, 4.95)}, only={'X4', 'X5', 'X2'}, react={'X4': 0.0, 'X5': 0.05, 'X2': 0.1}, kinds={'X4': 'run', 'X5': 'run'})
    p.mark('wall', d0 + 0.6)
    rel = r3(d1 + 0.15)
    rim = p.miss('O2', rel, hit=0.12, hitLat=0.32, three=False)
    # crash and box out
    p.move('O4', r3(rel + 0.1), [(1.3, 4.7), (0.5, 3.7)], 'run', tag='crash')
    p.move('O5', r3(rel + 0.05), [(-3.3, 1.35)], 'run', tag='crash')
    for o in ('O4', 'O5'):
        p.act(o, {'type': 'crash', 'face': 'rim', 'from': r3(rel + 0.2), 'to': r3(rim + 0.5)})
    t0 = r3(rel + 0.12)
    p.boxout('X3', 'O5', t0, r3(rim + 0.35), kind='run')
    p.move('X1', r3(rel + 0.2), [(-0.6, 5.3)], 'shuffle', tag='long')          # long rebound
    p.boxout('X5', 'O4', r3(t0 + 0.15), r3(rim + 0.35), kind='run')
    p.move('X2', r3(rel + 0.3), [(2.6, 5.3)], 'shuffle', tag='long')
    p.mark('boxout', t0)
    catch = r3(rim + 0.8)
    p.move('X3', r3(max(p.m['X3'].t + 0.01, rim + 0.25)), [(-1.45, 1.85)], 'shuffle')
    catch = p.rebound('X3', catch, H=0.42)
    p.mark('secured', catch)
    return reg(p, end=catch + 2.0, extra={'x5StepUpMax': 5.3})


if __name__ == '__main__':
    rot(); hp_sc(); sc(); overload()
    action('e2al2-c5-bad', 'E2AL-002 ch5: undisciplined zone (ball-watching, free cutter, flying closeout)', False)
    action('e2al2-c5-good', 'E2AL-002 ch5: disciplined zone (cutter called and bumped, screen called, controlled closeout)', True)
    rebound('e2al2-reb', 'E2AL-002 ch6: find a body, box out, rebound, outlet', True)
    rebound('e2al2-m-nobox', 'E2AL-002 ch7 mistake: no box-out', False)
    static(); double(); hp_good(); full()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(f"{k:20s} {v['duration']:6.2f} s")
