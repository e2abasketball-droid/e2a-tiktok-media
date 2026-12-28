#!/usr/bin/env python3
"""E2A BASKETBALL - ZONE OVERLOAD · HOW TO BEAT A 2-3 ZONE V001 (owner brief 21 Dec 2026 14:39Z).

Reference (third-party screen recording, analysed only, never committed or shown): Louisville "Zone Overload" vs a 2-3, whiteboard
at ~22-35 s. What the board shows (coach frame below, viewer at half court looking at the basket):
  start   1 top with the ball | 2 left wing, inside the arc | 4 + 5 BOTH low on the LEFT (block / dunker) | 3 RIGHT short corner
          2-3 zone: two top defenders, three low (left low, middle, right low)
  1       2 steps UP and screens the top-LEFT defender on his sideline side (step-up screen)
  2       1 dribbles over the screen down the LEFT side to the low wing ("attack the outside of the zone")
  3       "Important: the bottom wing defender has to come up after the ball screen" -> X3 (left low) steps up to the ball
  4       4 and 5 slide RIGHT along the baseline and PIN: 4 on the MIDDLE defender (X5), 5 on the RIGHT low defender (X4)
  5       3 runs the baseline from the right short corner, under both pins, to the LEFT block: pass from 1, open finish
          ("an open look as the 4 and the 5's screens clear out the paint")
Differences from the owner brief (§6-7), resolved toward the reference: the brief puts O5 "near the baseline" and O4 "near the
block" - on the board both start low on the LEFT and both screens are set by sliding RIGHT; 1 drives to the left LOW WING (not
the corner) and passes along the baseline. The cutter passes UNDER the basket in front of the endline (legal, in bounds, below
the backboard), never behind it.

Defensive logic (no defender moves "to let the play happen"):
  X1 top-left  on the ball, slides with the dribble -> hits O2's step-up screen (bump), goes over late, then takes O2 back
  X2 top-right zone shift to the middle as the ball goes left
  X3 left low  2-3 rule: when the ball beats the top line on his side he must step up and stop it (STEP UP = the help)
  X5 middle    when X3 leaves, the middle defender must slide down to the left block -> PINNED by O4 (bump, fights, late)
  X4 right low when the middle slides, the weak low defender drops to the rim -> PINNED by O5 (bump, fights, late)
  O3 cuts behind them all along the baseline: nobody is left between him and the left block.
Second read (zo-stay): X3 stays home on the block (no step-up): O1 keeps attacking the gap he leaves (pull-up two at the left
elbow area, X1 still behind the screen, X3 2.5 m away). Identical to zo-main until the FORK (X3's decision).

Coach frame: sx metres right of the basket line seen from half court, y from the baseline, rim (0, 1.575).
  python3 tactical/episodes/zoverload/plays_zo.py -> tactical/plays/zo-main.json, zo-stay.json + zoverload/plays-index.json
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'learn', 'lib'))
from playkit import r3  # noqa: E402
from mankit import MPlay  # noqa: E402
from helpkit import smooth_tracks, toward  # noqa: E402
sys.path.insert(0, os.path.join(HERE, '..', 'veer'))
from plays_veer_v2 import flow  # noqa: E402

PLAYS = os.path.join(HERE, '..', '..', 'plays')
ALL = {}

OFF = {'O1': (0.35, 9.25), 'O2': (-4.55, 6.15), 'O3': (4.45, 1.05), 'O4': (-2.65, 1.15), 'O5': (-1.25, 0.8)}
DEF = {'X1': (-1.0, 7.75), 'X2': (1.85, 7.05), 'X3': (-3.35, 2.75), 'X5': (-0.35, 2.6), 'X4': (2.75, 2.35)}
SCR1 = (-1.85, 7.45)          # O2 step-up spot: on X1's sideline / lower side (X1 faces the ball at the top)
PIN_MID = (-0.6, 1.85)        # V002: O4 pins the middle defender as he starts to slide (keeps him OUT of the pass lane)
PIN_LOW = (1.95, 1.65)        # O5 pins the right low defender: between X4 and the rim (X4's baseline-left side)
# V002 (owner review 21 Dec 20:17Z): O1 attacks DOWNHILL after the screen (vertical, slightly toward the basket), no longer
# drifting to the sideline / baseline; the low defender steps FORWARD to contain him (was a lateral slide to the low wing).
DRIVE_PATH = [(-1.0, 8.75), (-2.5, 8.2), (-3.4, 6.95), (-3.55, 5.75)]
DRIVE_END = (-3.45, 5.0)      # O1 stops above the left block, inside the arc (V001: (-5.6, 2.2) low wing)
X3_STOP = (-3.62, 3.95)       # X3 meets the ball in FRONT of the drive: between the ball and the basket, ~1.05 m, chest to O1
PULLUP = (-3.45, 4.95)        # read 2: the same drive, X3 stays home -> pull-up two in the gap
X3_REACT_Y = 7.5              # X3 reacts when O1 beats the top line (crosses y 7.0 on his side)
CATCH = (-0.55, 0.85)          # O3 catch spot: left of the rim, in front of the endline, under the pins
ROLES = {'O1': 'Guard: ball handler', 'O2': 'Step-up screener', 'O3': 'Weak-side baseline runner', 'O4': 'Big: pins the middle',
         'O5': 'Big: pins the weak low defender', 'X1': 'Top-left (ball)', 'X2': 'Top-right', 'X3': 'LOW DEFENDER (left)',
         'X5': 'Middle', 'X4': 'Weak low defender (right)'}
CLAIMS_DOC = []
T_GO = 1.95                   # O1 uses the screen only after it is set (>= 0.3 s stationary)


def o1_crosses(p, y):
    """first time O1 (coach frame) goes below y on the drive: the moment he beats the top line (X3 reacts to THAT)"""
    for t, x, yy in p.m['O1'].wp if hasattr(p.m['O1'], 'wp') else []:
        if t > T_GO and yy < y:
            return r3(t)
    raise ValueError('O1 never crosses y', y)


def ev_screen(p, screener, target, t_set, t_off, contact, kind):
    return p.screen(screener, target, t_set, t_off, contact=contact, kind=kind, legal=True, hit=True, label=kind)


def shared(pid, title):
    p = MPlay(pid, title, concept='e2a-zone-overload')
    p.secure_catch = 0.3
    p.start(dict(OFF), dict(DEF), ball='O1')
    for k, v in ROLES.items():
        p.role(k, v)
    # ---- 0.00-1.30: live dribble at the top, O2 steps up and SETS (stationary) before O1 uses it
    p.dribble('O1', 0.0, T_GO, [(0.15, 9.2), (0.0, 9.1)], 'adjust')
    p.move('X1', 0.15, [(-0.75, 7.85)], 'adjust', tag='on the ball, stance')
    e2, _ = flow(p, 'O2', 0.05, [(-3.4, 6.95), SCR1], v0=0.0, vmax=3.8, v_end=0.0, acc=5.0, dec=5.0, hold_ball=False)
    p.mark('STEPUP_MOVE', 0.2)
    t_set1 = r3(e2 + 0.05)
    p.mark('STEPUP_SET', t_set1)
    assert t_set1 < T_GO - 0.3, t_set1
    p.move('X3', 0.35, [(-3.45, 2.85)], 'adjust', tag='2-3: left low, sees ball + block')
    p.move('X5', 0.35, [(-0.45, 2.55)], 'adjust', tag='middle, shaded to the overload')
    p.move('X4', 0.35, [(2.65, 2.3)], 'adjust', tag='right low, related to the short corner')
    p.move('X2', 0.35, [(1.6, 7.1)], 'adjust', tag='top-right')
    # ---- 1.30: O1 changes pace and comes off O2's shoulder going LEFT (over the top of the screen)
    t_go = T_GO
    p.mark('USE_SCREEN', t_go)
    t_end, _ = flow(p, 'O1', t_go, DRIVE_PATH + [DRIVE_END], v0=0.0, vmax=5.0, v_end=0.0, acc=6.0, dec=5.0)
    p.mark('DRIVE_END', t_end)
    # X1 slides with the ball and runs into the screen: bump, held, goes over the top, late
    p.move('X1', r3(t_go + 0.05), [(-1.2, 7.95)], 'shuffle', tag='slides with the ball')
    t_hit1 = r3(t_go + 0.42)
    ev_screen(p, 'O2', 'X1', t_set1, r3(t_hit1 + 0.55), t_hit1, 'stepup')
    flow(p, 'X1', r3(t_hit1 + 0.35), [(-1.7, 8.45), (-2.75, 8.35), (-3.3, 7.6)], v0=0.0, vmax=4.2, v_end=0.0, acc=5.5, dec=5.5, hold_ball=False)  # fights over the top: late
    p.move('X2', r3(t_go + 0.3), [(0.2, 7.4), (-0.55, 6.9)], 'shuffle', tag='zone shift: covers the top middle')
    return p, t_go, t_hit1, t_end


def main(pid='zo-main', title='Zone Overload: step-up screen, the low defender steps up, double pin, baseline runner finishes'):
    p, t_go, t_hit1, t_end = shared(pid, title)
    # ---- FORK: X3 must stop the ball (2-3 rule) -> steps up as O1 turns the corner
    t_fork = o1_crosses(p, X3_REACT_Y)
    p.mark('FORK', t_fork)
    e3, _ = flow(p, 'X3', t_fork, [X3_STOP], v0=0.0, vmax=3.4, v_end=0.0, acc=6.0, dec=3.2, hold_ball=False)   # forward, decelerates into stance
    p.mark('X3_STEP', t_fork)
    p.mark('X3_SET', e3)
    p.act('X3', {'from': r3(e3 - 0.3), 'to': r3(e3 + 1.4), 'type': 'stance', 'face': 'O1', 'width': 1.1, 'dip': 0.12})
    p.guard('X3', 'O1', t_fork)
    # V002 (owner): the help is a DEFENSIVE step-up, not a jog: first explosive steps straight at the ball (run, chest to
    # O1 = the path), then chop / slide steps with the defence arms (shuffle facing O1) while he decelerates into stance
    X3_PIECES = [{'a': r3(t_fork), 'b': r3(t_fork + 0.4), 'mode': 'run'}, {'a': r3(t_fork + 0.4), 'b': r3(e3), 'mode': 'shuffle'}]
    # ---- the bigs slide right while the defence looks at the ball, set the pins (stationary) before the contacts
    e4, _ = flow(p, 'O4', r3(t_go + 0.35), [(-1.6, 1.4), PIN_MID], v0=0.0, vmax=3.0, v_end=0.0, acc=4.0, dec=4.5, hold_ball=False)
    e5, _ = flow(p, 'O5', r3(t_go + 0.15), [(-0.2, 0.75), (1.1, 1.05), PIN_LOW], v0=0.0, vmax=3.6, v_end=0.0, acc=4.5, dec=5.0,
                 hold_ball=False)
    p.mark('PIN_MID_SET', r3(e4 + 0.05))
    p.mark('PIN_LOW_SET', r3(e5 + 0.05))
    # X5: the low defender left -> the middle slides down to the left block ... into O4 (bump)
    t5 = r3(max(e4 + 0.12, t_fork + 0.35))
    p.move('X5', t5, [(-0.75, 2.5)], 'shuffle', tag='starts to slide toward the left block (2-3 rotation)')
    t_hit_mid = r3(p.m['X5'].t + 0.02)
    ev_screen(p, 'O4', 'X5', r3(e4 + 0.05), r3(t_hit_mid + 1.2), t_hit_mid, 'pinMid')
    # X4: the weak low defender drops toward the rim ... into O5 (bump)
    t4 = r3(max(e5 + 0.15, t5 + 0.1))
    p.move('X4', t4, [(2.35, 2.25)], 'shuffle', tag='drops toward the rim (2-3 rotation)')
    t_hit_low = r3(p.m['X4'].t + 0.02)
    ev_screen(p, 'O5', 'X4', r3(e5 + 0.05), r3(t_hit_low + 1.5), t_hit_low, 'pinLow')
    p.mark('DOUBLE_PIN', max(t_hit_mid, t_hit_low))
    # ---- O3: the cut starts only when both pins are SET (no early cut), runs the baseline under them
    t_cut = r3(max(e4, e5) + 0.25)
    p.mark('CUT', t_cut)
    e3c, v3 = flow(p, 'O3', t_cut, [(3.2, 0.85), (1.2, 0.72), (0.2, 0.7), CATCH], v0=0.0, vmax=5.0, v_end=1.6, acc=6.0, dec=4.5,
                   hold_ball=False, over=0.3)
    # O1: picks up the dribble at the low wing in front of X3 (jump stop), then the pass leads the runner
    rel = r3(e3c - 0.62)
    assert rel > t_end + 0.15, ('pass before the pick-up', rel, t_end)
    if rel - t_end > 0.5:   # V002: keeps the dribble alive in front of the helper (small protect / hesitation dribble), picks up at the pass
        p.dribble('O1', max(t_end, p.m['O1'].t), r3(rel - 0.12), [(DRIVE_END[0] - 0.12, DRIVE_END[1] + 0.12)], 'adjust')
    p.act('O1', {'from': r3(max(t_end, rel - 0.45)), 'to': r3(e3c), 'type': 'face', 'face': 'O3'})
    c = p.pass_('O1', 'O3', rel, style='bounce', fl=r3(e3c - rel), mark='pass')   # timed to land in his hands at the spot
    p.mark('CATCH', c)
    # defenders fight the pins (try to get around, late) - they never freeze
    flow(p, 'X5', r3(t_hit_mid + 0.45), [(-0.5, 3.15)], v0=0.0, vmax=3.4, v_end=0.0, acc=5.0, dec=5.0, hold_ball=False)  # fights around the pin: late
    flow(p, 'X4', r3(t_hit_low + 0.45), [(1.6, 2.6), (0.6, 2.45)], v0=0.0, vmax=3.6, v_end=0.0, acc=5.0, dec=5.0, hold_ball=False)  # fights over the pin: late
    p.move('X2', r3(rel), [(-1.9, 5.6)], 'run', tag='sinks to the elbow')
    p.move('X1', r3(rel - 0.2), [(-3.0, 7.1)], 'adjust', tag='back on O2')
    p.guard('X1', 'O2', r3(rel - 0.2))
    p.move('O4', r3(c + 0.05), [(-0.2, 2.3)], 'adjust', tag='releases the pin: seals up, clears the finish')
    mk = p.layup('O3', c, finish=(-0.85, 1.3))   # reverse layup on the left side: the body keeps the run's direction
    p.move('O2', r3(rel), [(-2.4, 7.9)], 'adjust', tag='pops: safety')
    p.claim(type='open', player='O3', at='pass_c', min=1.5, says='the baseline runner catches with no defender within 1.5 m')
    return reg(p, end=r3(mk + 0.45), branch='ZO_STEP_UP', pieces={'X3': X3_PIECES})


def stay(pid='zo-stay', title='Second read: the low defender stays home, the guard keeps attacking the gap (pull-up two)'):
    p, t_go, t_hit1, t_end = shared(pid, title)
    t_fork = r3(t_go + 0.75)
    p.mark('FORK', t_fork)
    p.move('X3', t_fork, [(-3.25, 2.55)], 'adjust', tag='STAYS HOME on the block')
    p.act('X3', {'from': r3(t_fork), 'to': r3(t_fork + 2.4), 'type': 'stance', 'face': 'O1', 'width': 1.0, 'dip': 0.08})
    p.mark('X3_STAY', t_fork)
    return p, t_fork


def reg(p, end=None, branch=None, pieces=None):
    p.finish(end=end)
    d = p.to_dict()
    smooth_tracks(d, keep=('O1',))
    d['v33pivotRate'] = True
    d['v33faceUp'] = True
    d['v33legs'] = True
    d['zoRoles'] = ROLES
    d['zone'] = {'type': '2-3', 'side': 'defence'}
    if branch:
        d['branch'] = branch
    if pieces:
        d['v33pieces'] = pieces   # engine opt-in: forced footwork pieces (compile33)
    ALL[p.pid] = {'title': p.title, 'duration': d.get('duration'), 'marks': p.marks}
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return p


def stay_play():
    # the stay read needs its own O1 path: the drive bends INTO the gap (left elbow area) and pulls up
    p = MPlay('zo-stay', 'Second read: the low defender stays home, the guard keeps attacking the gap (pull-up two)', concept='e2a-zone-overload')
    p.secure_catch = 0.3
    p.start(dict(OFF), dict(DEF), ball='O1')
    for k, v in ROLES.items():
        p.role(k, v)
    p.dribble('O1', 0.0, T_GO, [(0.15, 9.2), (0.0, 9.1)], 'adjust')
    p.move('X1', 0.15, [(-0.75, 7.85)], 'adjust', tag='on the ball, stance')
    e2, _ = flow(p, 'O2', 0.05, [(-3.4, 6.95), SCR1], v0=0.0, vmax=3.8, v_end=0.0, acc=5.0, dec=5.0, hold_ball=False)
    t_set1 = r3(e2 + 0.05)
    p.mark('STEPUP_SET', t_set1)
    p.move('X3', 0.35, [(-3.45, 2.85)], 'adjust', tag='2-3: left low')
    p.move('X5', 0.35, [(-0.45, 2.55)], 'adjust', tag='middle')
    p.move('X4', 0.35, [(2.65, 2.3)], 'adjust', tag='right low')
    p.move('X2', 0.35, [(1.6, 7.1)], 'adjust', tag='top-right')
    t_go = T_GO
    p.mark('USE_SCREEN', t_go)
    # identical first part of the drive (same path up to the corner turn), then it keeps attacking the gap X3 left open
    t_end, _ = flow(p, 'O1', t_go, DRIVE_PATH + [PULLUP], v0=0.0, vmax=5.0, v_end=0.0, acc=6.0, dec=5.0)   # V002: same downhill drive as zo-main
    p.mark('PULLUP_SET', t_end)
    p.move('X1', r3(t_go + 0.05), [(-1.2, 7.95)], 'shuffle', tag='slides with the ball')
    t_hit1 = r3(t_go + 0.42)
    ev_screen(p, 'O2', 'X1', t_set1, r3(t_hit1 + 0.55), t_hit1, 'stepup')
    flow(p, 'X1', r3(t_hit1 + 0.35), [(-1.7, 8.45), (-2.75, 8.35), (-3.2, 7.35)], v0=0.0, vmax=4.2, v_end=0.0, acc=5.5, dec=5.5, hold_ball=False)  # fights over the top: late
    p.move('X2', r3(t_go + 0.3), [(0.2, 7.4), (-1.1, 6.7)], 'shuffle', tag='zone shift: late to the gap')
    t_fork = o1_crosses(p, X3_REACT_Y)
    p.mark('FORK', t_fork)
    p.move('X3', t_fork, [(-3.3, 2.7)], 'adjust', tag='STAYS HOME on the block')
    p.act('X3', {'from': r3(t_fork), 'to': r3(t_fork + 2.6), 'type': 'stance', 'face': 'O1', 'width': 1.0, 'dip': 0.08})
    p.mark('X3_STAY', t_fork)
    e4, _ = flow(p, 'O4', r3(t_go + 0.35), [(-1.9, 1.35), PIN_MID], v0=0.0, vmax=3.0, v_end=0.0, acc=4.0, dec=4.5, hold_ball=False)
    e5, _ = flow(p, 'O5', r3(t_go + 0.15), [(-0.2, 0.75), (1.1, 1.05), PIN_LOW], v0=0.0, vmax=3.6, v_end=0.0, acc=4.5, dec=5.0,
                 hold_ball=False)
    t_end = p.dribble('O1', p.m['O1'].t, r3(t_end + 0.3), [(PULLUP[0] + 0.03, PULLUP[1] - 0.06)], 'adjust')   # V002: rhythm dribble into the pull-up (no dead stop)
    rel = r3(t_end + 0.3)
    p.act('O1', {'from': r3(t_end - 0.2), 'to': r3(rel), 'type': 'face', 'face': 'rim'})
    p.shot('O1', rel, make=True, three=False, mark='pullup')
    p.move('X3', r3(rel - 0.1), [(-3.6, 3.6)], 'run', tag='too late to contest')
    p.claim(type='open', player='O1', at='pullup', min=2.0, says='low defender stayed home: open pull-up two')
    return reg(p, branch='ZO_STAY')


if __name__ == '__main__':
    main()
    stay_play()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(k, round(v['duration'], 2), {m: round(t, 2) for m, t in v['marks'].items()})
