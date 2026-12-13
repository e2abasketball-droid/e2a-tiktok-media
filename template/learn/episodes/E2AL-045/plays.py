#!/usr/bin/env python3
"""E2A LEARN 045 - THE 1-3-1 THREE-QUARTER COURT PRESS: every play of the lesson (game speed; the edit remaps time).

Rules = learn/lib/press131.py (shared with E2AL-049): X1 FRONT, X2 LEFT WING, X3 MIDDLE, X4 RIGHT WING, X5 SAFETY.
Coach frame (fullcourt.py): the offence inbounds from behind y = 28 and attacks y = 0, centre line y = 14, sx > 0 = right.
Offence: O4 inbounds right of the basket and steps in as the trailer, O1 right receiver, O2 left receiver, O3 between the
lines, O5 deep. Trap side = RIGHT unless stated. Variations and mistakes are explicit; mistake plays carry flags['mistake'].

  align      the SET picture (made basket, ball out of bounds), inbound ALLOWED, X1 picks up the catch (ch1-2, ch9 #1 fix)
  trap       inbound, pick-up on the inside shoulder, steer up the right sideline, X4 traps from the front + X1 from
             behind before half court; X3 middle, X5 up the line, X2 basket; O3 flashes middle, the lob is picked off by
             X3 (ch3-5, game 1, ch9 #2/#6 fixes)
  behind     same trap: flash middle (X3 in front), up-the-line cut (X5 takes it), diagonal (X2 reads it), the pass back to
             the trailer is free (ch5, ch9 #3 fix)
  reverse    steer, the ball goes back to the trailer and across: X1 sprints across inside the ball, X2 steps up, X4 drops
             to the middle; contain on the left, no trap; 8-second violation (ch6, game 2, ch9 #5 fix)
  longpick   steer, long diagonal lob to the deep man: X5 reads the eyes and picks it off (ch7, ch9 #4 fix)
  broken     trap; a pass up the line beats it: X5 stops it in front and delays, X2 basket, everybody sprints back, the
             press is over -> half-court 1-3-1 zone, contested three (ch7-8, game 3, ch9 #7 fix)
  m_early    pressing before everybody is organized: quick inbound, the safety is not home, long pass, layup (ch9 #1)
  m_middle   X3 follows the ball to the sideline: pass to the middle, the press is broken, 3 v 2 (ch9 #2)
  m_support  trap while X5 stays home: the pass up the line is free (ch9 #3)
  m_safety   the safety plays too high (above the deepest attacker): one pass over his head, layup (ch7, ch9 #4)
  m_reverse  slow reaction to the reversal: X2 does not step up, X1 jogs: the weak side is open, ball over half court (ch9 #5)
  m_foul     X1 reaches from behind in the trap: foul (ch9 #6)
  m_recover  the press is broken and everybody jogs: layup (ch9 #7)

  python3 learn/episodes/E2AL-045/plays.py        -> template/tactical/plays/e2al45-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, catmull, arclen  # noqa: E402
from press131 import setup131, press131_spots as P, trap_spots131, SAFE131, CATCH131  # noqa: E402

ALL = {}
TRAP_BALL = (6.1, 16.6)       # the sideline trap, just before the centre line (backcourt)
C = 'e2a-learn-press131'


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
    p = setup131('e2al45-' + pid, 'E2AL-045 ' + title, off=off, deff=deff)
    p.concept = C
    return p


def catch(p, t0=0.35, rec='O1', spot=CATCH131, side=1, press=True):
    """the receiver steps to the deep catch spot (allowed), throw-in, catch facing up court; the press goes PICKUP"""
    arr = p.move(rec, t0, [spot], 'jog', tag='to the catch')
    rel = r3(max(1.0, arr - 0.45))
    c = p.inbound('O4', rec, rel, style='chest', step_in=(SAFE131 if side > 0 else (-SAFE131[0], SAFE131[1])))
    if press:
        p.press131(rel, 'PICKUP', side, react={'X1': 0.05})
    face(p, rec, c + 0.05, 0.5, 'rim')
    p.mark('catch', c)
    p.mark('pickup', r3(c + 0.3))
    return rel, c


def steer(p, c, ball=TRAP_BALL, dur=2.6, x1=None):
    """O1 dribbles up the right sideline; X1 shadows on the middle shoulder (arm's length, no reach); the others STEER"""
    d0 = r3(c + 0.55)
    mid = (5.5, 21.6)
    e = drib(p, 'O1', d0, d0 + dur, [mid, ball], 'run', mark='steer')
    p.press131(r3(d0 + 0.1), 'STEER', 1, only=['X2', 'X3', 'X5'], kinds={'X2': 'run'})
    p.move('X1', r3(d0 + 0.1), [(4.4, 21.0), x1 or (ball[0] - 1.0, ball[1] + 0.25)], 'shuffle', dur=r3(e - d0 - 0.15), tag='shadow, inside shoulder')
    p.move('X4', r3(d0 + 0.2), [(4.7, 14.7)], 'adjust', tag='waits ahead, out of sight')
    return d0, e


def side_trap(p, e, ball=TRAP_BALL, until=None, support=True, extra=None):
    """trigger 0.6 s before the pickup: X4 comes from the FRONT; support rotates; trap set at the end of the dribble"""
    tg = r3(e - 0.6)
    p.mark('trigger', tg)
    sp = trap_spots131(ball, 1, extra)
    p.move('X4', tg, [sp['X4']], 'closeout', tag='trap from the front, cuts the line')
    if support:
        p.press131(tg, 'TRAP', 1, spots={k: sp[k] for k in ('X2', 'X3', 'X5')}, react={'X2': -0.7, 'X3': -0.1, 'X5': -0.4},
                   kinds={'X2': 'run', 'X3': 'shuffle', 'X5': 'run'})
    u = until or e + 2.0
    p.trap_mark(r3(e - 0.05), 'O1', 1, until=u, settle=0.5)
    stance(p, 'X1', 'O1', e - 0.3, u)
    stance(p, 'X4', 'O1', p.m['X4'].t - 0.1, u)
    face(p, 'O1', e + 0.05, 0.6, 'O4')
    p.mark('trap', r3(e))
    return tg


def offence_flow(p, c, o3=(1.2, 18.2), o5=(5.9, 12.6), o2=(-4.0, 21.0)):
    """the offence spreads while the ball goes up the line: O3 flashes toward the ball, O5 comes up the line, O2 stays"""
    p.move('O3', r3(c + 1.0), [o3], 'jog', tag='flash toward the middle')
    p.move('O5', r3(c + 0.9), [(1.4, 12.0), o5], 'jog', tag='up the line outlet')
    p.move('O2', r3(c + 0.7), [o2], 'jog', tag='spread')


# ============================================================================================== CH1-2: the alignment
def align():
    p = new('align', 'ch1-2: SET after a made basket, the inbound is allowed, X1 picks up the catch')
    p.mark('set', 0.0)
    rel, c = catch(p, t0=1.4)
    p.move('O2', r3(rel + 0.3), [(-4.0, 22.6)], 'jog', tag='spread')
    p.move('O3', r3(rel + 0.4), [(-0.4, 20.2)], 'adjust')
    stance(p, 'X1', 'O1', c, c + 2.0)
    return reg(p, end=c + 2.4)


# ============================================================================================== CH3-5: the sideline trap
def trap_base(pid, title, until_k=1.9, support=True, extra=None):
    p = new(pid, title)
    rel, c = catch(p)
    offence_flow(p, c)
    d0, e = steer(p, c)
    side_trap(p, e, until=e + until_k, support=support, extra=extra)
    return p, c, e


def trap():
    p, c, e = trap_base('trap', 'ch3-5 + game 1: pick-up, steer, sideline trap before half court, lob to the middle picked off by X3')
    p.move('O3', r3(e - 0.1), [(1.4, 17.4)], 'adjust', tag='shows for the lob')
    tl = r3(e + 1.55)
    p.mark('lob', tl)
    p.move('X3', r3(tl - 0.25), [(2.9, 16.85)], 'shuffle', tag='step into the lane')
    s = p.steal('O1', 'X3', tl, style='overhead', fl=0.5, arc=2.8, mark='p_lob', over_trap=['X1', 'X4'])
    p.act('X3', {'type': 'catchReady', 'face': 'O1', 'from': r3(tl + 0.1), 'to': r3(s + 0.04)})
    drib(p, 'X3', r3(s + 0.4), r3(s + 2.4), [(2.2, 20.0), (1.2, 23.6)], kind='run', mark='run')
    p.move('O3', r3(s + 0.2), [(0.4, 21.0)], 'run', tag='chase')
    p.move('X1', r3(s + 0.3), [(3.9, 19.8)], 'run', tag='fill the lane')
    p.move('O1', r3(s + 0.4), [(5.6, 18.4)], 'jog', tag='back')
    return reg(p, end=s + 3.0)


def behind():
    p, c, e = trap_base('behind', 'ch5: behind the trap: flash middle (X3), up the line (X5), diagonal (X2); the pass back is free', until_k=2.9)
    p.move('O3', r3(e - 0.2), [(2.0, 17.9)], 'cut', tag='flash middle')
    p.move('X3', r3(e + 0.05), [(2.6, 16.6)], 'shuffle', tag='steps in front')
    p.mark('flash', r3(e + 0.2))
    p.move('O5', r3(e + 0.4), [(6.5, 12.0)], 'adjust', tag='up the line')
    p.move('X5', r3(e + 0.5), [(4.7, 12.4), (5.35, 13.75)], 'shuffle', tag='takes the line')
    p.mark('line', r3(e + 0.5))
    p.move('O2', r3(e + 0.2), [(-3.4, 17.0), (-2.6, 11.4)], 'cut', tag='diagonal cut')
    p.move('X2', r3(e + 0.5), [(-1.2, 8.6)], 'shuffle', tag='reads the diagonal')
    p.mark('diagonal', r3(e + 0.8))
    tb = r3(e + 2.9)
    c2 = p.pass_('O1', 'O4', tb, style='chest', mark='p_back')
    p.ball[-1]['overTrap'] = ['X1', 'X4']
    p.press131(tb, 'BACK', 1, over={'X2': (-1.4, 8.8), 'X5': (2.6, 10.6)}, react={'X1': 0.1, 'X4': 0.2, 'X3': 0.15, 'X5': 0.2, 'X2': 0.2})
    face(p, 'O4', c2 + 0.05)
    p.mark('free', c2)
    return reg(p, end=c2 + 1.8)


# ============================================================================================== CH6: ball reversal
def reverse_base(pid, title, good=True):
    p = new(pid, title)
    rel, c = catch(p)
    p.move('O2', r3(c + 0.6), [(-4.4, 22.2)], 'jog', tag='spread wide')
    p.move('O3', r3(c + 0.8), [(-0.6, 19.0)], 'adjust')
    p.move('O5', r3(c + 0.9), [(-2.6, 11.0)], 'adjust')
    d0, e = steer(p, c, ball=(5.95, 19.6), dur=1.7, x1=(5.0, 19.85))
    p.mark('trigger', r3(e - 0.4))
    tb = r3(e + 0.15)                                    # the ball goes back BEFORE the trap closes
    c1 = p.pass_('O1', 'O4', tb, style='chest', mark='p_back')
    p.mark('back', tb)
    # back: X1 contains the trailer from the middle side, X4 sits back, X2 starts up while the ball is in the air
    p.press131(tb, 'BACK', 1, react={'X1': 0.05, 'X4': 0.2, 'X3': 0.1, 'X2': 0.1, 'X5': 0.15})
    face(p, 'O4', c1 + 0.05, 0.4, 'O2')
    t2 = r3(c1 + 0.9)
    c2 = p.pass_('O4', 'O2', t2, style='chest', mark='p_across', min_hold=0.85)
    return p, c, c1, t2, c2


def reverse():
    p, c, c1, t2, c2 = reverse_base('reverse', 'ch6 + game 2: back, then across: the press shifts with the ball in the air, contain, 8 s')
    # STEER mirrored: X1 sprints across inside the ball, X2 steps up to the left line, X4 drops to the middle / deep
    sp = P('STEER', -1)
    p.press131(t2, 'REVERSE', -1, spots={'X1': (-3.4, 21.0), 'X2': (-5.4, 17.2), 'X3': (-1.6, 17.6), 'X4': (1.4, 12.2), 'X5': (-2.0, 9.0)},
               react={'X1': 0.0, 'X2': 0.0, 'X3': 0.05, 'X4': 0.05, 'X5': 0.1}, kinds={'X1': 'sprint', 'X4': 'run'})
    p.mark('shift', t2)
    face(p, 'O2', c2 + 0.05, 0.4)
    # contain on the left: O2 dribbles toward the sideline, X1 shadows the middle shoulder, X2 holds in front: no trap
    d = drib(p, 'O2', r3(c2 + 0.5), r3(c2 + 2.4), [(-5.2, 20.6), (-5.6, 19.4)], kind='jog', mark='contain')
    p.move('X1', r3(c2 + 0.6), [(-4.3, 20.0)], 'shuffle', dur=r3(d - c2 - 0.7), tag='contain, middle shoulder')
    p.move('X2', r3(c2 + 0.9), [(-5.6, 17.9)], 'adjust', tag='holds in front')
    stance(p, 'X1', 'O2', d - 0.2, d + 3.4)
    stance(p, 'X2', 'O2', d - 0.2, d + 3.4)
    p.mark('pickup2', d)
    # O2 holds, closely guarded, nothing open; the count runs out
    p.move('O4', r3(c2 + 0.4), [(-1.6, 24.0)], 'jog', tag='trailer')
    p.move('O3', r3(c2 + 0.6), [(-1.8, 18.8)], 'adjust', tag='fronted')
    p.move('X3', r3(c2 + 0.8), [(-2.2, 17.8)], 'adjust', tag='fronts the middle')
    face(p, 'O2', d + 0.05, 3.0, 'O4')
    p.mark('eight', r3(c + 8.25))
    p.event('violation', r3(c + 8.25), rule='FIBA Art. 28 - 8 seconds')
    return reg(p, end=max(d + 1.4, c + 9.6))


# ============================================================================================== CH7: long passes
def longpick():
    p = new('longpick', 'ch7: steer, long diagonal lob to the deep man: the safety reads the eyes and picks it off')
    rel, c = catch(p)
    p.move('O2', r3(c + 0.7), [(-4.0, 21.4)], 'jog')
    p.move('O3', r3(c + 0.9), [(0.6, 19.0)], 'adjust')
    d0, e = steer(p, c, ball=(5.95, 19.8), dur=1.6, x1=(5.0, 20.05))
    p.move('O5', r3(c + 0.4), [(-2.2, 10.6), (-1.2, 9.6)], 'cut', tag='deep cut')
    p.move('X5', r3(c + 0.6), [(0.6, 8.2)], 'shuffle', tag='stays deeper than the deepest attacker')
    tl = r3(e + 0.1)
    p.mark('lob', tl)
    p.move('X5', r3(tl - 0.05), [(-0.4, 9.2)], 'run', tag='reads the eyes')
    p.mark('steal', tl)
    s = p.steal('O1', 'X5', tl, style='overhead', fl=1.35, arc=3.6, mark='p_long')
    p.act('X5', {'type': 'catchReady', 'face': 'O1', 'from': r3(tl + 0.3), 'to': r3(s + 0.04)})
    drib(p, 'X5', r3(s + 0.4), r3(s + 2.2), [(-0.8, 12.8), (-1.2, 16.4)], kind='run', mark='run')
    p.move('X2', r3(s + 0.1), [(0.3, 10.2), (-0.2, 6.6)], 'run', tag='takes the basket')
    p.move('O5', r3(s + 0.1), [(-2.2, 11.4)], 'run', tag='chase')
    return reg(p, end=s + 2.8)


def broken_base(pid, title, recover=True):
    p, c, e = trap_base(pid, title, until_k=1.0)
    p.move('O3', r3(e - 0.2), [(1.4, 18.4)], 'adjust')
    tp = r3(e + 1.0)
    c1 = p.pass_('O1', 'O5', tp, style='overhead', arc=3.3, fl=0.55, mark='p_line')   # over the trappers' hands
    p.ball[-1]['overTrap'] = ['X1', 'X4']
    p.mark('beat', c1)
    face(p, 'O5', c1 + 0.03, 0.4)
    return p, c, e, tp, c1


def broken():
    p, c, e, tp, c1 = broken_base('broken', 'ch7-8 + game 3: a pass up the line beats the trap: the safety stops it in front, basket first, the 1-3-1 zone is set')
    # the safety stops the ball IN FRONT and gives ground (delays); the deep wing holds the basket; everybody sprints back
    p.move('X5', r3(tp + 0.25), [(5.3, 10.9)], 'adjust', tag='stops it in front')
    stance(p, 'X5', 'O5', c1 - 0.1, c1 + 2.4)
    d = drib(p, 'O5', r3(c1 + 0.45), r3(c1 + 2.2), [(6.0, 11.4), (5.7, 10.0)], kind='jog', mark='delay')
    p.move('X5', r3(c1 + 0.5), [(4.9, 8.4)], 'shuffle', dur=r3(d - c1 - 0.45), tag='gives ground, delays')
    p.mark('broken', c1)
    p.press131(r3(c1 + 0.1), 'BACK', 1, spots={'X1': (1.0, 11.0), 'X3': (0.2, 7.6), 'X2': (-0.4, 4.2)},
               kinds={'X1': 'sprint', 'X4': 'sprint', 'X3': 'sprint', 'X2': 'run'}, react={'X1': 0.1, 'X4': 0.15, 'X3': 0.1, 'X2': 0.1})
    p.move('X4', r3(c1 + 0.25), [(3.4, 11.6), (3.2, 5.0)], 'sprint', tag='sprints back inside')
    p.move('O1', r3(c1 + 0.2), [(6.7, 13.4)], 'jog', tag='stays wide')
    p.move('O3', r3(c1 + 0.3), [(-0.8, 12.6)], 'run', tag='trails')
    p.move('O2', r3(c1 + 0.2), [(-3.0, 15.0), (-5.6, 7.6)], 'run', tag='fills the left wing')
    p.move('O4', r3(c1 + 0.4), [(1.0, 18.6), (2.8, 13.4)], 'run', tag='trails to the right slot (away from O3 at the top)')
    # O5 picks up and kicks back to O3 at the top: press over -> half-court 1-3-1 (TOP), ball swung to the left wing
    tk = r3(d + 0.35)
    c2 = p.pass_('O5', 'O3', tk, style='chest', mark='p_top', min_hold=0.6)
    p.zone131(r3(tk), 'TOP', react={'X5': 0.1, 'X1': 0.05, 'X2': 0.1, 'X3': 0.1, 'X4': 0.1})
    p.mark('zone', r3(c2 + 1.0))
    face(p, 'O3', c2 + 0.05, 0.5)
    t3 = r3(c2 + 1.05)
    c3 = p.pass_('O3', 'O2', t3, style='chest', mark='p_wing', min_hold=0.9)
    p.zone131(t3, 'L_WING', react={'X2': 0.0, 'X1': 0.05, 'X3': 0.1, 'X5': 0.1, 'X4': 0.1}, kinds={'X2': 'closeout'})
    stance(p, 'X2', 'O2', c3, c3 + 1.8)
    face(p, 'O2', c3 + 0.03, 0.4)
    p.mark('contested', r3(c3 + 0.75))
    p.miss('O2', r3(c3 + 0.8), three=True, mark='shot')
    return reg(p, end=c3 + 3.0)


# ============================================================================================== CH9: mistakes
def m_early():
    """the defence is still getting back when the ball is inbounded: X5 is not home, long pass, layup"""
    late = {'X5': (0.8, 21.4), 'X2': (-3.4, 21.0), 'X4': (3.0, 21.6), 'X3': (1.6, 22.6), 'X1': (0.6, 24.6)}
    p = new('m_early', 'ch9 #1: pressing before everybody is organized: the safety is not home, long pass, layup', deff=late)
    p.move('X5', 0.6, [(0.5, 14.2)], 'run', tag='still getting back')   # V2: O5 now catches at y 9.8
    p.move('X2', 0.2, [(-4.6, 17.2)], 'run')
    p.move('X4', 0.2, [(4.6, 17.4)], 'run')
    p.move('X3', 0.3, [(1.9, 16.8)], 'run')
    p.move('X1', 0.25, [(0.8, 21.6)], 'run')
    p.move('O5', 0.2, [(-2.2, 9.8)], 'run', tag='runs deep')   # V2: catch at y 9.8 so the capped lob (apex <= 4 m) stays <= 14 m/s
    rel, c = catch(p, t0=0.2, press=False)
    tl = r3(c + 0.6)
    c2 = p.lob('O1', 'O5', tl, arc=4.0, mark='p_long', speed=11.0)
    p.claim(type='open', player='O5', at='p_long_c', min=2.5, says='the safety is not home')
    p.move('X5', r3(tl + 0.75), [(-0.6, 8.4)], 'run', tag='too late')   # V2: the capped lob is 0.9 s shorter: X5 turns as it arrives
    p.layup('O5', c2, finish=(-0.5, 1.4), v_gather=1.9)
    return reg(p, 'press-not-organized')


def m_middle():
    p = new('m_middle', 'ch9 #2: X3 follows the ball to the sideline: one pass to the middle, the press is broken')
    rel, c = catch(p)
    p.move('O2', r3(c + 0.7), [(-4.0, 21.0)], 'jog')
    d0 = r3(c + 0.55)
    e = drib(p, 'O1', d0, d0 + 1.7, [(5.6, 21.6), (5.95, 19.8)], 'run', mark='steer')
    p.move('X1', r3(d0 + 0.1), [(4.95, 20.1)], 'shuffle', dur=r3(e - d0 - 0.15), tag='shadow')
    p.move('X4', r3(d0 + 0.2), [(5.7, 16.4)], 'adjust')
    p.move('X3', r3(d0 + 0.2), [(4.6, 17.6)], 'run', tag='follows the ball (leaves the middle)')
    p.move('X2', r3(d0 + 0.2), [(-1.6, 12.6)], 'run')
    p.move('X5', r3(d0 + 0.3), [(2.2, 9.4)], 'run')
    p.move('O3', r3(c + 0.6), [(0.5, 18.5)], 'jog', tag='flash middle')
    tp = r3(e + 0.15)
    c2 = p.pass_('O1', 'O3', tp, style='chest', mark='p_mid')
    p.claim(type='open', player='O3', at='p_mid_c', min=2.5, says='the middle is empty')
    face(p, 'O3', c2 + 0.03, 0.35)
    p.mark('broken', c2)
    d = drib(p, 'O3', r3(c2 + 0.4), r3(c2 + 2.3), [(0.4, 14.0), (0.2, 10.4)], kind='run', mark='attack')
    p.move('O5', r3(c2 + 0.1), [(-3.6, 8.0)], 'run', tag='wide')
    p.move('O2', r3(c2 + 0.2), [(-5.4, 13.0)], 'run', tag='fills')
    p.move('X3', r3(c2 + 0.3), [(2.2, 13.2)], 'run', tag='too late')
    p.move('X2', r3(c2 + 0.4), [(-0.6, 8.6)], 'shuffle', tag='steps up')
    p.move('X5', r3(c2 + 0.5), [(-1.4, 5.4)], 'run', tag='2 v 3 behind')
    tk = r3(d + 0.1)
    c3 = p.pass_('O3', 'O5', tk, style='chest', mark='p_kick')
    p.claim(type='open', player='O5', at='p_kick_c', min=1.8, says='numbers behind the press')
    p.move('X5', r3(tk + 0.6), [(-2.6, 6.4)], 'closeout', tag='late')
    face(p, 'O5', c3 + 0.05, 0.9, 'rim')
    p.shot('O5', r3(c3 + 1.0), make=True, three=False)
    return reg(p, 'middle-open')


def m_support():
    p, c, e = trap_base('m_support', 'ch9 #3: trap while the safety stays home: the pass up the line is free', until_k=1.0, support=False)
    p.press131(r3(e - 0.6), 'TRAP', 1, spots={'X3': (2.4, 15.6), 'X2': (-0.4, 7.4)}, react={'X2': -0.7, 'X3': -0.1})
    p.move('X5', r3(e - 0.8), [(0.6, 8.0)], 'adjust', tag='stays home')
    tp = r3(e + 1.0)
    c1 = p.pass_('O1', 'O5', tp, style='overhead', arc=3.3, fl=0.55, mark='p_line')   # over the trappers' hands
    p.ball[-1]['overTrap'] = ['X1', 'X4']
    p.claim(type='open', player='O5', at='p_line_c', min=3.0, says='nobody covers the sideline pass')
    face(p, 'O5', c1 + 0.03, 0.35)
    d = drib(p, 'O5', r3(c1 + 0.4), r3(c1 + 2.2), [(4.4, 7.6), (2.4, 4.4)], kind='run', mark='attack')
    p.move('X5', r3(c1 + 0.2), [(1.0, 3.0)], 'run', tag='too late')
    p.move('O3', r3(c1 + 0.2), [(1.2, 12.0)], 'run')
    p.mark('broken', c1)
    return reg(p, 'trap-without-support', end=d + 0.8)


def m_safety():
    p = new('m_safety', 'ch7 + ch9 #4: the safety plays too high: one pass over his head, layup', deff={'X5': (0.6, 13.6)})
    rel, c = catch(p)
    p.move('O2', r3(c + 0.7), [(-4.0, 21.4)], 'jog')
    p.move('O3', r3(c + 0.9), [(0.6, 19.0)], 'adjust')
    d0, e = steer(p, c, ball=(5.95, 19.8), dur=1.6, x1=(5.0, 20.05))
    p.move('X5', r3(d0 + 0.3), [(1.6, 13.4)], 'adjust', tag='too high')
    p.move('O5', r3(c + 0.4), [(-2.0, 10.4), (-0.6, 5.2)], 'cut', tag='behind the safety')
    tl = r3(e + 0.1)
    c2 = p.lob('O1', 'O5', tl, arc=4.0, mark='p_long', speed=10.0)
    p.claim(type='open', player='O5', at='p_long_c', min=3.0, says='nobody behind the safety')
    p.move('X5', r3(tl + 0.15), [(0.2, 6.2)], 'run', tag='turns and chases')
    p.layup('O5', c2, finish=(-0.4, 1.4), v_gather=1.8)
    return reg(p, 'safety-too-high')


def m_reverse():
    p, c, c1, t2, c2 = reverse_base('m_reverse', 'ch9 #5: slow reaction to the reversal: X1 jogs, X2 stays deep: the weak side is open', good=False)
    p.move('X1', r3(c2 + 0.3), [(-1.6, 21.6)], 'jog', tag='jogs across (late)')
    p.move('X2', r3(c2 + 0.5), [(-3.4, 14.2)], 'jog', tag='does not step up')
    p.move('X3', r3(c2 + 0.4), [(-0.6, 17.0)], 'jog')
    p.move('X4', r3(c2 + 0.6), [(2.6, 14.6)], 'jog')
    p.move('X5', r3(c2 + 0.6), [(-0.8, 9.2)], 'jog')
    face(p, 'O2', c2 + 0.05, 0.3)
    d = drib(p, 'O2', r3(c2 + 0.35), r3(c2 + 2.6), [(-5.4, 18.4), (-5.2, 12.6)], kind='run', mark='free')
    p.claim(type='open', player='O2', at='free', min=3.0, says='the weak side is open')
    p.move('X2', r3(c2 + 1.6), [(-4.4, 12.2)], 'run', tag='too late')
    p.mark('crossed', r3(d - 0.6))
    return reg(p, 'slow-reversal', end=d + 1.0)


def m_foul():
    p, c, e = trap_base('m_foul', 'ch9 #6: X1 reaches from behind in the trap: foul', until_k=1.6)
    tr = r3(e + 0.7)
    p.move('X1', tr, [(5.45, 16.78)], 'adjust', tag='reaches from behind')
    p.mark('reach', tr)
    p.mark('foul', r3(tr + 0.35))
    p.event('foul', r3(tr + 0.35), by='X1', on='O1', rule='FIBA Art. 33 cylinder / Art. 34 personal foul')
    return reg(p, 'reach-foul', end=e + 2.6)


def m_recover():
    p, c, e, tp, c1 = broken_base('m_recover', 'ch9 #7: the press is broken and everybody jogs: layup')
    p.move('X5', r3(tp + 0.25), [(5.3, 10.8)], 'adjust')
    d = drib(p, 'O5', r3(c1 + 0.4), r3(c1 + 2.0), [(4.2, 8.0), (2.4, 5.0)], kind='run', mark='attack')
    p.move('X5', r3(c1 + 0.35), [(0.8, 2.8)], 'run', tag='alone, back to the rim')
    for x, to in (('X1', (4.6, 14.6)), ('X4', (6.4, 13.0)), ('X3', (2.0, 12.6)), ('X2', (-1.2, 8.2))):
        p.move(x, r3(c1 + 0.5), [to], 'walk', tag='jogs back')
    p.move('O1', r3(c1 + 0.2), [(3.6, 14.6), (2.2, 8.0), (-1.2, 3.4)], 'run', tag='runs the floor')
    tk = r3(d + 0.1)
    c2 = p.pass_('O5', 'O1', tk, style='bounce', fl=0.5, mark='p_dump')
    p.claim(type='open', player='O1', at='p_dump_c', min=1.5, says='nobody sprinted back')
    p.mark('broken', c1)
    p.layup('O1', c2, finish=(-0.4, 1.4), v_gather=2.0)
    return reg(p, 'no-recovery')


if __name__ == '__main__':
    for f in [align, trap, behind, reverse, longpick, broken, m_early, m_middle, m_support, m_safety, m_reverse, m_foul, m_recover]:
        f()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print('\n'.join(f"{k}: {v['duration']:.2f}s" for k, v in ALL.items()))
