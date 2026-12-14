#!/usr/bin/env python3
"""E2A LEARN 058 - THE 2-1-2 THREE-QUARTER COURT PRESS: every play of the lesson (game speed; the edit remaps time).

Rules = learn/lib/press212.py: X1 FRONT RIGHT, X2 FRONT LEFT, X3 CENTRAL INTERCEPTOR, X4 DEEP RIGHT, X5 DEEP LEFT.
Coach frame (fullcourt.py): the offence inbounds from behind y = 28 and attacks y = 0, centre line y = 14, sx > 0 = right.
Offence: O4 inbounds right of the basket and steps in as the trailer, O1 right receiver, O2 left receiver, O3 between the
lines, O5 deep. Trap side = RIGHT unless stated. Mistake plays carry flags['mistake'] (validators list them as expected).

  align      SET after a made basket, the inbound is ALLOWED, X1 meets the catch, X2 sinks to the middle (ch1-2)
  trap       inbound, pick-up, steer up the right sideline, trigger: X3 traps from the FRONT + X1 from behind before half
             court; X2 middle, X4 up the line, X5 basket; the pass to the middle is picked off by X2 (ch5, game 2)
  behind     same trap: flash middle (X2 in front), up the line (X4 steps up, X5 drops to the rim), diagonal (X5 reads it);
             the pass back is free; X3 recovers to the middle first (ch3-5)
  intercept  first catch, O3 flashes between the lines, a floated pass: X3 reads the eyes and jumps it (ch3)
  reverse    steer, back to the trailer, across: the shape slides with the ball in the air, contain on the left, no chase,
             the offence crosses late (~7 s) into the half-court 2-1-2 zone (ch6, ch8, game 1)
  middle     a flash behind the front line: X3 stops it in front, the front pair digs and sprints back, the deep pair holds;
             ball over half court, the 2-1-2 zone, contested shot (ch7-8, game 3)
  m_gap      front pair too far apart: the dribbler splits them (ch9 #1)
  m_lane     X3 drifts to the ball: one pass to the middle breaks the press (ch9 #2)
  m_support  trap while X4 stays home: the pass up the line is free (ch9 #3)
  m_depth    both deep defenders play high: one pass over the top, layup (ch9 #4)
  m_gamble   X3 jumps a pass he cannot reach: numbers behind the press (ch9 #5)
  m_recover  the press is broken and everybody jogs: layup (ch9 #6)

  python3 learn/episodes/E2AL-058/plays.py        -> template/tactical/plays/e2al58-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, catmull, arclen  # noqa: E402
from press212 import setup212, trap_spots212, SAFE212, CATCH212  # noqa: E402

ALL = {}
TRAP_BALL = (6.1, 16.6)       # the sideline trap, just before the centre line (backcourt)
C = 'e2a-learn-press212'


def reg(p, mistake=None, **meta):
    if mistake:
        p.flags['mistake'] = mistake
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **({'mistake': mistake} if mistake else {}), **meta}
    p.write()
    return p


def drib(p, pid, t0, t1, pts, kind='run', mark=None):
    s0 = max(t0, p.m[pid].t + 0.02)
    L = arclen(catmull([p.m[pid].pos] + [tuple(q) for q in pts]))[-1]
    dur = max(t1 - t0, 1.875 * L / 6.2, (L / 1.25 + 0.6) / 2)      # <= 1.4 m per bounce (ballhandling_audit SHORT)
    return p.dribble(pid, r3(s0), r3(s0 + dur), pts, kind, mark=mark)


def face(p, pid, t, dt=0.5, to='rim'):
    p.act(pid, {'type': 'face', 'face': to, 'from': r3(t), 'to': r3(t + dt)})


def stance(p, x, o, t0, t1):
    p.act(x, {'type': 'closeout', 'face': o, 'from': r3(t0), 'to': r3(t1)})


def new(pid, title, off=None, deff=None):
    p = setup212('e2al58-' + pid, 'E2AL-058 ' + title, off=off, deff=deff)
    p.concept = C
    return p


def catch(p, t0=0.35, rec='O1', spot=CATCH212, press=True, step=SAFE212):
    """the receiver steps to the deep catch spot (allowed), throw-in, catch facing up court; the press goes PICKUP"""
    arr = p.move(rec, t0, [spot], 'jog', tag='to the catch')
    rel = r3(max(1.0, arr - 0.45))
    c = p.inbound('O4', rec, rel, style='chest', step_in=step)
    if press:
        p.press212(rel, 'PICKUP', 1, react={'X1': 0.05})
    face(p, rec, c + 0.05, 0.5, 'rim')
    p.mark('catch', c)
    p.mark('pickup', r3(c + 0.3))
    return rel, c


def steer(p, c, ball=TRAP_BALL, dur=2.6, x1=None, mid=(5.5, 21.6), x1pts=None):
    """O1 dribbles up the right sideline; X1 shadows on the middle shoulder (arm's length, no reach); the others STEER"""
    d0 = r3(c + 0.55)
    e = drib(p, 'O1', d0, d0 + dur, [mid, ball], 'run', mark='steer')
    p.press212(r3(d0 + 0.1), 'STEER', 1, only=['X2', 'X4', 'X5'], kinds={'X2': 'run'})
    p.move('X1', r3(d0 + 0.1), x1pts or [(4.4, 21.0), x1 or (ball[0] - 1.0, ball[1] + 0.25)], 'shuffle', dur=r3(e - d0 - 0.15), tag='shadow, inside shoulder')
    p.move('X3', r3(d0 + 0.2), [(4.0, 15.4)], 'run', tag='waits ahead, out of sight')
    return d0, e


def side_trap(p, e, ball=TRAP_BALL, until=None, support=True, extra=None):
    """trigger 0.6 s before the pickup: X3 comes from the FRONT; support rotates; trap set at the end of the dribble"""
    tg = r3(e - 0.6)
    p.mark('trigger', tg)
    sp = trap_spots212(ball, 1, extra)
    p.move('X3', tg, [sp['X3']], 'closeout', tag='trap from the front, cuts the line')
    if support:
        p.press212(tg, 'TRAP', 1, spots={k: sp[k] for k in ('X2', 'X4', 'X5')}, react={'X2': -0.3, 'X4': -0.2, 'X5': -0.2},
                   kinds={'X2': 'run', 'X4': 'shuffle', 'X5': 'shuffle'})
    u = until or e + 2.0
    p.trap_mark(r3(e - 0.05), 'O1', 1, until=u, settle=0.5)
    stance(p, 'X1', 'O1', e - 0.3, u)
    stance(p, 'X3', 'O1', p.m['X3'].t - 0.1, u)
    face(p, 'O1', e + 0.05, 0.6, 'O4')
    p.mark('trap', r3(e))
    return tg


def offence_flow(p, c, o3=(0.2, 19.8), o5=(5.9, 12.6), o2=(-4.0, 21.0)):
    """the offence spreads while the ball goes up the line: O3 flashes toward the ball, O5 comes up the line, O2 stays"""
    p.move('O3', r3(c + 1.0), [o3], 'jog', tag='flash toward the middle')
    p.move('O5', r3(c + 0.9), [(1.4, 12.6), o5], 'jog', tag='up the line outlet')
    p.move('O2', r3(c + 0.7), [o2], 'jog', tag='spread')


# ============================================================================================== CH1-2: the alignment
def align():
    p = new('align', 'ch1-2: SET after a made basket, the inbound is allowed, X1 meets the catch, X2 sinks')
    p.mark('set', 0.0)
    rel, c = catch(p, t0=1.4)
    p.move('O2', r3(rel + 0.3), [(-4.0, 22.8)], 'jog', tag='spread')
    p.move('O3', r3(rel + 0.4), [(-0.6, 20.0)], 'adjust')
    stance(p, 'X1', 'O1', c, c + 2.0)
    return reg(p, end=c + 2.4)


# ============================================================================================== CH5: the sideline trap
def trap_base(pid, title, until_k=1.9, support=True, extra=None):
    p = new(pid, title)
    rel, c = catch(p)
    offence_flow(p, c)
    d0, e = steer(p, c)
    side_trap(p, e, until=e + until_k, support=support, extra=extra)
    return p, c, e


def trap():
    p, c, e = trap_base('trap', 'ch5 + game 2: pick-up, steer, X3 + X1 trap before half court, the pass to the middle picked off by X2')
    p.move('O3', r3(e - 0.1), [(1.2, 17.6)], 'adjust', tag='shows for the pass')
    tl = r3(e + 1.55)
    p.mark('lob', tl)
    p.move('X2', r3(tl - 0.25), [(2.8, 16.9)], 'shuffle', tag='step into the lane')
    s = p.steal('O1', 'X2', tl, style='overhead', fl=0.5, arc=2.8, mark='p_lob', over_trap=['X1', 'X3'])
    p.act('X2', {'type': 'catchReady', 'face': 'O1', 'from': r3(tl + 0.1), 'to': r3(s + 0.04)})
    drib(p, 'X2', r3(s + 0.4), r3(s + 2.4), [(2.2, 20.0), (1.2, 23.6)], kind='run', mark='run')
    p.move('O3', r3(s + 0.2), [(0.4, 21.0)], 'run', tag='chase')
    p.move('X1', r3(s + 0.3), [(3.9, 19.8)], 'run', tag='fill the lane')
    p.move('O1', r3(s + 0.4), [(5.6, 18.4)], 'jog', tag='back')
    return reg(p, end=s + 3.0)


def behind():
    p, c, e = trap_base('behind', 'ch3-5: behind the trap: flash middle (X2), up the line (X4 up, X5 to the rim), diagonal (X5); pass back free', until_k=2.9)
    p.move('O3', r3(e - 0.2), [(2.0, 18.0)], 'cut', tag='flash middle')
    p.move('X2', r3(e + 0.05), [(2.4, 16.8)], 'shuffle', tag='steps in front')
    p.mark('flash', r3(e + 0.2))
    p.move('O5', r3(e + 0.4), [(6.5, 12.2)], 'adjust', tag='up the line')
    p.move('X4', r3(e + 0.5), [(5.0, 12.4), (5.4, 13.3)], 'shuffle', tag='steps up: takes the line')
    p.move('X5', r3(e + 0.5), [(-0.2, 5.6)], 'shuffle', tag='drops to the rim')
    p.mark('line', r3(e + 0.5))
    p.move('O2', r3(e + 0.2), [(-3.4, 17.0), (-2.4, 11.0)], 'cut', tag='diagonal cut')
    p.move('X5', r3(e + 1.5), [(-1.2, 7.4)], 'shuffle', tag='reads the diagonal')
    p.mark('diagonal', r3(e + 0.8))
    tb = r3(e + 2.9)
    c2 = p.pass_('O1', 'O4', tb, style='chest', mark='p_back')
    p.ball[-1]['overTrap'] = ['X1', 'X3']
    p.press212(tb, 'BACK', 1, over={'X5': (-1.4, 8.0), 'X4': (3.0, 10.6), 'X2': (-2.2, 20.6)},
               react={'X1': 0.1, 'X3': 0.1, 'X2': 0.25, 'X4': 0.2, 'X5': 0.2}, kinds={'X3': 'sprint'})
    p.mark('recover', r3(tb + 0.1))
    face(p, 'O4', c2 + 0.05)
    p.mark('free', c2)
    return reg(p, end=c2 + 1.8)


# ============================================================================================== CH3: the interceptor
def intercept():
    p = new('intercept', 'ch3: the first catch, O3 flashes between the lines, a floated pass: X3 reads the eyes and jumps it')
    rel, c = catch(p)
    p.move('O2', r3(c + 0.6), [(-4.0, 22.4)], 'jog', tag='spread')
    p.move('O5', r3(c + 0.5), [(-2.6, 12.0)], 'adjust')
    d0 = r3(c + 0.55)
    e = drib(p, 'O1', d0, d0 + 1.3, [(5.3, 22.8), (5.6, 21.4)], 'jog', mark='steer')
    p.move('X1', r3(d0 + 0.1), [(4.6, 21.7)], 'shuffle', dur=r3(e - d0 - 0.1), tag='shadow, inside shoulder')
    p.press212(r3(d0 + 0.1), 'STEER', 1, only=['X2', 'X4', 'X5'], over={'X2': (-0.2, 20.4)}, kinds={'X2': 'run'})
    p.move('O3', r3(c + 0.5), [(0.4, 17.6)], 'jog', tag='flash between the lines')
    p.move('X3', r3(c + 0.6), [(1.0, 17.0)], 'adjust', tag='reads the passer')
    tl = r3(e + 0.25)
    p.mark('lob', tl)
    p.move('X3', r3(tl - 0.15), [(2.6, 19.0)], 'shuffle', tag='jumps the pass')
    s = p.steal('O1', 'X3', tl, style='overhead', fl=0.75, arc=3.0, mark='p_float')
    p.act('X3', {'type': 'catchReady', 'face': 'O1', 'from': r3(tl + 0.2), 'to': r3(s + 0.04)})
    p.mark('steal', s)
    drib(p, 'X3', r3(s + 0.4), r3(s + 2.4), [(2.0, 20.4), (1.0, 23.8)], kind='run', mark='run')
    p.move('O3', r3(s + 0.2), [(0.6, 21.4)], 'run', tag='chase')
    p.move('O1', r3(s + 0.3), [(5.8, 23.4)], 'jog')
    return reg(p, end=s + 3.0)


# ============================================================================================== CH6: ball reversal
def reverse():
    p = new('reverse', 'ch6 + ch8 + game 1: back, then across: the shape slides, contain, no chase, delayed entry into the 2-1-2 zone')
    rel, c = catch(p)
    p.move('O2', r3(c + 0.6), [(-4.8, 19.8)], 'jog', tag='spread wide')
    p.move('O3', r3(c + 0.8), [(2.6, 19.2)], 'adjust')
    p.move('O5', r3(c + 0.9), [(-2.6, 12.0)], 'adjust')
    d0, e = steer(p, c, ball=(5.6, 22.2), dur=1.0, mid=(5.2, 23.6), x1pts=[(4.5, 22.6)])
    tb = r3(e + 0.15)                                    # the ball goes back BEFORE any trap
    c1 = p.pass_('O1', 'O4', tb, style='chest', mark='p_back')
    p.mark('back', tb)
    p.press212(tb, 'BACK', 1, over={'X2': (-2.4, 20.0)}, react={'X1': 0.05, 'X3': 0.1, 'X2': 0.1, 'X4': 0.15, 'X5': 0.15}, kinds={'X3': 'run'})
    face(p, 'O4', c1 + 0.05, 0.4, 'O2')
    t2 = r3(c1 + 0.65)
    c2 = p.pass_('O4', 'O2', t2, style='chest', mark='p_across', min_hold=0.6)
    # PICKUP mirrored while the ball is in the air: X2 meets it, X1 sinks to the middle, X3 / deep pair slide left
    p.press212(t2, 'REVERSE', -1, spots={'X2': (-3.8, 18.8), 'X1': (-0.8, 18.8), 'X3': (-1.6, 16.8), 'X5': (-3.6, 10.6), 'X4': (1.2, 8.8)},
               react={'X1': 0.0, 'X2': 0.15, 'X3': 0.05, 'X4': 0.1, 'X5': 0.1}, kinds={'X2': 'run', 'X1': 'run'})
    p.mark('shift', t2)
    face(p, 'O2', c2 + 0.05, 0.4)
    # contain on the left: controlled, no trap (head up, no trigger); O2 works up the sideline and crosses late
    d = drib(p, 'O2', r3(c2 + 0.5), r3(c2 + 3.0), [(-5.4, 16.6), (-5.3, 12.4)], kind='run', mark='contain')
    p.move('X2', r3(c2 + 0.65), [(-4.6, 15.6), (-4.4, 13.6)], 'shuffle', dur=r3(d - c2 - 1.0), tag='contain, middle shoulder')
    p.move('X1', r3(c2 + 0.9), [(-1.0, 18.2), (-1.4, 15.0)], 'run', dur=r3(d - c2 - 1.2), tag='sinks with the ball')
    p.move('X3', r3(c2 + 1.0), [(-2.6, 15.4), (-2.4, 12.6)], 'shuffle', dur=r3(d - c2 - 1.2), tag='holds in front, no trap')
    p.move('X5', r3(c2 + 1.2), [(-3.8, 9.8)], 'adjust', tag='ball-side deep')
    p.move('O4', r3(c2 + 0.4), [(-1.0, 23.4), (-0.6, 17.0)], 'jog', tag='trailer')
    p.move('O3', r3(c2 + 0.6), [(1.4, 16.4), (1.8, 12.6)], 'jog', tag='clears through')
    p.move('O5', r3(c2 + 0.8), [(-1.0, 11.8), (2.8, 10.6)], 'jog', tag='clears to the right')
    p.move('O1', r3(c2 + 0.5), [(5.4, 18.0), (5.6, 11.0)], 'jog', tag='runs the right lane')
    # the press is over: the same five shrink into the half-court 2-1-2 zone
    tz = r3(d - 0.9)
    p.mark('crossed', tz)
    p.zone212(tz, 'L_WING', react={'X1': 0.1, 'X2': 0.0, 'X3': 0.1, 'X4': 0.15, 'X5': 0.1})
    p.mark('broken', tz)
    p.move('O2', r3(d + 0.1), [(-5.3, 11.0)], 'adjust')
    face(p, 'O2', d + 0.05, 1.2, 'rim')
    p.mark('zone', r3(d + 0.8))
    return reg(p, end=d + 2.4)


# ============================================================================================== CH7: central progression
def middle_base(pid, title):
    p = new(pid, title)
    rel, c = catch(p)
    p.move('O2', r3(c + 0.6), [(-4.6, 21.6)], 'jog', tag='spread')
    p.move('O5', r3(c + 0.6), [(-3.2, 12.6)], 'adjust')
    p.move('O3', r3(c + 0.3), [(0.4, 19.6), (1.4, 20.0)], 'cut', tag='flash behind the front line')
    tp = r3(c + 1.15)
    c1 = p.pass_('O1', 'O3', tp, style='overhead', arc=3.0, fl=0.85, mark='p_mid', min_hold=0.6)
    p.mark('flash', tp)
    face(p, 'O3', c1 + 0.03, 0.6, 'rim')
    return p, c, tp, c1


def middle():
    p, c, tp, c1 = middle_base('middle', 'ch7-8 + game 3: flash behind the front line: X3 stops it in front, the deep pair holds, the front sprints back; 2-1-2 zone, contested')
    # X3 stops the ball IN FRONT (no lunge); the front pair digs from behind, then sprints back below the ball
    p.press212(r3(tp + 0.05), 'MIDDLE', 1, spots={'X3': (1.2, 18.4), 'X1': (2.4, 21.0), 'X2': (0.2, 21.2), 'X4': (3.0, 9.6), 'X5': (-2.8, 9.4)},
               react={'X3': 0.05, 'X1': 0.1, 'X2': 0.1, 'X4': 0.15, 'X5': 0.15}, kinds={'X3': 'closeout'})
    stance(p, 'X3', 'O3', c1, c1 + 1.3)
    p.mark('stop', r3(c1 + 0.1))
    p.mark('dig', r3(c1 + 0.2))
    # O3 kicks to O2 on the left (the press is beaten): X5 stops it in front, the front sprints back
    p.move('O2', r3(c1 - 0.3), [(-5.4, 17.4)], 'run', tag='sideline outlet')
    tk = r3(c1 + 1.1)
    c2 = p.pass_('O3', 'O2', tk, style='chest', mark='p_wing', min_hold=0.9)
    p.mark('beat', c2)
    p.move('X1', r3(tk + 0.2), [(3.2, 17.4), (1.2, 12.4)], 'sprint', tag='sprints back below the ball')
    p.press212(r3(tk + 0.1), 'LONG', -1, spots={'X2': (-3.0, 14.4), 'X3': (1.4, 11.0), 'X4': (0.6, 5.2), 'X5': (-4.2, 10.6)},
               kinds={'X2': 'sprint', 'X3': 'sprint', 'X4': 'run', 'X5': 'run'}, react={'X1': 0.1, 'X2': 0.15, 'X3': 0.1, 'X4': 0.1, 'X5': 0.1})
    p.mark('sprint', r3(tk + 0.3))
    face(p, 'O2', c2 + 0.03, 0.4)
    d = drib(p, 'O2', r3(c2 + 0.45), r3(c2 + 2.3), [(-5.6, 14.6), (-5.4, 11.2)], kind='jog', mark='delay')
    stance(p, 'X5', 'O2', c2 + 0.4, d + 0.6)
    p.move('O3', r3(c2 + 0.4), [(-0.4, 17.6), (-0.8, 13.0), (-1.6, 9.8)], 'run', tag='trails to the left slot')
    p.move('O1', r3(c2 + 0.2), [(4.4, 16.0), (5.4, 7.8)], 'run', tag='fills the right wing')
    p.move('O5', r3(c2 + 0.3), [(-3.6, 9.0), (-6.2, 2.4)], 'run', tag='left corner')
    p.move('O4', r3(c2 + 0.5), [(1.0, 18.4), (2.2, 14.6)], 'jog', tag='safety')
    p.mark('broken', r3(d - 0.9))
    p.zone212(r3(d - 0.7), 'L_WING', react={'X1': 0.1, 'X2': 0.1, 'X3': 0.1, 'X4': 0.1, 'X5': 0.05})
    tk2 = r3(d + 0.35)
    c3 = p.pass_('O2', 'O3', tk2, style='chest', mark='p_top', min_hold=0.6)
    p.zone212(tk2, 'L_SLOT', react={'X1': 0.05, 'X2': 0.05, 'X3': 0.1, 'X4': 0.1, 'X5': 0.1})
    p.mark('zone', r3(c3 + 0.6))
    face(p, 'O3', c3 + 0.05, 0.5)
    t4 = r3(c3 + 1.05)
    c4 = p.pass_('O3', 'O1', t4, style='chest', mark='p_wing2', min_hold=0.9)
    p.zone212(t4, 'R_WING', react={'X1': 0.0, 'X2': 0.05, 'X3': 0.1, 'X4': 0.1, 'X5': 0.1}, kinds={'X1': 'closeout'})
    stance(p, 'X1', 'O1', c4, c4 + 1.8)
    face(p, 'O1', c4 + 0.03, 0.4)
    p.mark('contested', r3(c4 + 0.75))
    p.miss('O1', r3(c4 + 0.8), three=True, mark='shot')
    return reg(p, end=c4 + 3.0)


# ============================================================================================== CH9: mistakes
def m_gap():
    """front pair 7+ m apart: the catch is central, the dribbler splits them and attacks the middle"""
    wide = {'X1': (4.4, 22.4), 'X2': (-3.6, 22.4)}
    p = new('m_gap', 'ch9 #1: front defenders too far apart: the dribbler splits them', deff=wide)
    rel, c = catch(p, spot=(2.2, 25.0), press=False, step=(-1.4, 26.0))
    p.move('X1', r3(rel + 0.1), [(4.2, 23.4)], 'adjust', tag='too wide')
    p.move('X2', r3(rel + 0.1), [(-3.4, 22.2)], 'adjust', tag='too wide')
    p.move('O2', r3(c + 0.4), [(-4.6, 22.6)], 'jog')
    d = drib(p, 'O1', r3(c + 0.5), r3(c + 2.4), [(1.2, 22.0), (0.6, 18.4)], kind='run', mark='split')
    p.claim(type='open', player='O1', at='split', min=2.5, says='the dribbler splits the front pair')
    p.move('X1', r3(c + 0.8), [(2.6, 21.6)], 'run', tag='late')
    p.move('X2', r3(c + 0.8), [(-1.6, 21.0)], 'run', tag='late')
    p.move('X3', r3(c + 1.0), [(0.4, 16.6)], 'shuffle', tag='has to stop it')
    p.move('O3', r3(c + 0.6), [(-2.8, 17.6), (-4.6, 13.4)], 'run', tag='fills the left lane')
    p.move('X5', r3(c + 1.6), [(-3.2, 9.0)], 'shuffle')
    tk = r3(d + 0.15)
    c2 = p.pass_('O1', 'O3', tk, style='chest', mark='p_kick')
    p.mark('broken', c2)
    p.claim(type='open', player='O3', at='p_kick_c', min=2.0, says='the press is broken in the middle')
    face(p, 'O3', c2 + 0.03, 0.4)
    d2 = drib(p, 'O3', r3(c2 + 0.4), r3(c2 + 2.0), [(-4.6, 9.6), (-3.4, 6.8)], kind='run', mark='attack')
    p.move('X5', r3(c2 + 0.3), [(-2.6, 7.4)], 'shuffle', tag='has to step up')
    p.move('O5', r3(c2 + 0.2), [(-1.0, 6.0), (0.4, 2.6)], 'cut', tag='cuts behind')
    tk2 = r3(d2 + 0.1)
    c3 = p.pass_('O3', 'O5', tk2, style='bounce', fl=0.5, mark='p_dump')
    p.move('X4', r3(tk2 + 0.1), [(1.4, 2.6)], 'run', tag='late help')
    p.layup('O5', c3, finish=(0.3, 1.4), v_gather=1.6)
    return reg(p, 'front-gap')


def m_lane():
    p = new('m_lane', 'ch9 #2: X3 drifts to the ball (and X2 stays wide): one pass to the middle breaks the press')
    rel, c = catch(p, press=False)
    p.move('X1', r3(rel + 0.05), [(3.4, 23.9)], 'run', tag='meets the catch')
    p.move('O2', r3(c + 0.7), [(-4.0, 21.6)], 'jog')
    d0 = r3(c + 0.55)
    e = drib(p, 'O1', d0, d0 + 1.7, [(5.6, 21.6), (5.95, 19.8)], 'run', mark='steer')
    p.move('X1', r3(d0 + 0.1), [(4.95, 20.1)], 'shuffle', dur=r3(e - d0 - 0.15), tag='shadow')
    p.move('X3', r3(d0 + 0.2), [(4.6, 17.8)], 'run', tag='drifts to the ball (leaves the middle)')
    p.move('X2', r3(d0 + 0.2), [(-2.6, 20.8)], 'adjust', tag='stays wide')
    p.move('X4', r3(d0 + 0.3), [(4.4, 11.4)], 'adjust')
    p.move('O3', r3(c + 0.6), [(0.5, 18.6)], 'jog', tag='flash middle')
    tp = r3(e + 0.15)
    c2 = p.pass_('O1', 'O3', tp, style='chest', mark='p_mid')
    p.claim(type='open', player='O3', at='p_mid_c', min=2.5, says='the middle is empty')
    face(p, 'O3', c2 + 0.03, 0.35)
    p.mark('broken', c2)
    d = drib(p, 'O3', r3(c2 + 0.4), r3(c2 + 2.3), [(0.4, 14.0), (0.2, 10.4)], kind='run', mark='attack')
    p.move('O5', r3(c2 + 0.1), [(-4.2, 9.0)], 'run', tag='wide')
    p.move('O2', r3(c2 + 0.2), [(-5.4, 14.0)], 'run', tag='fills')
    p.move('X3', r3(c2 + 0.3), [(2.4, 13.4)], 'run', tag='too late')
    p.move('X5', r3(c2 + 0.4), [(-0.6, 8.4)], 'shuffle', tag='has to step up')
    p.move('X4', r3(c2 + 0.5), [(1.0, 5.4)], 'run', tag='alone behind')
    tk = r3(d + 0.1)
    c3 = p.pass_('O3', 'O5', tk, style='chest', mark='p_kick')
    p.claim(type='open', player='O5', at='p_kick_c', min=1.8, says='numbers behind the press')
    p.move('X4', r3(tk + 0.5), [(-2.6, 7.0)], 'closeout', tag='late')
    face(p, 'O5', c3 + 0.05, 0.9, 'rim')
    p.shot('O5', r3(c3 + 1.0), make=True, three=False)
    return reg(p, 'middle-open')


def m_support():
    p, c, e = trap_base('m_support', 'ch9 #3: trap while X4 stays home: the pass up the line is free', until_k=1.0, support=False)
    p.press212(r3(e - 0.6), 'TRAP', 1, spots={'X2': (2.4, 16.0), 'X5': (0.0, 7.6)}, react={'X2': -0.3, 'X5': -0.2})
    p.move('X4', r3(e - 0.8), [(2.0, 8.6)], 'adjust', tag='stays home')
    tp = r3(e + 1.0)
    c1 = p.pass_('O1', 'O5', tp, style='overhead', arc=3.3, fl=0.55, mark='p_line')   # over the trappers' hands
    p.ball[-1]['overTrap'] = ['X1', 'X3']
    p.claim(type='open', player='O5', at='p_line_c', min=3.0, says='nobody covers the sideline pass')
    face(p, 'O5', c1 + 0.03, 0.35)
    d = drib(p, 'O5', r3(c1 + 0.4), r3(c1 + 2.2), [(4.6, 8.2), (2.6, 4.6)], kind='run', mark='attack')
    p.move('X4', r3(c1 + 0.2), [(1.2, 3.0)], 'run', tag='too late')
    p.move('O3', r3(c1 + 0.2), [(1.2, 12.0)], 'run')
    p.mark('broken', c1)
    return reg(p, 'trap-without-support', end=d + 0.8)


def m_depth():
    high = {'X4': (2.6, 13.4), 'X5': (-2.4, 13.6)}
    p = new('m_depth', 'ch9 #4: both deep defenders play high: one pass over the top, layup', deff=high)
    rel, c = catch(p, press=False)
    p.press212(rel, 'PICKUP', 1, only=['X1', 'X2', 'X3'], react={'X1': 0.05})
    p.move('O2', r3(c + 0.7), [(-4.0, 21.4)], 'jog')
    p.move('O3', r3(c + 0.9), [(-0.6, 20.0)], 'adjust')
    d0 = r3(c + 0.55)
    e = drib(p, 'O1', d0, d0 + 1.6, [(5.6, 21.6), (5.95, 19.8)], 'run', mark='steer')
    p.move('X1', r3(d0 + 0.1), [(5.0, 20.05)], 'shuffle', dur=r3(e - d0 - 0.15), tag='shadow')
    p.press212(r3(d0 + 0.1), 'STEER', 1, only=['X2', 'X3'], kinds={'X2': 'run'})
    p.move('X4', r3(d0 + 0.3), [(3.6, 13.2)], 'adjust', tag='too high')
    p.move('X5', r3(d0 + 0.3), [(-1.6, 13.4)], 'adjust', tag='too high')
    p.move('O5', r3(c + 0.4), [(-2.0, 11.0), (-0.6, 5.2)], 'cut', tag='behind the deep pair')
    tl = r3(e + 0.1)
    c2 = p.lob('O1', 'O5', tl, arc=4.0, mark='p_long', speed=10.0)   # V2 (C-058-1): apex <= 4 m (SYS-2); 3.6 made the 16 m pass 15.3 m/s > 14 (as 045 m_safety)
    p.claim(type='open', player='O5', at='p_long_c', min=2.0, says='nobody home')
    p.move('X5', r3(tl + 0.15), [(-0.2, 6.4)], 'run', tag='turns and chases')
    p.move('X4', r3(tl + 0.2), [(1.4, 6.8)], 'run', tag='turns and chases')
    p.layup('O5', c2, finish=(-0.4, 1.4), v_gather=1.8)
    return reg(p, 'poor-depth')


def m_gamble():
    p = new('m_gamble', 'ch9 #5: X3 jumps a pass he cannot reach: numbers behind the press')
    rel, c = catch(p)
    p.move('O2', r3(c + 0.6), [(-4.0, 22.4)], 'jog', tag='spread')
    p.move('O5', r3(c + 0.5), [(-2.6, 12.0)], 'adjust')
    d0 = r3(c + 0.55)
    e = drib(p, 'O1', d0, d0 + 1.3, [(5.3, 22.8), (5.6, 21.4)], 'jog', mark='steer')
    p.move('X1', r3(d0 + 0.1), [(4.6, 21.7)], 'shuffle', dur=r3(e - d0 - 0.1), tag='shadow')
    p.press212(r3(d0 + 0.1), 'STEER', 1, only=['X2', 'X4', 'X5'], over={'X2': (0.8, 19.6)}, kinds={'X2': 'run'})
    p.move('O3', r3(c + 0.7), [(-0.6, 18.0), (-1.4, 16.4)], 'cut', tag='flash between the lines (weak side)')
    tl = r3(e + 0.3)
    p.mark('lob', tl)
    p.move('X3', r3(tl - 0.1), [(2.6, 17.8)], 'run', tag='gambles on the wrong lane')
    c1 = p.pass_('O1', 'O3', tl, style='overhead', arc=3.2, mark='p_mid')
    p.claim(type='open', player='O3', at='p_mid_c', min=2.5, says='the interceptor gambled')
    p.mark('broken', c1)
    face(p, 'O3', c1 + 0.03, 0.35)
    d = drib(p, 'O3', r3(c1 + 0.4), r3(c1 + 2.2), [(-1.2, 12.6), (-0.8, 9.4)], kind='run', mark='attack')
    p.move('X3', r3(c1 + 0.1), [(0.6, 14.2)], 'run', tag='out of the play')
    p.move('O5', r3(c1 + 0.1), [(-4.4, 8.6)], 'run', tag='wide')
    p.move('O4', r3(c1 + 0.3), [(3.0, 21.4), (4.8, 13.0)], 'run', tag='fills')
    p.move('X5', r3(c1 + 0.3), [(-1.2, 7.4)], 'shuffle', tag='has to step up')
    p.move('X4', r3(c1 + 0.4), [(0.6, 4.6)], 'run')
    tk = r3(d + 0.1)
    c3 = p.pass_('O3', 'O5', tk, style='chest', mark='p_kick')
    p.claim(type='open', player='O5', at='p_kick_c', min=1.8, says='numbers behind the press')
    p.move('X4', r3(tk + 0.5), [(-2.8, 6.4)], 'closeout', tag='late')
    face(p, 'O5', c3 + 0.05, 0.9, 'rim')
    p.shot('O5', r3(c3 + 1.0), make=True, three=False)
    return reg(p, 'gamble')


def m_recover():
    p, c, tp, c1 = middle_base('m_recover', 'ch9 #6: the press is broken and everybody jogs: layup')
    p.press212(r3(tp + 0.05), 'MIDDLE', 1, spots={'X3': (1.2, 18.4), 'X1': (2.4, 21.0), 'X2': (0.2, 21.2), 'X4': (3.0, 9.6), 'X5': (-2.8, 9.4)},
               react={'X3': 0.05, 'X1': 0.1, 'X2': 0.1, 'X4': 0.15, 'X5': 0.15}, kinds={'X3': 'closeout'})
    p.move('O2', r3(c1 - 0.3), [(-5.4, 17.4)], 'run', tag='sideline outlet')
    tk = r3(c1 + 1.1)
    c2 = p.pass_('O3', 'O2', tk, style='chest', mark='p_wing', min_hold=0.9)
    p.mark('broken', c2)
    face(p, 'O2', c2 + 0.03, 0.4)
    d = drib(p, 'O2', r3(c2 + 0.4), r3(c2 + 2.2), [(-5.0, 12.4), (-3.0, 7.6)], kind='run', mark='attack')
    p.move('X5', r3(c2 + 0.3), [(-3.6, 5.6)], 'shuffle', tag='steps to the ball')
    p.move('X4', r3(c2 + 0.4), [(-2.2, 5.0)], 'run', tag='also steps to the ball')
    p.move('O5', r3(c2 + 0.1), [(2.6, 10.4)], 'jog', tag='clears')
    for x, to in (('X1', (3.2, 17.2)), ('X2', (-2.2, 17.0)), ('X3', (2.0, 16.0))):
        p.move(x, r3(c2 + 0.5), [to], 'walk', tag='jogs back')
    p.move('O3', r3(c2 + 0.2), [(-0.8, 18.4), (-0.4, 14.0), (0.8, 8.0), (1.4, 3.0)], 'run', tag='runs the floor')
    tk2 = r3(d + 0.1)
    c3 = p.pass_('O2', 'O3', tk2, style='bounce', fl=0.5, mark='p_dump')
    p.claim(type='open', player='O3', at='p_dump_c', min=1.5, says='nobody sprinted back')
    p.layup('O3', c3, finish=(0.4, 1.4), v_gather=2.0)
    return reg(p, 'no-recovery')


if __name__ == '__main__':
    for f in [align, trap, behind, intercept, reverse, middle, m_gap, m_lane, m_support, m_depth, m_gamble, m_recover]:
        f()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print('\n'.join(f"{k}: {v['duration']:.2f}s" for k, v in ALL.items()))
