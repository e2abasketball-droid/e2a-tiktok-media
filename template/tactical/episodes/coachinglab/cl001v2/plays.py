#!/usr/bin/env python3
"""E2A COACHING LAB 001 V002 - CONTINUOUS 3v2 -> 2v1: the drill as five engine plays (Graphics Engine V2.1/V3 bodies).

THE DRILL (exact rules: coaching-lab/episodes/E2A-CL-001/V002/DRILL_GUIDE.md)
  Start line = HALF COURT. Three attackers (#1 middle with the ball, #2 / #3 wide), two defenders in tandem (#4 top, #5 rim).
  3v2 to basket A. The rep ends with the shot: make or miss, the two defenders take the ball and attack basket B 2v1.
  #1 (the middle attacker) sprints back alone and is the only defender. #2 / #3 stay: they are the next two defenders at A.
  The next three (#6 #7 #8, waiting at the half-court sideline) step on when the 2v1 has crossed half court.

PLAYS (coach frame: sx metres right, y metres from the endline attacked, rim (0, 1.575), 14 = centre line)
  cl2-hook   THE WASTED ADVANTAGE: #1 dribbles into both defenders and forces the shot, #2 is alone on the wing
  cl2-space  SPACING ERROR: #2 drifts next to the ball, #4 guards two people alone
  cl2-early  TOO EARLY: #1 passes before anybody guards him; #5 takes #2, #4 has time to drop into the lane
  cl2-rep    THE REP: #1 attacks until #4 commits, pass; #5 has to leave the rim, extra pass, lay-up
  cl2-2v1    THE CONTINUATION, written toward y = 0 = basket B: #4 (ball) + #5 against #1
The body of an engine player follows the digit of his id, so every person keeps his digit when he changes team:
  #1 = O1 / X1, #2 = O2 / X2, #3 = O3 / X3, #4 = X2 / O2, #5 = X5 / O5, #6 = O4 / X4, #7 = O5 / X5, #8 = X1 / O1
  python3 template/tactical/episodes/coachinglab/cl001v2/plays.py [play ids]
"""
import copy, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from cl_play import CLPlay, flow, r3, mirror_pt  # noqa: E402
from helpkit import smooth_tracks, toward  # noqa: E402

PLAYS = os.path.join(HERE, '..', '..', '..', 'plays')
RIM = (0.0, 1.575)
ALL = {}
CAST_A = {'O1': 1, 'O2': 2, 'O3': 3, 'X2': 4, 'X5': 5, 'O4': 6, 'O5': 7, 'X1': 8}
CAST_B = {'X1': 1, 'X2': 2, 'X3': 3, 'O2': 4, 'O5': 5, 'X4': 6, 'X5': 7, 'O1': 8}
HIDE_A, HIDE_B = ('X3', 'X4'), ('O3', 'O4')
TOP, BACK = 'X2', 'X5'

START_O = {'O1': (0.0, 14.55), 'O2': (5.7, 14.45), 'O3': (-5.7, 14.45), 'O4': (8.55, 15.6), 'O5': (8.6, 17.0)}
START_X = {'X2': (0.0, 7.6), 'X5': (0.0, 2.75), 'X1': (8.5, 18.4), 'X3': (-9.4, 24.0), 'X4': (-9.4, 26.0)}
T0 = 4.6                                   # everybody is in his place, the ball is alive: the picture of the set-up
WAIT_A = ('O4', 'O5', 'X1', 'X3', 'X4')
BALL_IN = [(0.02, 12.4), (0.06, 10.6)]     # common way of the ball: the three versions are one play until 10.6


def idle(p, ids):
    for k in ids:
        p.act(k, {'from': 0.0, 'to': 60.0, 'type': 'face', 'face': 'ball'})


def base(pid, title):
    p = CLPlay(pid, title)
    p.secure_catch = 0.3
    p.start(dict(START_O), dict(START_X), ball='O1')
    p.retreat_face = True
    p.dribble_to(T0, 'O1')                 # live dribble while the coach counts them in
    p.mark('start', T0)
    return p


