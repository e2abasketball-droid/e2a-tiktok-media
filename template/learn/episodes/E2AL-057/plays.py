#!/usr/bin/env python3
"""E2A LEARN 057 - THE 2-1-2 ZONE DEFENSE: every play of the lesson (game speed; the edit remaps time).

Coach frame (learn/lib/playkit.py): sx = metres right of the basket line as seen from half court, y = metres from the
baseline. Numbering (learn/lib/zone212.py, same as the E2A Learn 2-3): X1 left top, X2 right top, X3 left low,
X4 right low, X5 = THE CENTRAL DEFENDER.

THE E2A LEARN 2-1-2 RULES (one system; table = zone212.ZONE212_R):
  ball top      ball-side top pressures; X5 under the free-throw line (high post); lows on the blocks.
  ball wing     ball-side top closes out; weak top sinks to the free-throw line; X5 slides to the ball-side mid-post;
                ball-side low takes the post; weak low = rim.
  ball corner   the ball-side LOW takes the corner; X5 recovers down to the ball-side block and fronts the post; weak low
                rim; ball-side top cuts the pass back; weak top fills the high post.
  short corner  (V3) X5 plays the ball from the ball-side block, the low stays with the corner, weak low to the
                ball-side rim, weak top sinks into the middle.
  high post     X5 fronts the flash from the ball side; on a catch X5 pressures, the tops dig, the lows stay home;
                high-low = the low on that side meets it; baseline cut = the low bodies the cutter, X5 covers the rim.
  reversal/skip everybody moves while the ball is in the air; on a skip the weak top closes out short, X5 crosses.
  penetration   X5 steps up to stop the ball (ONE helper), everybody else stays in the lanes, then X5 recovers.
  shot          closeout defender boxes the shooter, lows box the blocks, X5 drops to the rim and takes the nearest
                crasher, the weak top takes the long rebound.

  python3 learn/episodes/E2AL-057/plays.py        -> template/tactical/plays/e2al57-*.json  (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import Play, zone_spots, r3  # noqa: E402
from zone212 import Play212, zone212_spots as Z  # noqa: E402
import playkit as _pk  # noqa: E402
# GEV3 remake (25 Dec 2026): the shared corner spot (6.85, 1.25) put the inside foot of the new bodies ON the corner
# three-point line (6.60). Episode-local: corner attackers stand at 7.0 so both feet are behind the line.
_pk.SPOTS.update({'R_CORNER': (7.0, 1.25), 'L_CORNER': (-7.0, 1.25)})

AREAS23 = {'X1': 'left guard', 'X2': 'right guard', 'X3': 'left forward (left corner)', 'X4': 'right forward (right corner)', 'X5': 'centre (rim, high post)'}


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
BASE = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-2.9, 3.3)}
WING = Z('R_WING')
CORNER = Z('R_CORNER')


# ------------------------------------------------------------------------- CH1/CH2: the formation + one ball tour
def form():
    """the base picture, then top -> wing -> top: all five move on every pass"""
    p = Play212('e2al57-form', 'E2AL-057 ch1-2: the 2-1-2 formation (top, wing, back to the top)', concept=C)
    p.start(BASE, Z('TOP'))
    p.mark('top', 0.0)
    t = 3.0
    c = p.pass_('O1', 'O2', t, mark='p_wing'); p.zone(t, 'R_WING', catch=c, onball='X2')
    c = p.pass_('O2', 'O1', r3(c + 2.2), mark='p_back'); p.zone(p.marks['p_back'], 'TOP', catch=c, onball='X2')
    return reg(p, end=c + 2.2)


# ------------------------------------------------------------------------- CH1/CH3/CH9: same offense vs two zones
def compare(kind):
    """the same offense (top -> wing -> corner) against the 2-1-2 (X5 high, drops to the block on the corner pass) and
    the 2-3 of E2AL-002 (X5 lives at the rim)"""
    if kind == '212':
        p = Play212('e2al57-cmp-212', 'E2AL-057: same offense vs the 2-1-2 (the middle starts high)', concept=C)
        sp = (Z('TOP'), Z('R_WING'), CORNER); ob = ('X2', 'X2', 'X4')
    else:
        p = Cmp23('e2al57-cmp-23', 'E2AL-057: same offense vs the 2-3 (E2AL-002 rules)', concept=C)
        top = {**zone_spots('TOP'), 'X1': (-1.6, 7.0), 'X2': (1.6, 7.0)}
        sp = (top, zone_spots('R_WING'), zone_spots('R_CORNER')); ob = (None, 'X2', 'X4')
    p.start(LINE5, sp[0])
    p.mark('top', 0.0)
    c = p.pass_('O1', 'O2', 1.6, mark='p_wing'); p.zone(1.6, sp[1], catch=c, onball=ob[1])
    c = p.pass_('O2', 'O4', r3(c + 2.0), mark='p_corner'); p.zone(p.marks['p_corner'], sp[2], catch=c, onball=ob[2])
    return reg(p, end=c + 2.4)


# ------------------------------------------------------------------------- CH3: the central defender's tour + penetration
def mid():
    """X5 by ball location with a real post to protect: top (under the free-throw line) -> wing (ball-side mid-post) ->
    corner (down to the block, fronts the post; X1 fills the high post)"""
    p = Play212('e2al57-mid', 'E2AL-057 ch3: the central defender by ball location', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-2.8, 3.2)}, Z('TOP'))
    p.mark('top', 0.0)
    c = p.pass_('O1', 'O2', 1.4, mark='p_wing'); p.zone(1.4, 'R_WING', catch=c, onball='X2')
    p.move('O5', r3(c - 0.2), [(0.6, 2.9), (2.75, 2.45)], 'jog', tag='posts up')
    p.mark('wing', r3(c + 1.0))
    t = r3(c + 2.4)
    c = p.pass_('O2', 'O4', t, mark='p_corner')
    drop_front(p, t, c, react={'X4': 0.14})
    p.mark('front', r3(c + 0.6))
    return reg(p, end=c + 2.2)


def pen():
    """penetration support: the top guard drives the right gap; X5 steps up to stop the ball (ONE helper, the lows stay
    home, X1 holds the free-throw line); kick-out to the wing, X2 closes out, X5 recovers to the mid-post"""
    p = Play212('e2al57-pen', 'E2AL-057 ch3: penetration support (one helper), then recover', concept=C)
    p.start(BASE, Z('TOP'))
    d0 = 0.8
    d1 = p.dribble('O1', d0, r3(d0 + 1.25), [(0.6, 8.0), (0.95, 6.8), (0.9, 5.95)], kind='jog', mark='drive')
    p.move('X2', r3(d0 + 0.15), [(1.75, 6.3)], 'shuffle', tag='beaten')
    p.move('X5', r3(d0 + 0.45), [(0.75, 5.0)], 'shuffle', tag='steps up')
    p.move('X1', r3(d0 + 0.5), [(-0.9, 6.2)], 'adjust', tag='holds')
    p.mark('stop', r3(d1 - 0.1))
    t = r3(d1 + 0.15)
    c = p.pass_('O1', 'O2', t, mark='p_kick')
    p.zone(t, {**WING, 'X1': (-0.2, 6.3)}, catch=c, onball='X2', react={'X2': 0.0, 'X5': 0.1})
    p.act('X2', {'type': 'closeout', 'face': 'O2', 'from': r3(c - 0.1), 'to': r3(c + 1.3)})
    p.mark('recover', c)
    p.move('O1', r3(c + 0.2), [(0.2, 8.6)], 'jog', tag='back out')
    return reg(p, end=c + 1.8)


# ------------------------------------------------------------------------- CH4: perimeter (top and wings)
def rot():
    """top -> right wing -> top -> left wing -> top"""
    p = Play212('e2al57-rot', 'E2AL-057 ch4: top and wings (tops and middle as a triangle)', concept=C)
    p.start(BASE, Z('TOP'))
    p.mark('top', 0.0)
    c = p.pass_('O1', 'O2', 1.4, mark='p_wing'); p.zone(1.4, 'R_WING', catch=c, onball='X2')
    c = p.pass_('O2', 'O1', r3(c + 1.8), mark='p_back'); p.zone(p.marks['p_back'], 'TOP', catch=c, onball='X2')
    c = p.pass_('O1', 'O3', r3(c + 1.4), mark='p_lwing'); p.zone(p.marks['p_lwing'], 'L_WING', catch=c, onball='X1')
    p.move('O5', r3(p.marks['p_lwing'] + 0.2), [(-3.4, 3.45)], 'jog', tag='post up')
    c = p.pass_('O3', 'O1', r3(c + 1.8), mark='p_back2'); p.zone(p.marks['p_back2'], 'TOP', catch=c, onball='X1')
    p.move('O5', r3(p.marks['p_back2'] + 0.2), [(-2.75, 3.75)], 'jog')
    return reg(p, end=c + 1.8)


# ------------------------------------------------------------------------- CH5: corners and baseline
CSET = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (2.75, 2.45)}   # V2 (C-057-1): post spot outside the lane
CZ = {**CORNER, 'X5': (3.0, 1.8)}   # V2: the post sits outside the lane (2.75, 2.45); X5 fronts it from the baseline side       # the post is on the block: X5 fronts it on the ball (baseline) side
WING_P = {**WING, 'X4': (3.55, 2.2), 'X5': (1.75, 3.95)}
WING_HP = {**WING, 'X1': (-0.95, 6.35)}
# V3 (owner 20 Dec 2026): short corner = the middle plays the ball (between the receiver at (4.1, 0.95) and the rim), the
# low stays with the corner shooter, the weak low fills the ball-side rim, the weak top sinks into the middle
SHORT_V3 = {'X1': (0.55, 4.25), 'X2': (3.05, 5.35), 'X3': (0.45, 1.95), 'X4': (5.85, 1.6), 'X5': (3.1, 1.25)}
X5_DROP = [(2.0, 3.0), (2.03, 2.2), (2.3, 1.82), (2.72, 1.67), CZ['X5']]   # an arc ~0.78 m around the post   # V2: inside-then-under route around the post  # the big is at the high post: the weak top sinks beside him, not onto him


def drop_front(p, t, c, onball='X4', react=None, t_x5=0.05):
    """the corner rule with a post on the block: everybody settles on CZ, X5 drops AROUND the post (outside, then down)
    to front it on the ball side"""
    rc = {'X4': 0.0}
    rc.update(react or {})
    p.zone(t, CZ, catch=c, onball=onball, only={'X1', 'X2', 'X3', 'X4'}, react=rc)
    p.move('X5', r3(t + t_x5), X5_DROP, 'run', vmax=3.0, tag='drops around the post')


def corner(mode):
    """wing -> corner. good: X4 takes the corner under control, X5 drops and fronts the post, X3 rim, X2 cuts the pass
    back, X1 fills the high post -> nothing, the ball is reset. late: X4 waits for the catch -> open corner three.
    static: X5 stays high -> post catch, layup"""
    p = Play212(f'e2al57-c5-{mode}', f'E2AL-057 ch5: corner coverage ({mode})', concept=C)
    # GEV3 remake (25 Dec): the corner shooter of 'late' stood ON the three-point line (gev2 right foot at 6.59 m, line 6.60):
    # his corner spot moves 0.2 m towards the sideline so both feet are behind the line
    p.start({**CSET, 'O4': (7.05, 1.25)} if mode == 'late' else CSET, WING_P, ball='O2')
    t = 0.8
    c = p.pass_('O2', 'O4', t, mark='p_corner')
    if mode == 'good':
        drop_front(p, t, c)
        p.mark('closeout', c)
        p.act('X4', {'type': 'closeout', 'face': 'O4', 'from': r3(c - 0.1), 'to': r3(c + 1.6)})
        p.mark('front', r3(c + 0.5))
        tb = r3(c + 2.0)
        p.move('O1', r3(tb - 1.0), [(3.0, 8.6)], 'jog', tag='help the corner')
        c2 = p.pass_('O4', 'O1', tb, style='overhead', arc=3.0, mark='p_out')
        p.zone(tb, {**Z('R_SLOT'), 'X2': (1.95, 7.3), 'X4': (3.55, 1.8)}, catch=c2, onball='X2', only={'X1', 'X2', 'X3', 'X4'})
        p.move('X5', r3(tb + 0.1), [(2.3, 1.82), (2.03, 2.2), (1.85, 3.2), (0.9, 4.5)], 'run', vmax=2.5, tag='back to the middle')
        return reg(p, end=c2 + 1.8)
    if mode == 'late':
        p.zone(t, CZ, catch=c, only={'X1', 'X2', 'X3'})
        p.move('X5', r3(t + 0.05), X5_DROP, 'run', vmax=3.0, tag='drops around the post')
        p.zone(t, {'X4': (5.4, 2.0)}, only={'X4'}, react={'X4': 0.85}, kinds={'X4': 'run'})
        p.mark('late', c)
        p.claim(type='open', player='O4', at='p_corner_c', min=2.4, says='the late low: open corner three')
        p.shot('O4', r3(c + 0.6), three=True)
        return reg(p)
    # static: X5 stays at the mid-post; O5 seals on the block; corner -> post, layup
    p.zone(t, {**CZ, 'X5': (1.6, 4.3), 'X4': (5.8, 2.15)}, catch=c, onball='X4', react={'X4': 0.0})
    p.mark('static', r3(c + 0.2))
    p.move('O5', r3(c - 0.2), [(2.68, 2.05)], 'adjust', tag='seals')
    t2 = r3(c + 0.75)
    c2 = p.pass_('O4', 'O5', t2, style='bounce', fl=0.5, mark='p_post')
    p.move('X5', r3(t2 + 0.3), [(1.8, 3.3)], 'run', tag='late')
    p.claim(type='open', player='O5', at='p_post_c', min=1.0, says='the middle stayed high: post catch')
    p.layup('O5', c2, finish=(0.6, 1.4), v_gather=1.5)
    return reg(p)


def short():
    """corner -> short corner (V3, owner review 20 Dec 2026): the MIDDLE (X5) steps out from the ball-side block and plays
    the short corner on the pass, arriving between the receiver and the rim (baseline foot down, no straight line to the
    basket); the ball-side LOW (X4) stays with the corner shooter; X3 slides to the ball-side rim, X1 sinks into the
    middle, X2 holds the pass back to the wing. Kick-out to the wing: X2 closes out, X4 takes the short corner / block,
    X5 recovers to the ball-side mid-post."""
    p = Play212('e2al57-c5-short', 'E2AL-057 ch5: short corner (the middle plays the ball, the low stays in the corner)', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-2.4, 3.0)}, CORNER, ball='O4')
    p.move('O5', 0.3, [(-0.5, 1.0), (2.6, 0.75), (4.1, 0.95)], 'run', tag='baseline run')
    t = r3(p.m['O5'].t + 0.1)
    c = p.pass_('O4', 'O5', t, fl=0.4, mark='p_short')
    p.zone(t, SHORT_V3, catch=c, onball='X5', react={'X5': 0.0, 'X4': 0.05, 'X3': 0.05})
    p.mark('behind', r3(c + 0.7))
    tb = r3(c + 1.8)
    c2 = p.pass_('O5', 'O2', tb, mark='p_out')
    p.zone(tb, {**WING, 'X4': (3.9, 1.85), 'X5': (2.1, 3.5)}, catch=c2, onball='X2')
    return reg(p, end=c2 + 1.6)


# ------------------------------------------------------------------------- CH6: high post, high-low, baseline cut
def hp_deny():
    """ball on the wing, the weak-side big flashes to the high post: X5 fronts it from the ball side -> no entry"""
    p = Play212('e2al57-c6-deny', 'E2AL-057 ch6: the middle fronts the high-post flash', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-2.85, 3.6)}, WING_HP, ball='O2')
    p.move('O5', 0.5, [(-1.2, 5.1), (0.2, 6.1)], 'cut', tag='flash')
    p.mark('flash', 0.5)
    p.move('X5', 0.65, [(0.95, 5.5)], 'shuffle', tag='fronts')
    p.mark('front', 1.4)
    t = 2.4
    c = p.pass_('O2', 'O1', t, mark='p_back')
    p.zone(t, 'TOP', catch=c, onball='X2', over={'X5': (0.3, 4.35)})
    p.move('O5', r3(t + 0.3), [(-1.6, 6.3)], 'adjust')
    return reg(p, end=c + 1.6)


def hp(kind):
    """the ball gets into the high post from the top: X5 pressures, the tops dig, the lows stay home. Then: hilo (the
    big seals at the right block, X4 meets the pass) or kick (out to the wing, X2 closes out short)"""
    p = Play212(f'e2al57-c6-{kind}', f'E2AL-057 ch6: high-post catch -> {kind}', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': (3.3, 3.1), 'O5': (-2.85, 4.0)}, {**Z('TOP'), 'X4': (2.2, 2.3)}, ball='O1')
    p.move('O5', 0.3, [(-1.5, 5.55), (-0.1, 6.1)], 'cut', tag='flash')
    t = r3(p.m['O5'].t - 0.2)
    c = p.pass_('O1', 'O5', t, fl=0.42, mark='p_hp')
    p.zone(t, 'HIGH_POST', catch=c, onball='X5', over={'X5': (0.0, 4.95), 'X1': (-1.0, 7.05), 'X2': (1.0, 7.05)}, react={'X5': 0.0})
    p.mark('catch', c)
    p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(c + 0.05), 'to': r3(c + 0.7)})
    t2 = r3(c + 1.1)
    if kind == 'hilo':
        p.move('O4', r3(c + 0.2), [(2.75, 1.75)], 'cut', tag='seal')
        c2 = p.pass_('O5', 'O4', t2, style='bounce', fl=0.5, mark='p_hilo')
        p.zone(t2, {'X4': (2.0, 1.35), 'X3': (-0.3, 1.9)}, catch=c2, onball='X4', only={'X4', 'X3'},
               react={'X4': 0.0, 'X3': 0.05}, kinds={'X4': 'shuffle'})
        p.mark('meet', c2)
        tb = r3(c2 + 1.4)
        c3 = p.pass_('O4', 'O2', tb, mark='p_out')
        p.zone(tb, {**WING_HP, 'X4': (2.0, 2.4)}, catch=c3, onball='X2')
        return reg(p, end=c3 + 1.6)
    c2 = p.pass_('O5', 'O2', t2, mark='p_kick')
    p.zone(t2, {**WING_HP, 'X5': (1.4, 4.4), 'X4': (3.0, 2.3)}, catch=c2, onball='X2', react={'X2': 0.0})
    p.act('X2', {'type': 'closeout', 'face': 'O2', 'from': r3(c2 - 0.1), 'to': r3(c2 + 1.4)})
    p.mark('closeout', c2)
    tb = r3(c2 + 1.6)
    c3 = p.pass_('O2', 'O1', tb, mark='p_back')
    p.zone(tb, 'TOP', catch=c3, onball='X2')
    p.move('O5', r3(tb + 0.2), [(-1.6, 6.35)], 'adjust')
    return reg(p, end=c3 + 1.6)


def base_cut(good):
    """ball on the right wing, the weak-side corner cuts along the baseline to the right block. good: X3 bodies the
    cutter (stays between him and the rim), X5 drops to cover the rim behind -> no pass, the ball goes back out.
    bad: X3 watches the ball -> bounce pass, layup"""
    p = Play212('e2al57-' + ('c6-cut' if good else 'm-cut'), 'E2AL-057 ' + ('ch6: baseline cut, the low bodies the cutter' if good else 'ch10 mistake: baseline cutter unprotected'), concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': (6.3, 4.6), 'O5': 'L_CORNER'}, WING, ball='O2')
    p.move('O5', 0.6, [(-4.6, 0.85), (-1.6, 0.7), (1.0, 0.85)], 'cut', tag='baseline cut')
    p.mark('cut', 0.6)
    if good:
        p.move('X3', 0.75, [(-0.65, 1.65), (0.35, 1.5)], 'shuffle', tag='bodies the cutter')
        p.move('X5', 1.0, [(0.8, 2.75)], 'shuffle', tag='covers the rim')
        p.mark('body', 1.9)
        t = 2.9
        c = p.pass_('O2', 'O1', t, mark='p_back')
        p.zone(t, 'TOP', catch=c, onball='X2', over={'X3': (-2.0, 2.2)})
        p.move('O5', r3(t + 0.2), [(2.9, 0.9)], 'jog')
        return reg(p, end=c + 1.6)
    p.act('X3', {'type': 'face', 'face': 'ball', 'from': 0.5, 'to': 2.6})
    t = r3(p.m['O5'].t - 0.55)
    c = p.pass_('O2', 'O5', t, style='bounce', fl=0.55, lead=True, mark='p_cut')
    p.move('X3', r3(t + 0.3), [(-0.6, 1.8)], 'run', tag='late')
    p.claim(type='open', player='O5', at='p_cut_c', min=1.0, says='nobody bodied the baseline cutter')
    p.layup('O5', c, finish=(0.6, 1.3), v_gather=1.8)
    return reg(p)


# ------------------------------------------------------------------------- CH7: reversal speed + skip
def reversal(fast):
    """wing -> top -> other wing. fast: they leave on the pass and arrive with the catch. slow: they wait -> open."""
    p = Play212('e2al57-c7-' + ('fast' if fast else 'slow'), 'E2AL-057 ch7: reversal, ' + ('on the pass' if fast else 'waiting for the catch'), concept=C)
    p.start(LINE5, WING, ball='O2')
    c = p.pass_('O2', 'O1', 0.6, mark='p_rev1')
    if fast:
        p.zone(0.6, 'TOP', catch=c, onball='X2')
        c = p.pass_('O1', 'O3', r3(c + 0.4), min_hold=0.85, mark='p_rev2')
        p.zone(p.marks['p_rev2'], 'L_WING', catch=c, onball='X1', react={'X1': 0.0, 'X2': 0.05, 'X3': 0.08, 'X4': 0.1, 'X5': 0.05})
        p.mark('arrive', c)
        t = r3(c + 1.4)
        c2 = p.pass_('O3', 'O1', t, mark='p_back')
        p.zone(t, 'TOP', catch=c2, onball='X1')
        return reg(p, end=c2 + 1.4)
    p.zone(0.6, 'TOP', catch=c, react={x: (c - 0.6) + 0.55 for x in ('X1', 'X2', 'X3', 'X4', 'X5')}, only={'X1', 'X2', 'X3', 'X4', 'X5'})
    t = r3(c + 0.4)
    c = p.pass_('O1', 'O3', t, min_hold=0.85, fl=0.55, mark='p_rev2')
    p.zone(t, 'L_WING', catch=c, onball='X1', react={x: (c - t) + 0.95 for x in ('X1', 'X2', 'X3', 'X4', 'X5')})
    p.claim(type='open', player='O3', at='p_rev2_c', min=2.4, says='the rotation waited for the catch')
    p.shot('O3', r3(c + 0.85), three=True)
    return reg(p)


def skip():
    """left wing -> skip to the right wing: X2 (sunk at the free-throw line) closes out short, X5 crosses the lane,
    everybody slides"""
    p = Play212('e2al57-c7-skip', 'E2AL-057 ch7: the skip pass (weak top closes out short, the middle crosses)', concept=C)
    p.start(LINE5, Z('L_WING'), ball='O3')
    t = 1.0
    c = p.pass_('O3', 'O2', t, style='overhead', arc=3.0, mark='p_skip')
    p.zone(t, {**WING, 'X2': (4.2, 6.25)}, catch=c, onball='X2', react={'X2': 0.0, 'X5': 0.05})
    p.act('X2', {'type': 'closeout', 'face': 'O2', 'from': r3(c - 0.1), 'to': r3(c + 1.5)})
    p.mark('closeout', c)
    tb = r3(c + 1.7)
    c2 = p.pass_('O2', 'O1', tb, mark='p_back')
    p.zone(tb, 'TOP', catch=c2, onball='X2')
    return reg(p, end=c2 + 1.6)


# ------------------------------------------------------------------------- CH8: rebounding
def rebound(good):
    """wing three (X2 closes out). good: X2 boxes the shooter, X4 boxes the right block, X3 the left block, X5 drops to
    the front of the rim and takes the high-post crasher, X1 long; X5 rebounds; outlet.
    bad (wrong jobs): X5 runs out at the shooter too, nobody takes the middle -> putback"""
    p = Play212('e2al57-c8-' + ('reb' if good else 'bad'), 'E2AL-057 ch8: ' + ('box out, rebound, outlet' if good else 'mistake: the middle runs out'), concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': (-4.6, 3.6), 'O4': (3.4, 3.0), 'O5': (-0.9, 5.4)}, {**WING, 'X3': (-1.3, 2.3), 'X4': (2.9, 2.4)}, ball='O2')
    rel = 0.9
    rim = p.miss('O2', rel, hit=0.1, hitLat=0.3, three=True)
    p.contested()
    p.act('X2', {'type': 'contest', 'face': 'O2', 'from': r3(rel - 0.1), 'to': r3(rel + 0.5)})
    p.move('O5', r3(rel + 0.05), [(-0.3, 3.6)], 'cut', tag='crash')
    p.move('O4', r3(rel + 0.1), [(2.6, 2.95)], 'jog', tag='crash')
    p.move('O3', r3(rel + 0.1), [(-3.4, 3.3)], 'jog', tag='crash')
    for o in ('O3', 'O4', 'O5'):
        p.act(o, {'type': 'crash', 'face': 'rim', 'from': r3(rel + 0.2), 'to': r3(rim + 0.5)})
    if good:
        t0 = r3(rel + 0.12)
        p.boxout('X5', 'O5', t0, r3(rim + 0.35), kind='run')
        p.boxout('X4', 'O4', t0, r3(rim + 0.35))
        p.boxout('X3', 'O3', t0, r3(rim + 0.35))
        p.boxout('X2', 'O2', r3(rel + 0.45), r3(rim + 0.35))
        p.move('X1', r3(t0 + 0.2), [(-0.4, 5.9)], 'shuffle', tag='long')
        p.mark('find', t0)
        catch = r3(rim + 0.8)
        p.move('X5', r3(rim + 0.05), [(-0.05, 2.35)], 'adjust')
        p.rebound('X5', catch, H=0.42)
        p.mark('secured', catch)
        c = outlet(p, 'X5', 'X1', catch, lane=-1)
        for o, q in (('O3', (-4.6, 6.2)), ('O5', (-1.0, 6.8)), ('O4', (1.6, 6.4)), ('O1', (0.0, 11.4)), ('O2', (0.8, 10.0))):
            p.move(o, r3(max(p.m[o].t, catch + 0.3)), [q], 'jog', tag='back')
        for x, q in (('X3', (-2.4, 6.6)), ('X4', (4.0, 6.4)), ('X2', (3.6, 9.0)), ('X5', (0.3, 6.0))):
            p.move(x, r3(max(p.m[x].t, c + 0.2)), [q], 'jog', tag='run')
        return reg(p)
    p.move('X5', r3(rel - 0.4), [(3.2, 5.4)], 'run', tag='runs out')
    p.mark('runs', r3(rel))
    for x in ('X1', 'X3', 'X4'):
        p.act(x, {'type': 'face', 'face': 'ball', 'from': r3(rel), 'to': r3(rim + 0.5)})
    arr = p.move('O5', r3(p.m['O5'].t + 0.002), [(0.2, 2.4)], 'cut', tag='crash past')
    catch = r3(max(rim + 0.6, arr - 0.1))
    p.rebound('O5', catch, H=0.45)
    p.claim(type='open', player='O5', at='reb', min=0.75, says='nobody took the middle crasher')
    return reg(p, end=catch + 1.8)


# ------------------------------------------------------------------------- CH10: collapsing
def m_collapse():
    """too much collapsing: the drive from the top; all five sink into the paint; kick-out to the wing -> open three"""
    p = Play212('e2al57-m-collapse', 'E2AL-057 ch10 mistake: everyone collapses on the drive', concept=C)
    p.start(BASE, Z('TOP'))
    d0 = 0.8
    d1 = p.dribble('O1', d0, r3(d0 + 1.25), [(0.6, 8.0), (0.95, 6.8), (0.9, 5.95)], kind='jog', mark='drive')
    p.move('X2', r3(d0 + 0.15), [(1.75, 5.9)], 'run', tag='collapses')
    p.move('X5', r3(d0 + 0.45), [(0.75, 4.95)], 'shuffle', tag='steps up')
    p.move('X1', r3(d0 + 0.4), [(-0.4, 5.6)], 'run', tag='collapses')
    p.move('X4', r3(d0 + 0.5), [(1.5, 3.4)], 'run', tag='collapses')
    p.move('X3', r3(d0 + 0.5), [(-1.2, 3.3)], 'run', tag='collapses')
    p.mark('collapse', r3(d1 - 0.1))
    t = r3(d1 + 0.15)
    c = p.pass_('O1', 'O2', t, mark='p_kick')
    p.move('X2', r3(t + 0.6), [(3.3, 6.25)], 'run', tag='late')
    p.move('O1', r3(c + 0.1), [(0.3, 7.6)], 'jog', tag='back out')   # V2 (SYS-1): the driver leaves the lane after the kick
    p.claim(type='open', player='O2', at='p_kick_c', min=2.4, says='everyone collapsed: open wing three')
    p.shot('O2', r3(c + 0.7), three=True)
    return reg(p)


# ------------------------------------------------------------------------- CH11: three game possessions
def g1():
    """high-post protection: wing entry; O5 flashes, X5 fronts; ball back to the top; second flash, catch; X5 pressures,
    the tops dig, the lows stay home; kick-out, X2 closes out, contested three; box out, X5 rebounds, outlet"""
    p = Play212('e2al57-g1', 'E2AL-057 ch11 possession 1: high-post protection', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (-2.85, 3.6)}, Z('TOP'))
    c = p.pass_('O1', 'O2', 0.7, mark='p_wing'); p.zone(0.7, WING_HP, catch=c, onball='X2')
    p.move('O5', r3(c + 0.1), [(-1.2, 5.1), (0.2, 6.1)], 'cut', tag='flash')
    p.move('X5', r3(c + 0.25), [(0.95, 5.5)], 'shuffle', tag='fronts')
    p.mark('front', r3(c + 1.0))
    t = r3(c + 1.6)
    c = p.pass_('O2', 'O1', t, mark='p_back'); p.zone(t, 'TOP', catch=c, onball='X2', over={'X5': (0.0, 4.5)})
    p.move('O5', r3(t + 0.1), [(-1.3, 6.35)], 'adjust')
    p.move('O5', r3(c + 0.5), [(-0.4, 6.2), (0.0, 6.1)], 'cut', tag='second flash')
    t = r3(p.m['O5'].t - 0.15)
    c = p.pass_('O1', 'O5', t, fl=0.42, mark='p_hp')
    p.zone(t, 'HIGH_POST', catch=c, onball='X5', over={'X5': (0.0, 4.95), 'X1': (-1.0, 7.05), 'X2': (1.0, 7.05)}, react={'X5': 0.0})
    p.mark('catch', c)
    p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(c + 0.05), 'to': r3(c + 0.7)})
    t2 = r3(c + 1.1)
    c2 = p.pass_('O5', 'O2', t2, mark='p_kick')
    p.zone(t2, {**WING_HP, 'X5': (1.4, 4.4)}, catch=c2, onball='X2', react={'X2': 0.0})
    p.mark('closeout', c2)
    rel = r3(c2 + 0.8)
    rim = p.miss('O2', rel, hit=0.1, hitLat=0.3, three=True)
    p.contested()
    p.act('X2', {'type': 'contest', 'face': 'O2', 'from': r3(rel - 0.1), 'to': r3(rel + 0.5)})
    p.move('O5', r3(rel + 0.05), [(0.5, 3.5)], 'cut', tag='crash')
    p.move('O4', r3(rel + 0.1), [(4.6, 2.2)], 'jog', tag='crash')
    p.boxout('X5', 'O5', r3(rel + 0.1), r3(rim + 0.35), kind='run')
    p.boxout('X4', 'O4', r3(rel + 0.1), r3(rim + 0.35))
    p.mark('boxout', r3(rel + 0.1))
    catch = r3(rim + 0.8)
    p.move('X5', r3(rim + 0.05), [(0.3, 2.3)], 'adjust')
    p.rebound('X5', catch)
    p.mark('secured', catch)
    c = outlet(p, 'X5', 'X1', catch, lane=-1)
    return reg(p, end=c + 2.2)


def g2():
    """corner and baseline attack: wing -> corner, X4 takes the corner (baseline taken), the corner drives baseline anyway,
    X4 cuts it off and X5 is home on the block; kick out to the wing (X2), contested three, X5 rebounds"""
    p = Play212('e2al57-g2', 'E2AL-057 ch11 possession 2: corner and baseline attack', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': (2.75, 2.45)}, {**Z('TOP'), 'X4': (3.35, 1.7)})
    c = p.pass_('O1', 'O2', 0.6, mark='p_wing'); p.zone(0.6, WING_P, catch=c, onball='X2')
    t = r3(c + 0.9)
    c = p.pass_('O2', 'O4', t, mark='p_corner')
    drop_front(p, t, c)
    p.move('O2', r3(t + 0.3), [(5.3, 7.4)], 'adjust')
    d0 = r3(c + 0.5)
    d1 = p.dribble('O4', d0, r3(d0 + 1.0), [(6.35, 0.85), (5.2, 0.7)], kind='jog', mark='drive')
    p.move('X4', r3(d0 + 0.05), [(5.0, 1.45)], 'shuffle', tag='cuts it off')
    p.move('X5', r3(d0 + 0.15), [(3.1, 1.55)], 'shuffle', tag='home on the block')
    p.move('O5', r3(d0 + 0.2), [(2.85, 3.2)], 'adjust')
    p.move('X3', r3(d0 + 0.2), [(1.75, 2.45)], 'shuffle', tag='takes the post')
    p.mark('wall', d1)
    t2 = r3(d1 + 0.2)
    c2 = p.pass_('O4', 'O2', t2, mark='p_kick')
    p.zone(t2, {'X2': (4.3, 6.35), 'X4': (5.0, 2.6), 'X5': (2.75, 2.2), 'X3': (0.6, 2.0), 'X1': (0.2, 5.6)}, catch=c2,
           onball='X2', react={'X2': 0.0})
    p.mark('closeout', c2)
    rel = r3(c2 + 0.9)
    rim = p.miss('O2', rel, hit=0.1, hitLat=-0.25, three=True)
    p.contested()
    p.act('X2', {'type': 'contest', 'face': 'O2', 'from': r3(rel - 0.1), 'to': r3(rel + 0.6)})
    p.boxout('X3', 'O5', r3(rel + 0.2), r3(rim + 0.3))
    catch = r3(rim + 0.8)
    p.move('X5', r3(rim + 0.1), [(2.2, 1.75)], 'adjust')
    p.rebound('X5', catch)
    p.mark('secured', catch)
    return reg(p, end=catch + 1.8)


def g3(good):
    """rapid reversal: right wing -> top -> left wing quickly, then a skip back to the right wing while the big posts up
    on the right block. bad: X5 stays on the old (left) side -> post catch, layup. good: X5 crosses with the pass,
    X2 closes out short, contested three, X5 rebounds"""
    p = Play212('e2al57-g3-' + ('good' if good else 'bad'), 'E2AL-057 ch11 possession 3: rapid reversal (' + ('corrected' if good else 'the middle stays') + ')', concept=C)
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': (6.6, 3.6), 'O5': (-2.85, 3.3)}, WING, ball='O2')
    c = p.pass_('O2', 'O1', 0.6, mark='p_rev1'); p.zone(0.6, 'TOP', catch=c, onball='X2')
    c = p.pass_('O1', 'O3', r3(c + 0.3), min_hold=0.85, mark='p_rev2'); p.zone(p.marks['p_rev2'], 'L_WING', catch=c, onball='X1')
    p.move('O5', r3(c - 0.2), [(-2.0, 1.6), (-0.6, 0.95), (1.4, 0.95), (2.8, 1.55)], 'run', tag='posts up right')
    t = r3(c + 0.9)
    c = p.pass_('O3', 'O2', t, style='overhead', arc=3.0, mark='p_skip')
    if not good:
        p.zone(t, {**WING, 'X2': (3.85, 6.0), 'X5': (-1.4, 4.0), 'X4': (4.4, 2.7)}, catch=c, onball='X2', react={'X2': 0.0, 'X5': 0.3})
        p.mark('stays', r3(c + 0.2))
        t2 = r3(c + 0.6)
        c2 = p.pass_('O2', 'O5', t2, style='bounce', fl=0.5, mark='p_post')
        p.move('X4', r3(t2 + 0.4), [(3.6, 1.6)], 'run', tag='late')
        p.claim(type='open', player='O5', at='p_post_c', min=1.0, says='the middle stayed on the old side: post catch')
        p.layup('O5', c2, finish=(0.6, 1.4), v_gather=1.5)
        return reg(p)
    p.zone(t, {**WING, 'X2': (4.2, 6.25), 'X5': (2.35, 2.3)}, catch=c, onball='X2', react={'X2': 0.0, 'X5': 0.0})
    p.mark('cross', r3(c + 0.2))
    rel = r3(c + 0.9)
    rim = p.miss('O2', rel, hit=0.1, hitLat=0.25, three=True)
    p.contested()
    p.act('X2', {'type': 'contest', 'face': 'O2', 'from': r3(rel - 0.1), 'to': r3(rel + 0.6)})
    p.move('O3', r3(rel + 0.05), [(-3.5, 4.2)], 'cut', tag='crash')
    p.boxout('X5', 'O5', r3(rel + 0.1), r3(rim + 0.35))
    p.boxout('X1', 'O3', r3(rel + 0.2), r3(rim + 0.35), kind='run')
    catch = r3(rim + 0.8)
    p.move('X3', r3(rim + 0.1), [(-0.2, 1.95)], 'adjust')
    p.rebound('X3', catch)
    p.mark('secured', catch)
    return reg(p, end=catch + 1.8)


if __name__ == '__main__':
    form()
    for k in ('212', '23'):
        compare(k)
    mid(); pen(); rot()
    for m in ('good', 'late', 'static'):
        corner(m)
    short()
    hp_deny(); hp('hilo'); hp('kick')
    base_cut(True); base_cut(False)
    reversal(True); reversal(False); skip()
    rebound(True); rebound(False)
    m_collapse()
    g1(); g2(); g3(False); g3(True)
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(f"{k:22s} {v['duration']:6.2f} s")
