#!/usr/bin/env python3
"""E2A LEARN 008 - HOW TO ATTACK A 3-2 ZONE DEFENSE: every play of the lesson (game speed; the edit remaps time).

ONE 3-2 rotation system (learn/lib/zone32.py, header; repo numbering, shared with E2AL-012): X1 top, X2 LEFT wing,
X3 RIGHT wing, X4 LEFT low, X5 RIGHT low (coach view).
  wing   : wing defender closes out, X1 sinks to the ball-side elbow, weak wing drops to the free-throw line,
           ball-side low takes the block, weak low protects the rim.
  corner : ball-side low closes out, weak low slides across to front the post, weak wing drops to the rim,
           ball-side wing sinks (short corner / wing gap), X1 ball-side elbow.
  high p.: X1 drops onto the high post from behind, wings pinch, lows stay home (a low stepping up = explicit variation).
Variations (wing defender rotating down, late closeout, low defender stepping up, weak side sinking) are explicit
`over=` overrides in each read; they are the situations the offense must read, the base rule never changes.

Offense: O1/O2 guards, O3 wing/corner, O4 forward (short corner / baseline), O5 post (middle / high post).
  python3 learn/episodes/E2AL-008/plays.py   (from template/) -> tactical/plays/e2al8-*.json + plays-index.json
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from zone32 import Play32 as Play, zone32_spots as Z, mix, r3  # noqa: E402
from zscreen import zscreen_class, on_path, around  # noqa: E402
from playkit import PLAYS_DIR, R4  # noqa: E402

ZS = zscreen_class(Play)      # V4: a 3-2 play that can screen (learn/lib/zscreen.py, E2AL-029)
ALL = {}


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    d = p.write()
    # V4 (owner review 20 Dec, legs of attacker 5 at 2:00 / 2:05 / 3:36 / 4:58 / 5:39): opt-in engine flag v33legs
    # (E2AL-006 V4: braking cadence + reach guarantee, no planted foot left behind the hips = no lunge / fall) on EVERY play
    d['v33legs'] = True
    # V8 (owner review 29 Dec: "el jugador tira girando en el aire"): opt-in engine flag v33squareShot (library33.ts): the shooter
    # squares to the ring on the floor before the take-off and keeps that heading in the air
    d['v33squareShot'] = True
    json.dump(d, open(os.path.join(PLAYS_DIR, p.pid + '.json'), 'w'), indent=1)
    return p


SPOTS_L_CORNER = (-6.85, 1.25)
MID = (0.45, 4.55)                      # "in the middle, behind the top line"
LINE_5OUT = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'R_CORNER', 'O5': 'L_CORNER'}
LINE_BAL = {'O1': 'L_SLOT', 'O2': 'R_SLOT', 'O3': 'R_CORNER', 'O4': 'L_SHORT', 'O5': MID}


# ------------------------------------------------------------------------------------------------ CHAPTER 1 (+2)
def c1_shift():
    """the rotation system: top -> right wing -> right corner -> wing -> top -> left wing -> left corner"""
    p = Play('e2al8-c1-shift', 'E2AL-008 ch1: the 3-2 zone shifts with every pass')
    p.start(LINE_5OUT, Z('TOP'))
    c = p.pass_('O1', 'O2', 1.2, mark='p_wing'); p.zone(1.2, 'R_WING', catch=c, onball='X3')
    c = p.pass_('O2', 'O4', 3.8, style='bounce', mark='p_corner'); p.zone(3.8, 'R_CORNER', catch=c, onball='X5')
    c = p.pass_('O4', 'O2', 6.4, mark='p_back'); p.zone(6.4, 'R_WING', catch=c, onball='X3')
    c = p.pass_('O2', 'O1', 8.2, mark='p_top'); p.zone(8.2, 'TOP', catch=c, onball='X1')
    c = p.pass_('O1', 'O3', 9.8, mark='p_lwing'); p.zone(9.8, 'L_WING', catch=c, onball='X2')
    c = p.pass_('O3', 'O5', 12.2, style='bounce', mark='p_lcorner'); p.zone(12.2, 'L_CORNER', catch=c, onball='X4')
    return reg(p, end=c + 2.6)


# ------------------------------------------------------------------------------------------------ CHAPTER 3
def c3_bad():
    """four perimeter players in front of the defenders, one static in the middle; the low two never move"""
    p = Play('e2al8-c3-bad', 'E2AL-008 ch3: ineffective alignment (perimeter in front of defenders, static middle)')
    off = {'O1': (0.0, 9.0), 'O2': (4.15, 8.0), 'O3': (-4.15, 8.0), 'O4': (5.9, 5.2), 'O5': (0.0, 6.05)}  # V3: static on the FT line, out of the lane (3 s)
    T = Z('TOP')
    p.start(off, {**T, 'X1': (0.0, 7.85), 'X3': (3.75, 7.0), 'X2': (-3.75, 7.0)})
    c = p.pass_('O1', 'O2', 1.2, mark='p1')
    p.zone(1.2, {'X1': (1.2, 7.55), 'X3': (3.85, 7.1), 'X2': (-2.9, 6.9)}, catch=c, only={'X1', 'X3', 'X2'})
    c = p.pass_('O2', 'O4', 3.2, mark='p2')
    p.zone(3.2, {'X3': (5.05, 5.85), 'X1': (2.0, 6.7), 'X2': (-1.9, 6.4)}, catch=c, only={'X1', 'X3', 'X2'})
    c = p.pass_('O4', 'O2', 5.2, mark='p3')
    p.zone(5.2, {'X3': (3.85, 7.1), 'X1': (1.2, 7.55), 'X2': (-2.9, 6.9)}, catch=c, only={'X1', 'X3', 'X2'})
    c = p.pass_('O2', 'O1', 7.0, mark='p4')
    p.zone(7.0, {'X3': (3.75, 7.0), 'X1': (0.0, 7.85), 'X2': (-3.75, 7.0)}, catch=c, only={'X1', 'X3', 'X2'})
    p.mark('static', 2.0)
    return reg(p, end=c + 1.6)


def c3_good():
    """balanced: guards in the top gaps, corner, short corner, middle; the corner pass makes the low two cover 3 threats"""
    p = Play('e2al8-c3-good', 'E2AL-008 ch3: balanced alignment (gaps, corner, short corner, middle)')
    p.start(LINE_BAL, Z('L_SLOT'))
    c = p.pass_('O1', 'O2', 1.0, mark='p1'); p.zone(1.0, 'R_SLOT', catch=c, onball='X1')
    p.move('O5', 1.3, [(0.9, 6.05)], 'adjust', tag='out of the lane')     # V3 (3 s): flash and exit
    c = p.pass_('O2', 'O3', r3(c + 1.1), style='bounce', mark='p_corner')
    p.zone(p.marks['p_corner'], {**Z('R_CORNER'), 'X4': (1.75, 2.6)}, catch=c, onball='X5')
    # the attackers re-space behind the shift: O5 ducks in to the ball-side post, O4 slides along the baseline
    p.move('O5', r3(c - 0.2), [(0.75, 4.75), (2.25, 3.25)], 'jog', tag='duck in')
    p.move('O4', r3(c - 0.1), [(-2.7, 0.7)], 'jog', tag='baseline')
    p.move('O2', r3(c + 0.1), [(4.6, 7.6)], 'drift', tag='space')
    p.mark('three', r3(c + 0.9))
    p.move('O5', r3(max(c + 1.5, p.m['O5'].t + 0.1)), [(2.75, 2.85)], 'adjust', tag='out to the block')   # V3 (3 s): leaves the lane in time
    return reg(p, end=c + 3.0)


# ------------------------------------------------------------------------------------------------ CHAPTER 4: corners
C4_START = {'O1': 'L_SLOT', 'O2': 'R_WING', 'O3': 'R_CORNER', 'O4': 'L_SHORT', 'O5': (1.7, 3.6)}


def c4_prefix(pid, title, corner_over=None, react=None, kinds=None, onball='X5'):
    p = Play(pid, title)
    p.start(C4_START, Z('R_WING'), ball='O2')
    c = p.pass_('O2', 'O3', 0.7, style='bounce', mark='p_corner')
    p.zone(0.7, {**Z('R_CORNER'), **(corner_over or {})}, catch=c, onball=onball, react=react, kinds=kinds)
    return p, c


def c4_reads():
    # READ 1: the low defender closes out hard -> baseline drive -> X4 must help -> pass inside, layup.
    # the others move on the corner catch: passer spaces, post seals, weak side fills behind the defense.
    p, c = c4_prefix('e2al8-c4-r1', 'E2AL-008 ch4 read 1: low defender closes out, baseline drive, inside pass',
                     corner_over={'X5': (6.2, 1.95), 'X4': (2.0, 2.15)}, kinds={'X5': 'sprint'})
    p.move('O2', 0.95, [(4.4, 8.15)], 'drift', tag='space')
    p.move('O5', 0.9, [(2.75, 2.95)], 'adjust', tag='seal')     # V3 (3 s): seals on the block, outside the lane
    p.act('O5', {'type': 'seal', 'from': 1.3, 'to': 2.6, 'face': 'ball'})
    p.move('O1', 1.0, [(-5.1, 6.2)], 'jog', tag='fill')
    p.move('O4', 1.05, [(-3.6, 0.85)], 'drift', tag='fill')
    p.mark('others', 1.0)
    p.act('O3', {'type': 'face', 'from': c + 0.04, 'to': c + 0.4, 'face': 'rim'})
    p.mark('fake', c + 0.05)
    d0 = r3(c + 0.45)
    d1 = p.dribble('O3', d0, d0 + 1.0, [(5.9, 0.75), (4.25, 0.8)], mark='drive')
    p.zone(d0 + 0.15, {'X4': (3.2, 1.35)}, only={'X4'}, kinds={'X4': 'shuffle'})
    p.zone(d0 + 0.3, {'X5': (5.0, 1.55)}, only={'X5'})
    p.zone(d0 + 0.45, {'X2': (0.6, 2.3)}, only={'X2'})
    p.move('O5', r3(d0 + 0.6), [(1.85, 2.05)], 'adjust', tag='dive')
    c2 = p.pass_('O3', 'O5', r3(d1 + 0.02), style='bounce', fl=0.42, mark='p_in')
    p.layup('O5', c2, finish=(0.7, 1.4))
    p.claim(type='open', player='O5', at='p_in_c', min=1.1, says='X4 leaves the post to stop the drive')
    reg(p, read=1)

    # READ 2: the wing defender rotates down -> the low line stays home -> extra pass to the wing -> reversal
    p, c = c4_prefix('e2al8-c4-r2', 'E2AL-008 ch4 read 2: wing defender rotates down, extra pass, reversal',
                     corner_over={'X3': (6.1, 2.05), 'X5': (3.05, 2.2), 'X4': (-0.5, 2.0), 'X1': (2.3, 6.0), 'X2': (-1.2, 5.5)},
                     onball='X3', kinds={'X3': 'closeout', 'X5': 'adjust'})
    p.mark('rotate', 0.85)
    p.move('O5', 0.95, [(2.75, 3.3)], 'adjust', tag='out to the block')      # V3 (3 s): flash and exit
    c2 = p.pass_('O3', 'O2', r3(c + 0.55), mark='p_extra')
    p.zone(p.marks['p_extra'], {'X1': (4.25, 6.35), 'X3': (5.4, 3.1)}, only={'X1', 'X3'}, onball='X1', react={'X1': 0.15})
    p.move('O1', r3(c + 0.2), [(-1.6, 8.6)], 'jog', tag='reversal spot')
    c3 = p.pass_('O2', 'O1', r3(c2 + 0.4), mark='p_rev', min_hold=0.35)
    p.zone(p.marks['p_rev'], {'X2': (-2.05, 7.25), 'X1': (1.6, 6.9), 'X3': (4.4, 5.6), 'X5': (2.0, 2.5), 'X4': (-1.95, 2.5)},
           catch=c3, onball='X2')
    p.claim(type='open', player='O2', at='p_extra_c', min=1.8, says='the wing is open for the extra pass')
    reg(p, read=2, end=c3 + 1.8)

    # READ 3: nobody arrives in time (X5 sealed on the block by O5, X3 late) -> catch ready and shoot
    p = Play('e2al8-c4-r3', 'E2AL-008 ch4 read 3: nobody arrives in time, corner three')
    p.start({**C4_START, 'O5': (3.2, 2.75)}, {**Z('R_WING'), 'X5': (2.55, 2.3)}, ball='O2')
    p.act('O5', {'type': 'seal', 'from': 0.0, 'to': 2.4, 'face': 'ball'})
    c = p.pass_('O2', 'O3', 0.7, style='bounce', mark='p_corner')
    p.zone(0.7, {**Z('R_CORNER'), 'X5': (3.6, 2.15), 'X3': (5.6, 3.2)}, catch=c, react={'X5': 0.5, 'X3': 0.42}, kinds={'X3': 'run'})
    p.mark('late', r3(c + 0.2))
    p.shot('O3', r3(c + 0.5), three=True)
    p.claim(type='open', player='O3', at='shot', min=1.8, says='nobody arrives in time: corner three')
    reg(p, read=3)


# ------------------------------------------------------------------------------------------------ CHAPTER 5: baseline
def c5_baseline():
    """weak-side baseline cut timed with the wing pass -> short corner; X5 chooses; the post seals X4 and scores"""
    p = Play('e2al8-c5-baseline', 'E2AL-008 ch5: baseline cut to the short corner, post seal between the lows')
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'L_SHORT', 'O5': (0.5, 6.05)}, Z('TOP'))  # V3 (3 s): high, out of the lane
    c = p.pass_('O1', 'O2', 0.8, mark='p_wing')
    p.zone(0.8, 'R_WING', catch=c, onball='X3')
    # the cut starts when the ball is in the air and the low defenders turn their heads to it
    p.move('O4', 0.95, [(-2.4, 0.6), (1.2, 0.55), (4.25, 0.95)], 'cut', tag='baseline cut')
    p.mark('cut', 0.95)
    p.move('O1', 1.3, [(-1.9, 8.6)], 'drift')
    t_ch = r3(p.m['O4'].t - 0.55)
    p.zone(t_ch, {'X5': (3.75, 1.75), 'X4': (0.85, 3.2)}, only={'X5', 'X4'}, react={'X5': 0.0, 'X4': 0.1})
    p.mark('choose', t_ch)
    # the post walks down and seals X4 on his back (legal: arms in, body position, no push)
    p.move('O5', r3(t_ch + 0.1), [(1.8, 3.55), (1.6, 2.6)], 'jog', dur=1.624, tag='seal')   # V3: same arrival as V2 (pass time kept)
    p.act('O5', {'type': 'seal', 'from': r3(t_ch + 0.7), 'to': r3(t_ch + 2.4), 'face': 'ball'})
    t_p = r3(max(p.m['O5'].t + 0.25, c + 1.6))
    c2 = p.pass_('O2', 'O5', t_p, style='bounce', mark='p_post')
    p.zone(t_p + 0.1, {'X2': (-0.45, 2.75), 'X5': (3.0, 1.9)}, only={'X2', 'X5'})
    p.layup('O5', c2, finish=(0.55, 1.45))
    p.claim(type='open', player='O5', at='p_post_c', min=0.7, says='the post catches between the two low defenders')
    return reg(p)


# ------------------------------------------------------------------------------------------------ CHAPTER 6: overloads
C6_START = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'R_CORNER', 'O4': 'R_SHORT', 'O5': 'L_ELBOW'}


def c6(pid, title):
    p = Play(pid, title)
    T = {**Z('TOP'), 'X5': (2.6, 2.2)}
    p.start(C6_START, T)
    c = p.pass_('O1', 'O2', 0.6, mark='p_wing')
    p.zone(0.6, {**Z('R_WING'), 'X5': (3.4, 2.0)}, catch=c, onball='X3')
    p.move('O5', 1.3, [(-3.7, 6.5), (-5.0, 6.9)], 'jog', tag='lift')
    p.mark('overload', c + 0.3)
    return p, c


def c6_reads():
    # A: the low defender takes the corner -> the short corner is open
    p, c = c6('e2al8-c6-a-short', 'E2AL-008 ch6 A: low defender takes the corner, short corner open')
    c2 = p.pass_('O2', 'O3', r3(c + 0.9), style='bounce', mark='p_corner')
    p.zone(p.marks['p_corner'], 'R_CORNER', catch=c2, onball='X5')
    c3 = p.pass_('O3', 'O4', r3(c2 + 0.45), mark='p_sc', min_hold=0.45)
    p.zone(p.marks['p_sc'] + 0.1, {'X4': (3.05, 1.55), 'X2': (0.3, 2.0)}, only={'X4', 'X2'}, react={'X4': 0.2})
    p.shot('O4', r3(c3 + 0.55), three=False)
    p.claim(type='open', player='O4', at='p_sc_c', min=1.5, says='short corner open behind the closeout')
    reg(p, read='short')
    # B: the wing defender helps down to the corner -> the wing is open
    p, c = c6('e2al8-c6-b-wing', 'E2AL-008 ch6 B: wing defender helps down, wing open')
    c2 = p.pass_('O2', 'O3', r3(c + 0.9), style='bounce', mark='p_corner')
    p.zone(p.marks['p_corner'], {**Z('R_CORNER'), 'X3': (6.05, 2.1), 'X5': (3.85, 1.45), 'X4': (1.5, 2.25)},
           catch=c2, onball='X3', kinds={'X5': 'adjust'})
    c3 = p.pass_('O3', 'O2', r3(c2 + 0.5), mark='p_extra', min_hold=0.5)
    p.zone(p.marks['p_extra'] + 0.15, {'X1': (3.45, 6.45)}, only={'X1'}, kinds={'X1': 'closeout'}, react={'X1': 0.3})
    p.shot('O2', r3(c3 + 0.5), three=True)
    p.claim(type='open', player='O2', at='shot', min=1.6, says='wing open after the help')
    reg(p, read='wing')
    # C: the defense adjusts well (every threat covered) -> the weak side is empty -> reverse the ball
    p, c = c6('e2al8-c6-c-reverse', 'E2AL-008 ch6 C: the defense adjusts well, reverse the ball')
    c2 = p.pass_('O2', 'O3', r3(c + 0.9), style='bounce', mark='p_corner')
    good = {'X5': (6.05, 1.7), 'X4': (3.55, 1.3), 'X3': (4.55, 5.0), 'X1': (2.1, 6.4), 'X2': (-0.4, 2.2)}
    p.zone(p.marks['p_corner'], good, catch=c2, onball='X5')
    p.mark('adjusted', r3(c2 + 0.8))
    c3 = p.pass_('O3', 'O2', r3(c2 + 1.2), mark='p_back')
    p.zone(p.marks['p_back'], {'X3': (4.35, 6.2), 'X5': (3.4, 2.0), 'X4': (0.2, 2.1), 'X1': (1.9, 6.2), 'X2': (-1.0, 5.4)},
           catch=c3, onball='X3')
    p.move('O1', r3(c2 + 0.6), [(-1.3, 8.7)], 'drift')
    c4 = p.pass_('O2', 'O1', r3(c3 + 0.35), mark='p_rev1', min_hold=0.35)
    p.zone(p.marks['p_rev1'], {'X1': (-0.6, 7.6), 'X2': (-2.6, 6.4), 'X3': (3.0, 6.6)}, only={'X1', 'X2', 'X3'}, catch=c4, onball='X1')
    c5 = p.pass_('O1', 'O5', r3(c4 + 0.35), mark='p_rev2', min_hold=0.35)
    p.zone(p.marks['p_rev2'], {**Z('L_WING'), 'X2': (-3.9, 6.05)}, catch=c5, onball='X2', kinds={'X2': 'closeout'})
    p.claim(type='open', player='O5', at='p_rev2_c', min=1.8, says='the weak side is empty after the shift')
    reg(p, read='reverse', end=c5 + 1.8)


# ------------------------------------------------------------------------------------------------ CHAPTER 7: high post
STEPUP = {'X5': (0.35, 4.1), 'X4': (-0.4, 2.1)}     # variation: the right low steps up between ball and rim
C7_START = {'O1': 'L_SLOT', 'O2': 'R_SLOT', 'O3': 'R_CORNER', 'O4': 'R_SHORT', 'O5': (-2.62, 3.9)}   # V3 (3 s): weak-side post, outside the lane
FLASH_DUR = 1.284   # = the V2 flash duration (same arrival at the high post: pass times unchanged)


def flash(p, t0, pid='O5'):
    p.move(pid, t0, [(-0.9, 4.35), (0.15, 5.2)], 'cut', dur=FLASH_DUR, tag='flash')


def step_out(p, t0, pid='O5'):
    """V3 (3 s): after his pass the high-post player relocates to the free-throw line (weak side of X1), out of the lane"""
    p.move(pid, r3(t0), [(-0.75, 6.45)], 'cut', tag='out of the lane')


def c7(pid, title, hp_over=None):
    """the flash behind the top three: O5 from the weak-side block to the free-throw line"""
    p = Play(pid, title)
    p.start(C7_START, {**Z('L_SLOT'), 'X4': (-1.2, 2.2)})
    flash(p, 0.4)
    p.mark('flash', 0.4)
    t = r3(p.m['O5'].t - 0.3)
    c = p.pass_('O1', 'O5', t, mark='p_hp')
    p.act('O5', {'type': 'face', 'from': c + 0.05, 'to': c + 0.6, 'face': 'rim'})
    p.mark('face', c + 0.2)
    if hp_over is not None:
        p.zone(t, {**Z('HIGH_POST'), **hp_over}, catch=c, react={'X5': 0.05})
    return p, c


def c7_reads():
    # 1 (V7): replaced by c7_r1v7 (owner 28 Dec: no second attacker into an occupied short corner)
    # 2: the weak side sinks (the right wing digs) -> find the shooter
    p, c = c7('e2al8-c7-r2', 'E2AL-008 ch7 read 2: wing sinks to dig, find the shooter',
              {'X3': (1.35, 5.1), 'X5': (1.0, 2.8)})
    p.mark('sink', p.marks['p_hp'])
    c2 = p.pass_('O5', 'O2', r3(c + 0.7), mark='p_kick', min_hold=0.6)
    step_out(p, p.marks['p_kick'] + 0.02)
    p.zone(p.marks['p_kick'] + 0.12, {'X3': (2.25, 7.0)}, only={'X3'}, kinds={'X3': 'closeout'})
    p.shot('O2', r3(c2 + 0.5), three=True)
    p.claim(type='open', player='O2', at='shot', min=1.6, says='the dig leaves the shooter')
    reg(p, read='shooter')
    # 3: nobody comes -> attack the space (one dribble, pull-up)
    p, c = c7('e2al8-c7-r3', 'E2AL-008 ch7 read 3: nobody comes, attack the space',
              {'X5': (1.5, 2.6), 'X4': (-1.4, 2.5), 'X1': (-0.6, 6.75), 'X3': (3.2, 6.4), 'X2': (-3.2, 6.4)})
    d0 = r3(c + 0.6)
    d1 = p.dribble('O5', d0, d0 + 0.7, [(0.25, 4.1)], mark='attack')
    p.zone(d0 + 0.2, {'X5': (0.9, 3.0), 'X4': (-0.7, 2.75)}, only={'X5', 'X4'}, react={'X5': 0.15, 'X4': 0.2})
    p.shot('O5', r3(d1 + 0.12), three=False)
    p.claim(type='open', player='O5', at='attack', min=1.6, says='nobody comes: attack the space')
    reg(p, read='space')
    # 4: the top defender drops into the high post -> the flash is gone, the perimeter is open
    p = Play('e2al8-c7-deny', 'E2AL-008 ch7: top defender drops into the high post, perimeter open')
    p.start(C7_START, {**Z('L_SLOT'), 'X4': (-1.2, 2.2)})
    flash(p, 0.4)
    p.move('X1', 0.55, [(0.3, 5.95)], 'run', tag='drop')
    p.mark('flash', 0.4)
    p.mark('drop', 0.6)
    p.zone(0.9, {'X2': (-3.0, 6.7)}, only={'X2'})
    p.shot('O1', 1.9, three=True)
    p.claim(type='open', player='O1', at='shot', min=1.8, says='the top defender left the perimeter')
    reg(p, read='deny')


# ------------------------------------------------------------------------------------------------ CHAPTER 8: reversal/skip
C8_START = {'O1': 'TOP', 'O2': 'R_WING', 'O3': 'R_CORNER', 'O4': 'R_SHORT', 'O5': 'L_WING'}


def c8_prefix(pid, title):
    p = Play(pid, title)
    p.start(C8_START, {**Z('TOP'), 'X5': (2.6, 2.2)})
    c = p.pass_('O1', 'O2', 0.6, mark='p_wing'); p.zone(0.6, {**Z('R_WING'), 'X5': (3.4, 2.0)}, catch=c, onball='X3')
    c = p.pass_('O2', 'O3', r3(c + 0.6), style='bounce', mark='p_corner')
    p.zone(p.marks['p_corner'], 'R_CORNER', catch=c, onball='X5')
    p.move('O1', r3(c - 0.3), [(-1.9, 8.5)], 'drift')
    p.mark('shift', r3(c + 0.5))
    c = p.pass_('O3', 'O2', r3(c + 0.55), mark='p_back', min_hold=0.55)
    p.zone(p.marks['p_back'], {'X3': (4.35, 6.25), 'X5': (3.5, 2.0), 'X1': (2.0, 6.0)}, only={'X3', 'X5', 'X1'}, catch=c, onball='X3')
    return p, c


def c8_skip():
    p, c = c8_prefix('e2al8-c8-skip', 'E2AL-008 ch8: overload, shift, skip, attack the long closeout')
    t = r3(c + 0.35)
    c2 = p.pass_('O2', 'O5', t, style='overhead', arc=3.4, fl=1.1, mark='p_skip', min_hold=0.35)   # V3 (SYS-2): apex <= 3.4 m (was 4.25 m, 1.46 s)
    p.zone(t + 0.05, {**Z('L_WING'), 'X2': (-4.1, 6.35), 'X1': (-1.7, 6.2), 'X3': (1.2, 5.9), 'X4': (-2.6, 2.4), 'X5': (0.4, 2.1)},
           catch=c2, onball='X2', kinds={'X2': 'closeout'})
    # O5 attacks the long closeout: shot fake, drive the gap, X1 helps, kick to O1
    p.act('O5', {'type': 'face', 'from': c2 + 0.04, 'to': c2 + 0.42, 'face': 'rim'})
    p.mark('fake', c2 + 0.05)
    d0 = r3(c2 + 0.48)
    d1 = p.dribble('O5', d0, d0 + 0.95, [(-5.75, 5.7), (-4.9, 4.3)], mark='drive')
    p.zone(d0 + 0.1, {'X4': (-3.75, 3.4), 'X1': (-2.0, 5.6)}, only={'X1', 'X4'})
    p.zone(d0 + 0.35, {'X2': (-5.0, 5.75)}, only={'X2'})
    c3 = p.pass_('O5', 'O1', r3(d1 + 0.05), mark='p_kick', min_hold=0.4)
    # V3 (S-ZONE): the zone moves on the kick-out release (was X1 alone, 0.15 s later): X1 closes out, the others shift
    p.zone(p.marks['p_kick'], {'X1': (-1.85, 7.05), 'X3': (0.3, 6.55), 'X4': (-2.5, 2.6), 'X5': (-0.5, 2.3)},
           only={'X1', 'X3', 'X4', 'X5'}, kinds={'X1': 'closeout'})
    p.shot('O1', r3(c3 + 0.55), three=True)
    p.claim(type='open', player='O5', at='p_skip_c', min=1.5, says='the skip makes the weak wing close out a long way')
    p.claim(type='open', player='O1', at='p_kick_c', min=1.6, says='move it again: open shot')
    return reg(p)


def c8_late():
    """the same skip, thrown late: the weak-side wing is already in the lane and steals it"""
    p, c = c8_prefix('e2al8-c8-late', 'E2AL-008 ch8: late skip, the lane is closed, turnover')
    # the zone has time to recover to the weak side while O2 holds the ball
    p.zone(r3(c + 0.6), {'X2': (-3.4, 6.65), 'X1': (0.6, 6.95)}, only={'X2', 'X1'})
    t = r3(max(c + 2.0, p.m['X2'].t + 0.1))
    p.mark('late', t)
    # X2 reads the slow skip and steps into the lane: interception
    p.move('X2', r3(t + 0.05), [(-3.55, 7.15)], 'adjust', tag='jump the lane')
    c2 = p.pass_('O2', 'X2', t, style='overhead', arc=3.4, fl=1.05, mark='p_skip', min_hold=0.35)   # V3 (SYS-2): apex <= 3.4 m
    p.mark('steal', c2)
    return reg(p, end=c2 + 1.8)


# ------------------------------------------------------------------------------------------------ CHAPTER 9: mistakes
def c9_congest():
    """two attackers on the same baseline spot: one defender guards both"""
    p = Play('e2al8-c9-congest', 'E2AL-008 ch9 mistake: two players on the same baseline spot')
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'L_WING', 'O4': 'L_SHORT', 'O5': (3.7, 1.6)}, Z('TOP'))
    c = p.pass_('O1', 'O2', 0.8, mark='p_wing')
    p.zone(0.8, {**Z('R_WING'), 'X5': (3.2, 2.35)}, catch=c, onball='X3')
    p.move('O4', 0.95, [(-2.4, 0.6), (1.2, 0.55), (4.75, 0.65)], 'cut', tag='baseline cut')
    p.mark('crowd', r3(p.m['O4'].t))
    p.zone(r3(p.m['O4'].t - 0.6), {'X5': (3.1, 2.2)}, only={'X5'})
    return reg(p, end=p.m['O4'].t + 1.4)


def c9_forced():
    """forcing a pass through a closed lane: the post is fronted, the weak low steals the lob"""
    p = Play('e2al8-c9-forced', 'E2AL-008 ch9 mistake: forcing a pass through a closed lane')
    p.start({'O1': 'TOP', 'O2': 'R_WING', 'O3': 'R_CORNER', 'O4': 'L_SHORT', 'O5': (2.9, 2.75)}, {**Z('R_WING'), 'X5': (2.6, 3.4)}, ball='O2')
    p.mark('fronted', 0.3)
    c = p.pass_('O2', 'X5', 1.1, style='bounce', mark='p_force')
    p.mark('steal', c)
    return reg(p, end=c + 1.6)


def c9_nothreat():
    """cuts in front of the zone, away from the ball: nobody has to decide"""
    p = Play('e2al8-c9-nothreat', 'E2AL-008 ch9 mistake: moving without a threat')
    p.start({'O1': 'L_SLOT', 'O2': 'R_SLOT', 'O3': 'R_CORNER', 'O4': 'L_WING', 'O5': (0.4, 4.8)}, Z('L_SLOT'))
    p.move('O4', 0.4, [(-3.0, 9.4), (2.6, 10.0), (5.4, 8.4)], 'jog', tag='cut in front')
    p.move('O5', 0.6, [(-0.5, 5.9), (-0.7, 6.4)], 'jog', tag='away')
    p.mark('cuts', 0.5)
    c = p.pass_('O1', 'O2', 2.6, mark='p1')
    p.zone(2.6, 'R_SLOT', catch=c, onball='X1')
    return reg(p, end=c + 1.8)


def c9_early():
    """the first shot, contested: the wing shoots over a closeout instead of making one more pass"""
    p = Play('e2al8-c9-early', 'E2AL-008 ch9 mistake: contested shot too early')
    p.start(C6_START, Z('TOP'))
    c = p.pass_('O1', 'O2', 0.6, mark='p_wing')
    p.zone(0.6, {**Z('R_WING'), 'X3': (4.55, 6.45)}, catch=c, onball='X3', react={'X3': 0.0})
    p.miss('O2', r3(c + 0.35), hit=0.2, three=True)
    p.mark('contest', r3(c + 0.35))
    return reg(p, end=p.tb + 1.0)


# ------------------------------------------------------------------------------------------------ CHAPTER 10: game situations
def g1():
    """corner catch pulls the low defender out; X4 slides late; the post seals and scores"""
    p = Play('e2al8-g1', 'E2AL-008 possession 1: corner catch, interior finish')
    p.start({'O1': 'TOP', 'O2': 'L_WING', 'O3': 'R_CORNER', 'O4': 'L_SHORT', 'O5': (2.9, 3.1)}, Z('TOP'))
    c = p.pass_('O1', 'O2', 0.7, mark='p1'); p.zone(0.7, 'L_WING', catch=c, onball='X2')
    p.move('O1', r3(c), [(1.6, 8.6)], 'drift')
    c = p.pass_('O2', 'O1', r3(c + 0.9), mark='p2'); p.zone(p.marks['p2'], 'R_SLOT', catch=c, onball='X1')
    p.move('O2', r3(c), [(-5.9, 5.3)], 'drift')
    c = p.pass_('O1', 'O3', r3(c + 0.9), mark='p_corner', style='overhead', arc=3.2, fl=1.05)  # V3 (SYS-2): apex <= 3.4 m (was 3.80 m, 1.35 s)  # 9 Dec: 7 m skip over X1 (a bounce went through his legs)
    p.zone(p.marks['p_corner'], {**Z('R_CORNER'), 'X4': (2.3, 3.35)}, catch=c, onball='X5', react={'X4': 0.35, 'X5': 0.45})  # X5 closes out as the lob lands, not before it
    p.move('O5', r3(c - 0.25), [(2.75, 2.65)], 'adjust', tag='seal')
    p.act('O5', {'type': 'seal', 'from': r3(c), 'to': r3(c + 1.0), 'face': 'ball'})
    p.mark('seal', r3(c + 0.2))
    c2 = p.pass_('O3', 'O5', r3(c + 0.6), style='bounce', mark='p_in', min_hold=0.6)
    # V3 (S-ZONE): the zone collapses on the inside pass release (was X2 alone, 0.1 s later)
    p.zone(p.marks['p_in'], {'X2': (0.3, 2.3), 'X1': (1.9, 4.1), 'X5': (4.4, 1.9)}, only={'X2', 'X1', 'X5'})
    p.layup('O5', c2, finish=(0.7, 1.4))
    p.claim(type='open', player='O5', at='p_in', min=0.65, says='the post seals the late defender')
    return reg(p)


def g2():
    """overload, shift, reversal, open weak-side shot"""
    p, c = c8_prefix('e2al8-g2', 'E2AL-008 possession 2: overload, reversal, weak-side shot')
    c2 = p.pass_('O2', 'O1', r3(c + 0.35), mark='p_rev1', min_hold=0.35)
    p.zone(p.marks['p_rev1'], {'X1': (-1.2, 7.4), 'X2': (-2.6, 6.2), 'X3': (3.4, 6.5), 'X5': (2.3, 2.3), 'X4': (-1.0, 2.2)}, catch=c2, onball='X1')
    c3 = p.pass_('O1', 'O5', r3(c2 + 0.35), mark='p_rev2', min_hold=0.35)
    p.zone(p.marks['p_rev2'], {**Z('L_WING'), 'X2': (-3.6, 6.25)}, catch=c3, onball='X2', kinds={'X2': 'closeout'})
    p.shot('O5', r3(c3 + 0.5), three=True)
    p.claim(type='open', player='O5', at='shot', min=1.5, says='reversal beats the shift')
    return reg(p)


def g3():
    """baseline cut + high-post flash; X5 steps up; the cutter scores behind him"""
    p = Play('e2al8-g3', 'E2AL-008 possession 3: baseline cut + high-post flash, step-up punished')
    p.start({'O1': 'L_SLOT', 'O2': 'R_SLOT', 'O3': 'R_WING', 'O4': 'L_SHORT', 'O5': C7_START['O5']}, {**Z('L_SLOT'), 'X4': (-1.2, 2.2)})
    flash(p, 0.5)
    p.mark('flash', 0.5)
    p.move('O4', 0.9, [(-2.3, 0.6), (0.6, 0.5), (2.8, 0.75)], 'cut', tag='baseline cut')
    p.mark('cut', 0.9)
    t = r3(p.m['O5'].t - 0.3)
    c = p.pass_('O1', 'O5', t, mark='p_hp')
    p.zone(t, {**Z('HIGH_POST'), **STEPUP}, catch=c, react={'X5': 0.05})
    p.mark('stepup', t + 0.3)
    t2 = r3(max(c + 0.7, p.m['O4'].t - 0.45))
    c2 = p.pass_('O5', 'O4', t2, style='bounce', lead=True, mark='p_base', min_hold=0.6)
    step_out(p, t2 + 0.02)
    p.zone(t2 + 0.1, {'X4': (-0.15, 2.0)}, only={'X4'})
    p.layup('O4', c2, finish=(0.7, 1.4))
    p.claim(type='open', player='O4', at='p_base_c', min=1.1, says='the cutter behind the step-up')
    return reg(p)


# ------------------------------------------------------------------------------------------------ V4 (owner review 20 Dec)
# A. THE CORNERS, THE MAIN WEAKNESS: the ball goes into the high post, the two outside players on the sides drop to the
#    corners (width, clear lanes). The 3-2 rule on a high-post catch (zone32.py): X1 digs from behind, the wings pinch
#    the elbows, the two lows stay home to protect the paint -> each corner is > 5 m from its low defender.
#    hp-stay : the lows stay in the paint -> the right corner is open (corner three)
#    hp-out  : X5 leaves the paint for the corner -> the paint opens behind him (O5 drives, layup)
HP_START = {'O1': 'L_SLOT', 'O4': 'R_SLOT', 'O2': 'R_WING', 'O3': 'L_WING', 'O5': (-2.62, 3.9)}
HP_CATCH = (0.2, 6.15)      # on the free-throw line (out of the lane: 3-second rule)
HP_ZONE = {**Z('HIGH_POST'), 'X1': (0.25, 6.95)}     # X1 digs from behind (top side of the catch)


def hp_prefix(pid, title):
    p = Play(pid, title)
    p.start(HP_START, {**Z('L_SLOT'), 'X4': (-1.2, 2.2)})
    p.move('O5', 0.4, [(-1.2, 4.7), HP_CATCH], 'cut', tag='flash')
    p.mark('flash', 0.4)
    t = r3(p.m['O5'].t - 0.3)
    c = p.pass_('O1', 'O5', t, mark='p_hp')
    p.zone(t, HP_ZONE, catch=c, react={'X1': 0.1})
    p.act('O5', {'type': 'face', 'from': r3(c + 0.05), 'to': r3(c + 0.6), 'face': 'rim'})
    # the two outside players on the sides drop to the corners on the catch
    p.move('O2', r3(c - 0.25), [(6.3, 4.6), (6.85, 1.35)], 'run', tag='to the corner')
    p.move('O3', r3(c - 0.2), [(-6.3, 4.6), (-6.85, 1.35)], 'run', tag='to the corner')
    p.move('O1', r3(c + 0.2), [(-2.9, 8.9)], 'drift', tag='space')
    p.move('O4', r3(c + 0.2), [(2.9, 8.9)], 'drift', tag='space')
    p.mark('drift', r3(c - 0.1))
    p.mark('corners', r3(max(p.m['O2'].t, p.m['O3'].t)))
    return p, c


def hp_reads():
    p, c = hp_prefix('e2al8-hp-stay', 'E2AL-008 V4: high-post catch, outside players to the corners, the lows stay home: corner open')
    t = r3(p.marks['corners'] + 0.35)
    p.mark('choose', r3(p.marks['corners'] - 0.4))
    c2 = p.pass_('O5', 'O2', t, mark='p_corner', min_hold=0.4)
    p.zone(t + 0.2, {'X5': (5.5, 1.95), 'X3': (3.3, 4.6)}, only={'X5', 'X3'}, kinds={'X5': 'closeout'}, react={'X5': 0.15})
    p.shot('O2', r3(c2 + 0.45), three=True)
    p.claim(type='open', player='O2', at='p_corner_c', min=2.0, says='the lows protect the paint: the corner is open')
    reg(p, read='stay')

    p, c = hp_prefix('e2al8-hp-out', 'E2AL-008 V4: high-post catch, a low defender leaves for the corner: the paint opens')
    p.mark('choose', r3(p.marks['corners'] - 0.4))
    # X5 steps out towards the corner as O2 arrives; the paint behind him is empty
    p.move('X5', r3(p.marks['corners'] - 0.6), [(5.4, 1.9)], 'run', tag='out to the corner')
    p.mark('out', r3(p.marks['corners'] - 0.6))
    d0 = r3(p.marks['corners'] - 0.05)
    p.zone(d0 + 0.25, {'X4': (-0.75, 2.3)}, only={'X4'}, react={'X4': 0.3})
    d1 = p.dribble('O5', d0, r3(d0 + 0.85), [(0.35, 3.35)], 'run', mark='drive')
    p.layup('O5', d1, finish=(0.45, 1.4))
    p.claim(type='open', player='O5', at='gather', min=1.0, says='the low defender left: the paint is open')
    reg(p, read='out')


# B. SCREEN THE LOW DEFENDER WHO OWNS THE CORNER: ball on the right wing, X5 (right low) owns the right corner. O4 sets a
#    stationary screen on X5's path to the corner before the pass; the wing swings it to the corner.
#    scr-open : nobody rotates -> open corner three
#    scr-drop / scr-stay : X3 (top-line wing) drops to the corner -> the wing behind him is open; O5 flashes to the high
#               post; X1 (middle of the top line) chooses: drop to the high post (-> back to the wing, shot) or stay
#               with the shooter (-> high post open, catch, face, score)
SC_START = {'O1': 'L_SLOT', 'O2': 'R_WING', 'O3': 'R_CORNER', 'O4': 'R_SHORT', 'O5': (-2.62, 3.9)}


def sc_prefix(pid, title, rotate):
    p = ZS(pid, title)
    zw, zc = Z('R_WING'), Z('R_CORNER')
    p.start(SC_START, {**zw, 'X1': (1.55, 6.35)}, ball='O2')
    x5 = zw['X5']
    at = on_path(x5, zc['X5'], 0.85)                 # on X5's path to the corner
    ev = p.set_screen('O4', 'X5', at, 0.25, None, 3.3, purpose='hold the low defender who owns the corner')
    tp = r3(max(1.55, ev['t_set'] + 0.35))
    c = p.pass_('O2', 'O3', tp, mark='p_corner')
    p.meet(ev, r3(tp + 0.1), on_path(x5, zc['X5'], 0.3))
    p.screened('X5', r3(p.marks['screen_hit'] + 0.36), around(p.m['X5'].pos, at, (4.9, 2.7), -1), 'run', vmax=2.6)
    p.zone(tp, {'X4': (1.6, 2.05), 'X2': (-0.7, 2.6)}, only={'X4', 'X2'})
    if rotate:
        # the top-line wing (X3) leaves the wing and drops to the corner; X1 sits between the wing and the high post
        p.move('X3', r3(tp + 0.05), [(5.9, 2.35)], 'closeout', tag='drops to the corner')
        p.mark('rotate', r3(tp + 0.05))
        p.move('O5', r3(tp + 0.35), [(-1.5, 5.45), HP_CATCH], 'cut', tag='flash')   # behind X2, who drops to the rim
        p.mark('flash', r3(tp + 0.35))
        p.move('X1', r3(tp + 0.15), [(2.0, 6.1)], 'shuffle', tag='between the two threats')
        p.mark('choose', r3(max(c + 0.55, p.m['O5'].t - 0.1)))
    else:
        p.move('X1', r3(tp + 0.15), [(1.8, 5.6)], 'shuffle', tag='ball-side elbow')
        p.move('X3', r3(tp + 0.15), [(4.3, 5.1)], 'shuffle', tag='sinks')
    return p, c


def sc_reads():
    p, c = sc_prefix('e2al8-scr-open', 'E2AL-008 V4: screen on the low defender, nobody rotates: open corner three', False)
    p.act('O3', {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + 0.45)})
    p.shot('O3', r3(c + 0.45), three=True)
    p.claim(type='open', player='O3', at='shot', min=2.0, says='nobody rotates: the corner is open')
    reg(p, read='open')

    p, c = sc_prefix('e2al8-scr-drop', 'E2AL-008 V4: X3 drops to the corner, X1 protects the high post: back to the wing', True)
    p.move('X1', r3(p.marks['choose']), [(0.9, 6.55)], 'shuffle', tag='protects the high post')
    t = r3(p.marks['choose'] + 0.3)
    c2 = p.pass_('O3', 'O2', t, style='overhead', arc=3.2, fl=0.95, mark='p_back', min_hold=0.4)
    p.move('X1', r3(c2 - 0.1), [(3.9, 6.6)], 'closeout', tag='too late')
    p.act('O2', {'type': 'shotready', 'face': 'rim', 'from': r3(c2 - 0.3), 'to': r3(c2 + 0.45)})
    p.shot('O2', r3(c2 + 0.45), three=True)
    p.claim(type='open', player='O2', at='p_back_c', min=2.2, says='X1 protects the high post: the shooter is open')
    reg(p, read='drop')

    p, c = sc_prefix('e2al8-scr-stay', 'E2AL-008 V4: X3 drops to the corner, X1 stays with the shooter: the high post is open', True)
    p.move('X1', r3(p.marks['choose']), [(3.75, 6.7)], 'closeout', tag='stays with the shooter')
    t = r3(p.marks['choose'] + 0.3)
    c2 = p.pass_('O3', 'O5', t, style='overhead', arc=3.2, fl=1.0, mark='p_hp2', min_hold=0.4)
    p.act('O5', {'type': 'face', 'from': r3(c2 + 0.04), 'to': r3(c2 + 0.45), 'face': 'rim'})
    p.zone(r3(c2 + 0.1), {'X2': (-0.6, 4.1), 'X4': (0.6, 2.6)}, only={'X2', 'X4'}, react={'X2': 0.2, 'X4': 0.2})
    p.shot('O5', r3(c2 + 0.55), three=False)
    p.claim(type='open', player='O5', at='p_hp2_c', min=2.0, says='X1 stays with the shooter: the high post is open')
    reg(p, read='stay')


# ================================================================================================ V7 (owner brief 28 Dec)
# THE OVERLOAD (main structure of the lesson): high post, strong-side low post, strong-side corner, strong-side 45,
# weak-side 45. Every V7 play answers: which defender is committed, which two threats he has, which move creates the
# advantage, which read the attacker makes, how it ends (claims + learnMeta['intent']).
HP_SPOT = (0.25, 6.2)        # high post on the free-throw line (out of the lane)
LP_R, LP_L = (2.95, 2.4), (-2.95, 2.4)     # low post on the block, out of the lane (3-second rule)
OV_R = {'O5': HP_SPOT, 'O4': LP_R, 'O3': 'R_CORNER', 'O2': 'R_WING', 'O1': 'L_WING'}
OV_L = {'O5': HP_SPOT, 'O4': LP_L, 'O3': 'L_CORNER', 'O1': 'L_WING', 'O2': 'R_WING'}
# 3-2 pictures with the overload's low post on the block: the ball-side low plays him (behind / three-quarter) and the
# weak low protects the rim (zone32.py rule), with the defenders a step off the attackers (no overlap)
ZW_R = {**Z('R_WING'), 'X5': (2.3, 1.85)}                       # ball on the right 45: X5 behind the low post
ZC_R = {**Z('R_CORNER'), 'X4': (2.35, 1.75)}                     # ball in the right corner: X4 fronts the post (baseline side)


def corner_r(p, t, c, over=None, x5=(6.05, 1.7)):
    """ball to the right corner with the low post on the block: X5 closes out UNDER the post (never through him),
    the rest of the 3-2 corner rule as zone32.py (X4 fronts the post on the baseline side, X2 to the rim)"""
    p.zone(t, {**ZC_R, **(over or {})}, catch=c, only={'X1', 'X2', 'X3', 'X4'})
    go(p, 'X5', r3(t + 0.11), [(3.3, 1.45), x5], 'closeout', tag='closes out under the post')


def go(p, pid, t, pts, kind='run', **kw):
    """a reaction that starts at t, or as soon as the player's previous move ends (never overlapping moves)"""
    return p.move(pid, r3(max(t, p.m[pid].t + 0.01)), pts, kind, **kw)


