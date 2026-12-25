#!/usr/bin/env python3
"""E2A LEARN 036 - BREAKING HALF-COURT TRAPS: every play of the lesson (game speed; the edit remaps time).

Built with learn/lib/hctrap.py (on manpress.py, E2AL-019): the offence is scripted, the MAN DEFENCE IS COMPUTED from
rules, and the traps are rule events (trap sites SIDE_HALF / WING / CORNER / PNR, creeping trapper, zone-up rotation:
interceptor / goalie / middle, scramble recovery). Chapter 8 uses the 1-3-1 zone system of E2AL-013/014/035
(learn/lib/zone131.py, wing trap = chaser X1 + right wing X4).

Numbering (man): O1 point guard, O2 right wing, O3 left wing, O4 right big, O5 left big; Xn guards On (D1-D5).
Coach frame: offence attacks y = 0, centre line y = 14 (backcourt), sx > 0 = right.

  python3 learn/episodes/E2AL-036/plays.py [names]   -> template/tactical/plays/e2al36-*.json (+ plays-index.json)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, catmull, arclen  # noqa: E402
from hctrap import setup_hc  # noqa: E402
from trap131 import Trap131Play, trap131_spots as Z131  # noqa: E402   (E2AL-035 1-3-1 trap rules, unchanged)

from fullcourt import FCPlay  # noqa: E402
import math  # noqa: E402

_ORIG_PASS = FCPlay.pass_


def _pass36(self, a, b, t0, style='chest', fl=None, *args, **kw):
    """E2AL-036 pass timing (episode-local, the kit is unchanged): real pass speeds (>= 6.2 m/s; a lob out of a trap
    ~9 m/s as FCPlay.lob) and the trappers the ball leaves from are tagged overTrap (lane check skips them 0.45 s)"""
    trappers = [x for e in self.events if e['type'] == 'trap' and e['ball'] == a and e['t'] - 1.5 <= t0 <= e['until']
                for x in e['by']]
    if fl is None and a != b:
        pa, pb = self.pos(a, t0), self.pos(b, t0 + 0.7)
        d = math.hypot(pa[0] - pb[0], pa[1] - pb[1])
        if style == 'overhead':
            fl = r3(max(0.6, 0.2 + d / 9.0))
        elif style in ('chest', 'bounce'):
            from playkit import flight
            fl = r3(min(flight(style, d), max(0.3, d / 6.4)))
    c = _ORIG_PASS(self, a, b, t0, style, fl, *args, **kw)
    if trappers and style in ('overhead', 'bounce', 'chest') and 'overTrap' not in self.ball[-1]:
        self.ball[-1]['overTrap'] = sorted(set(trappers))
    return c


FCPlay.pass_ = _pass36
ALL = {}
ONLY = sys.argv[1:]
TRAP_PT = (5.75, 11.5)          # sideline near half court (right): 1.75 m from the sideline, 2.5 m from the centre line


def reg(p, end=None, **meta):
    p.finish(end=end)
    if hasattr(p, 'defend'):
        p.defend()
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, **meta}
    p.write()
    return p


def drib(p, pid, t0, t1, pts, kind='run', mark=None, vavg=2.5):
    """live dribble that starts when the player's previous move has ended; controlled speed with the ball"""
    s0 = max(t0, p.m[pid].t + 0.02)
    L = arclen(catmull([p.m[pid].pos] + [tuple(q) for q in pts]))[-1]
    dur = max(t1 - t0, L / vavg)
    return p.dribble(pid, r3(s0), r3(s0 + dur), pts, kind, mark=mark)


def face(p, pid, who, t0, t1):
    p.act(pid, {'type': 'face', 'face': who, 'from': r3(t0), 'to': r3(t1)})


def entry(pid, title, to=TRAP_PT, t0=0.2, dur=2.6, off=None):
    """O1 brings the ball across the centre line and up the right sideline (D1 pushes him there)"""
    p = setup_hc(pid, title, base='ENTRY', off=off)
    p.pb['live'] = True
    mid = ((p.m['O1'].pos[0] + to[0]) / 2 + 0.4, (p.m['O1'].pos[1] + to[1]) / 2 + 0.2)
    e = drib(p, 'O1', t0, t0 + dur, [mid, to], 'run', mark='entry')
    p.mark('cross', t0 + dur * 0.35)
    return p, e


# ============================================================================================================ chapter 1
def c1_half():
    """sideline near half court: D1 turns O1 to the sideline, D2 leaves O2 and traps from below; the centre line behind"""
    p, e = entry('e2al36-c1-half', 'E2AL-036 sideline trap near half court: sideline + centre line = extra defenders')
    p.creep('X2', e - 1.6, e - 0.5, 'O1', f1=0.45)
    p.trap('X1', 'X2', 'O1', e - 0.45, until=e + 3.2, site='SIDE_HALF', arrive=0.45)
    p.rotate(e - 0.4, interceptor=('X4', 'O2', 'O4', 0.45), goalie=('X5', 'O5', 'O3'), middle=('X3', 'O3', 'O1', 0.55))
    st = drib(p, 'O1', e, e + 0.6, [(5.85, 11.35)], 'adjust')        # last bounce, then he stops: trapped
    p.chin('O1', st + 0.05, st + 2.4)
    p.move('O2', e - 0.8, [(5.9, 7.2)], 'adjust')
    p.move('O4', e - 0.6, [(2.8, 4.8)], 'adjust')
    return reg(p, end=st + 2.6)