def reg(p, cast, hide, end, keep=(), smooth_until=None, mirrored=False):
    p.finish(end=end)
    d = p.to_dict()
    raw = {k: [list(w) for w in d['tracks'][k]] for k in (smooth_until or {})}
    smooth_tracks(d, keep=keep)
    for k, tu in (smooth_until or {}).items():
        sm = {'tracks': {k: raw[k]}}
        smooth_tracks(sm)
        d['tracks'][k] = [w for w in sm['tracks'][k] if w[0] < tu] + [w for w in raw[k] if w[0] >= tu]
    d.update(v33pivotRate=True, v33faceUp=True, v33legs=True, clCast=cast, clHidden=list(hide), clMirrored=mirrored)
    d['marks'] = dict(p.marks)
    ALL[p.pid] = d
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    return d


def wing(p, pid, pts, v_end=0.0, vmax=5.6, t0=T0 - 0.1):
    return flow(p, pid, t0, pts, v0=0.0, vmax=vmax, v_end=v_end, acc=4.4, dec=3.4, hold_ball=False)


def stance(p, x, a, t0, t1, **k):
    p.act(x, {'from': r3(t0), 'to': r3(t1), 'type': 'stance', 'face': a, 'width': 1.1, 'dip': 0.12, **k})


def hook():
    p = base('cl2-hook', 'The wasted advantage: #1 forces the shot over two, #2 is alone')
    STOP = (-0.75, 5.2)
    tb, _ = flow(p, 'O1', T0, BALL_IN + [(-0.05, 9.0), (-0.75, 7.4), STOP], v0=0.0, vmax=5.0, v_end=0.0, acc=4.2, dec=3.4)
    p.mark('DRIVE_END', tb)
    wing(p, 'O2', [(5.95, 12.0), (5.9, 9.0), (5.45, 7.0), (5.2, 6.3)])
    wing(p, 'O3', [(-5.95, 12.0), (-5.9, 9.4), (-5.7, 7.4)])
    t = r3(tb - 1.4)
    flow(p, TOP, t, [(0.2, 6.9), (0.2, 5.65)], v0=0.0, vmax=3.0, v_end=0.0, acc=5.0, dec=4.0, hold_ball=False)
    stance(p, TOP, 'O1', t, tb + 1.6)
    t5 = r3(tb - 0.9)
    flow(p, BACK, t5, [toward(STOP, RIM, 1.05)], v0=0.0, vmax=3.2, v_end=0.0, acc=5.5, dec=3.6, hold_ball=False)
    stance(p, BACK, 'O1', t5, tb + 1.6)
    rel = r3(tb + 0.32)
    p.mark('FORCED', rel)
    p.miss('O1', rel, hit=0.18, three=False, mark='shot')
    for x in (TOP, BACK):
        p.act(x, {'from': r3(rel - 0.1), 'to': r3(rel + 0.7), 'type': 'contest', 'face': 'O1'})
    idle(p, WAIT_A)
    p.claim(type='open', player='O2', at='shot', min=3.0, says='#2 is alone on the wing when #1 forces it')
    return reg(p, CAST_A, HIDE_A, r3(rel + 1.3))


def space():
    p = base('cl2-space', 'Spacing error: #2 drifts next to the ball, one defender guards both')
    tb, _ = flow(p, 'O1', T0, BALL_IN + [(0.05, 9.3)], v0=0.0, vmax=4.6, v_end=0.0, acc=4.2, dec=3.6)
    p.mark('ball_stop', tb)
    e2, _ = wing(p, 'O2', [(5.2, 12.4), (3.6, 10.3), (2.25, 8.75)], vmax=5.4)
    p.mark('tight', max(tb, e2))
    wing(p, 'O3', [(-5.95, 12.0), (-5.9, 9.4), (-5.7, 7.4)])
    # #4 stands between the two and sees both: he does not have to choose
    p.move(TOP, r3(tb - 0.8), [(0.85, 7.55)], 'shuffle', tag='guards two')
    stance(p, TOP, 'O1', r3(tb - 0.8), tb + 3.0)
    p.move(BACK, r3(tb - 0.7), [(0.35, 2.9)], 'adjust', tag='protects the rim')
    p.dribble_to(r3(tb + 1.4), 'O1')
    idle(p, WAIT_A)
    return reg(p, CAST_A, HIDE_A, r3(tb + 1.5))