def intent(p, **kw):
    p.notes.append('intent: ' + '; '.join(f'{k}={v}' for k, v in kw.items()))
    p.intent = kw


def _alive(d, still=()):
    """MASTER PROMPT v2 §03 (28 Dec): nobody freezes because his path ended. A player who holds a spot for >= 1.9 s while
    the ball is live gets an ACTIVE hold: a small out-and-back adjustment (0.3 m, 1.9 s, eased) aligned to the passes.
    Attackers drift away from the nearest defender (never inside the arc when they are shooters), defenders step at the
    ball. Never: the ball holder, a receiver around his catch, a corner attacker (the corner stays filled), a screener or
    a screened defender during the screen, the explicit holds of the lesson (`still` = [(pid, t0, t1)])."""
    T = d['duration']
    tr = d['tracks']
    rel = [e['t0'] for e in d['ball'] if e['type'] in ('shot', 'layup')]
    last = min(rel) if rel else T
    passes = [e for e in d['ball'] if e['type'] == 'pass']
    holds = [e for e in d['ball'] if e['type'] == 'hold']
    ex = list(still)
    for sc in d.get('learnMeta', {}).get('screens', []) or []:
        pass
    ids = list(tr)

    def at(pid, t):
        k = tr[pid]
        if t <= k[0][0]:
            return k[0][1], k[0][2]
        for a_, b_ in zip(k, k[1:]):
            if a_[0] <= t <= b_[0]:
                u = (t - a_[0]) / max(1e-9, b_[0] - a_[0])
                return a_[1] + (b_[1] - a_[1]) * u, a_[2] + (b_[2] - a_[2]) * u
        return k[-1][1], k[-1][2]

    def ball_at(t):
        for e in holds:
            if e['from'] <= t <= e['to']:
                return at(e['player'], t)
        for e in passes:
            if e['t0'] <= t <= e['t1']:
                a_, b_ = at(e['from'], e['t0']), at(e['to'], e['t1'])
                u = (t - e['t0']) / max(1e-9, e['t1'] - e['t0'])
                return a_[0] + (b_[0] - a_[0]) * u, a_[1] + (b_[1] - a_[1]) * u
        return None

    added = 0
    CY, LEG = 1.4, 0.7          # out 0.7 s, back 0.7 s, then the next cycle (any 2 s window holds >= one full leg)
    for pid in ids:
        k = tr[pid]
        off = pid.startswith('O')
        # still stretches (identical consecutive keys)
        stretches = []
        i = 0
        while i < len(k):
            j = i
            while j + 1 < len(k) and abs(k[j + 1][1] - k[i][1]) + abs(k[j + 1][2] - k[i][2]) < 2e-3:
                j += 1
            if k[j][0] - k[i][0] >= 1.5:
                stretches.append((k[i][0], k[j][0], (k[i][1], k[i][2])))
            i = j + 1
        new = []
        for h0, h1, P in stretches:
            h1c = min(h1, last + 2.0)
            if h1c - h0 < 1.5:
                continue
            if off and abs(P[0]) > 5.2 and P[1] < 3.2:
                continue           # corner attacker: the corner stays filled
            cands = sorted(set([r3(e['t0'] + 0.2) for e in passes if h0 + 0.05 <= e['t0'] + 0.2 <= h1c - CY]
                               + [r3(h0 + 0.1 + 0.05 * i) for i in range(400)]))
            busy_until = h0 + 0.05
            for s0 in cands:
                if s0 < busy_until or s0 + CY > h1c - 0.02:
                    continue
                s1 = s0 + CY
                if any(e['player'] == pid and e['from'] < s1 + 0.2 and e['to'] > s0 - 0.2 for e in holds):
                    continue
                if any(e['to'] == pid and s0 - 0.6 <= e['t1'] <= s1 + 0.4 for e in passes):
                    continue
                if any(x == pid and a_ < s1 + 0.2 and b_ > s0 - 0.2 for x, a_, b_ in ex):
                    continue
                tm = s0 + 0.9
                if off:
                    near = min((q for q in ids if q.startswith('X')), key=lambda q: math.dist(at(q, tm), P))
                    v = (P[0] - at(near, tm)[0], P[1] - at(near, tm)[1])
                else:
                    b = ball_at(tm)
                    if b is None:
                        continue
                    v = (b[0] - P[0], b[1] - P[1])
                L = math.hypot(*v)
                if L < 1e-3:
                    continue
                u = (v[0] / L, v[1] / L)
                if off:
                    rr = (P[0], P[1] - 1.575)
                    R = math.hypot(*rr)
                    if R > 6.6:                    # shooter: slide along the arc / lift, never inside it
                        rn = (rr[0] / R, rr[1] / R)
                        dot = u[0] * rn[0] + u[1] * rn[1]
                        if dot < 0:
                            u = (u[0] - dot * rn[0], u[1] - dot * rn[1])
                            n = math.hypot(*u)
                            if n < 0.2:
                                continue
                            u = (u[0] / n, u[1] / n)
                ok = None
                for dd in (0.3, 0.22, 0.16):
                    Q = (P[0] + u[0] * dd, P[1] + u[1] * dd)
                    if abs(Q[0]) > 7.25 or Q[1] < 0.35 or Q[1] > 9.5:
                        continue
                    if all(math.dist(Q, at(q, t)) >= 0.72 for q in ids if q != pid for t in (s0 + 0.35, s0 + 0.7, s0 + 1.05)):
                        ok = Q
                        break
                if ok is None:
                    continue
                keys = []
                for j in range(1, 8):        # out and back: one smooth bump (sin^2), no stop at the far point
                    w = j / 7
                    keys.append([R4(s0 + CY * w * 0.5), R4(P[0] + (ok[0] - P[0]) * math.sin(w * math.pi / 2) ** 2), R4(P[1] + (ok[1] - P[1]) * math.sin(w * math.pi / 2) ** 2)])
                for j in range(1, 8):
                    w = j / 7
                    keys.append([R4(s0 + CY * (0.5 + w * 0.5)), R4(ok[0] + (P[0] - ok[0]) * math.sin(w * math.pi / 2) ** 2), R4(ok[1] + (P[1] - ok[1]) * math.sin(w * math.pi / 2) ** 2)])
                new.append([[R4(s0), R4(P[0]), R4(P[1])]] + keys)
                busy_until = s1 + 0.12
                added += 1
        if new:
            for blk in new:
                k = [q for q in k if not (blk[0][0] - 1e-4 < q[0] < blk[-1][0] + 1e-4)] + blk   # the still keys inside the bump go
            k.sort(key=lambda q: q[0])
            ded = []
            for q in k:
                if ded and abs(q[0] - ded[-1][0]) < 1e-4:
                    continue
                ded.append(q)
            tr[pid] = ded
    d.setdefault('learnMeta', {})['alive'] = added
    return added


