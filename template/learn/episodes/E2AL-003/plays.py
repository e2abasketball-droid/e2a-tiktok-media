#!/usr/bin/env python3
"""E2A LEARN 003 - SPAIN PICK AND ROLL: every play of the lesson (game speed; the edit remaps time to the voice).

Man-to-man kit: learn/lib/mankit.py (timed tracks, screens with recorded contact). Coach frame: sx = metres right of
the basket line as seen from half court, y = metres from the baseline, rim (0, 1.575).
Spain set (same geometry as the E2A Spain PnR reels, FBCV v4 lineage, mirrored to the coach frame):
  O1 ball handler at the top, O5 ball screen on X1's right hip -> O1 comes off to the RIGHT, toward the elbow;
  O2 starts on the weak-side (left) block and back-screens X5 (drop) as he turns to the roll, then pops to the left slot;
  O3 ball-side (right) corner, O4 weak-side (left) corner. Xn guards On.

  python3 learn/episodes/E2AL-003/plays.py   -> template/tactical/plays/e2al3-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from mankit import MPlay, r3  # noqa: E402
from playkit import SECURE_CATCH, PLAYS_DIR as PLAYS  # noqa: E402

ALL = {}
START_OFF = {'O1': (0.0, 9.0), 'O2': (-1.6, 2.6), 'O3': (6.6, 1.3), 'O4': (-6.6, 1.3), 'O5': (2.0, 6.4)}
START_DEF = {'X1': (0.0, 8.15), 'X2': (-2.0, 3.6), 'X3': (5.5, 2.2), 'X4': (-4.6, 2.6), 'X5': (1.4, 5.6)}


def reg(p, end=None, **meta):
    p.finish(end=end)
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    d = p.write()
    h0 = getattr(p, 'ball_hand0', None)
    if h0:  # V2: protecting hand of the first dribble set by hand (ballhandling_audit HAND)
        d['ball'][0]['hand'] = h0
    v4flags(d)
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return p


def v4flags(d):
    """V4 (owner review 15 Dec): engine opt-ins of every 003 play (also applied by _v4flags.py to the unchanged JSONs)
    v33faceUp: the ball handler keeps his chest to the rim on his slow sell / retreat steps (0:06, 0:20 back to the basket)
    v33autoClip=False: O5 is drawn by his V3.3 body, never the legacy screen-roll take (0:48 catch, 4:21 'stops early')"""
    d['v33faceUp'] = True
    d['v33autoClip'] = False
    return d


def T_(p, pid, T, pts):
    return p.timed(pid, [(r3(T + t), xy) for t, xy in pts])


def new(pid, title, T=0.0, start_off=None, start_def=None):
    p = MPlay(pid, title)
    p.shot_ready = True
    p.secure_catch = SECURE_CATCH  # V2 (owner review 9 Dec): no dribble on the catch frame, runners keep their speed
    p.start(dict(start_off or START_OFF), dict(start_def or START_DEF))
    return p


# ------------------------------------------------------------------------------------------------ shared pieces
def ballscreen(p, T=0.0):
    """O5 walks up, slows down and is STATIONARY on X1's right hip from 0.94 to 1.40; O1 sells left, comes off tight"""
    T_(p, 'O5', T, [(0.30, (1.8, 6.8)), (0.60, (1.22, 7.55)), (0.78, (0.92, 7.92)), (0.94, (0.78, 8.06)), (1.40, (0.78, 8.06))])
    p.screen('O5', 'X1', T + 0.94, T + 1.40, contact=T + 1.22, kind='ball')
    T_(p, 'O1', T, [(0.35, (-0.28, 9.1)), (0.72, (-0.22, 9.12)), (1.02, (0.55, 9.2)), (1.30, (1.45, 8.98)), (1.62, (2.3, 8.3))])
    T_(p, 'X1', T, [(0.38, (-0.24, 8.22)), (0.80, (-0.1, 8.3)), (1.10, (0.32, 8.52)), (1.32, (0.52, 8.7)), (1.62, (1.25, 8.92))])
    p.mark('ballscreen', T + 0.94)
    p.mark('contact1', T + 1.22)
    p.mark('attack', T + 1.02)


def drop_x5(p, T=0.0):
    T_(p, 'X5', T, [(0.55, (1.48, 5.75)), (1.40, (1.66, 6.08)), (1.62, (1.5, 5.95)), (1.85, (1.35, 5.88))])


O2_WIDE = (-2.75, 2.6)   # V3 (SYS-1, FIBA art. 26): weak-side block spot OUTSIDE the restricted area (+0.15 m margin)


def backscreen(p, T=0.0, hold_to=2.05, wide=False):
    """O2 from the weak-side block up the lane, decelerates and is stationary behind X5 (blind side) from 1.55.
    wide=True (V3): he starts at O2_WIDE (outside the lane) and enters it only when he goes to screen"""
    if wide:
        T_(p, 'O2', T, [(0.25, (-2.4, 2.78)), (0.55, (-1.45, 3.05)), (1.05, (0.3, 4.62)), (1.40, (0.88, 5.2)), (1.55, (0.98, 5.3)),
                        (hold_to, (0.98, 5.3))])
    else:
        T_(p, 'O2', T, [(0.20, (-1.58, 2.66)), (0.62, (-0.9, 3.5)), (1.05, (0.3, 4.62)), (1.40, (0.88, 5.2)), (1.55, (0.98, 5.3)),
                        (hold_to, (0.98, 5.3))])
    p.screen('O2', 'X5', T + 1.55, T + hold_to, contact=T + 1.82, kind='back')
    if wide:   # V3: X2 helps one step higher so the screener runs under him
        T_(p, 'X2', T, [(0.30, (-1.85, 3.85)), (0.75, (-1.2, 4.15)), (1.15, (-0.5, 4.4)), (1.5, (0.2, 4.65)), (1.75, (0.4, 4.75))])
    else:
        T_(p, 'X2', T, [(0.30, (-1.95, 3.66)), (0.75, (-1.35, 3.95)), (1.15, (-0.55, 4.3)), (1.5, (0.2, 4.65)), (1.75, (0.4, 4.75))])
    p.mark('backscreen', T + 1.55)
    p.mark('contact2', T + 1.82)


def roll_start(p, T=0.0):
    T_(p, 'O5', T, [(1.58, (0.62, 7.86)), (1.80, (0.25, 7.4)), (2.10, (-0.3, 6.62))])
    p.roll('O5', T + 1.42, T + 2.6)
    p.mark('roll', T + 1.40)


def pop(p, T=0.0, t0=2.05):
    """O2 relocates to the left slot behind the arc (feet behind the line), turns to the ball"""
    d = t0 - 2.05
    # V2 (owner review 2:26): he ARRIVES and is set (feet behind the line, turned to the rim) ~0.2 s before the catch
    T_(p, 'O2', T, [(2.35 + d, (0.9, 5.8)), (2.65 + d, (0.3, 6.7)), (2.95 + d, (-0.5, 7.6)), (3.2 + d, (-1.1, 8.1)), (3.4 + d, (-1.4, 8.33)), (3.6 + d, (-1.5, 8.38))])
    p.mark('pop', T + t0)


