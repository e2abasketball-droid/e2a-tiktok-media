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
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from zone32 import Play32 as Play, zone32_spots as Z, mix, r3  # noqa: E402
from zscreen import zscreen_class, on_path, around  # noqa: E402
from playkit import PLAYS_DIR  # noqa: E402

ZS = zscreen_class(Play)      # V4: a 3-2 play that can screen (learn/lib/zscreen.py, E2AL-029)
ALL = {}


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    d = p.write()
    # V4 (owner review 20 Dec, legs of attacker 5 at 2:00 / 2:05 / 3:36 / 4:58 / 5:39): opt-in engine flag v33legs
    # (E2AL-006 V4: braking cadence + reach guarantee, no planted foot left behind the hips = no lunge / fall) on EVERY play
    d['v33legs'] = True
    json.dump(d, open(os.path.join(PLAYS_DIR, p.pid + '.json'), 'w'), indent=1)
    return p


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
C7_START = {'O1': 'L_SLOT', 'O2': 'R_SLOT', 'O3': 'R_CORNER', 'O4': 'L_SHORT', 'O5': (-2.62, 3.9)}   # V3 (3 s): weak-side post, outside the lane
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
    # 1: a low defender steps up -> the baseline behind him (O3 cuts from the corner)
    p, c = c7('e2al8-c7-r1', 'E2AL-008 ch7 read 1: low defender steps up, baseline behind him', STEPUP)
    p.mark('stepup', p.marks['p_hp'])
    p.move('O3', r3(c - 0.05), [(5.6, 0.8), (2.6, 0.7)], 'cut', tag='baseline')
    c2 = p.pass_('O5', 'O3', r3(c + 0.68), style='bounce', lead=True, mark='p_base', min_hold=0.6)  # V3: 0.07 s earlier (3 s)
    step_out(p, p.marks['p_base'] + 0.02)
    p.zone(p.marks['p_base'] + 0.1, {'X4': (-0.1, 2.05), 'X5': (1.0, 3.3)}, only={'X4', 'X5'})
    p.layup('O3', c2, finish=(0.75, 1.35))
    p.claim(type='open', player='O3', at='p_base_c', min=1.1, says='the baseline behind the step-up')
    reg(p, read='baseline')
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


if __name__ == '__main__':
    c1_shift(); c3_bad(); c3_good(); c4_reads(); c5_baseline(); c6_reads(); c7_reads(); c8_skip(); c8_late()
    c9_congest(); c9_forced(); c9_nothreat(); c9_early(); g1(); g2(); g3()
    hp_reads(); sc_reads()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(f"{k:22s} {v['duration']:6.2f} s")
