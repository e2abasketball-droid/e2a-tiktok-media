#!/usr/bin/env python3
"""E2A LEARN 043 - THE 1-2-2 HALF-COURT ZONE DEFENSE: every play of the lesson (game speed; the edit remaps time).

Coach frame (learn/lib/playkit.py): sx = metres right of the basket line as seen from half court, y = metres from the
baseline. Numbering (learn/lib/zone122.py, same as zone32/press122): X1 top, X2 LEFT wing, X3 RIGHT wing, X4 LEFT low,
X5 RIGHT low.

THE E2A LEARN 1-2-2 RULES (one system; table = zone122.ZONE122_R):
  ball top      X1 pressures above the free-throw line; wings in the gaps just outside the elbows; lows on the blocks.
  ball wing     ball-side wing closes out; X1 sinks to the ball-side elbow; weak wing to the free-throw line;
                ball-side low takes the post; weak low = rim.
  ball corner   the ball-side WING follows the ball down (controlled closeout, baseline taken away); BOTH lows stay
                home (ball-side block + rim); X1 drops to the wing (no pass back); weak wing sinks into the paint.
  short corner  ball-side low plays the ball; the other low behind inside; X3 sinks; X1 elbow; X2 weak block.
  high post     X1 drops onto it, the wings pinch, the lows stay home; high-low = the low meets it; kick-out = wing.
  reversal/skip everybody moves while the ball is in the air; on a skip the weak-side wing closes out short.
  shot          closeout defender boxes the shooter, lows box the bigs, weak wing takes the weak-side crasher, X1 long.

  python3 learn/episodes/E2AL-043/plays.py        -> template/tactical/plays/e2al43-*.json  (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import Play, zone_spots, r3  # noqa: E402
from zone122 import Play122, zone122_spots as Z  # noqa: E402
from zone32 import Play32, zone32_spots  # noqa: E402

AREAS32 = {'X1': 'top', 'X2': 'left wing', 'X3': 'right wing', 'X4': 'left low (takes the left corner)', 'X5': 'right low (takes the right corner)'}
AREAS23 = {'X1': 'left guard', 'X2': 'right guard', 'X3': 'left forward (left corner)', 'X4': 'right forward (right corner)', 'X5': 'centre (rim, high post)'}


class Cmp32(Play32):
    def to_dict(self):
        d = Play32.to_dict(self)
        d['zone']['areas'] = dict(AREAS32)
        return d


class Cmp23(Play):
    def to_dict(self):
        d = Play.to_dict(self)
        d['zone'] = {**(d.get('zone') or {'type': '2-3', 'side': 'defence'}), 'areas': dict(AREAS23)}
        return d

ALL = {}
C = 'e2a-learn-defense'


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def catch_x(p, x, frm, t0, t1):
    p.act(x, {'type': 'catchReady', 'face': frm, 'from': r3(t0 - 0.3), 'to': r3(t1 + 0.04)})


def outlet(p, reb, to, catch, lane=-1):
    p.move(to, r3(catch + 0.1), [(4.4 * lane, 7.7)], 'run', tag='outlet')
    t_out = r3(max(catch + 1.0, p.m[to].t - 0.2))
    c = p.pass_(reb, to, t_out, mark='p_outlet')
    catch_x(p, to, reb, t_out, c)
    p.dribble(to, r3(c + 0.15), r3(c + 2.0), [(3.6 * lane, 10.2), (2.6 * lane, 12.9)], kind='jog', mark='run')
    return c


LINE5 = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': 'L_CORNER'}
WING = Z('R_WING')
CORNER = Z('R_CORNER')


# ------------------------------------------------------------------------- CH1/CH2: the formation + one ball tour
def form():
    """the base picture, then top -> wing -> top: all five move on every pass"""
    p = Play122('e2al43-form', 'E2AL-043 ch1-2: the 1-2-2 formation (top, wing, back to the top)', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-2.75, 3.6)}, Z('TOP'))
    p.mark('top', 0.0)
    t = 3.0
    c = p.pass_('O1', 'O2', t, mark='p_wing'); p.zone(t, 'R_WING', catch=c, onball='X3')
    c = p.pass_('O2', 'O1', r3(c + 2.2), mark='p_back'); p.zone(p.marks['p_back'], 'TOP', catch=c, onball='X1')
    return reg(p, end=c + 2.2)


# ------------------------------------------------------------------------- CH1/CH9: same offense vs three zones
def compare(kind):
    """the same offense (top -> wing -> corner) against the 1-2-2 (wing takes the corner), the E2A 3-2 of E2AL-012 (the
    low takes the corner) and the 2-3 of E2AL-002"""
    if kind == '122':
        p = Play122('e2al43-cmp-122', 'E2AL-043: same offense vs the 1-2-2 (the wing takes the corner)', concept=C)
        sp = (Z('TOP'), Z('R_WING'), CORNER); ob = ('X1', 'X3', 'X3')
    elif kind == '32':
        p = Cmp32('e2al43-cmp-32', 'E2AL-043: same offense vs the E2A 3-2 (E2AL-012 rules: the low takes the corner)', concept=C)
        sp = (zone32_spots('TOP'), zone32_spots('R_WING'), {**zone32_spots('R_CORNER'), 'X5': (6.0, 1.55)}); ob = ('X1', 'X3', 'X5')
    else:
        p = Cmp23('e2al43-cmp-23', 'E2AL-043: same offense vs the 2-3 (E2AL-002 rules)', concept=C)
        top = {**zone_spots('TOP'), 'X1': (-1.15, 7.5), 'X2': (1.15, 7.5)}
        sp = (top, zone_spots('R_WING'), zone_spots('R_CORNER')); ob = (None, 'X2', 'X4')
    p.start(LINE5, sp[0])
    p.mark('top', 0.0)
    c = p.pass_('O1', 'O2', 1.6, mark='p_wing'); p.zone(1.6, sp[1], catch=c, onball=ob[1])
    c = p.pass_('O2', 'O4', r3(c + 2.0), mark='p_corner'); p.zone(p.marks['p_corner'], sp[2], catch=c, onball=ob[2],
                                                                   react={'X3': 0.0} if kind == '122' else None)
    return reg(p, end=c + 2.4)


# ------------------------------------------------------------------------- CH3: top and wings
def rot():
    """top -> right wing -> top -> left wing -> top"""
    p = Play122('e2al43-rot', 'E2AL-043 ch3: top and wings (ball pressure, gaps, interior, weak side)', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-2.75, 3.6)}, Z('TOP'))
    p.mark('top', 0.0)
    c = p.pass_('O1', 'O2', 1.4, mark='p_wing'); p.zone(1.4, 'R_WING', catch=c, onball='X3')
    c = p.pass_('O2', 'O1', r3(c + 1.8), mark='p_back'); p.zone(p.marks['p_back'], 'TOP', catch=c, onball='X1')
    c = p.pass_('O1', 'O3', r3(c + 1.4), mark='p_lwing'); p.zone(p.marks['p_lwing'], 'L_WING', catch=c, onball='X2')
    p.move('O5', r3(p.marks['p_lwing'] + 0.2), [(-3.6, 2.7)], 'jog', tag='post up')
    c = p.pass_('O3', 'O1', r3(c + 1.8), mark='p_back2'); p.zone(p.marks['p_back2'], 'TOP', catch=c, onball='X1')
    p.move('O5', r3(p.marks['p_back2'] + 0.2), [(-2.75, 3.6)], 'jog')
    return reg(p, end=c + 1.8)


# ------------------------------------------------------------------------- CH4: the corners
CSET = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (3.0, 3.0)}
CZ = {**CORNER, 'X5': (3.05, 2.05)}      # the post is on the block: X5 stays home on its baseline side / high side


def corner(mode):
    """wing -> corner. good: X3 follows the ball down under control, X5 stays home with the post, X1 drops to the wing
    (no pass back), X2 sinks, X4 rim -> nothing, the ball is reset. wild: X3 flies past high, baseline drive, X5 has to
    leave the post -> dump-off layup. late: X3 waits for the catch -> open corner three."""
    p = Play122(f'e2al43-c4-{mode}', f'E2AL-043 ch4: corner coverage ({mode})', concept=C)
    p.start(CSET, {**WING, 'X5': (2.5, 2.3)}, ball='O2')
    t = 0.8
    c = p.pass_('O2', 'O4', t, mark='p_corner')
    if mode == 'good':
        p.zone(t, CZ, catch=c, onball='X3', react={'X3': 0.0})
        p.mark('closeout', c)
        p.act('X3', {'type': 'closeout', 'face': 'O4', 'from': r3(c - 0.1), 'to': r3(c + 1.6)})
        p.move('O2', r3(c + 0.1), [(5.4, 7.6)], 'adjust', tag='denied')
        tb = r3(c + 2.0)
        p.move('O1', r3(tb - 1.0), [(2.2, 8.3)], 'jog', tag='help the corner')
        c2 = p.pass_('O4', 'O1', tb, style='overhead', arc=3.0, mark='p_out')
        p.zone(tb, {**Z('R_SLOT'), 'X1': (1.75, 7.35)}, catch=c2, onball='X1', react={'X1': 0.55})
        return reg(p, end=c2 + 1.8)
    if mode == 'late':
        p.zone(t, CZ, catch=c, only={'X1', 'X2', 'X4', 'X5'})
        p.zone(t, {'X3': (5.75, 2.5)}, only={'X3'}, react={'X3': 0.85}, kinds={'X3': 'run'})
        p.mark('late', c)
        p.claim(type='open', player='O4', at='p_corner_c', min=2.4, says='the late wing: open corner three')
        p.shot('O4', r3(c + 0.6), three=True)
        return reg(p)
    # wild: X3 sprints at the shooter's top shoulder and flies by; baseline drive; X5 leaves the post
    p.zone(t, CZ, catch=c, only={'X1', 'X2', 'X4', 'X5'})
    p.move('X3', r3(t + 0.05), [(5.7, 3.1), (6.75, 2.15)], 'run', tag='flyby')
    p.mark('flyby', r3(c + 0.2))
    d0 = r3(c + 0.35)
    d1 = p.dribble('O4', d0, r3(d0 + 1.05), [(6.2, 0.8), (4.4, 0.75)], kind='jog', mark='drive')
    p.move('X5', r3(d0 + 0.35), [(3.4, 0.6)], 'run', tag='help')
    p.move('O5', r3(d0 + 0.5), [(1.75, 2.3)], 'cut', tag='dive')
    tp = r3(d1 + 0.05)
    c2 = p.pass_('O4', 'O5', tp, style='bounce', fl=0.45, mark='p_dump')
    p.move('X4', r3(tp + 0.1), [(-0.3, 2.5)], 'shuffle', tag='late')
    p.claim(type='open', player='O5', at='p_dump_c', min=1.0, says='X5 left the post: dump-off layup')
    p.layup('O5', c2, finish=(0.55, 1.4), v_gather=1.6)
    return reg(p)


# ------------------------------------------------------------------------- CH5: high post
HPSET = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-2.75, 3.9)}


def hp_deny():
    """ball on the wing, the big flashes: X1 drops onto the high post, the wings pinch, the lows stay home -> no entry"""
    p = Play122('e2al43-c5-deny', 'E2AL-043 ch5: discourage the high-post entry', concept=C)
    p.start(HPSET, WING, ball='O2')
    p.move('O5', 0.5, [(-2.5, 5.0), (-1.4, 5.85), (0.3, 6.05)], 'jog', tag='flash')
    p.mark('flash', 0.5)
    p.zone(0.55, {'X1': (1.0, 6.45), 'X2': (-1.4, 4.9)}, only={'X1', 'X2'}, react={'X1': 0.05, 'X2': 0.1})
    p.mark('drop', 1.2)
    t = 2.4
    c = p.pass_('O2', 'O1', t, mark='p_back')
    p.zone(t, 'TOP', catch=c, onball='X1')
    p.move('O5', r3(t + 0.3), [(-2.75, 4.6)], 'adjust')
    return reg(p, end=c + 1.6)


def hp(kind):
    """the ball gets into the high post from the top: X1 pressures, the wings pinch, the lows wall up the rim. Then:
    hilo (the big at the block gets the high-low pass, the low meets it) or kick (out to the wing, X3 closes out short)"""
    p = Play122(f'e2al43-c5-{kind}', f'E2AL-043 ch5: high-post catch -> {kind}', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': (2.9, 2.6), 'O5': (-2.75, 4.4)}, Z('TOP'), ball='O1')
    p.move('O5', 0.3, [(-1.3, 5.65), (-0.15, 6.05)], 'cut', tag='flash')
    t = r3(p.m['O5'].t - 0.2)
    c = p.pass_('O1', 'O5', t, fl=0.42, mark='p_hp')
    p.zone(t, 'HIGH_POST', catch=c, onball='X1', over={'X5': (1.5, 2.5), 'X1': (0.15, 6.95)}, react={'X1': 0.0})
    p.mark('catch', c)
    p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(c + 0.05), 'to': r3(c + 0.7)})
    t2 = r3(c + 1.1)
    if kind == 'hilo':
        p.move('O4', r3(c + 0.2), [(2.72, 1.75)], 'cut', tag='seal')
        c2 = p.pass_('O5', 'O4', t2, style='bounce', fl=0.5, mark='p_hilo')
        p.zone(t2, {'X5': (1.85, 2.0), 'X4': (-0.2, 1.9), 'X1': (0.75, 6.75)}, catch=c2, onball='X5',
               only={'X5', 'X4', 'X1'}, react={'X5': 0.0, 'X4': 0.05}, kinds={'X5': 'shuffle'})
        p.mark('meet', c2)
        tb = r3(c2 + 1.4)
        c3 = p.pass_('O4', 'O2', tb, mark='p_out')
        p.zone(tb, 'R_WING', catch=c3, onball='X3')
        return reg(p, end=c3 + 1.6)
    c2 = p.pass_('O5', 'O2', t2, mark='p_kick')
    p.zone(t2, 'R_WING', catch=c2, onball='X3', react={'X3': 0.0}, over={'X5': (2.3, 2.0)})
    p.act('X3', {'type': 'closeout', 'face': 'O2', 'from': r3(c2 - 0.1), 'to': r3(c2 + 1.4)})
    p.mark('closeout', c2)
    tb = r3(c2 + 1.6)
    c3 = p.pass_('O2', 'O1', tb, mark='p_back')
    p.zone(tb, 'TOP', catch=c3, onball='X1')
    p.move('O5', r3(tb + 0.2), [(-2.75, 4.6)], 'adjust')
    return reg(p, end=c3 + 1.6)


# ------------------------------------------------------------------------- CH6: reversal speed + skip
def reversal(fast):
    """wing -> top -> other wing. fast: they leave on the pass and arrive with the catch. slow: they wait -> open."""
    p = Play122('e2al43-c6-' + ('fast' if fast else 'slow'), 'E2AL-043 ch6: reversal, ' + ('on the pass' if fast else 'waiting for the catch'), concept=C)
    p.start(LINE5, WING, ball='O2')
    c = p.pass_('O2', 'O1', 0.6, mark='p_rev1')
    if fast:
        p.zone(0.6, 'TOP', catch=c, onball='X1')
        c = p.pass_('O1', 'O3', r3(c + 0.4), min_hold=0.85, mark='p_rev2')
        p.zone(p.marks['p_rev2'], 'L_WING', catch=c, onball='X2', react={'X2': 0.0, 'X1': 0.05, 'X4': 0.08, 'X5': 0.1, 'X3': 0.08})
        p.mark('arrive', c)
        t = r3(c + 1.4)
        c2 = p.pass_('O3', 'O1', t, mark='p_back')
        p.zone(t, 'TOP', catch=c2, onball='X1')
        return reg(p, end=c2 + 1.4)
    p.zone(0.6, 'TOP', catch=c, react={x: (c - 0.6) + 0.55 for x in ('X1', 'X2', 'X3', 'X4', 'X5')}, only={'X1', 'X3', 'X4', 'X5'})
    t = r3(c + 0.4)
    c = p.pass_('O1', 'O3', t, min_hold=0.85, mark='p_rev2')
    p.zone(t, 'L_WING', catch=c, onball='X2', react={x: (c - t) + 0.95 for x in ('X1', 'X2', 'X3', 'X4', 'X5')})
    p.claim(type='open', player='O3', at='p_rev2_c', min=2.4, says='the rotation waited for the catch')
    p.shot('O3', r3(c + 0.85), three=True)
    return reg(p)


def skip():
    """left wing -> skip to the right wing: X3 (sunk at the free-throw line) closes out short, everybody slides"""
    p = Play122('e2al43-c6-skip', 'E2AL-043 ch6: the skip pass (weak-side wing closes out short)', concept=C)
    p.start(LINE5, Z('L_WING'), ball='O3')
    t = 1.0
    c = p.pass_('O3', 'O2', t, style='overhead', arc=3.0, mark='p_skip')  # V2 C-043-1: arc 3.6 peaked 4.2 m
    p.zone(t, {**WING, 'X3': (4.35, 6.3)}, catch=c, onball='X3', react={'X3': 0.0})
    p.act('X3', {'type': 'closeout', 'face': 'O2', 'from': r3(c - 0.1), 'to': r3(c + 1.5)})
    p.mark('closeout', c)
    tb = r3(c + 1.7)
    c2 = p.pass_('O2', 'O1', tb, mark='p_back')
    p.zone(tb, 'TOP', catch=c2, onball='X1')
    return reg(p, end=c2 + 1.6)


# ------------------------------------------------------------------------- CH7: overload
OVSET = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': 'R_SHORT'}
OV_WING = {**WING, 'X5': (3.35, 1.8), 'X4': (0.55, 2.0)}       # the ball-side low already shades the short corner
OV_GOOD = {**CORNER, 'X3': (6.1, 1.75), 'X5': (3.65, 1.65), 'X4': (2.2, 2.05), 'X1': (4.05, 5.5), 'X2': (-0.3, 2.9)}


def overload(good):
    """wing, corner and short corner on one side. good: X3 corner, X5 meets the short corner, X4 crosses to the
    ball-side post, X1 covers the wing, X2 sinks to the rim -> back out, the weak-side shooter is the price.
    bad: X4 stays on the weak side -> short-corner layup"""
    p = Play122('e2al43-c7-' + ('good' if good else 'bad'), 'E2AL-043 ch7: defending the overload (' + ('good' if good else 'wrong') + ')', concept=C)
    p.start(OVSET, OV_WING, ball='O2')
    t = 0.9
    c = p.pass_('O2', 'O4', t, mark='p_corner')
    if good:
        p.zone(t, OV_GOOD, catch=c, onball='X3', react={'X3': 0.0})
        p.mark('front', c + 0.3)
        tb = r3(c + 1.8)
        c2 = p.pass_('O4', 'O2', tb, mark='p_back')
        p.zone(tb, {'X1': (4.4, 6.3), 'X3': (5.3, 3.4)}, catch=c2, onball='X1', only={'X1', 'X3'}, react={'X1': 0.0})
        p.claim(type='open', player='O3', at='p_back_c', min=3.0, says='the price: the weak side stays thin')
        return reg(p, end=c2 + 1.8)
    p.zone(t, {**OV_GOOD, 'X4': (-0.9, 2.0), 'X5': (2.4, 2.9), 'X2': (-1.3, 3.5)}, catch=c, onball='X3', react={'X3': 0.0})
    p.mark('stays', c + 0.3)
    t2 = r3(c + 0.7)
    p.move('O5', r3(t2 - 0.3), [(3.9, 0.9)], 'adjust')
    c2 = p.pass_('O4', 'O5', t2, style='bounce', fl=0.42, mark='p_sc')
    p.move('X4', r3(t2 + 0.6), [(0.9, 3.15)], 'run', tag='late')
    p.claim(type='open', player='O5', at='p_sc_c', min=1.4, says='X4 stayed on the weak side: short-corner layup')
    p.layup('O5', c2, finish=(0.75, 1.3), v_gather=1.8)
    return reg(p)


# ------------------------------------------------------------------------- CH8: rebounding
def rebound(good):
    """corner three, X3 in the corner. good: X3 contests and boxes the shooter, X5 boxes the post, X2 (sunk in the
    paint) takes the weak-side crasher, X4 holds the rim side and rebounds, X1 long; outlet. bad: nobody boxes out."""
    p = Play122('e2al43-c8-' + ('reb' if good else 'nobox'), 'E2AL-043 ch8: ' + ('box out, rebound, outlet' if good else 'mistake: no box-out'), concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (2.95, 2.9)}, CZ, ball='O4')
    rel = 0.9
    rim = p.miss('O4', rel, hit=0.1, hitLat=-0.35, three=True)
    p.contested()
    p.move('O3', r3(rel + 0.05), [(-3.6, 4.6), (-3.3, 4.0)], 'cut', tag='crash')
    p.move('O5', r3(rel + 0.1), [(2.5, 2.95)], 'jog', tag='crash')
    p.move('O2', r3(rel + 0.2), [(4.8, 4.9)], 'jog', tag='crash')
    for o in ('O3', 'O5', 'O2'):
        p.act(o, {'type': 'crash', 'face': 'rim', 'from': r3(rel + 0.2), 'to': r3(rim + 0.5)})
    if good:
        t0 = r3(rel + 0.12)
        p.boxout('X2', 'O3', r3(rel + 0.05), r3(rim + 0.35), kind='run')
        p.boxout('X5', 'O5', t0, r3(rim + 0.35))
        p.move('X1', r3(t0 + 0.2), [(3.1, 4.7)], 'shuffle', tag='long')
        p.act('X3', {'type': 'face', 'face': 'O4', 'from': r3(rim - 0.5), 'to': r3(rim + 0.4)})
        p.mark('find', t0)
        arr = p.move('X4', r3(rim + 0.05), [(-0.2, 1.95)], 'adjust')
        catch = r3(max(rim + 0.8, arr - 0.1))
        p.rebound('X4', catch, H=0.42)
        p.mark('secured', catch)
        c = outlet(p, 'X4', 'X1', catch, lane=1)
        for o, q in (('O3', (-4.6, 6.2)), ('O5', (1.0, 6.8)), ('O4', (6.6, 3.4)), ('O1', (0.0, 11.4)), ('O2', (1.6, 9.2))):
            p.move(o, r3(max(p.m[o].t, catch + 0.3)), [q], 'jog', tag='back')
        for x, q in (('X4', (0.3, 6.2)), ('X5', (2.6, 6.4)), ('X2', (-1.6, 9.6)), ('X3', (5.2, 6.4))):
            p.move(x, r3(max(p.m[x].t, c + 0.2)), [q], 'jog', tag='run')
        return reg(p)
    for x in ('X1', 'X2', 'X3', 'X4', 'X5'):
        p.act(x, {'type': 'face', 'face': 'ball', 'from': r3(rel), 'to': r3(rim + 0.5)})
    arr = p.move('O3', r3(p.m['O3'].t + 0.002), [(-1.9, 2.5)], 'cut', tag='crash past')
    catch = r3(max(rim + 0.6, arr - 0.1))
    p.rebound('O3', catch, H=0.45)
    p.claim(type='open', player='O3', at='reb', min=0.75, says='nobody boxed out the weak side')
    return reg(p, end=catch + 1.8)


# ------------------------------------------------------------------------- CH10: mistakes
def m_top():
    """too much top pressure: X1 chases the ball out to 10 m; the high post opens behind; flash, catch, jumper"""
    p = Play122('e2al43-m-top', 'E2AL-043 ch10 mistake: too much top pressure, the high post opens', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-2.75, 3.8)}, Z('TOP'))
    p.dribble('O1', 0.4, 1.6, [(-0.6, 9.9)], kind='jog', mark='retreat')
    p.move('X1', 0.5, [(0.35, 9.3)], 'run', tag='chases')
    p.mark('chase', 1.2)
    p.move('O5', 1.0, [(-1.3, 5.6), (0.1, 6.05)], 'cut', tag='flash')
    t = r3(p.m['O5'].t - 0.25)
    c = p.pass_('O1', 'O5', t, fl=0.42, mark='p_hp')
    p.move('X1', r3(t + 0.75), [(0.45, 7.95)], 'run', tag='late')
    p.claim(type='open', player='O5', at='p_hp_c', min=1.6, says='nobody behind the top defender')
    p.shot('O5', r3(c + 1.1), three=False)
    return reg(p)


def m_gap():
    """open central gaps: the wings sit wide on the wings; the guard drives the gap; X5 has to step up; dump-off"""
    p = Play122('e2al43-m-gap', 'E2AL-043 ch10 mistake: open central gaps', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (3.1, 1.6)},
            {**Z('TOP'), 'X3': (4.5, 6.7), 'X2': (-4.5, 6.7)})
    p.mark('wide', 0.3)
    d0 = 0.8
    d1 = p.dribble('O1', d0, r3(d0 + 1.3), [(1.0, 7.4), (1.3, 4.4)], kind='jog', mark='drive')
    p.move('X1', r3(d0 + 0.2), [(0.4, 6.4)], 'run', tag='beaten')
    p.move('X5', r3(d0 + 0.7), [(1.2, 3.4)], 'shuffle', tag='steps up')
    p.move('O5', r3(d0 + 0.8), [(1.6, 1.3)], 'cut', tag='dive')
    t = r3(d1 + 0.05)
    c = p.pass_('O1', 'O5', t, style='bounce', fl=0.5, mark='p_dump')
    p.move('X4', r3(t + 0.1), [(-0.6, 2.0)], 'shuffle', tag='late')
    p.claim(type='open', player='O5', at='p_dump_c', min=1.0, says='the gap was open: help, dump-off')
    p.layup('O5', c, finish=(0.6, 1.35), v_gather=1.5)
    return reg(p)


def m_base():
    """poor baseline protection: X5 drifts up toward the elbow; the corner drives baseline -> layup"""
    p = Play122('e2al43-m-base', 'E2AL-043 ch10 mistake: poor baseline protection', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-2.75, 3.6)}, {**WING, 'X5': (2.6, 2.6)}, ball='O2')
    t = 0.7
    c = p.pass_('O2', 'O4', t, mark='p_corner')
    p.zone(t, {**CORNER, 'X5': (2.4, 3.9), 'X4': (-0.6, 2.4)}, catch=c, onball='X3', react={'X3': 0.0, 'X5': 0.1})
    p.mark('drift', r3(c))
    d0 = r3(c + 0.45)
    d1 = p.dribble('O4', d0, r3(d0 + 1.3), [(6.3, 0.75), (3.4, 0.7), (1.6, 1.1)], kind='jog', mark='drive')
    p.move('X5', r3(d0 + 0.5), [(2.3, 2.4)], 'run', tag='late')
    p.claim(type='open', player='O4', at='gather', min=1.0, says='the block was empty: baseline layup')
    p.layup('O4', d1, finish=(0.8, 1.3), v_gather=1.5)
    return reg(p)


def m_weak():
    """wrong weak-side rotation: ball on the right wing, X2 stays high on the left wing; O3 cuts behind into the lane
    (the free-throw line spot is empty) -> catch and jumper"""
    p = Play122('e2al43-m-weak', 'E2AL-043 ch10 mistake: weak-side wing stays high', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-2.75, 2.2)}, {**WING, 'X2': (-3.7, 6.4)}, ball='O2')
    p.mark('high', 0.3)
    p.move('O3', 0.6, [(-4.2, 5.2), (-2.7, 4.2), (-1.2, 4.0)], 'cut', tag='cut behind')
    t = r3(p.m['O3'].t - 0.3)
    c = p.pass_('O2', 'O3', t, mark='p_cut')
    p.move('X2', r3(t + 0.5), [(-2.7, 5.5)], 'run', tag='late')
    p.claim(type='open', player='O3', at='p_cut_c', min=1.6, says='the weak-side wing stayed high')
    p.shot('O3', r3(c + 1.0), three=False)
    return reg(p)


# ------------------------------------------------------------------------- CH11: three game possessions
def g1():
    """perimeter circulation: wing, top, skip; everybody moves on the pass; controlled closeout; contested three;
    box out, rebound, outlet"""
    p = Play122('e2al43-g1', 'E2AL-043 ch11 possession 1: perimeter ball circulation', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-2.75, 3.8)}, Z('TOP'))
    c = p.pass_('O1', 'O3', 0.7, mark='p_wing'); p.zone(0.7, 'L_WING', catch=c, onball='X2')
    c = p.pass_('O3', 'O1', r3(c + 0.9), mark='p_rev1'); p.zone(p.marks['p_rev1'], 'TOP', catch=c, onball='X1')
    c = p.pass_('O1', 'O3', r3(c + 0.5), min_hold=0.85, mark='p_rev2'); p.zone(p.marks['p_rev2'], 'L_WING', catch=c, onball='X2')
    t = r3(c + 1.0)
    c = p.pass_('O3', 'O2', t, style='overhead', arc=3.0, mark='p_skip')  # V2 C-043-1: arc 3.6 peaked 4.2 m
    p.zone(t, {**WING, 'X3': (4.35, 6.3)}, catch=c, onball='X3', react={'X3': 0.0})
    p.move('O5', r3(t + 0.2), [(-1.9, 3.0)], 'adjust')
    p.mark('closeout', c)
    rel = r3(c + 0.85)
    rim = p.miss('O2', rel, hit=0.1, hitLat=0.3, three=True)
    p.contested()
    p.act('X3', {'type': 'contest', 'face': 'O2', 'from': r3(rel - 0.1), 'to': r3(rel + 0.6)})
    p.move('O5', r3(rel + 0.1), [(-1.0, 2.6)], 'run', tag='crash')
    p.move('O3', r3(rel + 0.05), [(-3.4, 4.3)], 'cut', tag='crash')
    p.act('O5', {'type': 'crash', 'face': 'rim', 'from': r3(rel + 0.2), 'to': r3(rim + 0.5)})
    t0 = r3(rel + 0.12)
    p.boxout('X4', 'O5', t0, r3(rim + 0.35))
    p.boxout('X2', 'O3', r3(rel + 0.02), r3(rim + 0.35), kind='run')
    p.move('X1', r3(rel + 0.2), [(0.6, 5.4)], 'shuffle', tag='long')
    p.mark('boxout', t0)
    catch = r3(rim + 0.8)
    p.move('X5', r3(rel + 0.4), [(0.95, 1.95)], 'shuffle', tag='finds the ball')
    p.rebound('X5', catch)
    p.mark('secured', catch)
    c = outlet(p, 'X5', 'X1', catch, lane=1)
    return reg(p, end=c + 2.2)


def g2():
    """corner and baseline attack: wing -> corner, X3 follows down (baseline taken), the corner drives baseline anyway,
    X5 is home and walls it, kick out to the wing (X1 there), contested jumper, X4 rebounds"""
    p = Play122('e2al43-g2', 'E2AL-043 ch11 possession 2: corner and baseline attack', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (2.95, 2.9)}, {**Z('TOP'), 'X5': (2.3, 2.3)})
    c = p.pass_('O1', 'O2', 0.6, mark='p_wing'); p.zone(0.6, {**WING, 'X5': (2.4, 2.25)}, catch=c, onball='X3')
    t = r3(c + 0.9)
    c = p.pass_('O2', 'O4', t, mark='p_corner')
    p.zone(t, CZ, catch=c, onball='X3', react={'X3': 0.0})
    p.move('O2', r3(t + 0.3), [(5.4, 7.4)], 'adjust')
    d0 = r3(c + 0.5)
    d1 = p.dribble('O4', d0, r3(d0 + 1.1), [(6.3, 0.85), (5.0, 0.7)], kind='jog', mark='drive')
    p.move('X5', r3(d0 + 0.1), [(4.25, 0.95)], 'shuffle', tag='home: walls the baseline')
    p.move('X3', r3(d0 + 0.05), [(5.6, 1.6)], 'shuffle', tag='trails')
    p.move('O5', r3(d0 + 0.2), [(2.0, 2.7)], 'adjust')
    p.move('X4', r3(d0 + 0.2), [(1.6, 2.1)], 'shuffle', tag='takes the post')
    p.mark('wall', d1)
    t2 = r3(d1 + 0.2)
    c2 = p.pass_('O4', 'O2', t2, mark='p_kick')
    p.zone(t2, {'X1': (4.3, 6.4), 'X3': (4.9, 3.6), 'X5': (2.9, 1.8), 'X4': (0.3, 2.0), 'X2': (-0.7, 4.6)}, catch=c2,
           onball='X1', react={'X1': 0.0})
    p.mark('closeout', c2)
    rel = r3(c2 + 0.9)
    rim = p.miss('O2', rel, hit=0.1, hitLat=-0.25, three=True)
    p.contested()
    p.act('X1', {'type': 'contest', 'face': 'O2', 'from': r3(rel - 0.1), 'to': r3(rel + 0.6)})
    p.boxout('X5', 'O5', r3(rel + 0.2), r3(rim + 0.3))
    catch = r3(rim + 0.8)
    p.move('X4', r3(rim + 0.1), [(0.4, 1.85)], 'adjust')
    p.rebound('X4', catch)
    p.mark('secured', catch)
    return reg(p, end=catch + 1.8)


def g3(good):
    """the overload after an entry: the big runs the baseline to the right short corner. bad: X4 late -> layup.
    good: X4 crosses on the pass, the ball swings back out, contested three, X4 rebounds"""
    p = Play122('e2al43-g3-' + ('good' if good else 'bad'), 'E2AL-043 ch11 possession 3: the overload (' + ('corrected' if good else 'X4 late') + ')', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-4.25, 0.95)}, Z('TOP'))
    p.move('O5', 0.3, [(-2.0, 0.65), (1.0, 0.6), (4.2, 0.95)], 'run', tag='overload')
    c = p.pass_('O1', 'O2', 0.8, mark='p_wing'); p.zone(0.8, OV_WING, catch=c, onball='X3')
    t = r3(c + 1.3)
    c = p.pass_('O2', 'O4', t, mark='p_corner')
    if not good:
        p.zone(t, {**OV_GOOD, 'X4': (-0.9, 2.0), 'X5': (2.4, 2.9), 'X2': (-1.3, 3.5)}, catch=c, onball='X3', react={'X3': 0.0})
        t2 = r3(c + 0.65)
        c2 = p.pass_('O4', 'O5', t2, style='bounce', fl=0.42, mark='p_sc')
        p.move('X4', r3(t2 + 0.6), [(0.9, 3.15)], 'run', tag='late')
        p.claim(type='open', player='O5', at='p_sc_c', min=1.4, says='X4 late: layup')
        p.layup('O5', c2, finish=(0.75, 1.3), v_gather=1.8)
        return reg(p)
    p.zone(t, OV_GOOD, catch=c, onball='X3', react={'X3': 0.0})
    p.mark('front', c + 0.3)
    tb = r3(c + 1.4)
    c2 = p.pass_('O4', 'O2', tb, mark='p_back')
    p.zone(tb, {'X1': (4.4, 6.3), 'X3': (5.3, 3.4)}, catch=c2, onball='X1', only={'X1', 'X3'}, react={'X1': 0.0})
    rel = r3(c2 + 0.6)
    rim = p.miss('O2', rel, hit=0.1, hitLat=-0.3, three=True)
    p.contested()
    p.act('X1', {'type': 'contest', 'face': 'O2', 'from': r3(rel - 0.1), 'to': r3(rel + 0.6)})
    p.move('O3', r3(rel + 0.05), [(-3.5, 4.5)], 'cut', tag='crash')
    p.move('O5', r3(rel + 0.05), [(3.0, 1.05)], 'adjust', tag='crash')
    p.boxout('X2', 'O3', r3(rel + 0.02), r3(rim + 0.35), kind='run')
    p.boxout('X5', 'O5', r3(rel + 0.12), r3(rim + 0.35))
    p.boxout('X1', 'O2', r3(rel + 0.3), r3(rim + 0.35))
    catch = r3(rim + 0.8)
    p.move('X4', r3(rim + 0.1), [(0.7, 1.95)], 'adjust')
    p.rebound('X4', catch)
    p.mark('secured', catch)
    return reg(p, end=catch + 1.8)


if __name__ == '__main__':
    form()
    for k in ('122', '32', '23'):
        compare(k)
    rot()
    for m in ('good', 'wild', 'late'):
        corner(m)
    hp_deny(); hp('hilo'); hp('kick')
    reversal(True); reversal(False); skip()
    overload(True); overload(False)
    rebound(True); rebound(False)
    m_top(); m_gap(); m_base(); m_weak()
    g1(); g2(); g3(False); g3(True)
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(f"{k:22s} {v['duration']:6.2f} s")