def x2_home(p, T=0.0, t0=2.45):
    """X2 stays with the screener: lets the roller pass, then follows the pop"""
    d = t0 - 2.45
    T_(p, 'X2', T, [(t0, (0.4, 4.75)), (2.8 + d, (0.35, 5.35)), (3.1 + d, (0.05, 6.2)), (3.4 + d, (-0.6, 7.1)), (3.75 + d, (-1.1, 7.6))])


def corners(p, T=0.0, t=3.1):
    T_(p, 'X3', T, [(t, (5.1, 2.4))])
    T_(p, 'X4', T, [(t, (-4.3, 2.7))])


# ------------------------------------------------------------------------------------------------ READS (chapters 1, 3, 4)
def read1(pid='e2al3-r1', T=0.0, title='E2AL-003 read 1: X2 stays home, nobody takes the roll -> pass to the roller'):
    p = new(pid, title)
    ballscreen(p, T); drop_x5(p, T); backscreen(p, T); roll_start(p, T)
    T_(p, 'O1', T, [(1.95, (2.85, 7.3)), (2.25, (3.15, 6.55)), (2.48, (3.27, 6.0)), (2.62, (3.3, 5.84)), (2.9, (3.3, 5.82))])
    T_(p, 'X1', T, [(1.95, (2.05, 8.45)), (2.3, (2.85, 7.4)), (2.7, (3.0, 6.75)), (3.0, (3.02, 6.62))])
    T_(p, 'O5', T, [(2.37, (-0.34, 5.95)), (2.64, (-0.38, 5.27)), (2.92, (-0.42, 4.6)), (3.19, (-0.46, 3.92)), (3.46, (-0.5, 3.25))])
    T_(p, 'X5', T, [(2.2, (1.5, 6.0)), (2.6, (1.6, 5.85)), (2.9, (1.6, 5.45)), (3.35, (1.5, 4.7)), (3.65, (1.2, 4.0)), (4.0, (0.8, 3.3)), (4.35, (0.55, 3.0))])
    pop(p, T); x2_home(p, T)
    corners(p, T)
    p.dribble_to(T + 2.55)
    c = p.pass_('O1', 'O5', T + 2.55, style='overhead', lead=True, fl=0.72, arc=3.0, mark='p_roll')
    p.layup('O5', c, finish=(-0.4, 1.85))   # V4: release in front of the rim (was (-0.6, 1.4), behind it)
    p.claim(type='open', player='O5', at='p_roll_c', min=1.3, says='nobody takes the roll')
    return reg(p, read=1)


def read2(pid='e2al3-r2', T=0.0, title='E2AL-003 read 2: X2 leaves to stop the roll -> O2 pops for the three'):
    p = new(pid, title)
    ballscreen(p, T); drop_x5(p, T); backscreen(p, T); roll_start(p, T)
    T_(p, 'O1', T, [(1.95, (2.85, 7.3)), (2.3, (3.1, 6.62)), (2.6, (3.18, 6.42)), (2.95, (3.2, 6.38))])
    T_(p, 'X1', T, [(1.95, (2.05, 8.45)), (2.3, (2.72, 7.95)), (2.7, (3.05, 7.58)), (3.0, (3.25, 7.42))])
    T_(p, 'O5', T, [(2.45, (-0.72, 5.45)), (2.8, (-0.86, 4.98)), (3.1, (-0.95, 4.95))])
    T_(p, 'X2', T, [(1.95, (0.4, 4.75)), (2.3, (0.05, 4.65)), (2.7, (-0.3, 4.5)), (3.1, (-0.45, 4.35))])
    p.mark('tag', T + 1.95)
    T_(p, 'X5', T, [(2.1, (1.5, 5.85)), (2.45, (1.7, 5.5)), (2.9, (1.55, 5.05)), (3.35, (1.2, 5.15)), (3.82, (0.5, 6.0)), (4.2, (-0.2, 6.8)), (4.5, (-0.6, 7.3)), (4.75, (-0.75, 7.45))])
    p.act('X5', {'type': 'closeout', 'face': 'O2', 'from': T + 3.85, 'to': T + 4.5})
    pop(p, T)
    corners(p, T)
    p.dribble_to(T + 3.35)
    c = p.pass_('O1', 'O2', T + 3.35, style='chest', fl=0.5, mark='p_pop')
    p.hold_to(r3(c + 0.45))
    p.shot('O2', r3(c + 0.45), three=True)
    p.claim(type='open', player='O2', at='p_pop_c', min=2.0, says='the back screener is open on the pop')
    return reg(p, read=2)


def read3(pid='e2al3-r3', T=0.0, title='E2AL-003 read 3: X5 escapes to the roll, X2 home -> O1 attacks the space, pull-up'):
    p = new(pid, title)
    ballscreen(p, T); backscreen(p, T); roll_start(p, T)
    # X5 escapes UNDER the back screen (baseline side) and takes the roll
    T_(p, 'X5', T, [(0.55, (1.48, 5.75)), (1.40, (1.66, 6.08)), (1.65, (1.6, 5.92)), (1.85, (1.55, 5.7)), (2.1, (1.65, 5.25)), (2.4, (1.45, 4.6)), (2.75, (0.8, 4.05)), (3.15, (0.15, 3.55)), (3.55, (0.15, 3.05))])
    T_(p, 'O5', T, [(2.45, (-0.42, 5.5)), (2.8, (-0.5, 4.6)), (3.3, (-0.55, 3.5)), (3.7, (-0.55, 3.15))])
    pop(p, T); x2_home(p, T)
    # O1: nobody in front -> downhill to the free-throw line extended, pull-up
    T_(p, 'O1', T, [(1.95, (2.85, 7.3)), (2.3, (3.1, 6.6)), (2.75, (2.75, 5.75)), (3.1, (2.2, 4.85)), (3.3, (2.15, 4.75))])
    T_(p, 'X1', T, [(1.95, (2.05, 8.45)), (2.3, (2.55, 7.85)), (2.75, (3.0, 7.1)), (3.1, (3.0, 6.75)), (3.4, (2.85, 6.5)), (3.7, (2.75, 6.3))])
    corners(p, T)
    p.dribble_to(T + 3.08)
    p.mark('read', T + 2.75)
    p.shot('O1', T + 3.38, three=False)
    p.claim(type='open', player='O1', at='read', min=1.2, says='nobody in front of the ball')
    return reg(p, read=3)