# ============================================================================================================ helpers
def live(p, pid, t):
    """the holder keeps his live dribble standing (or already moving) until t"""
    assert p.holder == pid
    if t > p.tb + 1e-6:
        p.ball.append({'type': 'hold', 'player': pid, 'from': r3(p.tb), 'to': r3(t), 'dribble': True})
        p.tb = r3(t)


def side_trap(pid, title, dur=2.6, creep=True, arrive=0.45, rot=True, react=0.25, rot_spec=None):
    """entry + the E2AL-036 sideline trap near half court (D1 top / centre-line side, D2 from below), zone-up behind it"""
    p, e = entry(pid, title, dur=dur)
    if creep:
        p.creep('X2', e - 1.6, e - 0.5, 'O1', f1=0.45)
    p.trap('X1', 'X2', 'O1', e - arrive, until=e + 6.0, site='SIDE_HALF', arrive=arrive)
    if rot:
        p.rotate(e - 0.4, react=react, **(rot_spec or dict(interceptor=('X4', 'O2', 'O4', 0.45), goalie=('X5', 'O5', 'O3'),
                                                           middle=('X3', 'O3', 'O1', 0.55))))
    return p, e


def support(p, t, mid=(1.7, 9.4), ahead=(6.35, 7.7), safety=(1.6, 12.4), weak=(-4.9, 7.3)):
    """the support triangle + weak side (chapter 5): O4 flashes middle, O2 comes up the sideline ahead of the ball,
    O3 runs to the safety spot behind the ball (frontcourt), O5 spaces to the weak-side wing"""
    a = p.move('O4', t, [(2.0, 7.2), mid], 'cut', tag='middle flash')
    b = p.move('O2', t + 0.15, [ahead], 'jog', tag='sideline, ahead of the ball')
    c = p.move('O3', t - 0.2, [(-1.6, 10.8), safety], 'run', tag='safety behind the ball')
    d = p.move('O5', t + 0.3, [weak], 'jog', tag='weak side spacing')
    return {'mid': a, 'ahead': b, 'safety': c, 'weak': d}


def stopped(p, e, hold=0.6):
    """last bounce, he stops: ball high (chin) under the trap"""
    st = drib(p, 'O1', e, e + hold, [(5.85, 11.35)], 'adjust')
    return st


# ============================================================================================================ chapter 1
def c1_wing():
    """wing trap: O2 catches above the free-throw line extended, D1 (from O1) and D2 trap; baseline side closed"""
    p = setup_hc('e2al36-c1-wing', 'E2AL-036 wing trap: the pass to the wing is the trigger', off={'O2': (5.3, 9.0), 'O1': (0.6, 9.8)})
    p.pb['live'] = True
    c = p.pass_('O1', 'O2', 0.5, style='chest')
    p.mode('X2', 'onball', 0.5, man='O2')
    p.trap('X2', 'X1', 'O2', c - 0.1, until=c + 3.2, site='WING', arrive=0.55)
    p.rotate(c, interceptor=('X4', 'O1', 'O4', 0.5), goalie=('X5', 'O5', 'O3'), middle=('X3', 'O3', 'O1', 0.6))
    p.chin('O2', c + 0.02, c + 2.6)
    p.move('O1', c + 0.3, [(1.4, 10.6)], 'adjust')
    return reg(p, end=c + 3.0)


def c1_corner():
    """deep corner: O2 drives baseline into the corner, D2 + D5 trap there (sideline + baseline)"""
    p = setup_hc('e2al36-c1-corner', 'E2AL-036 corner trap: sideline and baseline close two sides',
                 off={'O2': (6.0, 5.6), 'O1': (1.6, 9.4), 'O4': (-0.6, 6.05), 'O5': (-2.75, 2.4)}, ball='O2')
    p.pb['live'] = True
    e = drib(p, 'O2', 0.3, 1.9, [(6.55, 3.2), (6.6, 1.6)], 'run', mark='baseline')
    p.trap('X2', 'X5', 'O2', e - 1.1, until=e + 3.0, site='CORNER', arrive=1.3)
    p.rotate(e - 0.5, interceptor=('X1', 'O1', 'O4', 0.4), goalie=('X4', 'O5', 'O4', 0.5), middle=('X3', 'O3', 'O1', 0.6))
    p.chin('O2', e + 0.05, e + 2.4)
    return reg(p, end=e + 2.8)


def c1_pnr():
    """after a ball screen: the screener's defender and the ball defender both jump the ball (blitz)"""
    p = setup_hc('e2al36-c1-pnr', 'E2AL-036 trap after a ball screen: both defenders jump the ball',
                 off={'O1': (0.6, 10.2), 'O4': (2.6, 6.4)})
    p.pb['live'] = True
    p.move('O4', 0.0, [(1.35, 9.1)], 'run', tag='ball screen')
    s0 = max(1.0, p.m['O4'].t + 0.05)
    p.screen('O4', 'X1', s0, s0 + 0.6, contact=None)
    e = drib(p, 'O1', 1.1, 2.3, [(2.6, 9.95), (4.2, 10.0)], 'run', mark='use screen')
    p.trap('X4', 'X1', 'O1', 1.5, until=e + 2.6, site='PNR', arrive=1.1)
    p.move('O4', r3(s0 + 0.65), [(1.0, 6.4)], 'run', tag='roll')
    p.rotate(1.6, interceptor=('X2', 'O2', 'O4', 0.55), goalie=('X5', 'O5', 'O4', 0.5), middle=('X3', 'O3', 'O1', 0.5))
    live(p, 'O1', e + 0.9)
    return reg(p, end=e + 2.2)