def v7reg(p, still=(), **meta):
    r = reg(p, **meta)
    f = os.path.join(PLAYS_DIR, p.pid + '.json')
    d = json.load(open(f))
    if getattr(p, 'intent', None):
        d.setdefault('learnMeta', {})['intent'] = p.intent
    _alive(d, still)
    json.dump(d, open(f, 'w'), indent=1)
    return r


def ov_base():
    """the overload: weak 45 -> high post -> strong 45 -> corner -> strong 45. With the ball in the corner the two low
    defenders face the corner, the low post and the rim; the high post and the weak 45 stretch the top line"""
    p = Play('e2al8-ov-base', 'E2AL-008 V7: the overload (high post, low post, corner, strong 45, weak 45)')
    p.start(OV_R, Z('L_WING'), ball='O1')
    c = p.pass_('O1', 'O5', 1.0, style='overhead', fl=0.78, mark='p_hp')
    p.zone(1.0, {**Z('HIGH_POST'), 'X5': (2.2, 2.0), 'X1': (0.35, 7.05)}, catch=c, react={'X1': r3(c - 1.0 - 0.12)})
    p.act('O5', {'type': 'face', 'from': r3(c + 0.05), 'to': r3(c + 0.6), 'face': 'rim'})
    c = p.pass_('O5', 'O2', r3(c + 1.0), mark='p_wing')
    p.zone(p.marks['p_wing'], ZW_R, catch=c, onball='X3')
    c = p.pass_('O2', 'O3', r3(c + 1.1), style='bounce', mark='p_corner')
    corner_r(p, p.marks['p_corner'], c)
    p.mark('threats', r3(c + 0.9))
    c = p.pass_('O3', 'O2', r3(c + 1.6), mark='p_back')
    p.zone(p.marks['p_back'], {**ZW_R, 'X5': (2.4, 1.55)}, catch=c, onball='X3')
    intent(p, committed='X4 and X5', threats='corner + low post + rim', move='three players on one side', read='count the defenders', result='more threats than defenders')
    return v7reg(p, end=c + 1.4)