# ------------------------------------------------------------------------------------------------ CHAPTER 2: poor spacing
def c2_bad():
    off = {'O1': (0.0, 9.0), 'O2': (-1.9, 6.3), 'O3': (4.9, 5.3), 'O4': (-4.9, 5.3), 'O5': (2.0, 6.4)}
    dfn = {'X1': (0.0, 8.15), 'X2': (-1.55, 5.45), 'X3': (3.95, 4.55), 'X4': (-3.95, 4.55), 'X5': (1.4, 5.6)}
    p = new('e2al3-c2-bad', 'E2AL-003 ch2: poor spacing (corners up, back screener too high, paint crowded)', start_off=off, start_def=dfn)
    ballscreen(p)
    T_(p, 'O1', 0, [(1.95, (2.85, 7.35)), (2.3, (3.05, 6.95)), (2.6, (3.1, 6.85))])
    T_(p, 'X1', 0, [(1.95, (2.0, 8.4)), (2.4, (2.6, 7.75)), (2.8, (2.7, 7.55))])
    roll_start(p)
    T_(p, 'O5', 0, [(2.5, (-0.4, 5.6)), (2.9, (-0.5, 4.6)), (3.3, (-0.5, 4.1))])
    T_(p, 'X5', 0, [(1.4, (1.5, 5.75)), (1.9, (1.2, 5.45)), (2.25, (0.8, 4.9)), (2.6, (0.45, 4.25)), (3.0, (0.2, 3.6)), (3.4, (0.15, 3.4))])
    T_(p, 'X4', 0, [(1.8, (-3.7, 4.6)), (2.4, (-2.2, 4.45)), (2.9, (-1.6, 4.4))])          # guards O4 AND the roll
    T_(p, 'X3', 0, [(1.9, (3.7, 4.9)), (2.5, (3.55, 5.35))])                               # guards O3 AND the drive
    T_(p, 'X2', 0, [(1.9, (-1.55, 5.5)), (2.6, (-1.25, 5.25))])
    T_(p, 'O2', 0, [(1.6, (-1.95, 6.4)), (2.4, (-2.3, 6.9))])
    p.dribble_to(2.7)
    p.hold_to(3.9)          # V3 (SYS-1): unshown tail shortened, the roller is not left 3+ s in the lane
    p.mark('dead', 2.7)
    return reg(p, end=4.1)


# ------------------------------------------------------------------------------------------------ CHAPTER 3: timing
def c3_early():
    p = new('e2al3-c3-early', 'E2AL-003 ch3: back screen too early (before the roll): X5 sees it, steps around, nothing changes',
            start_off=dict(START_OFF, O2=(-1.2, 3.2)), start_def=dict(START_DEF, X2=(-1.7, 4.0)))
    ballscreen(p)
    T_(p, 'O2', 0, [(0.3, (-0.9, 3.6)), (0.6, (-0.3, 4.25)), (0.9, (0.45, 4.95)), (1.15, (0.85, 5.2)), (1.3, (0.98, 5.3)), (2.3, (0.98, 5.3))])
    p.screen('O2', 'X5', 1.3, 2.3, contact=None, kind='back', hit=False)
    T_(p, 'X2', 0, [(0.3, (-1.5, 4.25)), (0.6, (-0.95, 4.5)), (0.95, (-0.2, 4.6)), (1.3, (0.4, 4.75))])
    T_(p, 'X5', 0, [(0.55, (1.6, 5.85)), (1.4, (2.0, 6.3)), (1.85, (1.95, 5.5)), (2.25, (1.5, 4.45)), (2.6, (0.95, 3.85)), (3.0, (0.35, 3.45)), (3.4, (0.15, 3.15))])
    roll_start(p)
    T_(p, 'O5', 0, [(2.45, (-0.42, 5.5)), (2.8, (-0.5, 4.6)), (3.3, (-0.55, 3.6)), (3.7, (-0.55, 3.3)),
                    (4.05, (-0.85, 3.2)), (4.4, (-1.6, 3.0)), (4.75, (-2.4, 2.8)), (5.0, (-2.75, 2.75))])   # V3 (SYS-1): clears the lane
    T_(p, 'O1', 0, [(1.95, (2.85, 7.3)), (2.3, (3.1, 6.62)), (2.6, (3.18, 6.42)), (2.95, (3.2, 6.38))])
    T_(p, 'X1', 0, [(1.95, (2.05, 8.45)), (2.3, (2.72, 7.95)), (2.7, (3.0, 7.4)), (3.0, (3.1, 7.25))])
    pop(p, 0, t0=2.3); x2_home(p, 0, t0=2.7)
    corners(p)
    p.dribble_to(4.2)
    p.mark('early', 1.3)
    return reg(p, end=4.6)


def c3_late():
    p = new('e2al3-c3-late', 'E2AL-003 ch3: back screen too late: X5 is already with the roller, the screen hits nobody',
            start_off=dict(START_OFF, O2=O2_WIDE))
    ballscreen(p)
    T_(p, 'X5', 0, [(0.55, (1.48, 5.75)), (1.40, (1.66, 6.08)), (1.62, (1.45, 5.85)), (2.1, (0.95, 5.05)), (2.45, (0.4, 4.4)), (2.8, (0.15, 3.9)),
                    (3.3, (0.12, 3.45)), (3.7, (0.15, 3.1))])
    roll_start(p)
    T_(p, 'O5', 0, [(2.45, (-0.42, 5.5)), (2.8, (-0.5, 4.6)), (3.3, (-0.55, 3.5)), (3.7, (-0.55, 3.15)),
                    (4.05, (-0.85, 3.05)), (4.4, (-1.6, 2.9)), (4.75, (-2.4, 2.78)), (5.0, (-2.75, 2.75))])     # V3 (SYS-1): clears the lane
    T_(p, 'O2', 0, [(1.2, (-2.75, 2.6)), (1.7, (-2.5, 3.1)), (2.1, (-1.85, 3.9)), (2.5, (-1.5, 5.0)), (2.9, (-0.5, 5.9)), (3.3, (0.3, 6.2)), (3.6, (0.45, 6.25)), (4.2, (0.45, 6.25))])
    p.screen('O2', 'X5', 3.6, 4.2, contact=None, kind='back', hit=False)
    T_(p, 'X2', 0, [(1.4, (-2.0, 3.6)), (2.0, (-2.6, 4.4)), (2.5, (-2.15, 5.55)), (2.9, (-1.0, 6.4)), (3.3, (-0.3, 6.85))])
    T_(p, 'O1', 0, [(1.95, (2.85, 7.3)), (2.3, (3.1, 6.62)), (2.6, (3.18, 6.42)), (2.95, (3.2, 6.38))])
    T_(p, 'X1', 0, [(1.95, (2.05, 8.45)), (2.3, (2.72, 7.95)), (2.7, (3.0, 7.4)), (3.0, (3.1, 7.25))])
    corners(p)
    p.dribble_to(4.2)
    p.mark('late', 3.6)
    return reg(p, end=4.6)


