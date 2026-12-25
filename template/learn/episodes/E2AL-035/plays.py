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
OSET = {'O1': (0.6, 17.4), 'O2': (6.0, 7.2), 'O3': (-5.9, 8.4), 'O4': (6.95, 1.45), 'O5': (-2.9, 3.4)}   # V2 C-035-1: weak-side block outside the lane (|x| > 2.60 incl. feet margin)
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
    p.move('O5', r3(c - 0.6), [(-1.0, 5.0), (1.2, 3.7), (2.8, 2.2)], 'jog', tag='post up')   # V2 C-035-1: crosses without stopping, posts on the outer block
    p.move('O2', r3(t2 + 0.3), [(5.6, 7.9)], 'jog', tag='lift')
    tr = dict(Z('R_CORNER_TRAP'))
    if front:
        tr['X3'] = (3.7, 1.75)                   # V2: fronts O5 on the outer block (2.8, 2.2)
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
    p.move('O4', r3(c2 + 0.7), [(7.0, 1.6)], 'adjust', tag='pivot')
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


# --------------------------------------------------------------------------------------------- CH6: behind the trap
def entry(p, ball=TRAP_BALL, **kw):
    e0 = bring_up(p)
    e = to_sideline(p, r3(e0 + 0.05), ball=ball)
    return e


def behind():
    p = new('behind', 'ch6: behind the trap: high-post flash fronted, corner cut taken, skip -> short closeout, everybody slides')
    e = entry(p)
    side_trap(p, e, until=e + 3.2)
    # 1) flash to the high post: X3 steps in front (between the ball and the flash)
    p.move('O5', r3(e - 0.4), [(-1.0, 6.2), (1.2, 8.6)], 'cut', tag='flash middle')
    p.move('X3', r3(e + 0.15), [(2.35, 9.55)], 'shuffle', tag='step in front')
    p.mark('flash', r3(e + 0.4))
    # 2) corner cut along the baseline side to the ball-side short corner: X5 sinks between the ball and both cutters
    p.move('O4', r3(e + 0.7), [(6.3, 3.0), (4.9, 4.7)], 'cut', tag='cut from the corner')
    p.move('X5', r3(e + 0.85), [(5.3, 6.5)], 'shuffle', tag='take the cut')
    p.mark('cut', r3(e + 0.9))
    p.move('O3', r3(e + 0.6), [(-5.4, 9.5)], 'jog', tag='lift')
    # 3) the skip: the weak-side wing closes out short, everybody slides (basket first: X5 to the rim)
    ts = r3(e + 2.3)
    p.move('O1', r3(e + 0.4), [(6.0, 12.3)], 'adjust', tag='pivot')
    c = p.lob('O1', 'O3', ts, arc=3.2, over_trap=['X1', 'X4'], mark='skip', speed=8.6)   # V2 C-035-2: 3.9 -> 3.2 (flight capped)
    p.zone(ts, {'X2': (-4.6, 8.55), 'X1': (-2.3, 9.4), 'X3': (-1.4, 6.0), 'X5': (-0.4, 2.7), 'X4': (1.9, 5.4)}, catch=c, onball='X2',
           react={'X2': 0.0, 'X1': 0.05, 'X3': 0.1, 'X5': 0.0, 'X4': 0.1}, kinds={'X2': 'closeout', 'X1': 'run', 'X4': 'run', 'X5': 'run', 'X3': 'run'})
    stance(p, 'X2', 'O3', c - 0.2, c + 1.6)
    face(p, 'O3', c + 0.05)
    p.move('O5', r3(ts + 0.3), [(0.6, 9.6)], 'jog', tag='slide')
    p.move('O4', r3(ts + 0.3), [(3.6, 2.6)], 'jog', tag='short corner')
    p.move('O1', r3(ts + 0.5), [(3.6, 11.2)], 'jog', tag='spot up')
    return reg(p, end=c + 2.0)