def ov_flip():
    """when the ball changes sides the overload is rebuilt: the low post crosses the lane, the corner runs the baseline
    to the new corner, the old strong 45 becomes the weak 45"""
    p = Play('e2al8-ov-flip', 'E2AL-008 V7: re-overload after the ball changes sides')
    p.start(OV_R, ZW_R, ball='O2')
    c = p.pass_('O2', 'O5', 0.6, style='overhead', fl=0.78, mark='p_hp')
    p.zone(0.6, {**Z('HIGH_POST'), 'X1': (0.35, 7.05)}, catch=c, react={'X1': r3(c - 0.6 - 0.12)})
    p.act('O5', {'type': 'face', 'from': r3(c + 0.05), 'to': r3(c + 0.6), 'face': 'rim'})
    p.move('O4', r3(c - 0.1), [(1.5, 3.7), (-1.5, 3.7), LP_L], 'jog', tag='crosses the lane')
    p.move('O3', r3(c + 0.05), [(5.6, 0.75), (2.4, 0.62), (-2.4, 0.62), (-5.6, 0.75), SPOTS_L_CORNER], 'run', tag='baseline run')
    p.mark('rebuild', r3(c - 0.1))
    c = p.pass_('O5', 'O1', r3(c + 1.0), mark='p_rev')
    p.zone(p.marks['p_rev'], {**Z('L_WING'), 'X4': (-2.4, 1.55)}, catch=c, onball='X2')
    t = r3(max(c + 1.0, p.m['O3'].t + 0.15))
    c = p.pass_('O1', 'O3', t, style='bounce', mark='p_corner')
    p.zone(t, {**Z('L_CORNER'), 'X5': (-2.35, 1.75)}, catch=c, onball='X4')
    p.mark('rebuilt', r3(c + 0.6))
    intent(p, committed='X4 and X5 again', threats='new corner + new low post', move='low post crosses, corner runs the baseline', read='rebuild before attacking', result='the overload on the new strong side')
    return v7reg(p, end=c + 1.6)