# ------------------------------------------------------------------------------------------------ CHAPTER 5: coverages
def c5_drop():
    """V2 (owner review 2:54): X5 sits in the deep drop in the middle of the lane; O2 comes across from the weak block and
    sets the back screen on X5's RIM side, so X5 is trapped above the screen. O5 rolls down the LEFT half of the lane
    (>= 1.4 m from the screen), and O1 lobs the ball over the pinned pair into the space behind the screener's back.
    O2 / X2 stay on the right of the lane, the left of the paint is empty for the finish."""
    # V3 (audit E2AL-003-S-3SEC, FIBA Art. 26): O2 waits on the weak block OUTSIDE the lane line, enters the restricted
    # area only from t ~0.55, screens 1.70-3.2 and is out by ~3.7; 3-second counter <= 2.8 s before O5's catch/layup.
    dfn = dict(START_DEF, X5=(0.6, 5.2), X2=(-1.95, 1.95))
    off = dict(START_OFF, O2=(-2.62, 2.6))
    p = new('e2al3-c5-drop', 'E2AL-003 ch5: deep drop, the back screen traps X5 above it, lob behind the screener, roller finishes', start_off=off, start_def=dfn)
    ballscreen(p)
    T_(p, 'O2', 0, [(0.25, (-2.75, 2.6)), (0.6, (-2.55, 2.85)), (0.95, (-1.3, 3.4)), (1.25, (-0.1, 3.9)), (1.5, (0.45, 4.2)), (1.70, (0.62, 4.3)),
                    (3.2, (0.62, 4.3)), (3.45, (0.9, 4.3)), (3.7, (1.6, 4.15)), (3.95, (2.45, 3.8)), (4.35, (3.0, 3.6))])
    p.screen('O2', 'X5', 1.70, 3.2, contact=1.95, kind='back')
    T_(p, 'X2', 0, [(0.3, (-2.2, 2.0)), (0.8, (-1.2, 2.55)), (1.3, (0.55, 3.2)), (1.75, (1.25, 3.8)), (3.3, (1.3, 3.72)), (3.6, (1.7, 3.4)), (3.95, (2.3, 3.05)), (4.3, (2.55, 2.85))])
    T_(p, 'X5', 0, [(0.6, (0.6, 5.25)), (1.4, (0.6, 5.2)), (1.95, (0.62, 5.05)), (2.4, (0.7, 5.15)), (2.9, (0.6, 5.35)), (3.3, (0.0, 4.95)),
                    (3.7, (-0.3, 4.05)), (4.1, (-0.4, 3.25))])
    p.act('X5', {'type': 'bump', 'from': 1.91, 'to': 2.3})
    T_(p, 'O5', 0, [(1.58, (0.62, 7.86)), (1.80, (0.25, 7.4)), (2.10, (-0.3, 6.62)), (2.45, (-0.75, 5.65)), (2.8, (-0.95, 4.65)), (3.15, (-0.9, 3.75)),
                    (3.45, (-0.8, 3.2))])
    p.roll('O5', 1.42, 3.0)
    T_(p, 'O1', 0, [(1.95, (2.85, 7.3)), (2.3, (3.0, 6.8)), (2.6, (3.05, 6.6))])
    T_(p, 'X1', 0, [(1.95, (2.05, 8.45)), (2.3, (2.6, 7.7)), (2.7, (2.85, 7.35))])
    corners(p)
    p.mark('roll', 1.40)
    p.mark('open', 2.3)
    p.dribble_to(2.55)
    c = p.pass_('O1', 'O5', 2.55, style='overhead', lead=True, fl=0.78, arc=3.3, mark='p_roll')
    p.layup('O5', c, finish=(-0.45, 2.15))   # V4: in front of the rim (was (-0.5, 1.45))
    p.claim(type='open', player='O5', at='p_roll_c', min=1.3, says='lob behind the screener, X5 trapped above the screen')
    return reg(p)


def c5_switch(pid='e2al3-c5-switch', T=0.0, pre=None):
    p = pre or new(pid, 'E2AL-003 ch5: switch, then the back screen on the small defender, the roller seals and scores')
    T_(p, 'O5', T, [(0.30, (1.8, 6.8)), (0.60, (1.22, 7.55)), (0.78, (0.92, 7.92)), (0.94, (0.78, 8.06)), (1.40, (0.78, 8.06))])
    p.screen('O5', 'X1', T + 0.94, T + 1.40, contact=T + 1.22, kind='ball')
    T_(p, 'O1', T, [(0.35, (-0.28, 9.1)), (0.72, (-0.22, 9.12)), (1.02, (0.55, 9.2)), (1.30, (1.45, 8.98)), (1.62, (2.3, 8.6)), (1.95, (2.9, 8.3)),
                    (2.3, (3.25, 8.05)), (2.6, (3.3, 8.0))])
    T_(p, 'X1', T, [(0.38, (-0.24, 8.22)), (0.80, (-0.1, 8.3)), (1.10, (0.32, 8.52)), (1.32, (0.48, 8.7)), (1.6, (0.75, 8.55)), (1.85, (0.95, 7.75)),
                    (2.2, (1.0, 6.85)), (2.6, (1.42, 6.25)), (2.95, (1.3, 5.0)), (3.3, (0.55, 4.05)), (3.6, (-0.1, 3.45)), (3.95, (-0.25, 3.35))])
    T_(p, 'X5', T, [(0.55, (1.5, 5.8)), (1.0, (1.65, 6.5)), (1.3, (1.9, 7.25)), (1.62, (2.15, 7.7)), (1.95, (2.25, 7.85)), (2.4, (2.3, 8.05))])
    p.guard('X5', 'O1', T + 1.25); p.guard('X1', 'O5', T + 1.25)
    p.act('X1', {'type': 'call', 'from': T + 0.7, 'to': T + 1.05})
    T_(p, 'O5', T, [(1.58, (0.62, 7.86)), (1.85, (0.3, 7.2)), (2.2, (-0.1, 6.2)), (2.6, (-0.25, 5.0)), (3.0, (-0.3, 3.6)), (3.4, (0.05, 2.95)), (3.7, (0.35, 2.75))])
    p.roll('O5', T + 1.42, T + 3.0)
    p.act('O5', {'type': 'seal', 'face': 'O1', 'from': T + 3.3, 'to': T + 4.4})
    T_(p, 'O2', T, [(0.4, (-1.2, 3.4)), (0.9, (-0.3, 4.6)), (1.4, (0.45, 5.6)), (1.75, (0.75, 6.0)), (2.6, (0.75, 6.0)), (3.05, (0.55, 6.55)),
                    (3.4, (0.0, 7.3)), (3.75, (-0.8, 8.0)), (4.1, (-1.4, 8.35))])
    p.screen('O2', 'X1', T + 1.75, T + 2.6, contact=T + 2.2, kind='back')
    T_(p, 'X2', T, [(1.0, (-1.7, 4.4)), (1.8, (-1.5, 4.8)), (2.6, (-1.4, 5.4)), (3.0, (-1.3, 6.2)), (3.6, (-1.6, 7.3)), (4.0, (-1.8, 7.6))])
    corners(p, T)
    p.mark('switch', T + 1.25)
    p.mark('roll', T + 1.40)
    p.dribble_to(T + 3.3)
    c = p.pass_('O1', 'O5', T + 3.3, style='overhead', fl=0.95, mark='p_in')
    p.layup('O5', c, finish=(0.35, 2.05))   # V4: power finish in front of the rim (was (0.5, 1.4), under it)
    p.claim(type='open', player='O5', at='p_in_c', min=0.7, says='sealed under the basket (small defender on his back)')
    if pre is None:
        return reg(p)
    return p