# ============================================================================================================ chapter 2
def c2_read():
    """the tell: D2 leaves O2 and creeps toward the ball, stance turned to the sideline -> O1 passes to O2 before the
    trap closes (O2 is the man D2 left)"""
    p, e = entry('e2al36-c2-read', 'E2AL-036 read the creeping defender: pass before the trap closes', to=(5.3, 12.3), dur=2.5)
    p.creep('X2', 0.7, e + 0.3, 'O1', f1=0.6)
    p.mark('read', e - 0.6)
    c = p.pass_('O1', 'O2', e, style='overhead', arc=3.0)
    p.mark('early', e)
    p.move('O2', 0.6, [(5.9, 7.4)], 'adjust')
    p.mode('X2', 'man', e + 0.3, man='O2', deny=0, vmax=6.0)
    p.lag('X2', e + 0.3, e + 1.3, 0.45)
    face(p, 'O2', 'rim', c + 0.2, c + 1.0)
    d1 = drib(p, 'O2', c + 0.6, c + 1.7, [(4.4, 4.6)], 'run', mark='attack')
    return reg(p, end=d1 + 0.8)


# ============================================================================================================ chapter 3
def c3_retreat():
    """live dribble: as the trap comes, two controlled retreat bounces back and to the middle (y stays < 13.3), the
    trappers follow him to the middle and the sideline pass ahead opens, release"""
    p, e = entry('e2al36-c3-retreat', 'E2AL-036 retreat dribble: two steps back, change direction, the angle opens', to=(5.6, 11.2), dur=2.5)
    p.creep('X2', e - 1.5, e - 0.3, 'O1', f1=0.5)
    p.trap('X1', 'X2', 'O1', e - 0.3, until=e + 1.2, site='SIDE_HALF', arrive=0.6)
    p.rotate(e - 0.2, interceptor=('X4', 'O2', 'O4', 0.4), goalie=('X5', 'O5', 'O3'), middle=('X3', 'O3', 'O1', 0.0))
    r1 = drib(p, 'O1', e, e + 1.0, [(5.2, 12.5)], 'adjust', mark='retreat', vavg=1.6)     # back, away from the trap
    r2 = drib(p, 'O1', r1, r1 + 0.9, [(3.0, 12.6)], 'adjust', mark='change', vavg=1.8)   # change of direction to the middle
    sp = support(p, e - 0.6, mid=(1.4, 9.9), safety=(0.2, 12.6))
    rel = r3(max(r2, sp['ahead'] - 0.1))
    live(p, 'O1', rel)
    c = p.pass_('O1', 'O2', rel, style='chest', mark='release')     # the trap followed him to the middle: the
    p.ball[-1]['overTrap'] = ['X1', 'X2']      # released past the hands of the trappers he retreated from
    p.recover(rel, assign={'X1': 'O1', 'X2': 'O4', 'X4': 'O2'}, lags={'X1': 0.3, 'X2': 0.4, 'X4': 0.2})  # sideline opens
    face(p, 'O2', 'rim', c + 0.15, c + 1.0)
    return reg(p, end=c + 1.6)


# ============================================================================================================ chapter 4
def c4_pivot():
    """the trap closes after the stop: ball high (chin), pivot away (<= 0.45 m), eyes up, look-off, pass to the middle"""
    p, e = side_trap('e2al36-c4-pivot', 'E2AL-036 trapped after the stop: protect high, pivot, face the court, pass')
    st = stopped(p, e)
    p.chin('O1', st + 0.02, st + 2.4)
    p.move('O1', st + 0.6, [(5.55, 11.55)], 'adjust', tag='pivot: step back')       # 0.36 m
    p.mark('pivot', st + 0.6)
    face(p, 'O1', 'O2', st + 1.2, st + 1.8)                                          # eyes up, look-off (fake side)
    p.mark('fake', st + 1.3)
    sp = support(p, e - 0.8)
    rel = r3(max(st + 2.3, sp['mid'] + 0.2))
    c = p.pass_('O1', 'O4', rel, style='overhead', arc=2.9, mark='out')
    p.recover(rel, assign={'X1': 'O1', 'X2': 'O2', 'X4': 'O4', 'X3': 'O3', 'X5': 'O5'}, lags={'X1': 0.35, 'X2': 0.3})
    face(p, 'O4', 'rim', c + 0.15, c + 1.0)
    return reg(p, end=c + 1.4)


# ============================================================================================================ chapter 5
def c5_static():
    """teammates stand still: three defenders zone four attackers, no outlet"""
    p, e = side_trap('e2al36-c5-static', 'E2AL-036 static teammates: three defenders guard four', rot_spec=dict(
        interceptor=('X4', 'O2', 'O4', 0.4), goalie=('X5', 'O5', 'O4', 0.4), middle=('X3', 'O3', 'O1', 0.45)))
    st = stopped(p, e)
    p.chin('O1', st + 0.02, st + 3.0)
    p.flags['mistake'] = 'static'
    return reg(p, end=st + 3.2)