def early():
    p = base('cl2-early', 'Too early: the pass leaves before anybody guards the ball, the defence has time')
    tb, _ = flow(p, 'O1', T0, BALL_IN + [(0.08, 10.2)], v0=0.0, vmax=4.6, v_end=0.0, acc=4.2, dec=4.4)
    p.mark('BALL_STOP', tb)
    rel = r3(tb + 0.12)
    C = (5.55, 7.3)
    e2, _ = wing(p, 'O2', [(5.95, 12.0), (5.9, 9.4), C], v_end=0.0)
    wing(p, 'O3', [(-5.95, 12.0), (-5.9, 9.4), (-5.7, 7.4)])
    p.act('O1', {'from': r3(tb - 0.3), 'to': r3(rel + 0.2), 'type': 'face', 'face': 'O2'})
    c = p.pass_('O1', 'O2', rel, style='chest', fl=r3(max(0.55, e2 - rel)), mark='pass1')
    p.mark('CATCH1', c)
    # the rim man takes the first pass while the ball is in the air, under control; the top man was never needed: he drops into the lane
    st = toward(C, RIM, 1.3)
    e5, _ = flow(p, BACK, r3(rel + 0.2), [(2.1, 4.1), st], v0=0.0, vmax=4.9, v_end=0.0, acc=6.0, dec=4.2, hold_ball=False)
    p.mark('X5_SET', e5)
    stance(p, BACK, 'O2', rel + 0.6, e5 + 3)
    p.guard(BACK, 'O2', r3(rel + 0.2))
    e4, _ = flow(p, TOP, r3(rel + 0.2), [(0.1, 6.2), (0.35, 4.3)], v0=0.0, vmax=4.4, v_end=0.0, acc=5.5, dec=4.2, hold_ball=False)
    p.mark('X4_DROP', e4)
    stance(p, TOP, 'O2', e4 - 0.4, e4 + 3)
    end = r3(max(e5, e4) + 1.3)
    p.move('O1', r3(rel + 0.6), [(0.3, 9.4)], 'jog', tag='follows')
    p.hold_to(end, 'O2')
    idle(p, WAIT_A)
    return reg(p, CAST_A, HIDE_A, end)