def c5_slip():
    p = new('e2al3-c5-slip', 'E2AL-003 ch5: early switch, the screener slips before contact and dives')
    T_(p, 'O5', 0, [(0.30, (1.7, 6.8)), (0.60, (1.25, 7.5)), (0.85, (1.0, 7.72)), (1.1, (0.7, 7.3)), (1.4, (0.35, 6.35)), (1.75, (0.05, 5.0)),
                    (2.1, (-0.12, 3.85)), (2.45, (-0.25, 2.95))])
    p.roll('O5', 0.85, 2.0)
    T_(p, 'X5', 0, [(0.5, (1.95, 6.3)), (0.9, (2.15, 7.4)), (1.2, (1.8, 8.3)), (1.6, (1.35, 8.55))])
    T_(p, 'X1', 0, [(0.4, (-0.1, 8.2)), (0.9, (0.3, 8.1)), (1.2, (0.15, 7.55)), (1.6, (1.1, 6.9)), (2.0, (0.95, 5.6)), (2.4, (0.65, 4.6)), (2.75, (0.45, 4.2)), (3.2, (0.3, 3.2)), (3.7, (0.15, 2.6))])
    p.guard('X5', 'O1', 0.85); p.guard('X1', 'O5', 0.85)
    p.act('X5', {'type': 'call', 'from': 0.45, 'to': 0.8})
    T_(p, 'O1', 0, [(0.35, (-0.28, 9.1)), (0.72, (-0.22, 9.12)), (1.0, (0.15, 9.25)), (1.35, (0.5, 9.35))])
    T_(p, 'O2', 0, [(0.5, (-2.5, 2.5)), (1.0, (-3.7, 3.5)), (1.55, (-4.45, 5.2)), (1.95, (-4.6, 6.0))])
    T_(p, 'X2', 0, [(0.5, (-2.2, 3.5)), (1.0, (-3.0, 4.2)), (1.6, (-3.6, 5.2)), (2.0, (-3.8, 5.6))])
    corners(p, 0, t=2.0)
    p.mark('slip', 0.85)
    p.dribble_to(1.2)
    p.hold_to(1.45)  # pick-up and load overhead
    # V2 (owner review 3:17): lob over the switch into the diver's run, caught above the head in front of the rim
    c = p.pass_('O1', 'O5', 1.45, style='overhead', lead=True, fl=0.72, arc=3.3, mark='p_slip')
    p.layup('O5', c, finish=(-0.3, 1.85))   # V4: in front of the rim (was (-0.55, 1.45))
    p.claim(type='open', player='O5', at='p_slip_c', min=0.9, says='the slip beats the switch')
    return reg(p)


def hedge(p, T=0.0):
    """X5 hedges high above the screen; O1 is pushed back and wide; X1 recovers over; O2 back-screens X5's recovery"""
    T_(p, 'O5', T, [(0.30, (1.8, 6.8)), (0.60, (1.22, 7.55)), (0.78, (0.92, 7.92)), (0.94, (0.78, 8.06)), (1.40, (0.78, 8.06))])
    p.screen('O5', 'X1', T + 0.94, T + 1.40, contact=T + 1.22, kind='ball')
    T_(p, 'O1', T, [(0.35, (-0.28, 9.1)), (0.72, (-0.22, 9.12)), (1.02, (0.55, 9.3)), (1.3, (1.2, 9.6)), (1.6, (1.95, 9.95)), (1.9, (2.75, 10.0)),
                    (2.25, (3.05, 9.85))])
    T_(p, 'X1', T, [(0.38, (-0.24, 8.22)), (0.80, (-0.1, 8.3)), (1.10, (0.32, 8.52)), (1.32, (0.48, 8.7)), (1.6, (0.95, 9.4)), (1.95, (1.85, 10.15)),
                    (2.3, (2.4, 10.45)), (2.6, (2.3, 10.25))])
    T_(p, 'X5', T, [(0.5, (1.6, 6.4)), (0.9, (1.75, 7.45)), (1.25, (1.95, 8.45)), (1.55, (2.1, 8.9)), (1.8, (2.12, 8.98)), (2.1, (1.95, 8.55)),
                    (2.4, (1.85, 7.65)), (2.6, (1.95, 7.4)), (2.85, (2.45, 7.2)), (3.1, (2.6, 6.6)), (3.4, (2.45, 6.1)), (3.7, (2.4, 5.95)), (4.0, (2.3, 5.75)), (4.3, (2.1, 5.5))])
    p.act('X5', {'type': 'blitz', 'face': 'O1', 'from': T + 1.15, 'to': T + 1.75})
    # V2 (owner review 3:26): the short roll stays on the RIGHT half (x ~0.75), away from the weak-side help
    T_(p, 'O5', T, [(1.7, (0.55, 7.62)), (2.0, (0.3, 6.9)), (2.3, (0.45, 6.25)), (2.6, (0.7, 5.85)), (2.85, (0.76, 5.75))])
    p.roll('O5', T + 1.42, T + 2.4)
    # V2: the back screen is set low on X5's recovery line (right of the lane), off the lob's flight and >= 1.4 m from the roll
    T_(p, 'O2', T, [(0.5, (-1.2, 3.4)), (1.0, (0.0, 4.6)), (1.45, (1.2, 5.8)), (1.8, (1.72, 6.38)), (2.1, (1.9, 6.6)), (2.85, (1.9, 6.6))])
    p.screen('O2', 'X5', T + 2.1, T + 2.8, contact=T + 2.5, kind='back')
    p.mark('hedge', T + 1.15)
    p.mark('shortroll', T + 1.6)


def c5_hedge():
    p = new('e2al3-c5-hedge', 'E2AL-003 ch5: hedge, pass behind it to the short roll, 4 v 3, the roller scores from the middle')
    hedge(p)
    T_(p, 'O2', 0, [(3.25, (1.6, 6.92)), (3.5, (0.95, 7.5)), (3.8, (0.0, 8.15)), (4.15, (-0.9, 8.42)), (4.5, (-1.4, 8.42)), (4.8, (-1.55, 8.4))])
    T_(p, 'X2', 0, [(0.6, (-1.75, 4.0)), (1.0, (-1.45, 4.3)), (1.8, (-1.55, 4.95)), (2.6, (-1.7, 5.15)), (3.2, (-1.85, 5.65)), (3.6, (-1.95, 6.4)), (4.0, (-1.95, 6.8))])
    corners(p, 0, t=3.0)
    p.dribble_to(2.05)
    c = p.pass_('O1', 'O5', 2.05, style='overhead', fl=0.62, arc=3.4, mark='p_short')
    T_(p, 'O5', 0, [(3.0, (0.8, 5.55)), (3.55, (0.88, 4.6)), (3.8, (0.92, 4.38)), (4.0, (0.92, 4.34))])
    p.dribble_to(3.55)  # auto_cross picks the left hand (X5 recovers on his right); >= 0.55 s after the secure catch (ball_rules)
    p.shot('O5', 4.05, three=False)  # pull-up: 0.5 s gather (pullup_gather)
    p.claim(type='open', player='O5', at='p_short_c', min=1.2, says='short-roll catch in the middle, 4 v 3')
    return reg(p)