def c5_triangle():
    """coordinated support: middle flash, sideline ahead, safety behind (frontcourt), weak side spaced"""
    p, e = side_trap('e2al36-c5-triangle', 'E2AL-036 support triangle: middle, sideline ahead, safety behind, weak side')
    st = stopped(p, e)
    p.chin('O1', st + 0.02, st + 2.6)
    sp = support(p, e - 0.9)
    p.mark('triangle', max(sp.values()))
    return reg(p, end=max(sp.values()) + 1.6)


# ============================================================================================================ chapter 6
def c6_middle():
    """the gap between the trappers is open (D2 still arriving): pass through the middle to the flash"""
    p, e = side_trap('e2al36-c6-middle', 'E2AL-036 gap open between the trappers: pass to the middle', arrive=0.9,
                     rot_spec=dict(interceptor=('X4', 'O2', 'O4', 0.25), goalie=('X5', 'O5', 'O3'), middle=('X3', 'O3', 'O1', 0.55)))
    sp = support(p, e - 1.6, mid=(1.3, 9.8))
    rel = r3(max(e + 0.1, sp['mid'] - 0.15))
    live(p, 'O1', rel)
    c = p.pass_('O1', 'O4', rel, style='chest', mark='out')
    p.recover(rel, assign={'X1': 'O1', 'X2': 'O2', 'X4': 'O4'}, lags={'X1': 0.35, 'X2': 0.35, 'X4': 0.5})
    face(p, 'O4', 'rim', c + 0.15, c + 1.0)
    return reg(p, end=c + 1.4)


def c6_safety():
    """the middle is closed (D4 jumps the flash): pivot, pass back to the safety behind the ball"""
    p, e = side_trap('e2al36-c6-safety', 'E2AL-036 middle closed: use the nearby safety', rot_spec=dict(
        interceptor=('X4', 'O4', 'O2', 0.15), goalie=('X5', 'O5', 'O3'), middle=('X3', 'O3', 'O5', 0.35)))
    st = stopped(p, e)
    p.chin('O1', st + 0.02, st + 1.6)
    sp = support(p, e - 0.9, safety=(2.0, 12.3))
    p.move('O1', st + 0.5, [(5.6, 11.6)], 'adjust', tag='pivot to open the angle')
    rel = r3(max(st + 1.5, sp['safety'] + 0.15))
    c = p.pass_('O1', 'O3', rel, style='chest', mark='out')
    p.recover(rel, assign={'X1': 'O1', 'X2': 'O2', 'X3': 'O3'}, lags={'X1': 0.35, 'X2': 0.2})
    face(p, 'O3', 'rim', c + 0.15, c + 1.0)
    return reg(p, end=c + 1.4)


def c6_beyond():
    """late rotation: the pass goes beyond the trap, up the sideline to O2; then reverse to the weak side"""
    p, e = side_trap('e2al36-c6-beyond', 'E2AL-036 late rotation: pass beyond the trap, then reverse', react=0.9)
    st = stopped(p, e)
    p.chin('O1', st + 0.02, st + 1.2)
    sp = support(p, e - 0.9, mid=(1.4, 8.6))
    rel = r3(max(st + 1.1, sp['ahead'] + 0.1))
    c = p.pass_('O1', 'O2', rel, style='overhead', arc=3.0, mark='out')
    p.recover(rel, assign={'X1': 'O1', 'X2': 'O2', 'X4': 'O4'}, lags={'X1': 0.4, 'X2': 0.35})
    c2 = p.pass_('O2', 'O4', c + 1.0, style='chest', mark='rev1')
    p.move('O5', c + 0.4, [(-5.4, 6.6)], 'adjust')
    c3 = p.pass_('O4', 'O5', c2 + 1.0, style='chest', mark='rev2')
    p.mode('X5', 'man', c2 + 0.2, man='O5', deny=0)
    p.lag('X5', c2, c2 + 1.4, 0.5)
    face(p, 'O5', 'rim', c3 + 0.1, c3 + 1.0)
    return reg(p, end=c3 + 1.4)


def c6_cross():
    """mistake: the long cross-court pass floats; the interceptor (D3) reads it and steals"""
    p, e = side_trap('e2al36-c6-cross', 'E2AL-036 mistake: the long cross-court pass, the interceptor steals',
                     rot_spec=dict(interceptor=('X4', 'O2', 'O4', 0.45), goalie=('X5', 'O5', 'O4', 0.4), middle=('X3', 'O3', 'O1', 0.3)))
    st = stopped(p, e)
    p.chin('O1', st + 0.02, st + 1.0)
    p.move('O3', e, [(-5.6, 7.9)], 'adjust')
    rel = r3(st + 0.9)
    p.spot('X3', rel + 0.2, (-3.6, 8.3), vmax=6.0)
    c = p.steal('O1', 'X3', rel, style='overhead', fl=1.45, arc=3.4, over_trap=['X1', 'X2'])
    p.flags['mistake'] = 'cross-court'
    dd = drib(p, 'X3', c + 0.25, c + 1.2, [(-3.0, 9.9)], 'jog', vavg=2.0)
    return reg(p, end=dd + 0.6)