def ex1():
    """CORNERS EXAMPLE 1 (owner 28 Dec): the corner drives the baseline, the low post HOLDS his spot (clear lane), the
    drive forces X4 to help, pass to the freed post, natural pivot, the defense collapses, the post finds the weak 45,
    open three and score"""
    p = Play('e2al8-ex1', 'E2AL-008 V7 corners example 1: baseline drive, post holds, help, post pivots, weak-side three')
    p.start(OV_R, ZW_R, ball='O2')
    c = p.pass_('O2', 'O3', 0.6, style='bounce', mark='p_corner')
    corner_r(p, 0.6, c, x5=(6.15, 1.95))
    p.act('O3', {'type': 'face', 'from': r3(c + 0.04), 'to': r3(c + 0.4), 'face': 'rim'})
    # the hard closeout arrives: the corner drives the baseline right past it
    d0 = r3(max(c + 0.42, p.m['X5'].t - 0.15))
    d1 = p.dribble('O3', d0, r3(d0 + 0.9), [(5.9, 0.78), (4.85, 0.82)], 'run', mark='drive')
    # X5 is beaten on the baseline side and trails; X4 (fronting the post on the baseline side) must help: he steps
    # FORWARD at the ball, between ball and rim, and contains at ~1 m -> the post he fronted is free
    go(p, 'X5', r3(p.m['X5'].t + 0.02), [(5.75, 1.45)], 'run', tag='beaten, trails')
    go(p, 'X4', r3(d0 + 0.2), [(3.85, 0.78)], 'shuffle', tag='helps on the drive')
    p.mark('help', r3(d0 + 0.2))
    p.mark('holds', r3(d0 + 0.1))
    c2 = p.pass_('O3', 'O4', r3(d1 + 0.02), style='bounce', fl=0.42, mark='p_post', min_hold=0.4)
    # the catch and a natural pivot: the post turns to the middle (front pivot) and sees the floor
    p.act('O4', {'type': 'face', 'from': r3(c2 + 0.05), 'to': r3(c2 + 0.7), 'face': 'rim'})
    p.mark('pivot', r3(c2 + 0.1))
    # the zone collapses on the post (release of the pass): X2 from the rim, X4 recovers, X1 and X3 sink
    p.zone(p.marks['p_post'], {'X2': (1.55, 2.95), 'X4': (3.25, 1.55), 'X1': (1.95, 4.35), 'X3': (3.9, 4.2), 'X5': (5.25, 1.3)},
           react={'X2': 0.15, 'X4': 0.1, 'X1': 0.2, 'X3': 0.25, 'X5': 0.1})
    p.mark('collapse', r3(c2 + 0.5))
    # the high post slides away from the post's path (left elbow), the weak 45 holds his lane
    p.move('O5', r3(c2 - 0.1), [(-1.15, 6.35)], 'adjust', tag='out of the path')
    c3 = p.pass_('O4', 'O1', r3(c2 + 0.85), style='overhead', fl=1.12, arc=3.2, mark='p_weak', min_hold=0.85)
    p.zone(p.marks['p_weak'] + 0.05, {'X1': (-4.05, 6.55), 'X2': (0.2, 3.2)}, only={'X1', 'X2'}, kinds={'X1': 'closeout'}, react={'X1': 0.12})
    p.act('O1', {'type': 'shotready', 'face': 'rim', 'from': r3(c3 - 0.3), 'to': r3(c3 + 0.42)})
    p.shot('O1', r3(c3 + 0.42), three=True)
    p.claim(type='open', player='O4', at='p_post_c', min=1.5, says='X4 helps on the drive: the post is free')
    p.claim(type='open', player='O1', at='p_weak_c', min=2.6, says='the defense collapsed: the weak 45 is alone')
    intent(p, committed='X4 (low defender)', threats='the baseline drive + the low post', move='corner baseline drive, post holds his spot',
           read='post catches, pivots, sees the collapse', result='weak-side 45 three')
    return v7reg(p, still=[('O4', p.marks['drive'] - 0.3, p.marks['p_post'] + 0.1)])   # owner: the post holds his spot during the drive


def ex2():
    """CORNERS EXAMPLE 2 (owner 28 Dec): the wing defender runs down to the corner; X1 must take the 45, the high post
    space is free and the post fills it; the low post seals his defender; X1 has two threats (high post + 45): he sinks
    to protect inside -> kick-out to the 45, open three"""
    p = Play('e2al8-ex2', 'E2AL-008 V7 corners example 2: wing defender to the corner, high post filled, high-low, kick-out three')
    p.start(OV_R, ZW_R, ball='O2')
    c = p.pass_('O2', 'O3', 0.6, style='bounce', mark='p_corner')
    # variation: the wing defender rotates down to the corner, the low line stays home (X5 behind the post, X4 rim),
    # X1 slides out between the 45 and the elbow, the weak wing X2 drops to the middle
    p.zone(0.6, {'X3': (6.1, 2.05), 'X5': (2.3, 1.8), 'X4': (-0.35, 2.05), 'X1': (3.35, 6.45), 'X2': (-1.35, 5.0)},
           catch=c, onball='X3', kinds={'X3': 'closeout'}, react={'X1': 0.2})
    p.mark('rotate', 0.8)
    # the high post fills the space the top line left (strong-side elbow), outside the lane
    p.move('O5', 0.95, [(1.0, 6.25), (1.85, 5.95)], 'cut', tag='fills the high post')
    p.mark('fill', r3(p.m['O5'].t - 0.3))
    p.move('O4', r3(c - 0.1), [(2.75, 2.55)], 'adjust', tag='seals')
    p.act('O4', {'type': 'seal', 'from': r3(c), 'to': r3(c + 2.6), 'face': 'ball'})
    t = r3(max(c + 0.55, p.m['O5'].t - 0.15))
    c2 = p.pass_('O3', 'O5', t, mark='p_hp', min_hold=0.55)
    p.act('O5', {'type': 'face', 'from': r3(c2 + 0.05), 'to': r3(c2 + 0.55), 'face': 'rim'})
    # two threats for X1: the high post facing the rim (shot + inside pass to the sealed post) and the 45. He sinks.
    go(p, 'X1', r3(c2 - 0.05), [(2.45, 5.25)], 'shuffle', tag='sinks to the high post')
    p.mark('choose', r3(c2 + 0.1))
    p.zone(r3(c2 - 0.05), {'X2': (-1.0, 4.6), 'X3': (5.6, 2.6)}, only={'X2', 'X3'}, react={'X2': 0.2, 'X3': 0.3})
    c3 = p.pass_('O5', 'O2', r3(c2 + 0.65), mark='p_out', min_hold=0.6)
    go(p, 'X1', r3(c3 - 0.15), [(4.2, 6.55)], 'closeout', tag='too late')
    p.act('O2', {'type': 'shotready', 'face': 'rim', 'from': r3(c3 - 0.3), 'to': r3(c3 + 0.42)})
    p.shot('O2', r3(c3 + 0.42), three=True)
    p.claim(type='open', player='O5', at='p_hp_c', min=1.5, says='the top line left the high post')
    p.claim(type='open', player='O2', at='p_out_c', min=2.0, says='X1 protects the inside: the 45 is open')
    intent(p, committed='X1 (top)', threats='the high post + the strong 45', move='wing defender to the corner, post fills the high post, low post seals',
           read='high post sees X1 sink', result='kick-out three on the 45')
    return v7reg(p)


# ---------------------------------------------------------------------------------------- V7 interior connection (high-low)
def hl_high():
    """the high post catches: the low post reacts at once. X5 steps up to stop the face-up -> the low post gets behind
    him (back to the rim side) -> bounce pass -> layup"""
    p = Play('e2al8-hl-high', 'E2AL-008 V7 high-low: high post catches, low defender steps up, low post behind him')
    p.start(OV_R, ZW_R, ball='O2')
    c = p.pass_('O2', 'O5', 0.6, style='overhead', fl=0.78, mark='p_hp')
    p.zone(0.6, {**Z('HIGH_POST'), 'X1': (0.4, 7.05), 'X5': (1.55, 2.75)}, catch=c, react={'X1': r3(c - 0.6 - 0.12)})
    p.act('O5', {'type': 'face', 'from': r3(c + 0.05), 'to': r3(c + 0.6), 'face': 'rim'})
    p.mark('face', r3(c + 0.15))
    go(p, 'X5', r3(c + 0.3), [(0.75, 4.3)], 'run', tag='steps up')
    p.mark('stepup', r3(c + 0.3))
    p.move('O4', r3(c + 0.75), [(2.35, 1.55), (1.25, 1.2)], 'cut', tag='behind him')
    # lob over the stepped-up defender (a bounce pass would go through his feet), caught on the run: no stop before the layup
    c2 = p.pass_('O5', 'O4', r3(max(c + 0.95, p.m['O4'].t - 1.2)), style='overhead', fl=1.0, arc=3.2, lead=True, mark='p_hl', min_hold=0.9)
    p.zone(p.marks['p_hl'] + 0.1, {'X4': (-0.15, 1.95)}, only={'X4'}, react={'X4': 0.25})
    p.layup('O4', c2, finish=(-0.5, 1.45))   # reverse finish: the approach keeps the run (no stop)
    p.claim(type='open', player='O4', at='p_hl_c', min=1.0, says='the low defender stepped up: the low post is behind him')
    intent(p, committed='X5 (low)', threats='the high post facing + the low post', move='high-post catch, low post reacts',
           read='X5 steps up', result='high-low layup')
    return v7reg(p)