# ------------------------------------------------------------------------------------------------ CHAPTER 6: the other two
def c6_help():
    p = new('e2al3-c6-help', 'E2AL-003 ch6: weak-side X4 helps on the roller, O4 lifts, kick-out, open three')
    ballscreen(p); drop_x5(p); backscreen(p); roll_start(p)
    T_(p, 'O1', 0, [(1.95, (2.85, 7.3)), (2.25, (3.15, 6.55)), (2.48, (3.27, 6.0)), (2.62, (3.3, 5.84)), (2.9, (3.3, 5.82))])
    T_(p, 'X1', 0, [(1.95, (2.05, 8.45)), (2.3, (2.85, 7.4)), (2.7, (3.0, 6.75)), (3.0, (3.02, 6.62))])
    T_(p, 'O5', 0, [(2.37, (-0.34, 5.95)), (2.64, (-0.38, 5.27)), (2.92, (-0.42, 4.6)), (3.15, (-0.45, 4.3))])
    T_(p, 'X5', 0, [(2.2, (1.5, 6.0)), (2.6, (1.45, 5.6)), (3.0, (1.0, 4.95)), (3.4, (0.55, 4.45))])
    T_(p, 'X4', 0, [(1.8, (-4.55, 2.62)), (2.15, (-4.0, 2.8)), (2.5, (-2.85, 3.2)), (2.85, (-1.65, 3.5)), (3.1, (-1.25, 3.6)), (3.35, (-1.3, 3.65)),
                    (3.75, (-2.0, 4.0)), (4.25, (-3.0, 4.6)), (4.7, (-3.75, 5.1)), (5.0, (-4.2, 5.35)), (5.2, (-4.4, 5.45))])
    p.act('X4', {'type': 'closeout', 'face': 'O4', 'from': 4.0, 'to': 5.2})
    T_(p, 'O4', 0, [(2.0, (-6.6, 1.35)), (2.4, (-6.45, 2.2)), (2.8, (-6.1, 3.6)), (3.2, (-5.7, 5.0)), (3.55, (-5.45, 5.85)), (3.8, (-5.4, 6.0))])
    T_(p, 'O3', 0, [(2.4, (6.6, 1.3)), (3.0, (6.65, 1.6))])
    pop(p); x2_home(p)
    T_(p, 'X3', 0, [(3.1, (5.1, 2.4))])
    p.mark('help', 2.25)
    p.mark('lift', 2.2)
    p.dribble_to(3.15)
    c = p.pass_('O1', 'O4', 3.15, style='chest', mark='p_kick')
    p.hold_to(r3(c + 0.5))
    p.shot('O4', r3(c + 0.5), three=True)
    p.claim(type='open', player='O4', at='p_kick_c', min=1.6, says='the help is punished: open three')
    return reg(p)


# ------------------------------------------------------------------------------------------------ CHAPTER 7: mistakes
def m_angle():
    p = new('e2al3-m-angle', 'E2AL-003 ch7 mistake: flat screen angle, no contact, X1 goes over and stays in front', start_off=dict(START_OFF, O2=O2_WIDE))
    T_(p, 'O5', 0, [(0.30, (1.8, 6.8)), (0.60, (1.35, 7.35)), (0.94, (1.05, 7.75)), (1.40, (1.05, 7.75))])
    p.screen('O5', 'X1', 0.94, 1.40, contact=None, kind='ball', hit=False)
    T_(p, 'O1', 0, [(0.35, (-0.28, 9.1)), (0.72, (-0.22, 9.12)), (1.02, (0.55, 9.3)), (1.3, (1.45, 9.2)), (1.62, (2.3, 8.75)), (1.95, (2.85, 8.2)),
                    (2.3, (3.15, 7.7)), (2.6, (3.2, 7.5))])
    T_(p, 'X1', 0, [(0.38, (-0.24, 8.22)), (0.80, (-0.1, 8.3)), (1.0, (0.3, 8.45)), (1.3, (0.95, 8.6)), (1.62, (1.8, 8.3)), (1.95, (2.35, 7.6)),
                    (2.3, (2.65, 7.1)), (2.6, (2.7, 6.95))])
    T_(p, 'O5', 0, [(1.75, (0.9, 7.25)), (2.1, (0.45, 6.3)), (2.5, (0.05, 5.15)), (2.85, (-0.1, 4.6)), (3.1, (-0.12, 4.5))])
    T_(p, 'X5', 0, [(0.55, (1.48, 5.75)), (1.4, (1.6, 5.9)), (1.9, (1.25, 5.3)), (2.4, (0.75, 4.5))])
    p.dribble_to(3.4, hand='engine')  # X1 goes over and turns in front: a handed dribble whips with the body
    p.mark('noangle', 1.0)
    return reg(p, end=3.6)


def m_norelocate():
    p = new('e2al3-m-norelocate', 'E2AL-003 ch7 mistake: the back screener stays in the paint, X2 guards two players',
            start_off=dict(START_OFF, O2=O2_WIDE))
    ballscreen(p); drop_x5(p); backscreen(p, hold_to=2.05, wide=True); roll_start(p)
    # V3 (SYS-1): he stays in the paint, then only drifts up to the free-throw line (never back to the arc): <= 2.8 s inside
    T_(p, 'O2', 0, [(2.35, (0.98, 5.3)), (2.55, (0.97, 5.5)), (2.75, (0.93, 5.85)), (2.95, (0.9, 6.08)), (3.4, (0.88, 6.15))])
    T_(p, 'O1', 0, [(1.95, (2.85, 7.3)), (2.3, (3.1, 6.62)), (2.6, (3.18, 6.42)), (2.95, (3.2, 6.38))])
    T_(p, 'X1', 0, [(1.95, (2.05, 8.45)), (2.3, (2.72, 7.95)), (2.7, (3.05, 7.58)), (3.0, (3.2, 7.35))])
    T_(p, 'O5', 0, [(2.45, (-0.72, 5.45)), (2.8, (-0.86, 4.98)), (3.1, (-0.95, 4.95))])
    T_(p, 'X2', 0, [(1.95, (0.4, 4.75)), (2.4, (0.15, 4.7)), (2.9, (-0.1, 4.55))])
    T_(p, 'X5', 0, [(2.1, (1.5, 5.85)), (2.45, (1.7, 5.5)), (2.9, (1.75, 5.05)), (3.3, (1.6, 4.7))])
    corners(p)
    p.dribble_to(3.4)
    p.hold_to(3.8)          # V3 (SYS-1): unshown tail shortened
    p.mark('stuck', 2.9)
    return reg(p, end=4.0)