# ============================================================================================================ chapter 7
def escape_middle(pid, title, arrive=0.45, rot_react=0.25):
    p, e = side_trap(pid, title, arrive=arrive, react=rot_react)
    st = stopped(p, e)
    p.chin('O1', st + 0.02, st + 1.0)
    sp = support(p, e - 1.0)
    rel = r3(max(st + 0.9, sp['mid'] - 0.1))
    c = p.pass_('O1', 'O4', rel, style='overhead', arc=2.9, mark='out')
    return p, rel, c


def c7_attack():
    """4 on 3: catch in the middle, turn, drive; help comes -> kick; the closeout comes -> one more pass, open shot"""
    p, rel, c = escape_middle('e2al36-c7-attack', 'E2AL-036 four on three: catch, turn, drive and kick, one more pass')
    p.recover(rel, assign={'X1': 'O1', 'X2': 'O2'}, lags={'X1': 0.9, 'X2': 0.9})
    p.move('O3', rel + 0.1, [(-1.5, 9.7)], 'run', tag='fills the top')
    p.claim_left(c + 0.2, 'O1')
    face(p, 'O4', 'rim', c + 0.1, c + 0.6)
    d = drib(p, 'O4', c + 0.6, c + 1.6, [(1.0, 5.9)], 'run', mark='drive', vavg=3.0)
    p.mode('X5', 'spot', d - 0.9, at=(0.6, 4.6), vmax=5.0)
    p.act('X5', {'type': 'help', 'from': r3(d - 0.4), 'to': r3(d + 0.6)})
    k = p.pass_('O4', 'O5', d, style='chest', mark='kick')
    p.mode('X3', 'onball', d + 0.15, man='O5', front=1.2)
    k2 = p.pass_('O5', 'O3', k + 1.0, style='chest', mark='extra')
    p.mode('X3', 'man', k + 1.1, man='O3', deny=0)
    p.lag('X3', k + 1.0, k + 2.4, 0.75)
    face(p, 'O3', 'rim', k2 - 0.1, k2 + 0.9)
    p.shot('O3', k2 + 0.5, make=True)
    return reg(p, end=k2 + 2.2)


def c7_reset():
    """the defence recovers in time: no advantage -> no forced shot, swing it and reset"""
    p, rel, c = escape_middle('e2al36-c7-reset', 'E2AL-036 the defence recovers: reset and run the offence')
    p.recover(rel, assign={'X1': 'O3', 'X2': 'O2', 'X3': 'O5', 'X4': 'O4', 'X5': 'O1'}, lags={'X1': 0.1})
    p.mode('X5', 'man', rel + 0.2, man='O5', deny=0)
    p.mode('X3', 'man', rel + 0.2, man='O3', deny=0)
    p.mode('X1', 'man', rel + 0.4, man='O1', deny=0)
    face(p, 'O4', 'rim', c + 0.1, c + 0.8)
    p.move('O1', rel + 0.3, [(4.9, 8.4)], 'jog', tag='back to the wing')
    p.move('O3', rel + 0.3, [(-0.2, 10.2)], 'jog', tag='to the top')
    k = p.pass_('O4', 'O3', c + 1.2, style='chest', mark='swing')
    p.move('O4', k + 0.2, [(2.4, 5.2)], 'jog', tag='back to the elbow')
    p.mark('reset', k + 0.4)
    return reg(p, end=k + 2.0)


# ============================================================================================================ chapter 8 (1-3-1)
O131 = {'O1': (2.3, 8.55), 'O2': (-5.6, 3.6), 'O3': (-2.4, 8.7), 'O4': (-0.9, 6.05), 'O5': (4.3, 1.0)}   # O4 above the FT line (C-036-1)
WING_BALL = (5.1, 7.2)


def t131(pid, title):
    """E2AL-035 rules: ball at the right slot, dribble to the wing, WING TRAP = X1 chaser (top side) + X4 right wing
    (baseline side); X3 middle, X5 in the lane ball side (corner / short corner), X2 = weak lane line (rim + skip).
    Offence: O4 middle (flashes behind the chaser into the free-throw line), O5 short corner and O3 opposite slot =
    the two diagonals, O2 weak-side corner."""
    p = Trap131Play(pid, title, concept='e2a-learn-hctrap-131')
    p.start(dict(O131), Z131('R_SLOT'), ball='O1')
    p.pb = {'inbound': False, 'live': True, 'halfcourt': True}
    e = drib(p, 'O1', 0.3, 1.6, [WING_BALL], 'jog', mark='to the wing')
    p.zone(0.5, 'R_WING', only={'X2', 'X3', 'X5'})
    tr = dict(Z131('R_WING_TRAP'))
    tr['X1'] = (4.4, 7.75)
    tr['X4'] = (5.2, 6.35)
    p.zone(e - 1.0, tr, kinds={'X1': 'run', 'X4': 'closeout'})
    p.trap(r3(e + 0.1), 'O1', 'X1', 'X4', until=e + 2.0, settle=0.5)
    p.act('X1', {'type': 'trap', 'face': 'O1', 'from': r3(e), 'to': r3(e + 1.9)})
    p.act('X4', {'type': 'trap', 'face': 'O1', 'from': r3(e), 'to': r3(e + 1.9)})
    p.mark('trap', e)
    p.chin('O1', e + 0.05, e + 1.0) if hasattr(p, 'chin') else p.act('O1', {'type': 'chin', 'from': r3(e + 0.05), 'to': r3(e + 1.0)})
    p.move('O4', e - 0.4, [(0.7, 6.5)], 'cut', tag='middle, behind the chaser')
    p.move('O1', e + 0.45, [(5.15, 7.12)], 'adjust', tag='pivot to open the angle')
    rel = r3(e + 1.05)
    c = p.pass_('O1', 'O4', rel, style='chest', mark='middle')
    for ev in p.events:
        if ev['type'] == 'trap':
            ev['until'] = min(ev['until'], rel)
    for x in ('X1', 'X4'):
        for a in p.extra_act[x]:
            if a['type'] == 'trap':
                a['to'] = min(a['to'], r3(rel + 0.1))
    face(p, 'O4', 'rim', c + 0.05, c + 0.7)
    p.move('X3', rel + 0.15, [(0.95, 5.25)], 'closeout', tag='steps up to the middle')
    return p, rel, c