# --------------------------------------------------------------------------------------------- CH7: the gamble
def gamble():
    p = new('gamble', 'ch7 + ch9 #6: X3 jumps the lane too early, pass to the empty high post, 4 v 3, layup')
    e = entry(p)
    side_trap(p, e, until=e + 1.15)
    p.move('O5', r3(e - 0.3), [(-1.6, 5.0), (0.3, 6.3)], 'cut', tag='flash middle')   # V3: catch AT the high post (was on the arc, 6.7 m out)
    tg = r3(e + 0.35)
    p.mark('gamble', tg)
    p.move('X3', tg, [(4.7, 9.4)], 'run', tag='jumps the lane (gamble)')
    tp = r3(e + 1.15)
    c = p.pass_('O1', 'O5', tp, style='overhead', arc=2.9, fl=0.6, mark='p_hp')
    p.ball[-1]['overTrap'] = ['X1', 'X4']
    p.claim(type='open', player='O5', at='p_hp_c', min=2.5, says='the high post is empty')
    face(p, 'O5', c + 0.02, 0.4)
    d = drib(p, 'O5', r3(c + 0.45), r3(c + 1.6), [(0.6, 5.2)], kind='run', mark='drive')   # V3: one hard dribble from the high post
    p.move('X2', r3(c + 0.2), [(0.3, 3.8)], 'shuffle', tag='steps up')
    p.move('O4', r3(c + 0.3), [(5.6, 1.0), (2.4, 1.1)], 'cut', tag='baseline cut')
    p.move('X3', r3(c + 0.1), [(2.8, 6.4)], 'run', tag='too late')
    tb = r3(d + 0.05)
    c2 = p.pass_('O5', 'O4', tb, style='bounce', fl=0.45, mark='p_dump')
    p.claim(type='open', player='O4', at='p_dump_c', min=1.3, says='four on three: nobody left for the cutter')
    p.move('O5', r3(tb + 0.35), [(-0.9, 6.6)], 'jog', tag='clear the lane')   # V2 C-035-1: out of the lane after the dump pass
    p.layup('O4', c2, finish=(0.5, 1.35), v_gather=1.8)
    return reg(p, 'gamble')


# --------------------------------------------------------------------------------------------- CH8: abandon the trap
OSET_E = {'O1': (0.6, 17.4), 'O2': (6.0, 7.2), 'O3': (-5.9, 8.4), 'O4': (-2.6, 17.0), 'O5': (-2.9, 3.4)}


def escape_base(pid, title):
    p = new(pid, title, off=OSET_E)
    p.move('O4', 0.5, [(-2.2, 14.6), (-1.7, 12.6)], 'jog', tag='trailer')
    e = entry(p)
    # the trap is coming (trigger) but the ball leaves before it closes: back to the trailer, then across
    tg = r3(e - 0.55)
    p.mark('trigger', tg)
    sp = side_trap_spots(TRAP_BALL, 1)
    p.move('X4', tg, [sp['X4']], 'closeout', tag='trap from the baseline side')
    p.zone(tg, {k: sp[k] for k in ('X2', 'X3', 'X5')}, react={'X2': -0.75, 'X3': -0.1, 'X5': -0.5}, kinds={'X2': 'run', 'X3': 'shuffle', 'X5': 'run'})
    tr = r3(e + 0.25)
    c1 = p.pass_('O1', 'O4', tr, style='chest', mark='reverse')
    p.ball[-1]['overTrap'] = ['X1', 'X4']
    t2 = r3(c1 + 0.85)
    c2 = p.pass_('O4', 'O3', t2, style='chest', mark='reverse2', min_hold=0.85)
    p.move('O3', r3(t2 - 0.5), [(-5.6, 9.1)], 'jog', tag='show')
    return p, c1, t2, c2