def m_rollstop():
    p = new('e2al3-m-rollstop', 'E2AL-003 ch7 mistake: the roller stops too early, X5 recovers in front',
            start_off=dict(START_OFF, O2=O2_WIDE))
    ballscreen(p); drop_x5(p); backscreen(p, hold_to=2.05, wide=True)
    T_(p, 'O2', 0, [(2.35, (0.55, 5.45)), (2.6, (-0.3, 5.7)), (2.85, (-1.2, 6.0)), (3.15, (-1.9, 6.6)),
                    (3.5, (-2.3, 7.3)), (3.8, (-2.4, 7.5))])   # V3 (SYS-1): relocates to the weak-side slot
    T_(p, 'O5', 0, [(1.62, (0.64, 7.88)), (1.85, (0.38, 7.38)), (2.1, (0.18, 6.98)), (2.3, (0.15, 6.9))])
    p.roll('O5', 1.42, 2.0)
    T_(p, 'X5', 0, [(2.2, (1.4, 6.05)), (2.5, (1.1, 6.35)), (2.8, (0.8, 6.45))])
    T_(p, 'O1', 0, [(1.95, (2.85, 7.3)), (2.3, (3.1, 6.62)), (2.6, (3.18, 6.42)), (2.95, (3.2, 6.38))])
    T_(p, 'X1', 0, [(1.95, (2.05, 8.45)), (2.3, (2.72, 7.95)), (2.7, (3.05, 7.58)), (3.0, (3.2, 7.35))])
    T_(p, 'X2', 0, [(2.0, (0.4, 4.75)), (2.6, (0.3, 4.9))])
    corners(p)
    p.dribble_to(3.4)
    p.mark('stop', 2.1)
    return reg(p, end=3.6)


def m_predetermine():
    p = new('e2al3-m-predetermine', 'E2AL-003 ch7 mistake: the ball handler decided before the read, the pass goes into the help')
    ballscreen(p); drop_x5(p); backscreen(p); roll_start(p)
    T_(p, 'O1', 0, [(1.95, (2.85, 7.3)), (2.25, (3.1, 6.7)), (2.5, (3.2, 6.45)), (2.8, (3.22, 6.4))])
    T_(p, 'X1', 0, [(1.95, (2.05, 8.45)), (2.3, (2.72, 7.95)), (2.7, (3.05, 7.58)), (3.0, (3.2, 7.35))])
    T_(p, 'O5', 0, [(2.45, (-0.72, 5.45)), (2.8, (-0.86, 4.98)), (3.1, (-0.95, 4.95))])
    T_(p, 'X2', 0, [(1.95, (0.4, 4.75)), (2.3, (0.05, 4.65)), (2.7, (-0.3, 4.5)), (3.1, (-0.45, 4.35))])
    T_(p, 'X5', 0, [(2.1, (1.5, 5.85)), (2.45, (1.65, 5.9)), (2.9, (1.45, 6.05)), (3.3, (0.9, 5.95))])
    pop(p)
    corners(p)
    p.dribble_to(2.6)
    # V2: the forced pass is INTERCEPTED by the help (X2 steps into the lane and catches it): no ball through a body
    c = p.pass_('O1', 'X2', 2.6, style='chest', mark='p_bad')
    p.hold_to(4.2)
    p.mark('help', 2.3)
    return reg(p, end=4.3)


def m_moving():
    p = new('e2al3-m-moving', 'E2AL-003 ch7 mistake: moving screen (contact while the screener is still moving) = offensive foul', start_off=dict(START_OFF, O2=O2_WIDE))
    T_(p, 'O5', 0, [(0.30, (1.8, 6.8)), (0.60, (1.3, 7.45)), (0.9, (1.0, 7.9)), (1.1, (0.9, 8.2)), (1.3, (0.85, 8.5)), (1.5, (0.95, 8.6))])
    p.screen('O5', 'X1', 0.94, 1.5, contact=1.1, kind='ball', legal=False)
    T_(p, 'O1', 0, [(0.35, (-0.28, 9.1)), (0.72, (-0.22, 9.12)), (1.02, (0.4, 9.35)), (1.35, (1.2, 9.45)), (1.7, (1.9, 9.2)), (2.0, (2.05, 9.1))])
    T_(p, 'X1', 0, [(0.38, (-0.24, 8.22)), (0.80, (-0.1, 8.3)), (1.05, (0.22, 8.45)), (1.3, (0.15, 8.75)), (1.7, (0.3, 8.85))])
    T_(p, 'X5', 0, [(0.55, (1.48, 5.75)), (1.4, (1.66, 6.08))])
    p.dribble_to(1.9)
    p.hold_to(2.4)
    p.mark('foul', 1.1)
    return reg(p, end=2.6)


def m_static():
    p = new('e2al3-m-static', 'E2AL-003 ch7 mistake: everybody else stands still, the help is free', start_off=dict(START_OFF, O2=O2_WIDE))
    ballscreen(p); drop_x5(p); roll_start(p)
    T_(p, 'O5', 0, [(2.37, (-0.34, 5.95)), (2.7, (-0.4, 5.0)), (3.1, (-0.45, 4.2))])
    T_(p, 'X5', 0, [(2.1, (1.0, 5.4)), (2.5, (0.55, 4.7)), (2.9, (0.35, 4.1)), (3.2, (0.25, 3.7))])
    T_(p, 'X2', 0, [(1.9, (-1.75, 3.75)), (2.5, (-1.35, 4.1)), (3.0, (-1.2, 4.0))])
    T_(p, 'X4', 0, [(2.0, (-4.4, 2.7)), (2.6, (-3.3, 3.25)), (3.0, (-3.0, 3.55))])
    T_(p, 'X3', 0, [(2.2, (4.9, 2.6)), (2.8, (4.5, 3.0))])
    T_(p, 'O1', 0, [(1.95, (2.85, 7.3)), (2.3, (3.1, 6.62)), (2.6, (3.18, 6.42)), (2.95, (3.2, 6.38))])
    T_(p, 'X1', 0, [(1.95, (2.05, 8.45)), (2.3, (2.72, 7.95)), (2.7, (3.05, 7.58)), (3.0, (3.2, 7.35))])
    p.dribble_to(3.2)
    p.hold_to(3.8)          # V3 (SYS-1): unshown tail shortened
    p.mark('free', 2.6)
    return reg(p, end=4.0)


# ------------------------------------------------------------------------------------------------ CHAPTER 8: game possessions
PRE_OFF = {'O1': (-1.3, 12.6), 'O2': (-4.6, 6.6), 'O3': (5.2, 6.3), 'O4': (-6.6, 1.3), 'O5': (2.7, 2.6)}
PRE_DEF = {'X1': (-1.1, 11.6), 'X2': (-3.9, 5.9), 'X3': (4.6, 5.6), 'X4': (-4.6, 2.6), 'X5': (2.05, 3.05)}
TP = 2.6