def rep():
    p = base('cl2-rep', 'The rep: attack until #4 commits, pass; #5 leaves the rim, extra pass, lay-up')
    STOP, MEET = (0.12, 8.55), (0.09, 7.5)
    C2, PICK, C3 = (4.75, 5.75), (3.3, 3.9), (-1.25, 2.35)
    tb, _ = flow(p, 'O1', T0, BALL_IN + [STOP], v0=0.0, vmax=4.8, v_end=0.0, acc=4.2, dec=4.0)
    p.mark('BALL_STOP', tb)
    tu = r3(tb - 0.8)
    # he gives a step while the ball comes, then he has to step UP to it: that is the commitment
    p.move(TOP, r3(tu - 0.75), [(0.03, 6.85)], 'adjust', tag='gives a step')
    e1, _ = flow(p, TOP, tu, [MEET], v0=0.0, vmax=2.4, v_end=0.0, acc=5.0, dec=4.0, hold_ball=False)
    p.mark('X4_COMMIT', tu)
    p.mark('X4_SET', e1)
    stance(p, TOP, 'O1', tu, tb + 0.45, width=1.15, dip=0.14)
    p.guard(TOP, 'O1', tu)
    p.move(BACK, r3(tb - 1.1), [(0.4, 2.85)], 'adjust', tag='protects the rim')
    rel1 = r3(max(tb, e1) + 0.18)
    e2, _ = wing(p, 'O2', [(5.95, 12.0), (5.9, 9.6), (5.6, 7.6), C2], v_end=2.4, vmax=5.2)
    wing(p, 'O3', [(-5.95, 12.0), (-5.9, 9.4), (-5.7, 7.4)])
    p.act('O1', {'from': r3(tb - 0.35), 'to': r3(rel1 + 0.2), 'type': 'face', 'face': 'O2'})
    c1 = p.pass_('O1', 'O2', rel1, style='chest', fl=r3(max(0.5, e2 - rel1)), mark='pass1')
    p.mark('CATCH1', c1)
    t5 = r3(rel1 + 0.28)
    e5, _ = flow(p, BACK, t5, [(1.2, 2.95), toward(PICK, RIM, 1.02)], v0=0.0, vmax=4.0, v_end=0.0, acc=6.0, dec=3.6, hold_ball=False)
    p.mark('X5_LEAVES', t5)
    p.mark('X5_SET', e5)
    stance(p, BACK, 'O2', t5 + 0.35, e5 + 1.4)
    p.guard(BACK, 'O2', t5)
    td = r3(c1 + 0.3)
    end2 = p.dribble('O2', td, r3(max(e5, td + 0.7)), [PICK], 'run')
    p.mark('O2_PICK', end2)
    rel2 = r3(end2 + 0.12)
    PATH = [(-4.1, 5.0), (-2.4, 3.2), C3]
    fl2 = r3(max(0.6, 0.2 + math.dist(PICK, C3) / 9.0))
    tc = None
    for k in range(80):
        t0 = r3(max(c1 - 0.6, p.m['O3'].t + 0.02) + k * 0.03)
        q = copy.deepcopy(p)
        e, _ = flow(q, 'O3', t0, PATH, v0=0.0, vmax=5.4, v_end=2.2, acc=6.0, dec=4.0, hold_ball=False, over=0.3)
        if e >= rel2 + fl2 - 0.01:
            tc = t0
            break
    e3, _ = flow(p, 'O3', tc, PATH, v0=0.0, vmax=5.4, v_end=2.2, acc=6.0, dec=4.0, hold_ball=False, over=0.3)
    p.mark('O3_CUT', tc)
    p.act('O2', {'from': r3(rel2 - 0.3), 'to': r3(rel2 + 0.2), 'type': 'face', 'face': 'O3'})
    c2 = p.pass_('O2', 'O3', rel2, style='overhead', arc=2.9, fl=r3(e3 - rel2), mark='pass2', min_hold=0.6)
    p.ball[-1]['overTrap'] = [BACK]
    p.mark('CATCH2', c2)
    flow(p, TOP, r3(rel1 + 0.4), [(-0.4, 6.2), (-0.95, 4.2)], v0=0.0, vmax=5.0, v_end=0.0, acc=5.0, dec=4.6, hold_ball=False)
    mk = p.layup('O3', c2, finish=(-0.72, 1.98))
    p.mark('MAKE', mk)
    p.act(TOP, {'from': r3(c2 - 0.1), 'to': r3(mk + 0.2), 'type': 'contest', 'face': 'O3'})
    p.move('O1', r3(rel1 + 0.5), [(0.5, 8.0)], 'jog', tag='follows his pass')
    idle(p, WAIT_A)
    p.claim(type='open', player='O2', at='pass1_c', min=2.0, says='#4 is on the ball: #2 catches alone')
    p.claim(type='open', player='O3', at='pass2_c', min=1.5, says='#5 has left the rim: #3 catches alone')
    return reg(p, CAST_A, HIDE_A, r3(mk + 0.9), keep=('O3',), smooth_until={'O3': r3(tc - 0.1)})


