#!/usr/bin/env python3
"""E2A LEARN 035 - THE 1-3-1 HALF-COURT TRAP: every play of the lesson (game speed; the edit remaps time to the voice).

Rules = learn/lib/trap131.py (shared with E2AL-036): X1 CHASER, X2 LEFT WING, X3 MIDDLE, X4 RIGHT WING, X5 BASELINE.
Coach frame (fullcourt.py): the offence attacks y = 0, centre line y = 14, sx > 0 = right. Trap side = RIGHT.
Offence: O1 point guard (brings the ball up), O2 right wing low (down the line), O3 left wing, O4 right corner,
O5 weak-side block (flashes). Variations and mistakes are explicit here; mistake plays carry flags['mistake'].

  align       the 013 1-3-1 zone picture -> the extended trap picture while the ball comes up (ch1-2)
  strap       bring-up, X1 steers right, trigger, X4 traps from the baseline side + X1 seals the middle; X3 middle lane,
              X5 down the line, X2 rim; flash to the middle, the lob is picked off by X3 (ch3-4, ch7, game 1)
  ctrap       steer, pass to the wing (contain, no trap), slow pass to the corner: X4 + X5 trap on the catch, X3 fronts
              the post, X1 denies the pass back, X2 rim; lob back out picked off by X1 (ch5, game 2)
  ctrapbad    same corner trap, X3 stays high: bounce pass to the post, layup (ch5 risk)
  behind      sideline trap; high-post flash (X3 in front), baseline cut (X5 takes it), skip to the weak wing: X2 closes
              out short, everybody slides to the 013 L_WING picture (ch6)
  gamble      sideline trap; X3 jumps the lane toward the ball early: pass to the empty high post, 4 v 3, layup (ch7, ch9)
  escape      steer; the ball is reversed to the trailer before the trap closes, swung to the weak wing: abandon, rim
              first, trappers sprint back, zone rebuilt, contested three (ch8, game 3)
  m_support   trap with X5 still home: the pass down the line is free, open shot (ch9 #1)
  m_highpost  trap, X3 drifts to the ball: the flash catches at the free-throw line, kick to the weak wing (ch9 #2)
  m_angle     X4 comes from above: the dribbler turns back to the middle (ch9 #3)
  m_split     a 2 m gap between X1 and X4: the dribbler splits the trap (ch9 #4)
  m_shooter   X2 sinks under the rim and loses the weak-side shooter: skip, open three (ch9 #5)
  m_basket    escape, everybody chases the ball: back cut, layup (ch9 #7)

  python3 learn/episodes/E2AL-035/plays.py        -> template/tactical/plays/e2al35-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, catmull, arclen  # noqa: E402
from trap131 import Trap131Play, trap131_spots as Z, side_trap_spots  # noqa: E402

ALL = {}
C = 'e2a-learn-trap131'
OSET = {'O1': (0.6, 17.4), 'O2': (6.0, 7.2), 'O3': (-5.9, 8.4), 'O4': (6.75, 1.45), 'O5': (-2.6, 3.4)}
TRAP_BALL = (5.9, 12.1)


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


def new(pid, title, off=None):
    p = Trap131Play('e2al35-' + pid, 'E2AL-035 ' + title, concept=C)
    p.start(dict(off or OSET), Z('T_TOP'), ball='O1')
    return p


def bring_up(p, t0=0.3, to=(2.6, 12.9)):
    """O1 dribbles over the centre line; X1 meets him just past it on the inside shoulder (STEER)"""
    e = drib(p, 'O1', t0, t0 + 2.1, [(1.5, 15.0), to], kind='jog', mark='bringup')
    p.mark('cross', r3(t0 + 1.35))
    p.zone(r3(t0 + 0.9), 'T_R_STEER', only={'X2', 'X3', 'X4', 'X5'})
    p.move('X1', r3(t0 + 0.7), [(1.6, 12.4)], 'shuffle', tag='meet the ball, inside shoulder')
    p.mark('steer', r3(t0 + 1.7))
    return e


def to_sideline(p, t0, ball=TRAP_BALL, x1=None):
    """O1 dribbles toward the right sideline (turned by X1, who shadows him on the middle shoulder)"""
    e = drib(p, 'O1', t0, t0 + 1.5, [(4.4, 12.5), ball], kind='jog', mark='sideline')
    p.move('X1', r3(t0 + 0.1), [(3.5, 12.55), x1 or (ball[0] - 1.05, ball[1] + 0.15)], 'shuffle', dur=r3(e - t0 - 0.05), tag='shadow, seal the middle')
    return e


def side_trap(p, e, ball=TRAP_BALL, until=None, support=True, x4_from=None, x4=None, react=None):
    """trigger 0.55 s before the pickup: X4 comes from the baseline side; support jobs; trap set at the pickup"""
    tg = r3(e - 0.55)
    p.mark('trigger', tg)
    sp = side_trap_spots(ball, 1)
    if x4:
        sp['X4'] = x4
    p.move('X4', tg, ([x4_from] if x4_from else []) + [sp['X4']], 'closeout', tag='trap from the baseline side')
    if support:
        rc = {'X2': -0.75, 'X3': -0.1, 'X5': -0.5}
        rc.update(react or {})
        p.zone(tg, {k: sp[k] for k in ('X2', 'X3', 'X5')}, react=rc, kinds={'X2': 'run', 'X3': 'shuffle', 'X5': 'run'})
    p.trap131(r3(e - 0.1), 'R_SIDE', 'O1', until=until or e + 2.0, settle=0.5)
    stance(p, 'X1', 'O1', e - 0.3, (until or e + 2.0))
    stance(p, 'X4', 'O1', p.m['X4'].t - 0.15, (until or e + 2.0))
    p.mark('trap', r3(e))
    return tg


# --------------------------------------------------------------------------------------------- CH1-2: the alignment
def align():
    p = Trap131Play('e2al35-align', 'E2AL-035 ch1-2: the 013 1-3-1 zone picture, then the extended trap picture', concept=C)
    p.start(dict(OSET), Z('TOP'), ball='O1')
    e = drib(p, 'O1', 1.0, 3.2, [(0.4, 15.5), (0.2, 13.4)], kind='walk', mark='bringup')
    p.mark('zone', 0.0)
    p.mark('extend', 1.4)
    p.zone(1.4, 'T_TOP', kinds={'X1': 'run', 'X2': 'jog', 'X4': 'jog', 'X3': 'jog'})
    stance(p, 'X1', 'O1', e - 0.2, e + 2.5)
    return reg(p, end=e + 3.0)


# --------------------------------------------------------------------------------------------- CH3-4: sideline trap
def strap(pid='strap', title='ch3-4 + game 1: steer, sideline trap near half court, lob to the middle picked off by X3'):
    p = new(pid, title)
    e0 = bring_up(p)
    e = to_sideline(p, r3(e0 + 0.05))
    side_trap(p, e, until=e + 1.9)
    # the offence answers: the weak-side big flashes to the middle, the wing holds down the line
    p.move('O5', r3(e - 0.4), [(-1.0, 6.2), (1.2, 8.6)], 'cut', tag='flash middle')
    p.move('O3', r3(e - 0.2), [(-5.4, 9.6)], 'jog', tag='lift')
    p.move('O1', r3(e + 0.35), [(6.0, 12.25)], 'adjust', tag='pivot')
    tl = r3(e + 1.6)
    p.mark('lob', tl)
    p.move('X3', r3(tl - 0.3), [(2.7, 9.75)], 'shuffle', tag='step into the lane')
    s = p.steal('O1', 'X3', tl, style='overhead', fl=0.62, arc=3.0, mark='p_lob', over_trap=['X1', 'X4'])
    p.act('X3', {'type': 'catchReady', 'face': 'O1', 'from': r3(tl + 0.1), 'to': r3(s + 0.04)})
    drib(p, 'X3', r3(s + 0.4), r3(s + 2.4), [(2.0, 12.0), (1.2, 15.8)], kind='run', mark='run')
    p.move('O5', r3(s + 0.2), [(1.6, 11.0)], 'run', tag='chase')
    p.move('X1', r3(s + 0.3), [(3.9, 14.8)], 'run', tag='fill the lane')
    p.move('O1', r3(s + 0.4), [(4.6, 14.0)], 'jog', tag='back')
    return reg(p, end=s + 3.0)


# --------------------------------------------------------------------------------------------- CH5: corner trap
def ctrap_base(pid, title, front=True):
    p = new(pid, title)
    e0 = bring_up(p)
    # no trap at half court (the wing outlet is open early): ball to the wing, CONTAIN (013 R_WING)
    t = r3(e0 + 0.4)
    p.move('O2', r3(t - 0.6), [(5.9, 8.2)], 'jog', tag='show')
    c = p.pass_('O1', 'O2', t, mark='p_wing')
    p.zone(t, 'R_WING', catch=c, onball='X4', react={'X5': 0.3, 'X2': 0.0})
    face(p, 'O2', c + 0.05)
    p.move('O1', r3(c + 0.2), [(1.8, 10.6)], 'jog', tag='replace')
    # slow, high pass into the corner: trap on the catch
    t2 = r3(c + 1.5)
    c2 = p.pass_('O2', 'O4', t2, style='overhead', arc=3.2, fl=1.05, mark='p_corner')
    p.move('O5', r3(c + 0.2), [(-1.0, 5.0), (1.2, 3.7), (2.3, 2.3)], 'jog', tag='post up')
    p.move('O2', r3(t2 + 0.3), [(5.6, 7.9)], 'jog', tag='lift')
    tr = dict(Z('R_CORNER_TRAP'))
    if front:
        tr['X3'] = (3.15, 2.0)
    else:
        tr['X3'] = (1.9, 4.6)                    # stays high: the post is open
    p.zone(t2, {k: v for k, v in tr.items() if k != 'X3'}, catch=c2, onball='X5', kinds={'X4': 'run', 'X5': 'closeout'})
    p.move('X3', r3(t2 + 0.15), [tr['X3']], 'run', tag='front the post' if front else 'stays high')
    p.trap131(r3(c2 + 0.05), 'R_CORNER', 'O4', until=c2 + 1.9, settle=0.55)
    stance(p, 'X5', 'O4', c2 - 0.05, c2 + 2.0)
    stance(p, 'X4', 'O4', c2, c2 + 2.0)
    face(p, 'O4', c2 + 0.05)
    p.mark('trap', c2)
    return p, c2


def ctrap():
    p, c2 = ctrap_base('ctrap', 'ch5 + game 2: corner trap on the catch, post fronted, pass back denied, lob picked off')
    p.move('O4', r3(c2 + 0.7), [(6.85, 1.6)], 'adjust', tag='pivot')
    tl = r3(c2 + 1.7)
    p.mark('lob', tl)
    p.move('X1', r3(tl - 0.25), [(5.4, 6.4)], 'run', tag='jump the lane')
    s = p.steal('O4', 'X1', tl, style='overhead', fl=0.74, arc=3.6, mark='p_lob', over_trap=['X4', 'X5'])
    p.act('X1', {'type': 'catchReady', 'face': 'O4', 'from': r3(tl + 0.1), 'to': r3(s + 0.04)})
    drib(p, 'X1', r3(s + 0.4), r3(s + 2.4), [(4.4, 9.5), (3.4, 12.8)], kind='run', mark='run')
    return reg(p, end=s + 3.0)


def ctrapbad():
    p, c2 = ctrap_base('ctrapbad', 'ch5: an unsupported corner trap, the post is open: bounce pass, layup', front=False)
    tp = r3(c2 + 1.0)
    c3 = p.pass_('O4', 'O5', tp, style='bounce', fl=0.55, mark='p_post')
    p.ball[-1]['overTrap'] = ['X4', 'X5']
    p.claim(type='open', player='O5', at='p_post_c', min=1.3, says='nobody fronts the post: one bounce pass beats the trap')
    p.move('X3', r3(tp + 0.1), [(1.6, 3.2)], 'run', tag='late')
    p.layup('O5', c3, finish=(0.5, 1.4), v_gather=1.4)
    return reg(p, 'unsupported-corner-trap')


if __name__ == '__main__':
    for f in [align, strap, ctrap, ctrapbad]:
        f()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print('\n'.join(f"{k}: {v['duration']:.2f}s" for k, v in ALL.items()))
