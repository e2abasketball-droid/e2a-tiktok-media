#!/usr/bin/env python3
"""E2A NONSTOP 3-ON-2 TO 2-ON-1 (owner 26 Dec 2026, IG reference DhYitply1pz, 3D graphics only): the drill as engine plays.

THE DRILL (rule of the reference, different from Coaching Lab 001 where the passer runs back):
  Half court start, three attackers (#1 middle with the ball, #2 / #3 wide) against a tandem (#4 top, #5 rim). One shot, no offensive rebound.
  WHOEVER SHOOTS sprints back alone and defends the other basket. #4 + #5 take the ball and attack it 2v1.
  The two attackers who did not shoot (#1, #2) stay at basket A as the next tandem; the next three (#6 #7 #8) step on: 3v2 again.

PLAYS (coach frame of cl_play: sx metres right, y metres from the attacked endline, 14 = centre line)
  cl2-rep    THE 3v2 REP, reused unchanged from Coaching Lab 001 V002 (#1 attacks until #4 commits, pass, extra pass, #3 lay-up)
  ns-2v1     THE CONTINUATION toward basket B: #4 (ball) + #5 against #3, the shooter, who sprints the whole floor back
  ns-lazy    THE MISTAKE: the shooter watches his lay-up; #4 and #5 run away from him, nobody between them and the rim
  python3 template/tactical/episodes/coachinglab/nonstop/plays.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', 'cl001v2')]
import plays as P  # noqa: E402  (Coaching Lab 001 V002 plays: base, reg, stance, idle, rep)
from cl_play import CLPlay, flow, r3, mirror_pt  # noqa: E402
from helpkit import toward  # noqa: E402

RIM = P.RIM
SHOOTER = 'X3'                                   # #3 in the cast of basket B


def start_b(dA, pid, title):
    p = CLPlay(pid, title)
    p.secure_catch = 0.3
    end = {k: (-w[-1][1], w[-1][2]) for k, w in dA['tracks'].items()}
    M = {k: mirror_pt(v) for k, v in end.items()}
    off = {'O1': mirror_pt(P.START_X['X1']), 'O2': (1.9, 25.1), 'O5': (-2.0, 22.7), 'O3': (9.4, 2.0), 'O4': (9.4, 4.0)}
    sh = M['O3']
    dfn = {'X1': M['O1'], 'X2': (-3.6, 24.3), SHOOTER: (sh[0], min(sh[1], 26.3)),
           'X4': mirror_pt(P.START_O['O4']), 'X5': mirror_pt(P.START_O['O5'])}
    p.start(off, dfn, ball='O2')
    p.retreat_face = True
    s = 0.55
    p.dribble_to(s, 'O2')
    p.mark('start', s)
    return p, s


def stay_and_step_on(p, s):
    # the two attackers who did not shoot stay at basket A and take the places of the tandem
    flow(p, 'X1', 1.2, [(-0.8, 20.6), (0.0, 20.4)], v0=0.0, vmax=2.4, v_end=0.0, acc=2.5, dec=2.5, hold_ball=False)
    flow(p, 'X2', 0.9, [(-1.6, 24.9), (0.0, 25.25)], v0=0.0, vmax=1.8, v_end=0.0, acc=2.5, dec=2.5, hold_ball=False)
    t3 = r3(s + 3.0)
    for k, q, w in (('O1', (-5.7, 13.6), 0.0), ('X5', (0.0, 13.45), 0.5), ('X4', (5.7, 13.55), 1.2)):
        a = p.pos(k)
        flow(p, k, r3(t3 - w), [((a[0] + q[0]) / 2, (a[1] + q[1]) / 2 + 0.5 * w), q], v0=0.0, vmax=3.4 + 0.6 * w, v_end=0.0, acc=3, dec=3, hold_ball=False)


def o5_run(p, s, rel, lead=0.52):
    RUN = [(-2.7, 22.2), (-4.7, 18.6), (-5.6, 14.0), (-5.6, 10.0), (-5.0, 7.0), (-4.1, 4.7), (-3.3, 3.6)]
    lo, hi = 3.6, 6.4
    for _ in range(24):
        v = (lo + hi) / 2
        q = copy.deepcopy(p)
        e, _ = flow(q, 'O5', r3(s - 0.1), RUN, v0=0.0, vmax=v, v_end=3.0, acc=4.8, dec=3.0, hold_ball=False, over=0.3)
        lo, hi = (v, hi) if e > rel + lead else (lo, v)
    ec, _ = flow(p, 'O5', r3(s - 0.1), RUN, v0=0.0, vmax=hi, v_end=3.0, acc=4.8, dec=3.0, hold_ball=False, over=0.3)
    p.mark('O5_RUN', s - 0.1)
    return ec


def cont(dA):
    p, s = start_b(dA, 'ns-2v1', 'The continuation: #4 and #5 attack the other basket, the shooter #3 sprints back alone')
    BH = [(1.6, 22.0), (1.1, 16.5), (1.3, 11.0), (1.75, 7.6), (1.85, 6.0)]
    STOP = BH[-1]
    eb, _ = flow(p, 'O2', s, BH, v0=0.0, vmax=4.9, v_end=0.0, acc=4.2, dec=3.4)
    p.mark('BH_STOP', eb)
    # the shooter lands, turns and sprints: through the middle, inside the ball, to the rim first
    land = 0.35
    eback, _ = flow(p, SHOOTER, land, [(-0.9, 23.0), (-1.0, 16.0), (-0.2, 9.0), (0.4, 4.75)], v0=0.0, vmax=7.2, v_end=0.0, acc=5.6, dec=4.0, hold_ball=False)
    p.mark('SPRINT', land)
    p.mark('X3_BACK', eback)
    rel = r3(eb + 0.16)
    ec = o5_run(p, s, rel)
    tu = r3(max(eback + 0.05, eb - 1.0))
    eu, _ = flow(p, SHOOTER, tu, [toward(STOP, RIM, 1.15)], v0=0.0, vmax=3.0, v_end=0.0, acc=6.0, dec=5.5, hold_ball=False)
    p.mark('X3_COMMIT', tu)
    p.mark('X3_SET', eu)
    P.stance(p, SHOOTER, 'O2', tu, eb + 1.4)
    p.guard(SHOOTER, 'O2', tu)
    p.act('O2', {'from': r3(rel - 0.3), 'to': r3(rel + 0.2), 'type': 'face', 'face': 'O5'})
    c = p.pass_('O2', 'O5', rel, style='bounce', fl=r3(max(0.5, ec - rel)), mark='pass')
    p.mark('CATCH', c)
    mk = p.layup('O5', c, finish=(-0.6, 1.78))
    p.mark('MAKE', mk)
    flow(p, SHOOTER, r3(rel + 0.3), [(-0.1, 3.3)], v0=0.0, vmax=4.0, v_end=0.0, acc=5.0, dec=4.5, hold_ball=False)
    p.act(SHOOTER, {'from': r3(mk - 0.6), 'to': r3(mk + 0.2), 'type': 'contest', 'face': 'O5'})
    stay_and_step_on(p, s)
    P.idle(p, ('X1', 'X2', 'O1', 'X4', 'X5', 'O3', 'O4'))
    p.claim(type='open', player='O5', at='pass_c', min=1.4, says='#3 is on the ball: #5 catches alone')
    return P.reg(p, P.CAST_B, P.HIDE_B, r3(mk + 1.0), keep=('O5', 'O2', SHOOTER), mirrored=True)


def lazy(dA):
    p, s = start_b(dA, 'ns-lazy', 'The mistake: the shooter admires his lay-up, #4 and #5 run away from him')
    BH = [(1.6, 22.0), (1.1, 16.5), (1.0, 10.0), (0.6, 5.0)]
    eb, _ = flow(p, 'O2', s, BH, v0=0.0, vmax=5.6, v_end=3.0, acc=4.4, dec=3.0)
    mk = p.layup('O2', eb, finish=(0.3, 1.8))
    p.mark('MAKE', mk)
    o5_run(p, s, eb, lead=0.0)
    # he stays where he landed, watches the net, then jogs far too late
    p.act(SHOOTER, {'from': 0.0, 'to': 1.6, 'type': 'face', 'face': 'ball'})
    flow(p, SHOOTER, 1.7, [(-0.5, 23.5), (-0.6, 20.5)], v0=0.0, vmax=2.0, v_end=0.0, acc=2.0, dec=2.0, hold_ball=False)
    p.mark('JOG', 1.7)
    stay_and_step_on(p, s)
    P.idle(p, ('X1', 'X2', 'O1', 'X4', 'X5', 'O3', 'O4'))
    return P.reg(p, P.CAST_B, P.HIDE_B, r3(mk + 0.8), keep=('O5', 'O2'), mirrored=True)


if __name__ == '__main__':
    dA = P.rep()
    cont(dA), lazy(dA)
    for k, v in P.ALL.items():
        print(k, round(v['duration'], 2), {m: round(t, 2) for m, t in v['marks'].items()})