def cont(dA):
    """basket B: starts a second after the make, #4 has taken the ball out of the net"""
    p = CLPlay('cl2-2v1', 'The continuation: #4 and #5 attack the other basket, #1 is back alone')
    p.secure_catch = 0.3
    end = {k: (-w[-1][1], w[-1][2]) for k, w in dA['tracks'].items()}
    M = {k: mirror_pt(v) for k, v in end.items()}
    off = {'O1': mirror_pt(START_X['X1']), 'O2': (0.75, 25.35), 'O5': (-2.0, 22.7), 'O3': (9.4, 2.0), 'O4': (9.4, 4.0)}
    dfn = {'X1': M['O1'], 'X2': (-3.6, 24.3), 'X3': (2.6, 25.6), 'X4': mirror_pt(START_O['O4']), 'X5': mirror_pt(START_O['O5'])}
    p.start(off, dfn, ball='O2')
    p.retreat_face = True
    s = 0.55
    p.dribble_to(s, 'O2')
    p.mark('start', s)
    BH = [(1.0, 22.0), (0.9, 16.5), (1.2, 11.0), (1.75, 7.6), (1.85, 6.0)]
    STOP = BH[-1]
    eb, _ = flow(p, 'O2', s, BH, v0=0.0, vmax=5.4, v_end=0.0, acc=4.2, dec=3.4)
    p.mark('BH_STOP', eb)
    eback, _ = flow(p, 'X1', r3(s - 0.15), [(0.2, 15.0), (0.1, 9.0), (0.15, 4.4)], v0=0.0, vmax=6.5, v_end=0.0, acc=5.0, dec=3.8, hold_ball=False)
    p.mark('X1_BACK', eback)
    rel = r3(eb + 0.16)
    # #5 leaves at once, level with the ball in the other lane; his speed is searched so that he arrives with the pass
    RUN = [(-2.7, 22.2), (-4.7, 18.6), (-5.6, 14.0), (-5.6, 10.0), (-5.0, 7.0), (-4.1, 4.7), (-3.3, 3.6)]
    lo, hi = 3.6, 6.4
    for _ in range(24):
        v = (lo + hi) / 2
        q = copy.deepcopy(p)
        e, _ = flow(q, 'O5', r3(s - 0.1), RUN, v0=0.0, vmax=v, v_end=3.0, acc=4.8, dec=3.0, hold_ball=False, over=0.3)
        lo, hi = (v, hi) if e > rel + 0.52 else (lo, v)
    ec, _ = flow(p, 'O5', r3(s - 0.1), RUN, v0=0.0, vmax=hi, v_end=3.0, acc=4.8, dec=3.0, hold_ball=False, over=0.3)
    p.mark('O5_RUN', s - 0.1)
    tu = r3(max(eback + 0.1, eb - 1.15))
    eu, _ = flow(p, 'X1', tu, [toward(STOP, RIM, 1.08)], v0=0.0, vmax=3.0, v_end=0.0, acc=5.0, dec=4.4, hold_ball=False)
    p.mark('X1_COMMIT', tu)
    p.mark('X1_SET', eu)
    stance(p, 'X1', 'O2', tu, eb + 1.4)
    p.guard('X1', 'O2', tu)
    p.act('O2', {'from': r3(rel - 0.3), 'to': r3(rel + 0.2), 'type': 'face', 'face': 'O5'})
    c = p.pass_('O2', 'O5', rel, style='bounce', fl=r3(max(0.5, ec - rel)), mark='pass')
    p.mark('CATCH', c)
    mk = p.layup('O5', c, finish=(-0.6, 1.78))
    p.mark('MAKE', mk)
    flow(p, 'X1', r3(rel + 0.3), [(-0.1, 3.3)], v0=0.0, vmax=4.0, v_end=0.0, acc=5.0, dec=4.5, hold_ball=False)
    p.act('X1', {'from': r3(mk - 0.6), 'to': r3(mk + 0.2), 'type': 'contest', 'face': 'O5'})
    # #2 and #3 stay at basket A and take the two places of the tandem
    flow(p, 'X2', 1.7, [(-1.6, 23.2), (0.0, 20.4)], v0=0.0, vmax=2.6, v_end=0.0, acc=2.5, dec=2.5, hold_ball=False)
    flow(p, 'X3', 0.9, [(1.0, 25.5), (0.0, 25.25)], v0=0.0, vmax=1.6, v_end=0.0, acc=2.5, dec=2.5, hold_ball=False)
    # the next three step on once the ball has crossed half court
    t3 = r3(s + 3.0)
    for k, q, w in (('O1', (-5.7, 13.6), 0.0), ('X5', (0.0, 13.45), 0.5), ('X4', (5.7, 13.55), 1.2)):      # who goes farthest leaves first
        a = p.pos(k)
        flow(p, k, r3(t3 - w), [((a[0] + q[0]) / 2, (a[1] + q[1]) / 2 + 0.5 * w), q], v0=0.0, vmax=3.4 + 0.6 * w, v_end=0.0, acc=3, dec=3, hold_ball=False)
    idle(p, ('X2', 'X3', 'O1', 'X4', 'X5', 'O3', 'O4'))
    p.claim(type='open', player='O5', at='pass_c', min=1.4, says='#1 is on the ball: #5 catches alone')
    return reg(p, CAST_B, HIDE_B, r3(mk + 1.0), keep=('O5', 'O2', 'X1'), mirrored=True)


if __name__ == '__main__':
    hook(), space(), early()
    cont(rep())
    for k, v in ALL.items():
        print(k, round(v['duration'], 2), {m: round(t, 2) for m, t in v['marks'].items()})
