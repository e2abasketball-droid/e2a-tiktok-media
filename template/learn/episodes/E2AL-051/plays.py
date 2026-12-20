#!/usr/bin/env python3
"""E2A LEARN 051 - HOW TO ATTACK A 1-2-2 ZONE: every play of the lesson (game speed; the edit remaps time).

Offense view of E2AL-043. The defenders follow the E2AL-043 rules unchanged (learn/lib/zone122.py, one system):
  ball top/slot  X1 on the ball, ball-side wing a step up, weak wing sinks to the elbow, lows on the blocks.
  ball wing      ball-side wing closes out, X1 sinks to the ball-side elbow, weak wing to the free-throw line,
                 ball-side low takes the post, weak low = rim.
  ball corner    the ball-side WING follows the ball down, BOTH lows stay home, X1 drops to the wing, weak wing sinks
                 into the paint.
  high post      X1 drops onto it, the wings pinch, the lows stay home.
Numbering (zone122 / zone32 / press122): X1 top, X2 LEFT wing, X3 RIGHT wing, X4 LEFT low, X5 RIGHT low (coach frame:
sx = metres right of the basket line seen from half court, y = metres from the baseline).

THE OFFENSE (one alignment, "two guards against one top defender"): O1 right slot, O2 left slot, O5 high post,
O3 right corner, O4 the baseline runner (left short corner). Every read in the lesson is a reaction of that zone:
  ch3  slot-to-slot: X1 must slide across; dribble into the gap, two defenders come, pass behind them (high post).
  ch4  reversal into the far-slot gap: nobody comes = shot; the wing steps up = corner; the low steps up = drop-off.
  ch5  ball to the corner: the wing runs down, X1 fills the wing; runner to the short corner + post seal; X1 gone
       from the middle = high-post flash and high-low.
  ch6  high-post catch: X1 stays behind = shot; a low steps up = bounce pass behind; the wing pinches = corner;
       the weak side sinks = far slot.
  ch7  overload (slot, wing, corner, short corner): the weak wing sinks into the paint; swing + skip = long closeout.
Taught mistakes are written explicitly (over= / react=) so the base rule never changes silently.

  python3 learn/episodes/E2AL-051/plays.py        -> template/tactical/plays/e2al51-*.json  (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3  # noqa: E402
from zone122 import Play122, zone122_spots as Z  # noqa: E402

ALL = {}
C = 'e2a-learn-offense'


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def ready(p, o, frm, t0, t1):
    p.act(o, {'type': 'catchReady', 'face': frm, 'from': r3(t0 - 0.3), 'to': r3(t1 + 0.04)})


def face(p, o, t0, t1, what='rim'):
    p.act(o, {'type': 'face', 'face': what, 'from': r3(t0), 'to': r3(t1)})


def contest(p, x, o, t0, t1):
    p.act(x, {'type': 'contest', 'face': o, 'from': r3(t0), 'to': r3(t1)})


HP = (0.15, 6.05)   # V2 C-051-1: high post above the free-throw line (was 5.35, inside the lane)
BASE = {'O1': 'R_SLOT', 'O2': 'L_SLOT', 'O5': HP, 'O3': 'R_CORNER', 'O4': 'L_SHORT'}
GAPSET = {'O1': (2.6, 8.7), 'O2': 'L_SLOT', 'O5': (2.95, 1.15), 'O3': 'R_CORNER', 'O4': 'L_SHORT'}
SLOT_R = Z('R_SLOT')
SLOT_L = Z('L_SLOT')
CORNER = Z('R_CORNER')
WING = Z('R_WING')


# ------------------------------------------------------------------------- CH1/CH2: the alignment
def form():
    """two guards in the slots, high post, right corner, baseline runner; slot -> slot -> slot: X1 slides every time"""
    p = Play122('e2al51-form', 'E2AL-051 ch1-2: two guards against one top defender (slot to slot)', concept=C)
    p.start(BASE, SLOT_R)
    p.mark('set', 0.0)
    t = 2.2
    c = p.pass_('O1', 'O2', t, mark='p_l'); p.zone(t, 'L_SLOT', catch=c, onball='X1', react={'X1': 0.0})
    ready(p, 'O2', 'O1', t, c)
    c = p.pass_('O2', 'O1', r3(c + 1.2), mark='p_r'); p.zone(p.marks['p_r'], 'R_SLOT', catch=c, onball='X1', react={'X1': 0.0})
    ready(p, 'O1', 'O2', p.marks['p_r'], c)
    return reg(p, end=c + 2.0)


def crowd():
    """overcrowded: four attackers on one side, nobody in the corners; X3 guards two of them, the lows do nothing"""
    p = Play122('e2al51-crowd', 'E2AL-051 ch2/ch8: overcrowded alignment, empty corners', concept=C)
    p.start({'O1': 'R_SLOT', 'O2': (5.0, 7.1), 'O3': (3.9, 4.6), 'O5': (2.9, 2.75), 'O4': (-2.4, 8.4)},
            {**SLOT_R, 'X5': (2.15, 2.15)})
    p.mark('set', 0.0)
    t = 1.6
    c = p.pass_('O1', 'O2', t, fl=0.42, mark='p_w')
    p.zone(t, {**WING, 'X3': (4.45, 6.0), 'X5': (2.1, 2.0)}, catch=c, onball='X3')
    p.mark('two', c + 0.4)
    t2 = r3(c + 1.6)
    c2 = p.pass_('O2', 'O1', t2, fl=0.42, mark='p_back')
    p.zone(t2, 'R_SLOT', catch=c2, onball='X1', over={'X3': (3.9, 5.75), 'X5': (2.15, 2.15)})
    return reg(p, end=c2 + 1.6)


# ------------------------------------------------------------------------- CH3: the top defender
def top():
    """slot -> slot: X1 slides across (arrives with the catch); back; O1 dribbles into the gap between X1 and X3, both
    come, O5 slides behind them at the high post: open catch behind the first line"""
    p = Play122('e2al51-top', 'E2AL-051 ch3: manipulate the top defender (slide, dribble into the gap, high post)', concept=C)
    p.start({**BASE, 'O5': (-0.6, 6.05)}, SLOT_R)
    t = 1.0
    c = p.pass_('O1', 'O2', t, mark='p_l'); p.zone(t, 'L_SLOT', catch=c, onball='X1', react={'X1': 0.0})
    ready(p, 'O2', 'O1', t, c)
    p.mark('slide', c)
    c = p.pass_('O2', 'O1', r3(c + 1.1), mark='p_r'); p.zone(p.marks['p_r'], 'R_SLOT', catch=c, onball='X1', react={'X1': 0.0})
    ready(p, 'O1', 'O2', p.marks['p_r'], c)
    d0 = r3(c + 0.45)
    d1 = p.dribble('O1', d0, r3(d0 + 1.1), [(3.0, 7.3), (3.05, 6.65)], kind='jog', mark='attack')
    p.move('X1', r3(d0 + 0.15), [(2.15, 6.95)], 'shuffle', tag='stays with the ball')
    p.move('X3', r3(d0 + 0.2), [(3.85, 5.75)], 'shuffle', tag='steps up')
    p.move('X2', r3(d0 + 0.4), [(-1.45, 5.5)], 'adjust')
    p.move('O5', r3(d0 + 0.3), [(0.5, 6.05)], 'jog', tag='behind the first line')
    p.mark('two', d1)
    t2 = r3(d1 + 0.1)
    c2 = p.pass_('O1', 'O5', t2, fl=0.36, mark='p_hp')
    ready(p, 'O5', 'O1', t2, c2)
    p.move('X2', r3(t2 + 0.35), [(-0.3, 5.0)], 'shuffle', tag='late')
    p.claim(type='open', player='O5', at='p_hp_c', min=1.8, says='two on the ball: the high post is free behind them')
    face(p, 'O5', r3(c2 + 0.05), r3(c2 + 1.2))
    return reg(p, end=c2 + 1.8)


# ------------------------------------------------------------------------- CH4: the intermediate gaps
def gap(read):
    """ball in the left slot; reversal to O1, who steps down into the far-slot gap (X1 far, X3 sunk at the elbow).
    shot: nobody comes. corner: X3 steps up, the corner behind him. drop: O1 attacks, X5 steps up, drop-off."""
    p = Play122(f'e2al51-gap-{read}', f'E2AL-051 ch4: the far-slot gap ({read})', concept=C)
    p.start(GAPSET, SLOT_L, ball='O2')
    p.move('O1', 0.45, [(2.6, 8.1)], 'jog', tag='into the gap')
    t = 0.85
    c = p.pass_('O2', 'O1', t, mark='p_gap')
    ready(p, 'O1', 'O2', t, c)
    p.mark('gap', c)
    if read == 'shot':
        p.zone(t, {**SLOT_R, 'X3': (2.3, 5.9)}, catch=c, react={'X1': 0.45, 'X3': 0.7, 'X2': 0.3, 'X4': 0.3, 'X5': 0.3})
        p.claim(type='open', player='O1', at='p_gap_c', min=2.0, says='nobody came: catch and shoot')
        rel = r3(c + 0.55)
        p.shot('O1', rel, three=True)
        p.move('X1', r3(rel - 0.2), [(1.75, 7.25)], 'shuffle', tag='late')
        return reg(p)
    if read == 'corner':
        p.zone(t, {**SLOT_R, 'X3': (1.95, 7.2), 'X1': (0.6, 7.7), 'X5': (2.0, 2.3)}, catch=c, onball='X3',
               react={'X3': 0.0, 'X1': 0.2})
        p.mark('step', c + 0.2)
        t2 = r3(c + 0.75)
        c2 = p.pass_('O1', 'O3', t2, style='overhead', arc=3.0, mark='p_corner')
        ready(p, 'O3', 'O1', t2, c2)
        p.move('X3', r3(t2 + 0.25), [(3.9, 4.7)], 'run', tag='late')
        p.claim(type='open', player='O3', at='p_corner_c', min=2.4, says='the wing stepped up: the corner behind him')
        p.shot('O3', r3(c2 + 0.6), three=True)
        return reg(p)
    # drop: X1 and X3 a beat late; O1 drives the gap, X5 steps up, O5 cuts to the rim
    p.zone(t, {**SLOT_R, 'X3': (2.35, 6.05)}, catch=c, react={'X1': 0.25, 'X3': 0.5})
    d0 = r3(c + 0.3)
    d1 = p.dribble('O1', d0, r3(d0 + 1.05), [(2.1, 6.4), (1.55, 4.6)], kind='jog', mark='drive')
    p.move('X3', r3(d0 + 0.2), [(3.15, 5.0)], 'run', tag='trails')
    p.move('X5', r3(d0 + 0.45), [(1.3, 3.55)], 'shuffle', tag='steps up')
    p.move('O5', r3(d0 + 0.55), [(2.3, 0.95)], 'cut', tag='to the rim')
    p.mark('step', r3(d0 + 0.6))
    tp = r3(d1 + 0.05)
    c2 = p.pass_('O1', 'O5', tp, style='bounce', fl=0.5, mark='p_drop')
    p.move('X4', r3(tp + 0.05), [(-0.35, 1.85)], 'shuffle', tag='late')
    p.move('O1', r3(tp + 0.3), [(1.1, 6.3)], 'jog', tag='clears the lane')   # V2 C-051-1: 3 s
    p.claim(type='open', player='O5', at='p_drop_c', min=1.1, says='the low stepped up: drop-off to the block')
    p.layup('O5', c2, finish=(0.6, 1.35), v_gather=1.5)
    return reg(p)


# ------------------------------------------------------------------------- CH5: corner and baseline
CBSET = {'O1': 'R_SLOT', 'O2': 'L_SLOT', 'O5': HP, 'O3': 'R_CORNER', 'O4': 'L_SHORT'}


# V3 (owner review 20 Dec, 2:21 / 4:11 / 4:55): the RIGHT spacing puts the post UP near the ball-side elbow, ~4.5 m from
# the runner in the short corner, so the ball-side low (X5) cannot guard both: he steps up with the post and the short
# corner opens. (The V2 "seal at the block" stood ~1.8 m from the runner: the same picture as mistake #5.)
ELBOW = (2.7, 5.05)      # just outside the lane line, below the right elbow (2.45, 5.8)
X5_UP = (2.45, 3.7)      # X5 follows the post up: the short corner is empty behind him
X1_HI = (4.3, 6.0)       # X1 fills the wing a step higher (clear of the post at the elbow)


def elbow_post(p, t, c):
    """O5 slides from the high post to the ball-side elbow, X5 follows him up (the low's two problems)"""
    p.move('O5', r3(t + 0.3), [(1.4, 5.7), ELBOW], 'jog', tag='up to the elbow')
    p.move('O1', r3(t + 0.5), [(1.0, 8.6)], 'jog', tag='space')
    p.move('X5', r3(c + 0.3), [X5_UP], 'shuffle', tag='stays with the post')
    p.move('X4', r3(c + 0.3), [(-0.45, 1.95)], 'adjust')


def wing_entry(p, t0=0.5, over=None):
    """O1 dribbles from the slot to the wing (the zone plays the wing: X3 out, X1 to the elbow); returns the pass time
    to the corner (the lane from the wing to the corner is clear of X3)"""
    d1 = p.dribble('O1', t0, r3(t0 + 1.1), [(4.0, 8.2), (5.0, 7.3)], kind='jog', mark='to_wing')
    p.zone(r3(t0 + 0.15), 'R_WING', onball='X3', over=over, react={'X3': 0.1, 'X1': 0.2, 'X2': 0.3, 'X4': 0.35, 'X5': 0.3})
    return r3(d1 + 0.15)


def cbase(read):
    """slot -> corner: X3 runs all the way down, X1 fills the wing (two long trips). sc: the runner fills the short corner,
    the post seals, X5 stays with the post -> short-corner layup. hilo: X1 is out on the wing, the middle is empty: the
    post flashes high, X2 steps up, the high-low goes to the runner sealing at the weak-side block."""
    p = Play122(f'e2al51-cb-{read}', f'E2AL-051 ch5: corner and baseline ({read})', concept=C)
    p.start({**CBSET, 'O5': HP if read == 'sc' else (-1.6, 6.6)}, SLOT_R)
    t = wing_entry(p)
    c = p.pass_('O1', 'O3', t, mark='p_corner')
    ready(p, 'O3', 'O1', t, c)
    if read == 'sc':
        p.zone(t, {**CORNER, 'X5': (2.85, 1.85), 'X1': X1_HI}, catch=c, onball='X3', react={'X3': 0.0})
        p.mark('trip', c)
        p.move('O4', r3(t + 0.1), [(-2.6, 0.6), (0.5, 0.5), (3.6, 0.6), (4.45, 0.85)], 'run', tag='baseline run')
        elbow_post(p, t, c)
        p.mark('choose', r3(c + 1.1))
        t2 = r3(max(c + 1.2, p.m['O4'].t - 0.15))
        c2 = p.pass_('O3', 'O4', t2, style='bounce', fl=0.36, mark='p_sc')
        ready(p, 'O4', 'O3', t2, c2)
        p.claim(type='open', player='O4', at='p_sc_c', min=1.4, says='the low stayed with the post: short corner')
        p.layup('O4', c2, finish=(0.85, 1.25), v_gather=1.6)
        return reg(p)
    # hilo
    p.zone(t, CORNER, catch=c, onball='X3', react={'X3': 0.0})
    p.mark('trip', c)
    p.move('O4', r3(t + 0.2), [(-2.8, 1.3)], 'jog', tag='weak block')
    p.move('O5', r3(c + 0.1), [(-0.4, 6.15), (0.9, 6.05)], 'run', tag='flash')
    p.move('O1', r3(t + 0.4), [(1.4, 8.6)], 'jog', tag='space')
    t2 = r3(p.m['O5'].t - 0.25)
    c2 = p.pass_('O3', 'O5', t2, style='overhead', arc=3.0, mark='p_hp')
    ready(p, 'O5', 'O3', t2, c2)
    p.move('X2', r3(c2 + 0.05), [(0.45, 4.55)], 'shuffle', tag='steps up')
    p.claim(type='open', player='O5', at='p_hp_c', min=1.5, says='the top defender is on the wing: the middle is empty')
    face(p, 'O5', r3(c2 + 0.05), r3(c2 + 0.8))
    p.move('O4', r3(c2 - 0.3), [(-1.75, 1.35)], 'adjust', tag='seal')
    t3 = r3(c2 + 0.75)
    c3 = p.pass_('O5', 'O4', t3, style='bounce', fl=0.5, mark='p_hilo')
    ready(p, 'O4', 'O5', t3, c3)
    p.move('X4', r3(t3 + 0.1), [(0.4, 1.95)], 'shuffle', tag='late')
    p.claim(type='open', player='O4', at='p_hilo_c', min=1.3, says='high-low to the weak-side block')
    p.layup('O4', c3, finish=(-0.3, 1.15), v_gather=1.4)
    return reg(p)


# ------------------------------------------------------------------------- CH6: high-post decisions
def hp(read):
    """slot -> high post (O5 flashes from the left elbow). X1 drops, the wings pinch, the lows stay home. Reads:
    shot (X1 stays behind), low (X4 steps up -> bounce to the runner), kick (X3 pinches -> corner), rev (the weak side
    sinks -> far slot). force = mistake: X1 already sits on the high post, the entry is forced, three collapse."""
    p = Play122(f'e2al51-hp-{read}', f'E2AL-051 ch6: high-post catch ({read})', concept=C)
    p.start({**BASE, 'O5': (-1.6, 6.6)}, SLOT_R)
    if read == 'force':
        p.zone(0.2, {'X1': (0.6, 6.75)}, only={'X1'})
        p.move('O5', 0.5, [(-0.4, 6.15), (0.2, 6.05)], 'jog', tag='flash')
        p.mark('sits', 0.9)
        t = 1.5
        c = p.pass_('O1', 'O5', t, style='bounce', fl=0.5, mark='p_hp')
        p.zone(t, {'X1': (0.5, 6.65), 'X3': (1.2, 5.6), 'X2': (-0.85, 5.6)}, catch=c, only={'X1', 'X2', 'X3'},
               react={'X1': 0.0, 'X2': 0.15, 'X3': 0.1})
        p.mark('collapse', c + 0.3)
        t2 = r3(c + 1.3)
        c2 = p.pass_('O5', 'O2', t2, fl=0.55, mark='p_out')
        p.zone(t2, 'L_SLOT', catch=c2, onball='X1')
        return reg(p, end=c2 + 1.4)
    p.move('O5', 0.4, [(-0.4, 6.15), (0.2, 6.05)], 'cut', tag='flash')
    t = r3(p.m['O5'].t - 0.2)
    c = p.pass_('O1', 'O5', t, fl=0.45, mark='p_hp')
    ready(p, 'O5', 'O1', t, c)
    hz = {**Z('HIGH_POST'), 'X1': (1.05, 7.75)}
    p.zone(t, hz, catch=c, react={'X1': 0.05})
    p.mark('catch', c)
    face(p, 'O5', r3(c + 0.05), r3(c + 0.75))
    t2 = r3(c + 1.05)
    if read == 'shot':
        p.claim(type='open', player='O5', at='p_hp_c', min=1.5, says='X1 stays behind: free-throw-line jumper')
        p.shot('O5', r3(c + 0.9), three=False)
        p.move('X1', r3(c + 0.75), [(0.35, 7.0)], 'shuffle', tag='late')
        return reg(p)
    if read == 'low':
        p.move('X4', r3(c + 0.15), [(0.15, 3.85)], 'shuffle', tag='steps up')
        p.move('O4', r3(c + 0.3), [(-2.6, 1.3), (-1.85, 1.35)], 'cut', tag='behind him')
        p.mark('step', r3(c + 0.5))
        t2 = r3(max(c + 1.05, p.m['O4'].t - 0.2))
        c2 = p.pass_('O5', 'O4', t2, style='bounce', fl=0.5, mark='p_low')
        ready(p, 'O4', 'O5', t2, c2)
        p.move('X5', r3(t2 + 0.2), [(0.4, 1.95)], 'shuffle', tag='late')
        p.claim(type='open', player='O4', at='p_low_c', min=1.2, says='a low stepped up: the block behind him')
        p.layup('O4', c2, finish=(-0.3, 1.15), v_gather=1.4)
        return reg(p)
    if read == 'kick':
        p.move('X3', r3(c + 0.1), [(1.15, 4.95)], 'shuffle', tag='pinches')
        p.mark('pinch', r3(c + 0.4))
        c2 = p.pass_('O5', 'O3', t2, style='overhead', arc=3.0, mark='p_kick')
        ready(p, 'O3', 'O5', t2, c2)
        p.move('X3', r3(t2 + 0.2), [(4.5, 3.6)], 'run', tag='late')
        p.claim(type='open', player='O3', at='p_kick_c', min=2.4, says='the wing pinched: the corner')
        p.shot('O3', r3(c2 + 0.6), three=True)
        return reg(p)
    # rev: the weak side sinks
    p.move('X2', r3(c + 0.1), [(-1.0, 4.45)], 'shuffle', tag='sinks')
    p.mark('sink', r3(c + 0.4))
    c2 = p.pass_('O5', 'O2', t2, mark='p_rev')
    ready(p, 'O2', 'O5', t2, c2)
    p.move('X2', r3(t2 + 0.25), [(-2.5, 6.9)], 'run', tag='late')
    p.claim(type='open', player='O2', at='p_rev_c', min=2.2, says='the weak side sank: the far slot')
    p.shot('O2', r3(c2 + 0.6), three=True)
    return reg(p)


# ------------------------------------------------------------------------- CH7: overload + skip
OVSET = {'O1': 'R_SLOT', 'O3': (5.05, 6.6), 'O4': 'R_CORNER', 'O5': 'R_SHORT', 'O2': (-2.5, 8.5)}
OV_WING = {**WING, 'X5': (3.35, 1.8), 'X4': (0.55, 2.0)}
OV_CORNER = {**CORNER, 'X3': (6.1, 1.75), 'X5': (3.65, 1.65), 'X4': (2.2, 2.05), 'X1': (4.05, 5.5), 'X2': (-0.3, 2.9)}


def overload(kind):
    """slot, wing, corner, short corner on one side. skip: wing -> corner (X2 sinks into the paint) -> back to the wing ->
    skip over the top to O2 on the weak wing: long closeout, open three. weak (mistake): the ball stays on the crowded
    side, contested corner three."""
    p = Play122(f'e2al51-ov-{kind}', f'E2AL-051 ch7: overload ({kind})', concept=C)
    p.start(OVSET, {**SLOT_R, 'X5': (2.6, 1.9)})
    t = 0.8
    c = p.pass_('O1', 'O3', t, mark='p_wing'); p.zone(t, OV_WING, catch=c, onball='X3')
    ready(p, 'O3', 'O1', t, c)
    t = r3(c + 1.0)
    c = p.pass_('O3', 'O4', t, mark='p_corner'); p.zone(t, OV_CORNER, catch=c, onball='X3', react={'X3': 0.0})
    ready(p, 'O4', 'O3', t, c)
    p.mark('shift', r3(c + 0.4))
    p.move('O2', r3(t + 0.2), [(-4.9, 7.0)], 'jog', tag='weak wing')
    if kind == 'weak':
        p.mark('crowded', r3(c + 0.6))
        rel = r3(c + 1.3)
        rim = p.miss('O4', rel, hit=0.12, hitLat=0.3, three=True)
        p.contested()
        contest(p, 'X3', 'O4', r3(rel - 0.1), r3(rel + 0.6))
        reb(p, rim, 'X4', (0.6, 1.95))
        return reg(p, end=rim + 1.6)
    tb = r3(c + 1.2)
    c = p.pass_('O4', 'O3', tb, mark='p_back')
    ready(p, 'O3', 'O4', tb, c)
    p.zone(tb, {'X1': (4.3, 6.15), 'X3': (5.3, 3.4)}, catch=c, onball='X1', only={'X1', 'X3'}, react={'X1': 0.0})
    p.mark('sunk', c)
    ts = r3(c + 0.55)
    c2 = p.pass_('O3', 'O2', ts, style='overhead', arc=3.3, min_hold=0.5, mark='p_skip')
    ready(p, 'O2', 'O3', ts, c2)
    p.zone(ts, {'X2': (-3.5, 5.8), 'X4': (-1.6, 2.2), 'X1': (0.6, 6.6), 'X5': (2.3, 2.1), 'X3': (5.0, 4.8)}, catch=c2,
           onball='X2', react={'X2': 0.55})
    p.claim(type='open', player='O2', at='p_skip_c', min=2.0, says='the long closeout: the skip beat the rotation')
    rel = r3(c2 + 0.4)
    p.shot('O2', rel, three=True)
    contest(p, 'X2', 'O2', r3(rel - 0.05), r3(rel + 0.6))
    return reg(p)


# ------------------------------------------------------------------------- CH8: mistakes (wrong versions)
def reb(p, rim, x='X4', at=(-0.2, 1.95)):
    """a defender secures the rebound of a contested miss (no loose ball at the end of a clip)"""
    p.move(x, r3(rim - 0.6), [at], 'shuffle', tag='rebound')
    catch = r3(rim + 0.8)
    p.rebound(x, catch)
    p.mark('secured', catch)
    return catch


def m_static():
    """standing still: slot -> slot -> slot, nobody else moves, X1 arrives every time; contested slot three"""
    p = Play122('e2al51-m-static', 'E2AL-051 ch8 mistake: standing still', concept=C)
    p.start(BASE, SLOT_R)
    c = p.pass_('O1', 'O2', 0.6, mark='p_l'); p.zone(0.6, 'L_SLOT', catch=c, onball='X1', react={'X1': 0.0})
    c = p.pass_('O2', 'O1', r3(c + 0.9), mark='p_r'); p.zone(p.marks['p_r'], 'R_SLOT', catch=c, onball='X1', react={'X1': 0.0})
    p.mark('waits', c)
    rel = r3(c + 1.0)
    rim = p.miss('O1', rel, hit=0.12, hitLat=-0.3, three=True)
    p.contested()
    contest(p, 'X1', 'O1', r3(rel - 0.1), r3(rel + 0.6))
    reb(p, rim)
    return reg(p, end=rim + 1.6)


def m_perim():
    """passing around the outside: slot, slot, wing, slot; the zone arrives with every catch; contested shot"""
    p = Play122('e2al51-m-perim', 'E2AL-051 ch8 mistake: passing around the outside', concept=C)
    p.start({**BASE, 'O3': (5.05, 6.8)}, SLOT_R)
    c = p.pass_('O1', 'O2', 0.5, mark='p1'); p.zone(0.5, 'L_SLOT', catch=c, onball='X1', react={'X1': 0.0})
    c = p.pass_('O2', 'O1', r3(c + 0.6), mark='p2'); p.zone(p.marks['p2'], 'R_SLOT', catch=c, onball='X1', react={'X1': 0.0})
    c = p.pass_('O1', 'O3', r3(c + 0.6), fl=0.45, mark='p3'); p.zone(p.marks['p3'], {**WING, 'X3': (4.3, 5.85)}, catch=c, onball='X3', react={'X3': 0.0})
    p.mark('arrives', c)
    rel = r3(c + 1.0)
    rim = p.miss('O3', rel, hit=0.12, hitLat=0.3, three=True)
    p.contested()
    contest(p, 'X3', 'O3', r3(rel - 0.1), r3(rel + 0.6))
    reb(p, rim, 'X5', (0.9, 1.95))
    return reg(p, end=rim + 1.6)


def m_base():
    """congested baseline: the runner stops next to the post, both in the right short corner; X5 guards both"""
    p = Play122('e2al51-m-base', 'E2AL-051 ch8 mistake: two players on the same baseline spot', concept=C)
    p.start({**CBSET, 'O5': (2.85, 2.15)}, {**SLOT_R, 'X5': (3.4, 1.35)})
    t = wing_entry(p, over={'X5': (3.5, 1.4)})
    c = p.pass_('O1', 'O3', t, mark='p_corner')
    p.zone(t, {**CORNER, 'X5': (3.55, 1.45)}, catch=c, onball='X3', react={'X3': 0.0})
    p.move('O4', r3(t + 0.1), [(-2.6, 0.6), (0.5, 0.5), (3.6, 0.6), (4.25, 0.8)], 'run', tag='same spot')
    p.mark('both', r3(c + 1.2))
    t2 = r3(c + 1.9)
    c2 = p.pass_('O3', 'O1', t2, fl=0.55, mark='p_out')
    p.zone(t2, 'R_SLOT', catch=c2, onball='X1', over={'X5': (3.3, 1.55)})
    return reg(p, end=c2 + 1.3)


def m_early():
    """the first contested shot: O1 catches at the slot with X1 on him and shoots"""
    p = Play122('e2al51-m-early', 'E2AL-051 ch8 mistake: the first contested shot', concept=C)
    p.start(BASE, SLOT_L, ball='O2')
    c = p.pass_('O2', 'O1', 0.6, mark='p_r'); p.zone(0.6, 'R_SLOT', catch=c, onball='X1', react={'X1': 0.0})
    rel = r3(c + 0.55)
    rim = p.miss('O1', rel, hit=0.12, hitLat=0.25, three=True)
    p.contested()
    contest(p, 'X1', 'O1', r3(rel - 0.1), r3(rel + 0.6))
    p.mark('hand', rel)
    reb(p, rim)
    return reg(p, end=rim + 1.6)


# ------------------------------------------------------------------------- CH9: three game possessions
def g1():
    """the gap: slot -> slot (X1 slides), reversal into the far-slot gap, O1 attacks, X5 steps up, drop-off layup"""
    p = Play122('e2al51-g1', 'E2AL-051 ch9 possession 1: through the intermediate gap', concept=C)
    p.start({**GAPSET, 'O1': 'R_SLOT'}, SLOT_R)
    c = p.pass_('O1', 'O2', 0.7, mark='p_l'); p.zone(0.7, 'L_SLOT', catch=c, onball='X1', react={'X1': 0.0})
    ready(p, 'O2', 'O1', 0.7, c)
    p.move('O1', r3(c + 0.2), [(2.9, 8.9)], 'jog', tag='lift')
    p.move('O1', r3(c + 1.0), [(2.6, 8.1)], 'jog', tag='into the gap')
    t = r3(c + 1.3)
    c = p.pass_('O2', 'O1', t, mark='p_gap')
    ready(p, 'O1', 'O2', t, c)
    p.zone(t, {**SLOT_R, 'X3': (2.35, 6.05)}, catch=c, react={'X1': 0.15, 'X3': 0.45})
    p.mark('gap', c)
    d0 = r3(c + 0.3)
    d1 = p.dribble('O1', d0, r3(d0 + 1.05), [(2.1, 6.4), (1.55, 4.6)], kind='jog', mark='drive')
    p.move('X3', r3(d0 + 0.2), [(3.15, 5.0)], 'run', tag='trails')
    p.move('X5', r3(d0 + 0.45), [(1.3, 3.55)], 'shuffle', tag='steps up')
    p.move('O5', r3(d0 + 0.55), [(2.3, 0.95)], 'cut', tag='to the rim')
    p.mark('step', r3(d0 + 0.6))
    tp = r3(d1 + 0.05)
    c2 = p.pass_('O1', 'O5', tp, style='bounce', fl=0.5, mark='p_drop')
    p.move('X4', r3(tp + 0.05), [(-0.35, 1.85)], 'shuffle', tag='late')
    p.move('O1', r3(tp + 0.3), [(1.1, 6.3)], 'jog', tag='clears the lane')   # V2 C-051-1: 3 s
    p.claim(type='open', player='O5', at='p_drop_c', min=1.1, says='drop-off layup')
    p.layup('O5', c2, finish=(0.6, 1.35), v_gather=1.5)
    return reg(p)


def g2():
    """corner and baseline: slot -> slot -> corner; X3 runs down, X1 fills the wing; runner to the short corner, post
    seals, X5 stays with the post -> short-corner layup"""
    p = Play122('e2al51-g2', 'E2AL-051 ch9 possession 2: corner and baseline', concept=C)
    p.start(CBSET, SLOT_L, ball='O2')
    c = p.pass_('O2', 'O1', 0.7, mark='p_r'); p.zone(0.7, 'R_SLOT', catch=c, onball='X1', react={'X1': 0.0})
    ready(p, 'O1', 'O2', 0.7, c)
    t = wing_entry(p, r3(c + 0.5))
    c = p.pass_('O1', 'O3', t, mark='p_corner')
    ready(p, 'O3', 'O1', t, c)
    p.zone(t, {**CORNER, 'X5': (2.85, 1.85), 'X1': X1_HI}, catch=c, onball='X3', react={'X3': 0.0})
    p.mark('trip', c)
    p.move('O4', r3(t + 0.1), [(-2.6, 0.6), (0.5, 0.5), (3.6, 0.6), (4.45, 0.85)], 'run', tag='baseline run')
    elbow_post(p, t, c)
    p.mark('choose', r3(c + 1.1))
    t2 = r3(max(c + 1.2, p.m['O4'].t - 0.15))
    c2 = p.pass_('O3', 'O4', t2, style='bounce', fl=0.36, mark='p_sc')
    ready(p, 'O4', 'O3', t2, c2)
    p.claim(type='open', player='O4', at='p_sc_c', min=1.4, says='short-corner layup')
    p.layup('O4', c2, finish=(0.85, 1.25), v_gather=1.6)
    return reg(p)


def g3():
    """overload and weak-side reversal: O2 enters to O1, O2 relocates; slot -> wing -> corner (X2 sinks) -> wing -> skip"""
    p = Play122('e2al51-g3', 'E2AL-051 ch9 possession 3: overload and weak-side reversal', concept=C)
    p.start({**OVSET, 'O2': 'L_SLOT', 'O1': (1.2, 8.9)}, SLOT_L, ball='O2')
    p.move('O1', 0.2, [(2.3, 8.55)], 'jog')
    c = p.pass_('O2', 'O1', 0.8, mark='p_r'); p.zone(0.8, {**SLOT_R, 'X5': (2.6, 1.9)}, catch=c, onball='X1', react={'X1': 0.0})
    ready(p, 'O1', 'O2', 0.8, c)
    t = r3(c + 0.9)
    c = p.pass_('O1', 'O3', t, mark='p_wing'); p.zone(t, OV_WING, catch=c, onball='X3')
    ready(p, 'O3', 'O1', t, c)
    p.move('O2', r3(t + 0.3), [(-4.9, 7.0)], 'jog', tag='weak wing')
    t = r3(c + 0.9)
    c = p.pass_('O3', 'O4', t, mark='p_corner'); p.zone(t, OV_CORNER, catch=c, onball='X3', react={'X3': 0.0})
    ready(p, 'O4', 'O3', t, c)
    p.mark('shift', r3(c + 0.4))
    tb = r3(c + 1.0)
    c = p.pass_('O4', 'O3', tb, mark='p_back')
    ready(p, 'O3', 'O4', tb, c)
    p.zone(tb, {'X1': (4.3, 6.15), 'X3': (5.3, 3.4)}, catch=c, onball='X1', only={'X1', 'X3'}, react={'X1': 0.0})
    p.mark('sunk', c)
    ts = r3(c + 0.55)
    c2 = p.pass_('O3', 'O2', ts, style='overhead', arc=3.3, min_hold=0.5, mark='p_skip')
    ready(p, 'O2', 'O3', ts, c2)
    p.zone(ts, {'X2': (-3.5, 5.8), 'X4': (-1.6, 2.2), 'X1': (0.6, 6.6), 'X5': (2.3, 2.1), 'X3': (5.0, 4.8)}, catch=c2,
           onball='X2', react={'X2': 0.55})
    p.claim(type='open', player='O2', at='p_skip_c', min=2.0, says='skip beats the closeout')
    rel = r3(c2 + 0.4)
    p.shot('O2', rel, three=True)
    contest(p, 'X2', 'O2', r3(rel - 0.05), r3(rel + 0.6))
    return reg(p)


if __name__ == '__main__':
    form(); crowd(); top()
    for r in ('shot', 'corner', 'drop'):
        gap(r)
    cbase('sc'); cbase('hilo')
    for r in ('shot', 'low', 'kick', 'rev', 'force'):
        hp(r)
    overload('skip'); overload('weak')
    m_static(); m_perim(); m_base(); m_early()
    g1(); g2(); g3()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(f"{k:22s} {v['duration']:6.2f} s")