def hl_low():
    """the low post catches: the high post cuts into the space the help left (weak side of the rim), never into the
    post's path; the shooters hold their lanes"""
    p = Play('e2al8-hl-low', 'E2AL-008 V7 high-low: low post catches, high post cuts to the open space')
    p.start(OV_R, {**ZW_R, 'X5': (3.3, 1.75)}, ball='O2')
    c = p.pass_('O2', 'O4', 0.6, style='bounce', mark='p_post')
    p.act('O4', {'type': 'face', 'from': r3(c + 0.05), 'to': r3(c + 0.7), 'face': 'rim'})
    # the low post is the biggest threat: X4 leaves the rim to help from the top side, X1 digs, X5 stays on his hip
    p.zone(0.6, {'X4': (1.6, 2.9), 'X1': (1.95, 4.45), 'X5': (3.5, 2.05)}, only={'X4', 'X1', 'X5'}, react={'X4': 0.2, 'X1': 0.25})
    p.mark('help', 0.85)
    p.move('O5', r3(c + 0.1), [(-0.5, 4.3), (-0.85, 1.8)], 'cut', tag='cuts to the open space')
    p.mark('cut', r3(c + 0.45))
    c2 = p.pass_('O4', 'O5', r3(p.m['O5'].t - 0.8), style='bounce', lead=True, mark='p_dump', min_hold=0.7)   # caught on the run
    p.zone(p.marks['p_dump'] + 0.1, {'X2': (-1.25, 3.7), 'X4': (0.45, 2.35), 'X1': (1.3, 4.6)}, only={'X2', 'X4', 'X1'}, react={'X2': 0.15, 'X4': 0.2, 'X1': 0.3})
    p.layup('O5', c2, finish=(-0.25, 1.2))   # across the rim: the approach keeps the run (no stop)
    p.claim(type='open', player='O5', at='p_dump_c', min=1.0, says='the help left the rim: the high post cuts behind it')
    intent(p, committed='X4 (low, helps on the post)', threats='the low post + the cutting high post', move='post entry, high post cuts away from the post',
           read='X4 leaves the rim', result='dump-off layup')
    return v7reg(p)


def skip_play(pid, title, sg, finish):
    """overload, high-post entry, the second inside player cuts, the bottom defense closes to stop the inside pass and
    the weak wing sinks -> the high post skips to the weak 45 -> late closeout -> shot (or attack the closeout)"""
    m = (lambda x, y: (r3(sg * x), y))
    X = (lambda k: k) if sg > 0 else (lambda k: {'X1': 'X1', 'X2': 'X3', 'X3': 'X2', 'X4': 'X5', 'X5': 'X4'}[k])
    S_, W_ = ('O2', 'O1') if sg > 0 else ('O1', 'O2')          # strong 45 / weak 45
    p = Play(pid, title)
    p.start({'O5': m(*HP_SPOT), 'O4': m(*LP_R), 'O3': m(6.85, 1.25), S_: m(5.05, 7.0), W_: m(-5.05, 7.0)},
            {X(k): m(*v) for k, v in ZW_R.items()}, ball=S_)
    c = p.pass_(S_, 'O5', 0.6, style='overhead', fl=0.78, mark='p_hp')
    # high-post rule (X1 digs from behind, the ball-side wing pinches, the lows home); the weak wing is already on the
    # free-throw line, he stays there to help on the lane
    hp = {k: v for k, v in {**Z('HIGH_POST'), 'X1': (0.4, 7.05), 'X5': (1.55, 2.75)}.items() if k != 'X2'}
    p.zone(0.6, {X(k): m(*v) for k, v in hp.items()}, catch=c, react={'X1': r3(c - 0.6 - 0.12)})
    p.act('O5', {'type': 'face', 'from': r3(c + 0.05), 'to': r3(c + 0.6), 'face': 'rim'})
    # the second inside player cuts to the rim the moment the ball is up
    p.move('O4', r3(c + 0.05), [m(2.0, 1.4), m(0.75, 1.12)], 'cut', tag='cuts to the rim')
    p.mark('cut', r3(c + 0.05))
    # both low defenders close on the cutter, the weak wing sinks to the lane: the inside pass is gone
    p.zone(r3(c + 0.2), {X(k): m(*v) for k, v in {'X5': (1.3, 2.05), 'X4': (-0.15, 1.95), 'X2': (-1.75, 4.35)}.items()},
           only={X('X5'), X('X4'), X('X2')}, react={X('X5'): 0.05, X('X4'): 0.1, X('X2'): 0.15})
    p.mark('collapse', r3(c + 0.75))
    t_sk = r3(max(c + 1.0, p.m[X('X2')].t - 0.1, p.m[X('X4')].t - 0.1))
    p.mark('advantage', r3(t_sk - 0.05))
    c2 = p.pass_('O5', W_, t_sk, style='overhead', fl=0.82, arc=3.1, mark='p_skip', min_hold=1.0)
    p.move('O4', r3(max(p.m['O4'].t + 0.05, t_sk - 0.2)), [m(-1.2, 1.0), m(-3.1, 1.05)], 'cut', tag='out of the lane')
    p.zone(p.marks['p_skip'] + 0.05, {X(k): m(*v) for k, v in {'X2': (-4.4, 6.75) if finish != 'shot' else (-3.55, 5.9), 'X1': (-1.6, 6.6), 'X4': (-1.3, 2.3)}.items()},
           only={X('X2'), X('X1'), X('X4')}, kinds={X('X2'): 'closeout'}, react={X('X2'): 0.3 if finish != 'shot' else 0.45})   # shot: the closeout is late (still ~2 m away at the release)
    if finish == 'shot':
        p.act(W_, {'type': 'shotready', 'face': 'rim', 'from': r3(c2 - 0.3), 'to': r3(c2 + 0.45)})
        p.shot(W_, r3(c2 + 0.4), three=True)
        p.claim(type='open', player=W_, at='p_skip_c', min=2.0, says='late closeout: open three')
    else:
        # attack the long closeout: shot fake, one hard dribble past the flying defender, pull-up
        p.act(W_, {'type': 'face', 'from': r3(c2 + 0.04), 'to': r3(c2 + 0.4), 'face': 'rim'})
        p.mark('fake', r3(c2 + 0.05))
        d0 = r3(c2 + 0.5)
        d1 = p.dribble(W_, d0, r3(d0 + 0.8), [m(-5.4, 5.6), m(-4.7, 4.35)], 'run', mark='attack')
        p.zone(r3(d0 + 0.1), {X('X4'): m(-3.4, 3.0)}, only={X('X4')})
        p.shot(W_, r3(d1 + 0.1), three=False)
        p.claim(type='open', player=W_, at='p_skip_c', min=2.0, says='the defense is still shifted')
    p.claim(type='open', player='O5', at='p_hp_c', min=0.9, says='the high post catches facing')
    intent(p, committed='X4, X5 and the weak wing', threats='the cutter at the rim + the weak 45', move='high-post entry, second big cuts',
           read='the bottom closes: skip', result=finish)
    return v7reg(p)


def hl_skip():
    return skip_play('e2al8-hl-skip', 'E2AL-008 V7 high-low: no shot, no inside pass, skip to the weak 45, attack the closeout', 1, 'attack')


def g2v7():
    return skip_play('e2al8-g2v7', 'E2AL-008 V7 possession 2: high-post entry, cut, the bottom closes, skip, weak-side three', -1, 'shot')



# ---------------------------------------------------------------------------------------- V7 screen on the bottom defender
RUN_R = [(-5.6, 0.75), (-2.4, 0.62), (2.4, 0.62), (5.6, 0.75), (6.85, 1.25)]     # left corner -> right corner, under the rim
X5_BLOCK = (2.75, 2.15)


def scr2_prefix(pid, title, rotate):
    """overload on the LEFT, the ball reverses to the right through the high post. The low post crosses and sets a
    stationary screen on the right low defender's path to the corner while the left corner runs the baseline into the
    right corner. The ball gets there first: X5 cannot."""
    p = ZS(pid, title)
    p.start(OV_L, {**Z('L_WING'), 'X4': (-2.3, 1.85)}, ball='O1')
    c = p.pass_('O1', 'O5', 0.5, style='overhead', fl=0.78, mark='p_hp')
    p.zone(0.5, {**Z('HIGH_POST'), 'X1': (0.4, 7.05), 'X4': (-1.55, 2.75)}, catch=c, react={'X1': r3(c - 0.5 - 0.12)})
    p.act('O5', {'type': 'face', 'from': r3(c + 0.05), 'to': r3(c + 0.55), 'face': 'rim'})
    zc = (6.05, 1.7)
    at = on_path(X5_BLOCK, zc, 0.85)
    p.move('O4', r3(c - 0.45), [(-1.5, 3.75), (1.6, 3.75), (at[0] - 0.35, at[1] + 0.55)], 'cut', vmax=4.6, tag='crosses the lane')
    p.move('O3', r3(c + 0.1), RUN_R, 'run', vmax=5.6, tag='baseline run')
    p.mark('run', r3(c + 0.1))
    c2 = p.pass_('O5', 'O2', r3(c + 0.9), mark='p_wing', min_hold=0.9)
    p.zone(p.marks['p_wing'], {**Z('R_WING'), 'X5': X5_BLOCK}, catch=c2, onball='X3')
    p.move('O5', r3(c2 - 0.3), [(-0.75, 6.95), (-1.9, 6.6)], 'adjust', tag='to the weak elbow')
    ev = p.set_screen('O4', 'X5', at, r3(p.m['O4'].t + 0.02), None, r3(c2 + 4.2), purpose='hold the low defender who owns the corner')
    tp = r3(max(c2 + 1.0, p.m['O3'].t - 0.75, ev['t_set'] + 0.3))
    c3 = p.pass_('O2', 'O3', tp, style='bounce', mark='p_corner', min_hold=1.0)
    p.meet(ev, r3(tp + 0.12), on_path(X5_BLOCK, zc, 0.3))
    p.screened('X5', r3(p.marks['screen_hit'] + 0.36), around(p.m['X5'].pos, at, (5.1, 2.75), -1, r=1.2), 'run', vmax=2.6)
    p.zone(tp, {'X4': (1.0, 1.95), 'X2': (-0.9, 3.2)}, only={'X4', 'X2'})
    if rotate:
        p.move('X3', r3(tp + 0.05), [(5.95, 2.4)], 'closeout', tag='drops to the corner')
        p.mark('rotate', r3(tp + 0.05))
        p.move('O5', r3(tp + 0.3), [(-1.0, 6.55), HP_CATCH], 'cut', tag='flash')
        p.mark('flash', r3(tp + 0.3))
        go(p, 'X1', r3(tp + 0.15), [(2.05, 6.15)], 'shuffle', tag='between the two threats')
        p.mark('choose', r3(max(c3 + 0.55, p.m['O5'].t - 0.1)))
    else:
        go(p, 'X1', r3(tp + 0.15), [(1.85, 5.6)], 'shuffle', tag='ball-side elbow')
        go(p, 'X3', r3(tp + 0.15), [(4.3, 5.2)], 'shuffle', tag='sinks')
    return p, c3


def scr2_reads():
    p, c = scr2_prefix('e2al8-scr2-open', 'E2AL-008 V7 screen: the low defender is held, the runner catches in the corner: three', False)
    p.act('O3', {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + 0.45)})
    p.shot('O3', r3(c + 0.45), three=True)
    p.claim(type='open', player='O3', at='shot', min=2.0, says='the screen holds X5: the corner is open')
    intent(p, committed='X5 (right low)', threats='the corner runner + his block', move='stationary screen on his path + baseline run',
           read='catch ready', result='corner three')
    v7reg(p, read='open', still=[('O4', p.marks['screen'] - 0.3, p.marks['screen_off'] + 0.9), ('X5', p.marks['screen'] - 0.3, p.marks['screen_off'] + 0.9)])

    p, c = scr2_prefix('e2al8-scr2-drop', 'E2AL-008 V7 screen read 2: X3 drops to the corner, X1 protects the high post: back to the wing', True)
    go(p, 'X1', r3(p.marks['choose']), [(0.95, 6.55)], 'shuffle', tag='protects the high post')
    t = r3(p.marks['choose'] + 0.3)
    c2 = p.pass_('O3', 'O2', t, style='overhead', arc=3.2, fl=0.95, mark='p_back', min_hold=0.4)
    go(p, 'X1', r3(c2 - 0.1), [(3.9, 6.6)], 'closeout', tag='too late')
    p.act('O2', {'type': 'shotready', 'face': 'rim', 'from': r3(c2 - 0.3), 'to': r3(c2 + 0.45)})
    p.shot('O2', r3(c2 + 0.45), three=True)
    p.claim(type='open', player='O2', at='p_back_c', min=2.2, says='X1 protects the high post: the shooter is open')
    intent(p, committed='X1 (top)', threats='the high post + the wing', move='X3 drops to the corner, the high post flashes', read='X1 sinks', result='wing three')
    v7reg(p, read='drop', still=[('O4', p.marks['screen'] - 0.3, p.marks['screen_off'] + 0.9), ('X5', p.marks['screen'] - 0.3, p.marks['screen_off'] + 0.9)])

    p, c = scr2_prefix('e2al8-scr2-stay', 'E2AL-008 V7 screen read 2: X3 drops to the corner, X1 stays with the shooter: high post open', True)
    go(p, 'X1', r3(p.marks['choose']), [(3.75, 6.7)], 'closeout', tag='stays with the shooter')
    t = r3(p.marks['choose'] + 0.3)
    c2 = p.pass_('O3', 'O5', t, style='overhead', arc=3.2, fl=1.0, mark='p_hp2', min_hold=0.4)
    p.act('O5', {'type': 'face', 'from': r3(c2 + 0.04), 'to': r3(c2 + 0.45), 'face': 'rim'})
    p.zone(r3(c2 + 0.1), {'X2': (-0.6, 4.1), 'X4': (0.6, 2.6)}, only={'X2', 'X4'}, react={'X2': 0.2, 'X4': 0.2})
    p.shot('O5', r3(c2 + 0.55), three=False)
    p.claim(type='open', player='O5', at='p_hp2_c', min=2.0, says='X1 stays with the shooter: the high post is open')
    intent(p, committed='X1 (top)', threats='the high post + the wing', move='X3 drops to the corner, the high post flashes', read='X1 stays out', result='high-post jumper')
    v7reg(p, read='stay', still=[('O4', p.marks['screen'] - 0.3, p.marks['screen_off'] + 0.9), ('X5', p.marks['screen'] - 0.3, p.marks['screen_off'] + 0.9)])