def pre(pid, title, o2=(-1.6, 2.6)):
    """2.6 s of game flow before the action: O1 brings the ball up, O3 fills the corner, O2 cuts to the weak block,
    O5 comes up from the block to his screening spot. Every defender stays with his man."""
    p = MPlay(pid, title)
    p.secure_catch = SECURE_CATCH
    p.shot_ready = True
    p.start(dict(PRE_OFF), dict(PRE_DEF))
    T_(p, 'O1', 0, [(0.8, (-1.0, 11.4)), (1.7, (-0.45, 10.0)), (2.6, (0.0, 9.0))])
    T_(p, 'X1', 0, [(0.8, (-0.85, 10.5)), (1.7, (-0.35, 9.1)), (2.6, (0.0, 8.15))])
    T_(p, 'O3', 0, [(0.9, (5.6, 5.0)), (1.8, (6.4, 2.6)), (2.6, (6.6, 1.3))])
    T_(p, 'X3', 0, [(1.0, (5.0, 4.4)), (1.9, (5.45, 2.9)), (2.6, (5.5, 2.2))])
    T_(p, 'O2', 0, [(0.7, (-4.7, 5.2)), (1.6, (-3.2, 3.2) if o2[0] > -2 else (-3.4, 3.1)), (2.6, o2)])   # V3: o2 = O2_WIDE in g1
    T_(p, 'X2', 0, [(0.8, (-3.85, 5.0)), (1.7, (-2.6, 3.9)), (2.6, (-2.0, 3.6))])
    T_(p, 'O5', 0, [(0.8, (2.75, 3.6)), (1.8, (2.45, 5.3)), (2.6, (2.0, 6.4))])
    T_(p, 'X5', 0, [(0.9, (1.95, 3.75)), (1.9, (1.6, 4.9)), (2.6, (1.4, 5.6))])
    p.dribble_to(TP)
    p.mark('action', TP)
    return p


def g1():
    p = pre('e2al3-g1', 'E2AL-003 ch8 possession 1 (drop): X2 leaves to stop the roll, O2 pops, three', o2=O2_WIDE)
    T = TP
    ballscreen(p, T); drop_x5(p, T); backscreen(p, T, wide=True); roll_start(p, T)
    T_(p, 'O1', T, [(1.95, (2.85, 7.3)), (2.3, (3.1, 6.62)), (2.6, (3.18, 6.42)), (2.95, (3.2, 6.38))])
    T_(p, 'X1', T, [(1.95, (2.05, 8.45)), (2.3, (2.72, 7.95)), (2.7, (3.05, 7.58)), (3.0, (3.25, 7.42))])
    T_(p, 'O5', T, [(2.45, (-0.72, 5.45)), (2.8, (-0.86, 4.98)), (3.1, (-0.95, 4.95))])
    T_(p, 'X2', T, [(1.95, (0.4, 4.75)), (2.3, (0.05, 4.65)), (2.7, (-0.3, 4.5)), (3.1, (-0.45, 4.35))])
    T_(p, 'X5', T, [(2.1, (1.5, 5.85)), (2.45, (1.7, 5.5)), (2.9, (1.55, 5.05)), (3.35, (1.2, 5.15)), (3.82, (0.5, 6.0)), (4.2, (-0.2, 6.8)), (4.5, (-0.6, 7.3)), (4.75, (-0.75, 7.45))])
    p.act('X5', {'type': 'closeout', 'face': 'O2', 'from': T + 3.85, 'to': T + 4.5})
    pop(p, T)
    corners(p, T)
    p.mark('tag', T + 1.95)
    p.dribble_to(T + 3.35)
    c = p.pass_('O1', 'O2', T + 3.35, style='chest', fl=0.5, mark='p_pop')
    p.hold_to(r3(c + 0.45))
    p.shot('O2', r3(c + 0.45), three=True)
    p.claim(type='open', player='O2', at='p_pop_c', min=2.0, says='O2 open on the pop')
    return reg(p, game=1)


def g2():
    p = pre('e2al3-g2', 'E2AL-003 ch8 possession 2 (switch): back screen on the small defender, seal, finish')
    c5_switch(T=TP, pre=p)
    return reg(p, game=2)


def g3():
    p = pre('e2al3-g3', 'E2AL-003 ch8 possession 3 (hedge): short roll, the weak-side defender steps up, kick to the corner three')
    T = TP
    hedge(p, T)
    T_(p, 'O2', T, [(3.25, (1.6, 6.92)), (3.5, (0.95, 7.5)), (3.8, (0.0, 8.15)), (4.15, (-0.9, 8.42)), (4.5, (-1.4, 8.42)), (4.8, (-1.55, 8.4))])
    T_(p, 'X2', T, [(0.6, (-1.75, 4.0)), (1.0, (-1.3, 4.3)), (1.8, (-1.35, 4.95)), (2.6, (-1.4, 5.3)), (3.1, (-1.25, 6.4)), (3.6, (-1.1, 7.4)), (4.0, (-1.2, 7.7))])
    T_(p, 'X3', T, [(3.0, (5.2, 2.4))])
    # weak-side X4 steps up on the short roll, O4 is alone in the corner
    # V2: X4 steps up IN FRONT of the roller (rim side), >= 1.8 m from him; the kick goes over the top
    T_(p, 'X4', T, [(2.45, (-4.45, 2.68)), (2.8, (-4.05, 2.82)), (3.1, (-3.0, 3.05)), (3.4, (-1.6, 3.35)), (3.65, (-0.75, 3.48)), (3.9, (-0.45, 3.5)), (4.15, (-0.7, 3.4)),
                    (4.75, (-1.6, 3.1)), (5.05, (-2.8, 2.7)), (5.35, (-3.95, 2.3)), (5.65, (-4.85, 2.0)), (6.0, (-5.3, 1.84)), (6.3, (-5.42, 1.8))])
    p.act('X4', {'type': 'closeout', 'face': 'O4', 'from': T + 4.65, 'to': T + 5.25})
    p.dribble_to(T + 2.05)
    c = p.pass_('O1', 'O5', T + 2.05, style='overhead', fl=0.62, arc=3.4, mark='p_short')
    T_(p, 'O5', T, [(3.0, (0.8, 5.55)), (3.55, (0.86, 4.85)), (3.75, (0.88, 4.75))])
    p.dribble_to(T + 3.55, hand=-1)  # >= 0.55 s after the secure catch (ball_rules)
    c2 = p.pass_('O5', 'O4', T + 3.75, style='overhead', fl=0.85, arc=3.0, mark='p_corner')  # V3 C-003-3: was ~1.15 s, peak 3.69 m
    p.hold_to(r3(c2 + 0.45))
    p.shot('O4', r3(c2 + 0.45), three=True)
    p.mark('stepup', T + 3.25)
    p.claim(type='open', player='O4', at='p_corner_c', min=1.8, says='corner three after the weak-side step-up')
    return reg(p, game=3)


if __name__ == '__main__':
    for f in (read1, read2, read3, c2_bad, c3_early, c3_late, c5_drop, c5_switch, c5_slip, c5_hedge, c6_help,
              m_angle, m_norelocate, m_rollstop, m_predetermine, m_moving, m_static, g1, g2, g3):
        f()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print(len(ALL), 'plays')
