#!/usr/bin/env python3
"""E2A BASKETBALL - THE X-OUT V2 (owner brief 16 Dec 2026 23:03Z, complete overhaul; V1 plays untouched in ../plays_xout.py).

Roles (V1 numbering kept): O_DRIVER O2 (right wing) | O_WEAK_CORNER O4 (left corner) | O_WEAK_WING O3 (left wing) |
O_OTHER O1 (top), O5 (right corner) | X_ON_BALL X2 | X_LOW_MAN X4 (guards O4) | X_WEAK_WING X3 (guards O3) | X_OTHER X1, X5.

XOUT_SHARED_INITIAL_STATE (identical offence, ball, driver, X2, X4 help, pass destination in both branches):
  O2 prepares with a live dribble (jab, hesitation), then attacks the baseline with a velocity-continuous burst (flow) and
  jump-stops at the low block. X2 contains the jab, loses the angle on the first step and trails on the hip (chase).
  X4 recognises the drive, pushes off and arrives in a balanced stance BETWEEN the ball and the rim, outside the restricted
  area, before the pick-up: the layup is gone (correct help). O2 pivots and skips the ball to O4 (overhead, real speed,
  apex capped 3.3 m -> ~0.95 s flight for ~9.8 m).
XOUT_FAILED_ROTATION   X3 stays attached to O3 on the wing and only moves when O4 catches; X4 tries to get back to his corner
                       from the paint: both late, open catch-and-shoot three (make).
XOUT_SUCCESSFUL_ROTATION  X3 sinks while O2 still has the ball (above X4's recovery line, so the two real routes cross);
                       on the release X3 closes out down to the corner (sprint, then chop steps, high hand) and X4 recovers up
                       to the wing at the same time (overlapping runs). O4 is contested and swings to O3: X4 is already there.
xout2-read (quiz)      the successful state held at the pick-up: X4 stepped up, X3 sunk; finish / corner / wing.
Event timeline marks: BASELINE_DRIVE_COMMITMENT, LOW_MAN_HELP_START, LOW_MAN_HELP_ESTABLISHED, WEAK_WING_SINK_START,
WEAK_WING_SINK_ESTABLISHED, SKIP_PASS_RELEASE, CORNER_ROTATION_START, WING_ROTATION_START, CORNER_CATCH, CORNER_CLOSEOUT,
WING_RECOVERY_COMPLETE.
  python3 tactical/episodes/xout/v2/plays_xout_v2.py -> tactical/plays/xout2-*.json + v2/plays-index.json
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '..', 'learn', 'lib'))
from playkit import r3  # noqa: E402
from helpkit import HelpPlay, chase, smooth_tracks, toward  # noqa: E402
sys.path.insert(0, os.path.join(HERE, '..', '..', 'veer'))
from plays_veer_v2 import flow  # noqa: E402

PLAYS = os.path.join(HERE, '..', '..', '..', 'plays')
ALL = {}
OFF = {'O1': (0.0, 8.9), 'O2': (5.25, 6.55), 'O3': (-5.25, 6.55), 'O4': (-6.85, 1.3), 'O5': (6.85, 1.3)}
X3_START = (-3.75, 5.95)       # help side but clearly ON O3 (one step off the wing)
X4_START = (-2.55, 2.35)       # low man: help side, lane line, clearly related to O4 in the corner
HELP = (1.3, 2.6)              # X4's help spot: between the ball and the rim, 1.66 m from the rim (outside the RA)
SINK = (-2.65, 5.05)           # X3's sink: inside, above X4's recovery line (the routes cross), 4.6 m from the corner
CORNER_CO = (-6.05, 1.95)      # X3's contest spot on O4
WING_RUN = (-3.95, 5.6)
WING_CO = (-4.6, 6.0)          # X4's contest spot on O3
ROLES = {'O2': 'O_DRIVER', 'O4': 'O_WEAK_CORNER', 'O3': 'O_WEAK_WING', 'O1': 'O_OTHER_1', 'O5': 'O_OTHER_2',
         'X2': 'X_ON_BALL', 'X4': 'X_LOW_MAN', 'X3': 'X_WEAK_WING', 'X1': 'X_OTHER_1', 'X5': 'X_OTHER_2'}


def reg(p, end=None, taught=(), branch=None):
    p.finish(end=end)
    d = p.to_dict()
    d['learnMeta']['taught'] = list(taught)
    smooth_tracks(d, keep=('O2', 'X2', 'X3', 'X4'))
    d['v33pivotRate'] = True
    d['v33faceUp'] = True            # 003/004 engine fix: the ball handler keeps his chest to the rim
    d['xoutRoles'] = ROLES
    if branch:
        d['branch'] = branch
    ALL[p.pid] = {'title': p.title, 'duration': d.get('duration', p.END), 'marks': p.marks, 'calls': p.calls}
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return p


def shared(pid, title):
    """XOUT_SHARED_INITIAL_STATE up to the pick-up. Returns (play, pick-up time)."""
    defs = {'X1': (1.15, 7.55), 'X2': (4.6, 6.0), 'X3': X3_START, 'X4': X4_START, 'X5': (5.85, 2.05)}
    p = HelpPlay(pid, title, 'R_WING')
    p.start(dict(OFF), defs, ball='O2')
    # 1-2 preparation dribble + jab (sells middle), X2 contains
    p.dribble('O2', 0.0, 0.62, [(5.05, 6.6)], 'adjust')
    p.move('X2', 0.12, [(4.5, 6.15)], 'adjust', tag='contains the jab')
    # 3-8 directional plant, first step, acceleration to the baseline (velocity continuous), ball protected (outside hand)
    t_go = 0.66
    t_pick, _v = flow(p, 'O2', t_go, [(5.55, 5.5), (5.35, 4.05), (4.45, 2.85), (3.15, 2.2)], v0=0.6, vmax=5.7, v_end=0.0, acc=6.8, dec=6.2)
    p.mark('drive', t_go)
    p.mark('BASELINE_DRIVE_COMMITMENT', r3(t_go + 0.2))
    chase(p, 'X2', 'O2', r3(t_go + 0.12), r3(t_pick + 0.45), gap=0.75, side=0.35, lag=0.3)   # loses the angle, trails the hip
    # X4: recognition -> weight transfer -> push off -> stance between ball and rim, BEFORE the pick-up
    t_h = r3(t_go + 0.26)          # reads the plant + first step
    e_h, _ = flow(p, 'X4', t_h, [toward(X4_START, HELP, 1.6), HELP], v0=0.0, vmax=5.2, v_end=0.0, acc=7.5, dec=7.5, hold_ball=False)
    p.mark('LOW_MAN_HELP_START', t_h)
    p.mark('LOW_MAN_HELP_ESTABLISHED', e_h)
    assert e_h < t_pick - 0.05, ('help must be established before the pick-up', e_h, t_pick)
    p.act('X4', {'from': r3(e_h - 0.05), 'to': r3(t_pick + 0.4), 'type': 'stance', 'face': 'O2', 'width': 1.15, 'dip': 0.1})
    p.call(r3(t_h + 0.1), 'X4', 'BALL!')
    p.guard('X4', 'O2', r3(t_h + 0.75))  # help on the ball once he is in the lane
    # others: X1 sags to the nail on the drive, X5 stays home on the ball-side corner, O1/O5 hold their spacing
    p.move('X1', r3(t_go + 0.3), [(0.55, 6.6)], 'adjust', tag='nail: sags on the drive, stays home')
    p.move('X5', r3(t_go + 0.5), [(5.95, 1.75)], 'adjust', tag='stays home on the corner shooter')
    p.move('O1', r3(t_go + 0.4), [(-0.6, 8.75)], 'adjust', tag='lifts: spacing')
    return p, t_pick


def finish_shared(p, t_pick):
    """pick-up -> pivot away from the help -> skip release"""
    p.move('O2', r3(t_pick + 0.02), [(3.25, 2.4)], 'adjust', tag='pivot away from the helper')
    rel = r3(t_pick + 0.3)
    c = p.pass_('O2', 'O4', rel, style='overhead', arc=3.3, mark='kick')
    p.mark('SKIP_PASS_RELEASE', rel)
    p.mark('CORNER_CATCH', c)
    p.guard('X2', 'O2', r3(rel + 0.2))
    p.move('X2', r3(rel + 0.25), [(2.6, 2.95)], 'shuffle', tag='takes the driver back (no help for him)')
    p.move('O2', r3(rel + 0.4), [(3.6, 2.2)], 'adjust', tag='steps out after the pass')
    return rel, c


def failed():
    p, t_pick = shared('xout2-fail', 'X-out V2: correct help, late weak side, open corner three')
    p.move('X3', 0.9, [(-4.25, 6.15)], 'adjust', tag='glued to O3: no sink (the mistake)')
    rel, c = finish_shared(p, t_pick)
    p.move('X3', r3(c + 0.08), [toward((-4.25, 6.15), (-6.85, 1.3), 1.9)], 'sprint', vmax=5.4, tag='leaves on the catch: too late')
    p.move('X4', r3(c - 0.15), [(-3.9, 2.0)], 'sprint', vmax=5.6, tag='tries to get back to his corner: 6 m away')
    p.guard('X4', 'O4', r3(c - 0.15))
    p.shot('O4', r3(c + 0.5), three=True, make=True)
    p.claim(type='open', player='O4', at='shot', min=2.5, says='the weak side waited for the catch: open corner three')
    return reg(p, taught=[{'x': 'X3', 't0': 0.9, 't1': 30.0, 'why': 'the mistake the reel teaches: the weak-side wing waits for the catch'},
                          {'x': 'X4', 't0': r3(c - 0.15), 't1': 30.0, 'why': 'correct help, impossible recovery'}],
               branch='XOUT_FAILED_ROTATION')


def success(pid='xout2', title='X-out V2: sink early, both rotations on the pass', hold=None):
    p, t_pick = shared(pid, title)
    t_s = r3(p.marks['LOW_MAN_HELP_START'] + 0.18)       # reads the low man's commitment
    e_s = p.move('X3', t_s, [SINK], 'shuffle', tag='sinks while the driver still has the ball')
    p.mark('WEAK_WING_SINK_START', t_s)
    p.mark('WEAK_WING_SINK_ESTABLISHED', e_s)
    p.act('X3', {'from': r3(e_s), 'to': r3(t_pick + 0.3), 'type': 'stance', 'face': 'O2', 'width': 1.0})
    if hold:
        return reg(p, end=r3(t_pick + hold), branch='XOUT_QUIZ')
    rel, c = finish_shared(p, t_pick)
    p.call(r3(rel - 0.25), 'X3', 'X-OUT!')
    # both rotations start on the release (ball in the air) and overlap
    t3, t4 = r3(rel + 0.06), r3(rel + 0.12)
    e3, v3 = flow(p, 'X3', t3, [toward(SINK, CORNER_CO, 2.2), toward(CORNER_CO, SINK, 1.1)], v0=0.2, vmax=5.6, v_end=2.0, acc=7.5, dec=6.5, hold_ball=False)
    e3b, _ = flow(p, 'X3', r3(e3), [CORNER_CO], v0=v3, vmax=v3, v_end=0.0, acc=3.0, dec=5.2, hold_ball=False)   # chop steps: controlled braking
    p.mark('CORNER_ROTATION_START', t3)
    p.mark('CORNER_CLOSEOUT', e3b)
    p.act('X3', {'from': r3(e3 - 0.1), 'to': r3(e3b + 0.6), 'type': 'contest', 'face': 'O4'})
    p.guard('X3', 'O4', t3)
    e4, v4 = flow(p, 'X4', t4, [(0.05, 3.15), (-2.0, 4.0), (-3.45, 4.85), WING_RUN], v0=0.0, vmax=5.4, v_end=1.6, acc=6.8, dec=6.0, hold_ball=False)
    p.mark('WING_ROTATION_START', t4)
    p.guard('X4', 'O3', t4)
    # O4 is contested: shot fake, swing to O3
    p.act('O4', {'from': r3(c + 0.05), 'to': r3(c + 0.55), 'type': 'catchReady', 'face': 'rim'})
    t2 = r3(c + 0.72)
    c2 = p.pass_('O4', 'O3', t2, style='chest', mark='swing', min_hold=0.5)
    e4b, _ = flow(p, 'X4', r3(e4), [WING_CO], v0=v4, vmax=v4, v_end=0.0, acc=3.0, dec=4.8, hold_ball=False)
    p.mark('WING_RECOVERY_COMPLETE', e4b)
    p.act('X4', {'from': r3(c2 - 0.05), 'to': r3(c2 + 0.9), 'type': 'contest', 'face': 'O3'})
    p.move('X3', r3(t2 + 0.15), [(-5.0, 3.0)], 'shuffle', tag='jumps to the ball after the swing')
    p.mark('covered', c2)
    return reg(p, end=r3(c2 + 1.1), branch='XOUT_SUCCESSFUL_ROTATION',
               taught=[{'x': 'X4', 't0': r3(rel), 't1': r3(e4b + 0.1), 'why': 'X-out: the low man recovers from the help spot to the wing'},
                       {'x': 'X3', 't0': r3(rel), 't1': r3(e3b + 0.1), 'why': 'X-out: the wing defender closes out to the corner'}])


if __name__ == '__main__':
    failed()
    success()
    success('xout2-read', 'X-out V2 quiz: the driver picks up, the low man steps up', hold=0.9)
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    for k, v in ALL.items():
        print(k, round(v['duration'], 2), {m: round(t, 2) for m, t in v['marks'].items()})