def c8_short():
    """the baseline defender steps up to the middle: bounce pass to the short corner, layup"""
    p, rel, c = t131('e2al36-c8-short', 'E2AL-036 1-3-1 wing trap: pass to the middle, the baseline defender steps up, short corner')
    p.move('X5', c - 0.1, [(1.9, 3.6)], 'run', tag='steps up: must choose')
    p.move('X1', rel + 0.2, [(2.6, 8.4)], 'run', tag='abandon, back to the zone')
    p.move('X4', rel + 0.25, [(4.4, 5.8)], 'run', tag='abandon')
    p.move('X2', rel + 0.2, [(-0.9, 2.9)], 'shuffle')
    k = p.pass_('O4', 'O5', c + 0.85, style='bounce', mark='short')
    p.layup('O5', k, finish=(0.8, 1.35))
    return reg(p, end=p.tb + 1.0)


def c8_reverse():
    """the baseline defender stays home: reverse to the opposite slot; X2 closes out short, the zone rebuilds: swing"""
    p, rel, c = t131('e2al36-c8-reverse', 'E2AL-036 1-3-1 wing trap: middle, the baseline defender stays, reverse, swing again')
    p.move('X5', c - 0.1, [(3.7, 2.2)], 'shuffle', tag='stays with the short corner')
    k = p.pass_('O4', 'O3', c + 0.9, style='chest', mark='reverse')
    lw = Z131('L_SLOT')
    p.zone(r3(c + 0.9), lw, onball='X2', react={'X1': 0.05, 'X4': 0.1})
    p.mark('recover', k)
    k2 = p.pass_('O3', 'O2', k + 1.2, style='overhead', arc=2.9, mark='swing')
    p.zone(r3(k + 1.2), 'L_CORNER', onball='X5')
    face(p, 'O2', 'rim', k2 + 0.05, k2 + 0.8)
    return reg(p, end=k2 + 1.6)


# ============================================================================================================ chapter 9 (mistakes)
def m1_corner():
    """mistake #1: dribbling into the corner: sideline + baseline + two defenders"""
    p = setup_hc('e2al36-m1-corner', 'E2AL-036 mistake #1: dribbling into the corner', off={'O2': (5.6, 7.6)}, ball='O2',
                 deff={'X4': (3.2, 5.08), 'X3': (-1.9, 6.78), 'X5': (0.3, 3.9)})
    p.pb['live'] = True
    p.mark('m', 0.2)
    e = drib(p, 'O2', 0.3, 2.0, [(6.4, 4.0), (6.55, 1.5)], 'run', mark='baseline')
    p.trap('X2', 'X5', 'O2', e - 1.1, until=e + 2.6, site='CORNER', arrive=1.45)
    p.rotate(e - 0.4, interceptor=('X1', 'O1', 'O4', 0.5), goalie=('X4', 'O5', 'O4', 0.6), middle=('X3', 'O3', 'O1', 0.6))
    p.chin('O2', e + 0.05, e + 2.4)
    p.flags['mistake'] = 'corner'
    return reg(p, end=e + 2.6)


def m2_early():
    """mistake #2: he ends the dribble early, before any passing angle: the trap closes, no outlet"""
    p, e = entry('e2al36-m2-early', 'E2AL-036 mistake #2: ending the dribble too early', to=(5.2, 12.2), dur=2.2)
    p.creep('X2', 0.8, e, 'O1', f1=0.5)
    p.trap('X1', 'X2', 'O1', e, until=e + 3.0, site='SIDE_HALF', arrive=0.8)
    p.rotate(e, interceptor=('X4', 'O2', 'O4', 0.4), goalie=('X5', 'O5', 'O3'), middle=('X3', 'O3', 'O1', 0.5))
    p.chin('O1', e + 0.05, e + 2.8)
    p.flags['mistake'] = 'early-pickup'
    return reg(p, end=e + 3.0)