def escape():
    p, c1, t2, c2 = escape_base('escape', 'ch8 + game 3: the ball escapes before the trap closes: rim first, trappers sprint back, contested three')
    # ABANDON: basket first (X5 sprints to the rim), X2 closes out short, trappers sprint back to their zone spots
    p.zone(r3(c1 - 0.25), {'X5': (-0.6, 2.6), 'X1': (-1.5, 8.0), 'X4': (2.8, 7.0), 'X3': (-1.7, 6.2)}, react={'X5': 0.0, 'X1': 0.0, 'X4': 0.25, 'X3': 0.2},
           kinds={'X5': 'run', 'X1': 'run', 'X4': 'run', 'X3': 'run'})
    p.move('X2', r3(t2 + 0.05), [(-4.6, 8.3)], 'closeout', tag='short closeout')
    stance(p, 'X2', 'O3', c2 - 0.1, c2 + 1.6)
    face(p, 'O3', c2 + 0.02, 0.3)
    p.mark('abandon', r3(c1))
    # one hard dribble middle, X2 contains, X3 helps: kick back to the trailer, X1 closes out: contested three
    p.move('O4', r3(c2 - 0.3), [(-2.5, 8.7)], 'jog', tag='spot up')   # V3: a trailer three ~0.85 m behind the arc (was 8.4 m out)
    tk = r3(c2 + 1.0)
    c3 = p.pass_('O3', 'O4', tk, style='chest', fl=0.45, mark='kick')
    p.move('X1', r3(tk + 0.05), [(-2.1, 7.35)], 'closeout', tag='contest')
    stance(p, 'X1', 'O4', c3 - 0.1, c3 + 1.6)
    p.mark('contested', r3(c3 + 0.7))
    p.miss('O4', r3(c3 + 0.75), three=True, mark='shot')
    p.ball[-1]['contested'] = True   # V3: narrated 'Contested shot' (X1 closes out to ~1.1 m)
    p.move('X5', r3(c3 + 0.6), [(-0.9, 2.3)], 'adjust', tag='box')
    return reg(p, end=c3 + 2.9)


def m_basket():
    p, c1, t2, c2 = escape_base('m_basket', 'ch9 #7: everybody chases the ball, nobody protects the rim: back cut, layup')
    # everybody runs at the ball side, nobody sprints to the rim
    p.move('X2', r3(t2 + 0.05), [(-4.6, 8.3)], 'closeout', tag='closeout')
    p.move('X5', r3(c1 - 0.1), [(1.4, 7.4), (-2.4, 7.4)], 'run', tag='chases the ball')
    p.move('X1', r3(c1 + 0.3), [(-1.6, 11.0)], 'jog', tag='jogs back')
    p.move('X4', r3(c1 + 0.6), [(3.4, 9.0)], 'jog', tag='jogs back')
    p.move('X3', r3(c1 + 0.2), [(-2.8, 8.4)], 'run', tag='ball watching')
    stance(p, 'X2', 'O3', c2 - 0.1, c2 + 1.6)
    face(p, 'O3', c2 + 0.02, 0.3)
    p.move('O2', r3(c2 - 0.4), [(4.6, 4.0), (1.4, 2.4)], 'cut', tag='back cut')
    tp = r3(c2 + 1.0)
    c3 = p.pass_('O3', 'O2', tp, style='overhead', arc=2.9, mark='p_cut')
    p.ball[-1]['overTrap'] = ['X2']
    p.claim(type='open', player='O2', at='p_cut_c', min=2.0, says='nobody is home')
    p.layup('O2', c3, finish=(0.45, 1.35), v_gather=1.9)
    # V3 (gev3 bodies): the cutter planted 3 times between the catch and the takeoff (travel). Catch 0.22 s later, on the frame
    # his first foot lands (becomes the 0-step): the same run, then 2 steps. Tracks untouched (method of E2AL-037).
    lc = r3(c3 + 0.22)
    for ev in p.ball:
        if ev['type'] == 'pass' and ev.get('to') == 'O2' and abs(ev['t1'] - c3) < 1e-3:
            t0o = ev['t0']
            ev['t0'], ev['t1'] = r3(t0o + 0.22), lc          # same flight (apex unchanged), released 0.22 s later
            for h in p.ball:
                if h['type'] == 'hold' and h.get('player') == 'O3' and abs(h['to'] - t0o) < 1e-3:
                    h['to'] = ev['t0']
        elif ev['type'] == 'hold' and ev.get('player') == 'O2' and abs(ev['from'] - c3) < 1e-3:
            ev['from'] = lc
    return reg(p, 'no-rim-protection')