# ---------------------------------------------------------------------------------------- V7 chapter 7 fix
def c7_r1v7():
    """the flash catches facing; X5 steps up. The short corner STAYS in the short corner (owner 28 Dec: never a second
    attacker into an occupied short corner), so X4 must guard the short corner and the rim: the corner is free"""
    p, c = c7('e2al8-c7v7-r1', 'E2AL-008 V7 ch7 read 1: low defender steps up, short corner holds, open corner three', STEPUP)
    p.mark('stepup', p.marks['p_hp'])
    go(p, 'X4', r3(c + 0.15), [(2.4, 1.5)], 'shuffle', tag='short corner + rim')
    p.mark('holds', r3(c + 0.2))
    c2 = p.pass_('O5', 'O3', r3(c + 0.7), style='overhead', fl=1.12, arc=3.1, mark='p_corner', min_hold=0.6)
    step_out(p, p.marks['p_corner'] + 0.02)
    go(p, 'X3', r3(p.marks['p_corner'] + 0.15), [(5.5, 2.9)], 'closeout', tag='too late')
    p.act('O3', {'type': 'shotready', 'face': 'rim', 'from': r3(c2 - 0.3), 'to': r3(c2 + 0.42)})
    p.shot('O3', r3(c2 + 0.42), three=True)
    p.claim(type='open', player='O3', at='p_corner_c', min=2.6, says='X4 must stay with the short corner: the corner is open')
    intent(p, committed='X4 (low)', threats='the short corner + the rim (X5 stepped up)', move='high-post flash, short corner holds',
           read='X4 sinks to the short corner', result='corner three')
    return v7reg(p, read='corner', still=[('O4', p.marks['p_hp'] - 0.2, p.marks['p_corner_c'] + 0.2)])   # owner point 7: the short corner holds


# ---------------------------------------------------------------------------------------- V7 possession 3
def g3v7():
    """corners always filled, both inside players used: overload right, corner, back, high post, reversal; the overload
    is rebuilt on the left (low post crosses and screens the left low defender, the corner runs the baseline into the
    new corner, the high post dives to hold the other low defender); the ball beats X4 to the corner: three"""
    p = ZS('e2al8-g3v7', 'E2AL-008 V7 possession 3: corners filled, rebuild, screen on the low defender, corner three')
    p.start(OV_R, ZW_R, ball='O2')
    c = p.pass_('O2', 'O3', 0.6, style='bounce', mark='p_corner1')
    corner_r(p, 0.6, c)
    c = p.pass_('O3', 'O2', r3(c + 0.9), mark='p_back', min_hold=0.9)
    p.zone(p.marks['p_back'], {**ZW_R, 'X5': (2.4, 1.55)}, catch=c, onball='X3')
    p.move('O5', r3(p.marks['p_back'] + 0.45), [(0.2, 6.2)], 'adjust', tag='presents to the ball')
    c = p.pass_('O2', 'O5', r3(c + 0.9), style='overhead', fl=0.78, mark='p_hp', min_hold=0.9)
    p.zone(p.marks['p_hp'], {**Z('HIGH_POST'), 'X1': (0.4, 7.05), 'X5': (1.55, 2.75)}, catch=c, react={'X1': r3(c - p.marks['p_hp'] - 0.12)})
    p.act('O5', {'type': 'face', 'from': r3(c + 0.05), 'to': r3(c + 0.5), 'face': 'rim'})
    x4b, zc = (-2.75, 2.15), (-6.05, 1.7)
    at = on_path(x4b, zc, 0.85)
    p.move('O4', r3(c - 0.45), [(1.5, 3.75), (-1.6, 3.75), (at[0] + 0.35, at[1] + 0.55)], 'cut', vmax=4.6, tag='crosses the lane')
    p.move('O3', r3(c + 0.05), RUN_R[::-1][1:] + [(-6.85, 1.25)], 'run', vmax=5.6, tag='baseline run: new corner')
    p.mark('rebuild', r3(c - 0.45))
    p.move('O1', r3(c + 0.05), [(-5.35, 7.35)], 'adjust', tag='lifts: opens the reversal lane')
    c2 = p.pass_('O5', 'O1', r3(c + 0.9), mark='p_rev', min_hold=0.9)
    p.zone(p.marks['p_rev'], {**Z('L_WING'), 'X4': x4b}, catch=c2, onball='X2')
    ev = p.set_screen('O4', 'X4', at, r3(p.m['O4'].t + 0.02), None, r3(c2 + 4.2), purpose='hold the low defender who owns the new corner')
    # the high post dives behind the play to hold the other low defender at the rim
    p.move('O5', r3(c2 + 0.1), [(0.02, 5.1), (0.45, 3.85), (1.3, 2.95)], 'cut', tag='dives: holds X5')
    p.mark('dive', r3(c2 + 0.1))
    tp = r3(max(c2 + 1.0, p.m['O3'].t - 0.75, ev['t_set'] + 0.3))
    c3 = p.pass_('O1', 'O3', tp, style='bounce', mark='p_corner', min_hold=1.0)
    p.meet(ev, r3(tp + 0.12), on_path(x4b, zc, 0.3))
    p.screened('X4', r3(p.marks['screen_hit'] + 0.36), around(p.m['X4'].pos, at, (-5.1, 2.75), 1, r=1.2), 'run', vmax=2.6)
    p.zone(tp, {'X5': (0.5, 2.05), 'X3': (0.35, 3.65)}, only={'X5', 'X3'})
    p.move('O5', r3(p.m['O5'].t + 0.4), [(2.8, 2.7)], 'adjust', tag='out of the lane')
    go(p, 'X5', r3(p.m['O5'].t - 0.3), [(1.95, 2.15)], 'shuffle', tag='follows the diver')
    p.act('O3', {'type': 'shotready', 'face': 'rim', 'from': r3(c3 - 0.3), 'to': r3(c3 + 0.45)})
    p.shot('O3', r3(c3 + 0.45), three=True)
    p.claim(type='open', player='O3', at='shot', min=2.0, says='X4 held by the screen, X5 held by the dive: corner three')
    intent(p, committed='X4 and X5', threats='new corner + low post screen + high post dive', move='reversal, rebuild, screen, dive',
           read='the ball beats X4 to the corner', result='corner three')
    return v7reg(p, still=[('O4', p.marks['screen'] - 0.3, p.marks['screen_off'] + 0.9), ('X4', p.marks['screen'] - 0.3, p.marks['screen_off'] + 0.9)])


# ---------------------------------------------------------------------------------------- V8 (owner review 29 Dec)
# The overload: the ball on the strong (right) 45, the high post on the STRONG-SIDE ELBOW (not the middle). Ball in the
# corner -> three passes: inside low (post), inside high (elbow), back out to the 45.
ELB_R, ELB_L = (2.6, 5.95), (-2.6, 5.95)            # elbow, just outside the lane (3-second rule)
OV2_R = {'O5': ELB_R, 'O4': LP_R, 'O3': 'R_CORNER', 'O2': 'R_WING', 'O1': 'L_WING'}
ZW2_R = {**ZW_R, 'X1': (2.0, 6.6)}                  # ball on the strong 45: X1 sits on the top side of the elbow
HPE_R = {'X1': (2.25, 6.85), 'X3': (3.8, 6.4), 'X2': (-1.6, 5.6), 'X5': (2.05, 2.5), 'X4': (-0.95, 2.25)}   # elbow catch: X1 digs from the top, X3 pinches, lows home


def ov_base():
    """V8 overload: ball on the strong 45 -> corner. The corner has three passes: low post, elbow, back to the 45. Then the
    ball goes inside high and the other inside player cuts at once"""
    p = Play('e2al8-ov-base', 'E2AL-008 V8: the overload (ball on the strong 45, elbow, low post, corner, weak 45)')
    p.start(OV2_R, ZW2_R, ball='O2')
    p.act('O2', {'type': 'face', 'from': 0.0, 'to': 0.9, 'face': 'rim'})
    p.mark('p_wing_c', 0.2)
    c = p.pass_('O2', 'O3', 1.0, style='bounce', mark='p_corner')
    corner_r(p, 1.0, c)
    p.act('O3', {'type': 'face', 'from': r3(c + 0.05), 'to': r3(c + 2.0), 'face': 'rim'})
    p.mark('threats', r3(c + 0.6))
    # the corner holds the ball while the three passes are shown, then hits the elbow (over the sinking wing defender)
    c2 = p.pass_('O3', 'O5', r3(c + 2.2), style='overhead', fl=0.95, arc=3.0, mark='p_high', min_hold=2.2)
    p.zone(p.marks['p_high'], {'X1': (2.2, 6.75), 'X3': (3.7, 6.15), 'X5': (3.6, 2.35), 'X4': (2.2, 1.6)}, only={'X1', 'X3', 'X5', 'X4'},
           react={'X1': 0.15, 'X3': 0.2, 'X5': 0.1, 'X4': 0.2})
    p.act('O5', {'type': 'face', 'from': r3(c2 + 0.05), 'to': r3(c2 + 0.9), 'face': 'rim'})
    # the other inside player cuts the moment the ball is inside: up the lane, over the defender who fronted him low
    p.move('O4', r3(c2 - 0.15), [(2.35, 2.95), (1.15, 2.75)], 'cut', tag='cuts')
    p.mark('cut', r3(c2 - 0.15))
    go(p, 'X4', r3(c2 + 0.25), [(1.6, 2.1)], 'shuffle', tag='chases the cut')
    intent(p, committed='X4 and X5', threats='corner + low post + elbow', move='ball on the strong 45, corner pass',
           read='three passes from the corner', result='inside pass, the other big cuts')
    return v7reg(p, end=c2 + 1.6)


def ov_flip():
    """V8 skip to the weak 45: nobody moves until he attacks the closeout; then the overload is rebuilt on the new side
    (the low post crosses, the corner runs the baseline, the high post takes the new elbow)"""
    p = Play('e2al8-ov-flip', 'E2AL-008 V8: skip, attack the closeout, then rebuild the overload')
    p.start(OV2_R, ZW2_R, ball='O2')
    c = p.pass_('O2', 'O1', 0.6, style='overhead', fl=1.05, arc=3.3, mark='p_skip')
    p.zone(0.6, {**Z('L_WING'), 'X2': (-4.0, 6.4), 'X4': (-2.4, 2.1), 'X5': (1.6, 2.1), 'X1': (-1.6, 6.3)}, catch=c, onball='X2',
           only={'X1', 'X2', 'X4', 'X5'}, kinds={'X2': 'closeout'}, react={'X2': 0.1})
    go(p, 'X3', 0.75, [(3.3, 7.2), (1.5, 6.9), (0.95, 5.35)], 'run', tag='weak wing over the top of the elbow')
    p.mark('wait', r3(c + 0.05))
    # he attacks the closeout: rip and one hard dribble into the gap
    d0 = r3(c + 0.55)
    p.act('O1', {'type': 'face', 'from': r3(c + 0.04), 'to': r3(d0), 'face': 'rim'})
    d1 = p.dribble('O1', d0, r3(d0 + 0.85), [(-5.3, 5.9), (-4.5, 4.6)], 'run', mark='attack')
    go(p, 'X3', r3(d1 + 0.3), [(0.3, 4.75)], 'shuffle', tag='sinks to the lane')
    p.zone(r3(d0 + 0.1), {'X2': (-4.55, 6.25), 'X1': (-2.75, 5.3), 'X4': (-3.3, 3.45)}, only={'X1', 'X2', 'X4'})
    # NOW the rebuild: low post crosses, corner runs the baseline, high post to the new elbow
    t = r3(d0 + 0.05)
    p.move('O4', t, [(1.4, 3.7), (-1.4, 3.7), LP_L], 'jog', tag='crosses the lane')
    p.move('O3', t, [(5.6, 0.75), (2.4, 0.62), (-2.4, 0.62), (-5.6, 0.75), SPOTS_L_CORNER], 'run', tag='baseline run')
    p.move('O5', r3(t + 0.2), [(0.6, 7.0), ELB_L], 'jog', tag='new elbow')
    p.move('O2', r3(t + 0.4), [(3.2, 7.9)], 'drift', tag='weak 45')
    p.mark('rebuild', t)
    tp = r3(max(d1 + 0.6, p.m['O3'].t - 0.55))
    c2 = p.pass_('O1', 'O3', tp, style='bounce', mark='p_corner', min_hold=0.6)
    p.zone(tp, {**Z('L_CORNER'), 'X5': (-2.35, 1.75), 'X1': (-1.5, 5.3), 'X2': (-3.75, 5.6)}, catch=c2, onball='X4')
    p.mark('rebuilt', r3(c2 + 0.5))
    intent(p, committed='X2 (long closeout), then X4 and X5 again', threats='the weak 45 attacking + the new overload', move='skip, wait, attack, rebuild',
           read='move only after the closeout is attacked', result='the overload on the new strong side')
    return v7reg(p, end=c2 + 1.4, still=[('O3', 0.0, t - 0.05), ('O4', 0.0, t - 0.05), ('O5', 0.0, t + 0.15)])   # owner: they wait for the attack