def m3_jump():
    """mistake #3: in the air without a target: a forced, floating pass out of the trap -> deflected / stolen"""
    p, e = side_trap('e2al36-m3-jump', 'E2AL-036 mistake #3: leaving the floor without a pass: the forced pass is stolen',
                     rot_spec=dict(interceptor=('X4', 'O2', 'O4', 0.5), goalie=('X5', 'O5', 'O3'), middle=('X3', 'O3', 'O1', 0.55)))
    st = stopped(p, e)
    p.chin('O1', st + 0.02, st + 0.9)
    rel = r3(st + 0.9)
    p.spot('X4', rel - 0.5, (4.4, 8.3), vmax=6.0)
    c = p.steal('O1', 'X4', rel, style='overhead', fl=0.55, arc=2.9, over_trap=['X1', 'X2'])
    face(p, 'X4', 'O1', rel - 0.2, c + 0.8)
    p.flags['mistake'] = 'jump-pass'
    return reg(p, end=c + 1.4)


def m5_outlet():
    """mistake #5: two players come to the same outlet: one defender guards both"""
    p, e = side_trap('e2al36-m5-outlet', 'E2AL-036 mistake #5: two players in the same outlet',
                     rot_spec=dict(interceptor=('X4', 'O4', 'O2', 0.5), goalie=('X5', 'O5', 'O3'), middle=('X3', 'O3', 'O1', 0.45)))
    st = stopped(p, e)
    p.chin('O1', st + 0.02, st + 2.6)
    p.move('O4', e - 0.9, [(2.25, 7.2), (3.1, 9.3)], 'cut', tag='flash')
    p.move('O2', e - 0.7, [(4.2, 9.0)], 'jog', tag='same spot')
    p.flags['mistake'] = 'same-outlet'
    return reg(p, end=st + 2.8)


def m7_center():
    """mistake #7: the retreat dribble goes back over the centre line: backcourt violation (Art. 30)"""
    p, e = entry('e2al36-m7-center', 'E2AL-036 mistake #7: a retreat dribble back across the centre line = backcourt violation',
                 to=(5.6, 12.0), dur=2.5)
    p.creep('X2', e - 1.4, e - 0.2, 'O1', f1=0.5)
    p.trap('X1', 'X2', 'O1', e - 0.3, until=e + 0.8, site='SIDE_HALF', arrive=0.5)
    r1 = drib(p, 'O1', e, e + 1.2, [(5.0, 14.6)], 'adjust', mark='back', vavg=2.2)
    p.mark('violation', r1 - 0.5)
    p.chin('O1', r1 + 0.05, r1 + 1.0)
    p.pb['backcourtDemo'] = True
    p.flags['mistake'] = 'backcourt'
    return reg(p, end=r1 + 1.2)


def m8_rush():
    """mistake #8: after escaping, a rushed contested shot (miss) instead of the advantage"""
    p, rel, c = escape_middle('e2al36-m8-rush', 'E2AL-036 mistake #8: rushing the shot after the escape')
    p.recover(rel, assign={'X1': 'O1', 'X2': 'O2'}, lags={'X1': 0.6, 'X2': 0.55})
    p.mode('X4', 'onball', c - 0.2, man='O4', front=0.9)
    face(p, 'O4', 'rim', c + 0.05, c + 0.5)
    t = p.miss('O4', c + 0.45, hit=0.2)
    for ev in p.ball:
        if ev['type'] in ('shot', 'miss') and ev.get('player') == 'O4':
            ev['contested'] = True        # the mistake: a contested rushed shot (QC exempts it from 'open')
    p.act('X4', {'type': 'contest', 'face': 'O4', 'from': r3(c + 0.35), 'to': r3(c + 1.2)})
    p.flags['mistake'] = 'rushed-shot'
    return reg(p, end=t + 1.0)


# ============================================================================================================ chapter 10 (game)
def g1_avoid():
    """possession 1: the guard reads the creep and hits O2 early; O2 attacks the closeout, kick to the weak side"""
    p, e = entry('e2al36-g1-avoid', 'E2AL-036 game 1: read the second defender, pass before the trap closes', to=(5.2, 12.0), dur=2.3)
    p.creep('X2', 0.6, e + 0.3, 'O1', f1=0.6)
    c = p.pass_('O1', 'O2', e, style='overhead', arc=3.0, mark='early')
    p.move('O2', 0.5, [(5.9, 7.6)], 'adjust')
    p.mode('X2', 'onball', e + 0.3, man='O2', front=1.0)
    p.lag('X2', e + 0.3, e + 1.4, 0.45)
    p.move('O1', e + 0.3, [(1.4, 10.2)], 'jog')
    d = drib(p, 'O2', c + 0.5, c + 1.5, [(4.6, 4.6)], 'run', mark='drive', vavg=3.0)
    p.mode('X4', 'spot', d - 0.8, at=(3.3, 3.5), vmax=5.0)
    p.act('X4', {'type': 'help', 'from': r3(d - 0.3), 'to': r3(d + 0.6)})
    k = p.pass_('O2', 'O4', d, style='bounce', mark='dump')
    p.layup('O4', k)
    return reg(p, end=p.tb + 1.0)