# --------------------------------------------------------------------------------------------- CH9: mistakes
def m_support():
    p = new('m_support', 'ch9 #1: trap without support: X5 still home, the pass down the line is free, open three')
    e = entry(p)
    side_trap(p, e, until=e + 0.75, support=False)
    p.move('X3', r3(e - 0.6), [(3.0, 10.0)], 'shuffle', tag='middle')
    p.move('X5', r3(e - 0.5), [(0.9, 2.7)], 'adjust', tag='stays home')
    tp = r3(e + 0.75)
    c = p.pass_('O1', 'O2', tp, style='chest', mark='p_line')
    p.ball[-1]['overTrap'] = ['X1', 'X4']
    p.claim(type='open', player='O2', at='p_line_c', min=3.0, says='the pass down the line is free')
    face(p, 'O2', c + 0.02, 0.4)
    p.move('X5', r3(c + 0.1), [(4.6, 5.6)], 'closeout', tag='too late')
    p.shot('O2', r3(c + 0.75), make=True, three=True)
    return reg(p, 'trap-without-support')


def m_highpost():
    p = new('m_highpost', 'ch9 #2: X3 watches the ball: the flash catches at the high post, kick to the weak wing')
    e = entry(p)
    side_trap(p, e, until=e + 1.0, support=False)
    p.move('X2', r3(e - 1.3), [(-0.6, 3.0)], 'run', tag='rim')
    p.move('X5', r3(e - 1.05), [(5.5, 8.5)], 'run', tag='down the line')
    p.move('X3', r3(e - 0.6), [(4.1, 11.0)], 'shuffle', tag='ball watching')
    p.move('O5', r3(e - 0.4), [(-1.0, 5.6), (0.6, 7.0)], 'cut', tag='flash high post')
    tp = r3(e + 1.0)
    c = p.pass_('O1', 'O5', tp, style='overhead', arc=2.9, fl=0.62, mark='p_hp')
    p.ball[-1]['overTrap'] = ['X1', 'X4']
    p.claim(type='open', player='O5', at='p_hp_c', min=2.5, says='the high post is open')
    face(p, 'O5', c + 0.02, 0.4)
    p.move('X2', r3(c + 0.05), [(-0.1, 4.9)], 'shuffle', tag='steps up')
    p.move('O3', r3(c - 0.6), [(-5.6, 8.9)], 'jog', tag='ready')
    tk = r3(c + 1.05)
    c2 = p.pass_('O5', 'O3', tk, style='chest', mark='p_kick')
    p.claim(type='open', player='O3', at='p_kick_c', min=3.0, says='weak-side three')
    face(p, 'O3', c2 + 0.02, 0.4)
    p.move('X2', r3(tk + 0.15), [(-3.9, 7.6)], 'closeout', tag='late')
    p.shot('O3', r3(c2 + 0.8), make=True, three=True)
    return reg(p, 'high-post-open')


def m_angle():
    p = new('m_angle', 'ch9 #3: X4 comes from above: the dribbler turns back to the middle')
    e0 = bring_up(p)
    e = drib(p, 'O1', r3(e0 + 0.05), r3(e0 + 1.55), [(4.4, 12.5), (5.6, 12.2)], kind='jog', mark='sideline')
    p.move('X1', r3(e0 + 0.15), [(3.5, 12.55), (4.6, 12.55)], 'shuffle', dur=r3(e - e0 - 0.1), tag='shadow')
    tg = r3(e - 0.55)
    p.mark('trigger', tg)
    p.move('X4', 2.0, [(6.5, 11.0), (6.5, 13.6)], 'run', tag='waits high')
    p.move('X4', r3(tg - 0.2), [(5.95, 13.1)], 'shuffle', tag='comes from above (wrong angle)')
    p.zone(tg, {'X2': (-0.6, 3.0), 'X3': (3.0, 10.0), 'X5': (5.5, 8.5)}, react={'X2': -0.75, 'X3': -0.1, 'X5': -0.5},
           kinds={'X2': 'run', 'X3': 'shuffle', 'X5': 'run'})
    p.mark('angle', r3(e - 0.1))
    # the baseline side is open: retreat-crossover, back to the middle below the trap
    d = drib(p, 'O1', r3(e + 0.15), r3(e + 1.7), [(5.4, 10.6), (3.9, 9.2), (2.4, 8.4)], kind='run', mark='middle')
    p.move('X4', r3(e + 0.35), [(4.4, 11.0)], 'run', tag='chases')
    p.move('X1', r3(e + 0.3), [(3.5, 11.0)], 'run', tag='chases')
    p.move('X3', r3(e + 0.5), [(1.7, 7.5)], 'shuffle', tag='has to step up')
    p.move('O3', r3(e + 0.5), [(-5.5, 9.2)], 'jog', tag='ready')
    tk = r3(d + 0.05)
    c = p.pass_('O1', 'O3', tk, style='chest', mark='p_kick')
    p.claim(type='open', player='O3', at='p_kick_c', min=2.5, says='the zone is stretched')
    face(p, 'O3', c + 0.02, 0.4)
    p.move('X2', r3(tk + 0.2), [(-3.9, 7.6)], 'closeout', tag='long closeout')
    return reg(p, 'poor-angle', end=c + 1.6)