def hl_high():
    """the elbow catches: the low post reacts at once. X5 steps up to stop the face-up -> the low post gets behind him -> lob -> layup"""
    p = Play('e2al8-hl-high', 'E2AL-008 V8 high-low: elbow catches, low defender steps up, low post behind him')
    p.start(OV2_R, ZW2_R, ball='O2')
    c = p.pass_('O2', 'O5', 0.6, mark='p_hp')
    p.zone(0.6, {**HPE_R, 'X5': (2.3, 2.75)}, catch=c, react={'X1': 0.12})
    p.act('O5', {'type': 'face', 'from': r3(c + 0.05), 'to': r3(c + 0.7), 'face': 'rim'})
    p.mark('face', r3(c + 0.15))
    go(p, 'X5', r3(c + 0.3), [(2.15, 4.1)], 'run', tag='steps up')
    p.mark('stepup', r3(c + 0.3))
    p.move('O4', r3(c + 0.75), [(2.3, 1.55), (1.2, 1.2)], 'cut', tag='behind him')
    c2 = p.pass_('O5', 'O4', r3(max(c + 0.95, p.m['O4'].t - 1.2)), style='overhead', fl=1.0, arc=3.2, lead=True, mark='p_hl', min_hold=0.9)
    p.zone(p.marks['p_hl'] + 0.1, {'X4': (-0.15, 1.95)}, only={'X4'}, react={'X4': 0.25})
    p.layup('O4', c2, finish=(-0.5, 1.45))
    p.claim(type='open', player='O4', at='p_hl_c', min=1.0, says='the low defender stepped up: the low post is behind him')
    intent(p, committed='X5 (low)', threats='the elbow facing + the low post', move='elbow catch, low post reacts',
           read='X5 steps up', result='high-low layup')
    return v7reg(p)


def hl_low():
    """the low post catches: the elbow cuts into the space the help left, never into the post's path"""
    p = Play('e2al8-hl-low', 'E2AL-008 V8 high-low: low post catches, the elbow cuts to the open space')
    p.start(OV2_R, {**ZW2_R, 'X5': (3.3, 1.75)}, ball='O2')
    c = p.pass_('O2', 'O4', 0.6, style='bounce', mark='p_post')
    p.act('O4', {'type': 'face', 'from': r3(c + 0.05), 'to': r3(c + 0.7), 'face': 'rim'})
    p.zone(0.6, {'X4': (1.6, 2.9), 'X5': (3.5, 2.05), 'X2': (-1.45, 4.55)}, only={'X4', 'X5', 'X2'}, react={'X4': 0.2, 'X2': 0.3})
    go(p, 'X1', r3(c + 0.1), [(1.7, 5.5), (1.95, 4.45)], 'run', tag='digs on the post')
    p.mark('help', 0.85)
    p.move('O5', r3(c + 0.45), [(1.55, 5.75), (0.45, 4.35), (-0.55, 2.55), (-0.85, 1.8)], 'cut', tag='cuts to the open space')
    p.mark('cut', r3(c + 0.45))
    c2 = p.pass_('O4', 'O5', r3(p.m['O5'].t - 0.8), style='bounce', lead=True, mark='p_dump', min_hold=0.7)
    p.zone(p.marks['p_dump'] + 0.1, {'X2': (-1.25, 3.7), 'X4': (0.45, 2.35), 'X1': (1.3, 4.6), 'X5': (2.45, 1.55)}, only={'X2', 'X4', 'X1', 'X5'}, react={'X2': 0.15, 'X4': 0.2, 'X1': 0.3, 'X5': 0.25})
    p.layup('O5', c2, finish=(-0.25, 1.2))
    p.claim(type='open', player='O5', at='p_dump_c', min=1.0, says='the help left the rim: the elbow cuts behind it')
    intent(p, committed='X4 (low, helps on the post)', threats='the low post + the cutting elbow', move='post entry, elbow cuts away from the post',
           read='X4 leaves the rim', result='dump-off layup')
    return v7reg(p)


def corner_play(pid, title, sg, finish):
    """V8: elbow entry, the second inside player cuts, the bottom closes on him; the wing on the side of the FREE corner drifts
    down into it -> skip to the corner -> late closeout: three ('shot'), or a fast closeout: shot fake and drive past it ('drive')"""
    m = (lambda x, y: (r3(sg * x), y))
    X = (lambda k: k) if sg > 0 else (lambda k: {'X1': 'X1', 'X2': 'X3', 'X3': 'X2', 'X4': 'X5', 'X5': 'X4'}[k])
    S_, W_ = ('O2', 'O1') if sg > 0 else ('O1', 'O2')          # strong 45 / weak 45
    p = Play(pid, title)
    p.start({'O5': m(*ELB_R), 'O4': m(*LP_R), 'O3': m(6.85, 1.25), S_: m(5.05, 7.0), W_: m(-5.05, 7.0)},
            {X(k): m(*v) for k, v in ZW2_R.items()}, ball=S_)
    c = p.pass_(S_, 'O5', 0.6, mark='p_hp')
    p.zone(0.6, {X(k): m(*v) for k, v in HPE_R.items()}, catch=c, react={X('X1'): 0.12})
    p.act('O5', {'type': 'face', 'from': r3(c + 0.05), 'to': r3(c + 0.7), 'face': 'rim'})
    p.move('O4', r3(c + 0.05), [m(2.0, 1.4), m(0.75, 1.12)], 'cut', tag='cuts to the rim')
    p.mark('cut', r3(c + 0.05))
    p.zone(r3(c + 0.2), {X(k): m(*v) for k, v in {'X5': (1.3, 2.05), 'X4': (-0.15, 1.95), 'X2': (-1.75, 4.35)}.items()},
           only={X('X5'), X('X4'), X('X2')}, react={X('X5'): 0.05, X('X4'): 0.1, X('X2'): 0.15})
    p.mark('collapse', r3(c + 0.75))
    # the wing on the side of the free corner drifts down into it the moment the elbow catches
    p.move(W_, r3(c + 0.1), [m(-6.1, 4.6), m(-6.85, 1.45)], 'run', tag='drifts to the free corner')
    p.mark('drift', r3(c + 0.1))
    t_sk = r3(max(c + 1.15, p.m[W_].t - 0.3, p.m[X('X4')].t - 0.1))
    p.mark('advantage', r3(t_sk - 0.05))
    c2 = p.pass_('O5', W_, t_sk, style='overhead', fl=1.15, arc=3.3, mark='p_skip', min_hold=1.0)
    if finish == 'shot':
        p.move('O4', r3(max(p.m['O4'].t + 0.05, t_sk - 0.2)), [m(1.2, 1.0), m(2.9, 1.15)], 'cut', tag='out of the lane')
        go(p, X('X4'), r3(p.marks['p_skip'] + 0.45), [m(-5.2, 2.2)], 'closeout', tag='too late')
        p.zone(p.marks['p_skip'] + 0.05, {X(k): m(*v) for k, v in {'X2': (-2.6, 4.6), 'X1': (0.4, 5.9)}.items()}, only={X('X2'), X('X1')})
        p.act(W_, {'type': 'shotready', 'face': 'rim', 'from': r3(c2 - 0.35), 'to': r3(c2 + 0.6)})
        p.shot(W_, r3(c2 + 0.6), three=True)
        p.claim(type='open', player=W_, at='p_skip_c', min=2.0, says='the free corner: late closeout, open three')
    else:
        p.move('O4', r3(max(p.m['O4'].t + 0.05, t_sk - 0.2)), [m(1.2, 1.0), m(2.9, 1.15)], 'cut', tag='out of the lane')
        go(p, X('X4'), r3(p.marks['p_skip'] + 0.1), [m(-5.95, 2.5)], 'closeout', tag='flies at him')
        p.zone(p.marks['p_skip'] + 0.05, {X(k): m(*v) for k, v in {'X2': (-2.4, 4.4), 'X1': (0.4, 5.9)}.items()}, only={X('X2'), X('X1')})
        p.act(W_, {'type': 'face', 'from': r3(c2 + 0.04), 'to': r3(c2 + 0.45), 'face': 'rim'})
        p.mark('fake', r3(c2 + 0.05))
        d0 = r3(c2 + 0.5)
        d1 = p.dribble(W_, d0, r3(d0 + 0.9), [m(-6.15, 0.9), m(-4.35, 1.0)], 'run', mark='attack')
        go(p, X('X4'), r3(d0 + 0.3), [m(-5.2, 1.85)], 'run', tag='beaten')
        p.zone(r3(d0 + 0.15), {X('X2'): m(-2.5, 3.5)}, only={X('X2')})
        p.shot(W_, r3(d1 + 0.15), three=False)
        p.claim(type='open', player=W_, at='p_skip_c', min=1.2, says='fast closeout: drive past it')
    # the other bottom defender turns to box out the cutter leaving the lane (never frozen while the ball flies)
    go(p, X('X5'), r3(p.marks['p_skip'] + 0.35), [m(2.05, 1.5)], 'shuffle', tag='boxes out the cutter')
    p.claim(type='open', player='O5', at='p_hp_c', min=0.9, says='the elbow catches facing')
    intent(p, committed='X4, X5 and the weak wing', threats='the cutter at the rim + the free corner', move='elbow entry, second big cuts, wing to the free corner',
           read='the bottom closes: skip to the corner', result=finish)
    return v7reg(p)


def hl_corner():
    return corner_play('e2al8-hl-corner', 'E2AL-008 V8 high-low: elbow catch, the wing drifts to the free corner, corner three', 1, 'shot')


def hl_drive():
    return corner_play('e2al8-hl-drive', 'E2AL-008 V8 high-low: elbow catch, free corner, fast closeout, drive past it', 1, 'drive')


def g2v8():
    return corner_play('e2al8-g2v8', 'E2AL-008 V8 possession 2: elbow entry, cut, the bottom closes, the wing fills the free corner, three', -1, 'shot')


def c8_rev():
    """V8 ball reversal (owner 29 Dec): overload right, the zone shifts, the ball reverses; the left wing attacks the gap; the
    short corner does NOT stand still: he rises into the open space in the middle of the paint, X5 must step up to him, and
    the corner behind him is open: three, the help never gets there"""
    p, c = c8_prefix('e2al8-c8-rev', 'E2AL-008 V8 ch8: reversal, drive, the short corner rises, open corner three')
    c2 = p.pass_('O2', 'O1', r3(c + 0.4), mark='p_rev1', min_hold=0.4)
    p.zone(p.marks['p_rev1'], {'X1': (-0.6, 7.6), 'X2': (-2.9, 6.5), 'X3': (2.6, 6.2), 'X5': (3.3, 1.9), 'X4': (-1.0, 2.2)}, catch=c2, onball='X1')
    c3 = p.pass_('O1', 'O5', r3(c2 + 0.45), mark='p_rev2', min_hold=0.45)
    p.zone(p.marks['p_rev2'], {**Z('L_WING'), 'X2': (-4.1, 6.45), 'X5': (2.2, 1.8), 'X3': (1.6, 5.7)}, catch=c3, onball='X2', kinds={'X2': 'closeout'})
    d0 = r3(c3 + 0.45)
    p.act('O5', {'type': 'face', 'from': r3(c3 + 0.04), 'to': d0, 'face': 'rim'})
    d1 = p.dribble('O5', d0, r3(d0 + 1.0), [(-5.4, 5.6), (-4.0, 4.15), (-2.7, 3.85)], 'run', mark='drive')
    p.zone(r3(d0 + 0.1), {'X4': (-1.6, 2.6), 'X1': (-1.55, 5.35), 'X2': (-4.75, 6.3)}, only={'X1', 'X2', 'X4'})
    # the short corner rises into the free space in the middle of the paint: X5 has to step up to him
    p.move('O4', r3(d0 + 0.2), [(3.4, 2.3), (1.0, 3.35)], 'cut', tag='rises to the middle')
    p.mark('rise', r3(d0 + 0.2))
    go(p, 'X5', r3(d0 + 0.45), [(1.6, 2.3)], 'shuffle', tag='steps up to him')
    p.mark('stepup', r3(d0 + 0.45))
    c4 = p.pass_('O5', 'O3', r3(d1 + 0.05), style='overhead', fl=1.1, arc=3.2, mark='p_corner2', min_hold=0.3)
    go(p, 'X3', r3(p.marks['p_corner2'] + 0.15), [(5.1, 3.0)], 'closeout', tag='too late')
    go(p, 'X5', r3(p.marks['p_corner2'] + 0.3), [(3.4, 1.85)], 'run', tag='too late')
    go(p, 'X1', r3(p.marks['p_corner2'] + 0.25), [(0.1, 4.6)], 'run', tag='rotates back')
    go(p, 'X2', r3(p.marks['p_corner2'] + 0.35), [(-3.5, 4.9)], 'run', tag='sinks to rebound')
    p.act('O3', {'type': 'shotready', 'face': 'rim', 'from': r3(c4 - 0.35), 'to': r3(c4 + 0.6)})
    p.shot('O3', r3(c4 + 0.6), three=True)
    p.claim(type='open', player='O3', at='p_corner2_c', min=2.4, says='the short corner rose: X5 left the corner')
    intent(p, committed='X5 (right low)', threats='the short corner rising + the corner', move='reversal, drive, short corner rises to the middle',
           read='X5 steps up', result='corner three')
    return v7reg(p)


if __name__ == '__main__':
    # V7 (owner brief 28 Dec): the plays of the rebuilt lesson only (V4-V6 plays that left the lesson stay in the code)
    c1_shift(); c3_bad(); c7_reads(); c8_skip(); c8_late()
    c9_congest(); c9_forced(); c9_nothreat(); c9_early(); g1()
    ov_base(); ov_flip(); ex1(); ex2(); hl_high(); hl_low(); hl_corner(); hl_drive(); g2v8(); c8_rev()
    scr2_reads(); c7_r1v7(); g3v7()
    # MASTER PROMPT v2 §03 also on the correct plays kept from V4-V6 (the taught mistakes stay as they are)
    for pid in ('e2al8-c1-shift', 'e2al8-c7-r2', 'e2al8-c7-r3', 'e2al8-c7-deny', 'e2al8-c8-skip', 'e2al8-g1',
                'e2al8-c8-late', 'e2al8-c9-congest', 'e2al8-c9-forced', 'e2al8-c9-nothreat', 'e2al8-c9-early'):   # mistakes: the others stay active, the taught error stays
        f_ = os.path.join(PLAYS_DIR, pid + '.json')
        d_ = json.load(open(f_))
        _alive(d_)
        json.dump(d_, open(f_, 'w'), indent=1)
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(f"{k:22s} {v['duration']:6.2f} s")