def g2_sideline():
    """possession 2: the sideline trap closes: pivot, middle flash, reverse to the weak side, open shot"""
    p, e = side_trap('e2al36-g2-sideline', 'E2AL-036 game 2: completed sideline trap: pivot, middle, reverse')
    st = stopped(p, e)
    p.chin('O1', st + 0.02, st + 1.5)
    p.move('O1', st + 0.5, [(5.55, 11.6)], 'adjust', tag='pivot')
    sp = support(p, e - 0.9)
    rel = r3(max(st + 1.4, sp['mid'] - 0.1))
    c = p.pass_('O1', 'O4', rel, style='overhead', arc=2.9, mark='out')
    p.recover(rel, assign={'X1': 'O1', 'X2': 'O2'}, lags={'X1': 0.9, 'X2': 0.9})
    p.move('O3', rel + 0.1, [(-2.9, 8.9)], 'run')
    p.claim_left(c + 0.2, 'O1')
    face(p, 'O4', 'O5', c + 0.1, c + 0.6)
    k = p.pass_('O4', 'O5', c + 0.75, style='chest', mark='reverse')
    face(p, 'O5', 'rim', k - 0.1, k + 0.9)
    p.mode('X5', 'onball', c + 0.9, man='O5', front=2.1)
    p.lag('X5', c + 0.75, c + 2.0, 0.6)
    p.shot('O5', k + 0.75, make=True)
    return reg(p, end=p.tb + 1.6)


def g3_corner():
    """possession 3: corner trap, pass out to the short corner flash... 4 on 3, drive and kick, one more pass, open three"""
    p = setup_hc('e2al36-g3-corner', 'E2AL-036 game 3: corner trap, pass out, four on three, one more pass',
                 off={'O2': (5.6, 7.4), 'O4': (1.8, 5.0)}, ball='O2')
    p.pb['live'] = True
    e = drib(p, 'O2', 0.3, 1.8, [(6.4, 3.9), (6.5, 2.2)], 'run', mark='baseline')
    p.trap('X2', 'X5', 'O2', e - 1.1, until=e + 3.0, site='CORNER', arrive=1.3)
    p.rotate(e - 0.4, interceptor=('X1', 'O1', 'O4', 0.35), goalie=('X4', 'O5', 'O4', 0.6), middle=('X3', 'O3', 'O1', 0.6))
    p.chin('O2', e + 0.05, e + 1.2)
    p.move('O4', e - 0.6, [(3.4, 6.2)], 'cut', tag='flash to the elbow (middle)')
    p.move('O1', e - 0.3, [(5.4, 8.4)], 'jog', tag='outlet up the sideline')
    p.move('O3', e - 0.2, [(-2.6, 8.6)], 'jog')
    p.move('O5', e, [(-5.9, 5.4)], 'jog')
    rel = r3(e + 1.1)
    c = p.pass_('O2', 'O4', rel, style='overhead', arc=2.9, mark='out')
    p.recover(rel, assign={'X2': 'O2', 'X5': 'O5'}, lags={'X2': 0.6, 'X5': 0.6})
    p.claim_left(c + 0.2, 'O2')
    face(p, 'O4', 'rim', c + 0.05, c + 0.5)
    p.spot('X4', c - 0.1, (2.5, 3.9), vmax=5.0)            # the goalie stays home (protects the rim)
    d = drib(p, 'O4', c + 0.5, c + 1.3, [(1.3, 6.0)], 'run', mark='drive', vavg=3.0)
    for h in p.ball:
        if h['type'] == 'hold' and h.get('dribble') and h['player'] == 'O4':
            h['handSet'] = True                    # right hand away from the trailing X1, crossover to the left
            h['cross'] = [r3((h['from'] + h['to']) / 2)]   # when the help (X3) comes from the rim side
    p.mode('X3', 'spot', d - 1.2, at=(0.6, 5.2), vmax=5.0)
    p.act('X3', {'type': 'help', 'from': r3(d - 0.3), 'to': r3(d + 0.6)})
    p.move('O3', c + 0.2, [(-3.3, 8.8)], 'jog', tag='spaces to the slot')
    k = p.pass_('O4', 'O3', d, style='chest', mark='kick')
    p.mode('X1', 'onball', d + 0.1, man='O3', front=1.2)
    k2 = p.pass_('O3', 'O5', k + 1.0, style='chest', mark='extra')
    p.mode('X1', 'man', k + 1.1, man='O3', deny=0)
    p.spot('X5', k - 0.2, (-3.4, 4.3), vmax=4.5)          # the recovering trapper is a step late
    p.mode('X5', 'onball', k2 + 0.1, man='O5', front=2.1)
    face(p, 'O5', 'rim', k2 - 0.1, k2 + 0.9)
    p.shot('O5', k2 + 0.75, make=True, three=True)
    return reg(p, end=p.tb + 1.8)


PLAYS = [c1_half, c1_wing, c1_corner, c1_pnr, c2_read, c3_retreat, c4_pivot, c5_static, c5_triangle, c6_middle, c6_safety,
         c6_beyond, c6_cross, c7_attack, c7_reset, c8_short, c8_reverse, m1_corner, m2_early, m3_jump, m5_outlet, m7_center, m8_rush, g1_avoid,
         g2_sideline, g3_corner]

if __name__ == '__main__':
    for f in PLAYS:
        if ONLY and f.__name__ not in ONLY:
            continue
        f()
    idx_f = os.path.join(HERE, 'plays-index.json')
    idx = json.load(open(idx_f)) if (ONLY and os.path.exists(idx_f)) else {}
    idx.update(ALL)
    json.dump(idx, open(idx_f, 'w'), indent=1)
    print(len(ALL), 'plays written')