def m_split():
    p = new('m_split', 'ch9 #4: a 2 m gap between the trappers: the dribbler splits the trap, 4 v 3, layup')
    e = entry(p, ball=(5.8, 12.1))
    side_trap(p, e, until=e + 0.35, x4=(6.4, 10.3))
    p.mark('gap', r3(e + 0.1))
    d = drib(p, 'O1', r3(e + 0.15), r3(e + 1.6), [(5.6, 11.2), (4.3, 9.6), (2.4, 7.2)], kind='run', mark='split')
    p.move('X4', r3(e + 0.35), [(6.15, 10.0)], 'adjust', tag='too late')
    p.move('X1', r3(e + 0.3), [(4.0, 11.2)], 'run', tag='chases')
    p.move('X3', r3(e + 0.45), [(2.2, 8.2)], 'run', tag='steps up')
    p.move('X2', r3(e + 0.9), [(1.6, 4.4)], 'shuffle', tag='steps up')
    p.move('O5', r3(e + 1.7), [(-1.5, 2.4)], 'cut', tag='duck in')   # V2 C-035-1: later duck-in (3-sec)
    tp = r3(d + 0.3)
    c = p.pass_('O1', 'O5', tp, style='bounce', fl=0.55, mark='p_dump')
    p.claim(type='open', player='O5', at='p_dump_c', min=1.3, says='four on three after the split')
    p.layup('O5', c, finish=(-0.5, 1.35), v_gather=1.5)
    return reg(p, 'gap-split')


def m_shooter():
    p = new('m_shooter', 'ch9 #5: X2 sinks under the rim and loses the weak-side shooter: skip, open three')
    e = entry(p)
    side_trap(p, e, until=e + 1.2, support=False)
    p.move('X3', r3(e - 0.6), [(3.0, 10.0)], 'shuffle', tag='middle')
    p.move('X5', r3(e - 1.05), [(5.5, 8.5)], 'run', tag='down the line')
    p.move('X2', r3(e - 1.3), [(0.1, 2.3)], 'run', tag='sinks too deep, ball only')
    p.move('O3', r3(e), [(-6.2, 7.4)], 'jog', tag='drift')
    ts = r3(e + 1.2)
    c = p.lob('O1', 'O3', ts, arc=3.4, over_trap=['X1', 'X4'], mark='skip', speed=8.8)   # V2 C-035-2: 3.9 -> 3.4 (13 m skip: <= 14 m/s needs T >= 0.93 s)
    p.claim(type='open', player='O3', at='skip_c', min=3.5, says='the weak-side shooter is lost')
    face(p, 'O3', c + 0.02, 0.4)
    p.move('X2', r3(ts + 0.75), [(-4.7, 6.5)], 'closeout', tag='too late')
    p.shot('O3', r3(c + 0.7), make=True, three=True)
    return reg(p, 'lost-shooter')


if __name__ == '__main__':
    for f in [align, strap, ctrap, ctrapbad, behind, gamble, escape, m_basket, m_support, m_highpost, m_angle, m_split, m_shooter]:
        f()
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print('\n'.join(f"{k}: {v['duration']:.2f}s" for k, v in ALL.items()))
