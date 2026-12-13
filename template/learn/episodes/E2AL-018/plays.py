#!/usr/bin/env python3
"""E2A LEARN 018 - THE RUN AND JUMP PRESS: every play of the lesson (game speed; the edit remaps time).

Built with learn/lib/runjump.py (man-to-man full court, simulated defenders) on fullcourt.py + playkit.py. Offence O1-O5
(O4 inbounds after the made basket and steps in, O1 first receiver right, O2 ahead up the right sideline, O3 weak side,
O5 deep middle); defence X1-X5 = D1-D5, Xn guards On. Teaching mistakes are flagged (learnMeta.flags.mistake).

  python3 learn/episodes/E2AL-018/plays.py        -> template/tactical/plays/e2al18-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3  # noqa: E402
from runjump import setup_rj, pickup  # noqa: E402

ALL = {}
STOP = (6.1, 18.8)        # where the dribbler is stopped by the jump (right sideline, 4.8 m before the centre line)
JUMP = (5.5, 17.85)       # the jumper's set spot: 1.1 m in front of the dribbler's path
TRAP1 = (4.95, 19.35)     # D1 closes from behind / the middle side
PATH = [(5.2, 22.9), (5.95, 20.7), STOP]


def reg(p, **meta):
    p.finish(**({'end': meta.pop('end')} if 'end' in meta else {}))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'flags': p.flags, **meta}
    p.write()
    return p


def when(p, pid, pt, d, t0, t1):
    """first time in [t0, t1] that pid is within d of pt"""
    t = t0
    while t <= t1:
        q = p.pos(pid, t)
        if math.hypot(q[0] - pt[0], q[1] - pt[1]) <= d:
            return r3(t)
        t += 0.02
    return r3(t1)


def push(p, c, dur=2.45, path=PATH):
    """O1 attacks the right sideline with a FAST dribble (signal 1), D1 on the middle-side hip pushes him (PUSH).
    Returns (dribble start, dribble end = the dribbler is stopped)."""
    t0 = r3(c + 0.45)
    p.task('X1', t0, p.rule('ball', 'O1', side=0.95, front=0.25), 'stance')
    d = p.dribble('O1', t0, t0 + dur, path, 'run', mark='push')
    return t0, d


def jump_at(p, t0, d, dist=4.3, spot=JUMP):
    """D2 leaves O2 when the dribbler is ~dist m from the jump spot (and moving fast): arrives set in front of his path"""
    tg = when(p, 'O1', spot, dist, t0, d)
    p.jump('X2', tg, spot)
    return tg


def core(pid, title, **kw):
    p = setup_rj(pid, title)
    c = pickup(p)
    p.move('O3', c + 0.6, [(-3.3, 21.0)], 'jog', tag='weak side')
    t0, d = push(p, c, **kw)
    tg = jump_at(p, t0, d)
    return p, c, t0, d, tg


def trap(p, d, tg):
    """D1 stays: TRAP (D1 behind / middle side), rotation behind it: D5 shades to the line, D4 middle lane, D3 weak side"""
    p.task('X1', tg + 0.35, TRAP1, 'set', tag='trap: closes from behind, middle side')
    p.trap(r3(d + 0.05), 'O1', 'X1', 'X2', until=r3(d + 2.6), settle=0.45)
    p.event('trapset', r3(d + 0.45), by=['X1', 'X2'])
    p.task('X5', tg + 0.25, (3.4, 11.7), 'run', tag='shades to the pass up the line, still the deepest')
    p.task('X4', tg + 0.2, (1.6, 18.4), 'run', tag='middle lane')
    p.task('X3', tg + 0.3, (-0.5, 10.8), 'run', tag='sinks weak side, between the ball and the basket')
    p.move('O4', d - 0.4, [(3.0, 23.4)], 'jog', tag='pass back (conceded)')
    p.act('O1', {'type': 'face', 'face': 'rim', 'from': r3(d), 'to': r3(d + 1.6)})


# =========================================================================== CORE A: the jump switch
p, c, t0, d, tg = core('e2al18-switch', 'Jump switch: D2 jumps, D1 runs to O2')
p.event('switch', r3(tg + 0.35), x1='X1', to='O2')
p.task('X1', tg + 0.35, (4.0, 17.0), 'sprint', tag='runs to O2 (inside the jumper)')
p.guard('X1', 'O2', tg + 1.15, 'deny', 'run', off=1.2)
p.guard('X2', 'O1', d + 0.4, 'ball', 'stance', side=0.6, front=0.7)
d2 = p.dribble('O1', d + 0.35, d + 1.6, [(5.5, 20.4)], 'jog', mark='retreat')
cb = p.pass_('O1', 'O4', d2 + 0.25, style='chest', fl=0.46, mark='back')
p.move('O4', d - 0.4, [(2.8, 23.6)], 'jog', tag='pass back')
p.mark('stop', d)
reg(p, end=r3(cb + 1.6))

# =========================================================================== CORE B: the double-team trap
p, c, t0, d, tg = core('e2al18-trap', 'Double-team trap and the rotation behind it')
trap(p, d, tg)
p.mark('stop', d)
cb = p.lob('O1', 'O4', d + 2.0, arc=3.6, over_trap=['X1', 'X2'], mark='back')
reg(p, end=r3(cb + 1.4))

# =========================================================================== SIGNAL 2: change of direction
# O1 starts to the middle, D1 beats him to the spot (middle-side hip), O1 crosses over back to the sideline and speeds
# up with his back to the jumper: D2 jumps, jump switch
p = setup_rj('e2al18-turn', 'Signal: a change of direction')
c = pickup(p)
p.move('O3', c + 0.6, [(-3.3, 21.0)], 'jog')
t0 = r3(c + 0.45)
p.task('X1', t0, p.rule('ball', 'O1', side=0.95, front=0.25), 'stance')
d1 = p.dribble('O1', t0, t0 + 0.95, [(3.1, 23.4)], 'jog', mark='push')     # slows into the change of direction
d = p.dribble('O1', d1, d1 + 2.0, [(3.55, 22.55), (5.4, 21.4), (6.0, 20.2), STOP], 'run')   # crossover, speeds up
p.mark('cross', d1)
tg = jump_at(p, d1 + 0.2, d, dist=5.4)
p.event('switch', r3(tg + 0.35), x1='X1', to='O2')
p.task('X1', tg + 0.35, (4.0, 17.0), 'sprint')
p.guard('X1', 'O2', tg + 1.15, 'deny', 'run', off=1.2)
p.guard('X2', 'O1', d + 0.4, 'ball', 'stance', side=0.6, front=0.7)
p.move('O4', d - 0.4, [(2.8, 23.6)], 'jog')
d2 = p.dribble('O1', d + 0.35, d + 1.6, [(5.5, 20.4)], 'jog', mark='retreat')
p.mark('stop', d)
reg(p, end=r3(d2 + 1.2))

# =========================================================================== ROTATION (no trap): D3 picks up O2, D1 runs to O3
p, c, t0, d, tg = core('e2al18-rotate', 'Rotation: D3 picks up O2, D1 runs to O3')
p.move('O2', tg + 0.15, [(2.3, 15.9)], 'cut', tag='flashes to the middle')
p.event('rotate', r3(tg + 0.3), chain=['X3->O2', 'X1->O3'])
p.guard('X3', 'O2', tg + 0.3, 'deny', 'run', off=1.1)
p.guard('X1', 'O3', tg + 0.45, 'help', 'sprint', f=0.3)
p.guard('X2', 'O1', d + 0.4, 'ball', 'stance', side=0.6, front=0.7)
p.task('X4', tg + 0.4, p.rule('help', 'O4', f=0.45), 'stance')
p.move('O4', d - 0.4, [(2.8, 23.6)], 'jog')
d2 = p.dribble('O1', d + 0.35, d + 1.6, [(5.5, 20.4)], 'jog', mark='retreat')
cb = p.pass_('O1', 'O4', d2 + 0.25, style='chest', mark='back')
p.mark('stop', d)
reg(p, end=r3(cb + 1.4))

# =========================================================================== CH8: anticipation -> turnover
p, c, t0, d, tg = core('e2al18-steal', 'Trap, lob up the line, D5 steps in front: turnover')
trap(p, d, tg)
p.mark('stop', d)
t = r3(d + 1.25)
p.task('X5', t - 1.0, (4.55, 15.25), 'sprint', tag='reads the eyes: up the inside of O2')
p.task('X5', t - 0.15, (5.6, 16.05), 'sprint', tag='steps in front of O2 (between the passer and him)')
ce = p.steal('O1', 'X5', t, style='overhead', arc=3.0, fl=0.44, over_trap=['X1', 'X2'], mark='steal')
p.ball.append({'type': 'hold', 'player': 'X5', 'from': r3(ce), 'to': r3(ce + 1.6), 'dribble': True})
p.tb, p.holder = r3(ce + 1.6), 'X5'
p.task('X5', ce + 0.35, (3.8, 16.6), 'run', tag='turnover, attack')
p.move('O2', ce + 0.3, [(6.4, 15.3)], 'jog')
reg(p, end=r3(ce + 1.8))

# =========================================================================== CH9: the long pass (the deepest never jumps)
p, c, t0, d, tg = core('e2al18-long', 'Long pass: the deepest defender stops it and delays')
trap(p, d, tg)
p.mark('stop', d)
p.move('O5', d + 0.1, [(-2.0, 11.3), (-1.3, 9.7), (1.4, 7.8)], 'cut', tag='deep, behind everybody (outside the sinking D3)')
t = r3(d + 1.25)
p.task('X5', d + 0.15, (2.2, 6.6), 'run', tag='stays deepest (drops with the deep cut)')
cl = p.lob('O1', 'O5', t, arc=4.4, over_trap=['X1', 'X2'], mark='long', speed=11.0)
p.guard('X5', 'O5', cl - 0.1, 'ball', 'stance', side=0.4, front=1.1)
p.task('X3', cl - 0.3, (-0.4, 4.0), 'sprint', tag='help arrives')
p.guard('X1', 'O2', cl + 0.1, 'deny', 'sprint', off=1.4)
d5 = p.dribble('O5', cl + 0.35, cl + 1.6, [(1.2, 6.9)], 'jog', mark='delay')
reg(p, end=r3(d5 + 1.4))

# =========================================================================== CH10: the offense wins -> RECOVER
p = setup_rj('e2al18-recover', 'A quick pass out of the jump: recover into the half court')
c = pickup(p)
p.move('O3', c + 0.6, [(-3.3, 21.0)], 'jog')
t0, d = push(p, c, dur=1.75, path=[(5.2, 22.9), (5.95, 20.95)])
tg = jump_at(p, t0, d + 1.0, spot=(5.45, 19.65))
t = r3(max(tg + 0.3, d + 0.12))
cq = p.lob('O1', 'O2', t, arc=3.4, over_trap=['X2'], mark='beat', speed=10.0)
p.event('beat', t, by='O1')
for e in p.rj:
    if e['type'] == 'jump':
        e['beaten'] = True   # the quick pass leaves before the jumper is set (the offense wins)
p.mark('quick', t)
dr = p.dribble('O2', cq + 0.35, cq + 3.2, [(4.9, 10.8), (3.2, 7.6)], 'run', mark='attack')
p.event('recover', r3(cq), by=['X1', 'X2', 'X3', 'X4', 'X5'])
p.mark('recover', cq)
# basket first: D5 stops the ball; D3 sprints back below it to the basket; everyone else sprints back and finds a man
p.task('X5', cq - 0.2, (2.4, 6.4), 'run', tag='stops the ball')
p.guard('X5', 'O2', cq + 1.6, 'ball', 'stance', side=0.2, front=0.9)
p.task('X3', cq + 0.1, (-0.3, 3.6), 'sprint', tag='basket first')
p.move('O5', cq + 1.4, [(-2.2, 4.4)], 'run', tag='post')
p.guard('X3', 'O5', cq + 2.6, 'deny', 'run', off=0.9)
p.move('O1', cq + 0.4, [(6.6, 18.0), (6.1, 12.0), (5.6, 8.4)], 'run', tag='fills the lane')
p.task('X1', cq + 0.1, (3.2, 9.6), 'sprint', tag='sprint back below the ball')
p.guard('X1', 'O1', cq + 2.2, 'deny', 'run', off=1.2)
p.move('O3', cq + 0.4, [(-3.8, 14.0), (-4.9, 7.4)], 'run')
p.task('X4', cq + 0.15, (-1.8, 8.6), 'sprint', tag='sprint back')
p.guard('X4', 'O3', cq + 2.4, 'deny', 'run', off=1.2)
p.move('O4', cq + 0.6, [(0.8, 16.0), (0.3, 9.6)], 'run', tag='trailer')
p.guard('X2', 'O4', cq + 1.0, 'help', 'sprint', f=0.25)
p.event('settle', r3(dr + 0.6))
p.mark('settle', dr + 0.6)
reg(p, end=r3(dr + 2.4))

# =========================================================================== CH11 MISTAKES
# 1 jumping too early: D2 leaves with the dribbler 9 m away, O1 sees it and lobs to O2
p = setup_rj('e2al18-early-bad', 'Mistake: jumping too early')
p.flags['mistake'] = 'jump-early'
c = pickup(p)
p.move('O3', c + 0.6, [(-3.3, 21.0)], 'jog')
t0, d = push(p, c, dur=2.6, path=[(5.0, 23.1), (5.6, 21.9)])
p.jump('X2', r3(t0 + 0.35), (5.3, 19.9))
t = r3(t0 + 1.25)
p.move('O2', t0 + 0.6, [(5.9, 14.2)], 'jog')
cq = p.lob('O1', 'O2', d + 0.25, arc=3.4, over_trap=['X2'], mark='beat', speed=10.0)
p.guard('X2', 'O1', cq, 'ball', 'stance')
p.task('X1', cq - 0.2, (4.4, 17.0), 'sprint', tag='too late')
p.task('X5', cq - 0.4, (4.2, 10.6), 'run')
dq = p.dribble('O2', cq + 0.35, cq + 2.05, [(5.0, 10.6)], 'run', mark='attack')
reg(p, end=r3(dq + 1.2))

# 2 poor communication: D2 jumps, D1 does not know: he neither traps nor runs, O2 is open up the line
p, c, t0, d, tg = core('e2al18-talk-bad', 'Mistake: poor communication')
p.flags['mistake'] = 'no-call'
p.task('X1', tg + 0.35, (4.6, 20.6), 'stance', tag='does not know (no call)')
p.move('O2', tg + 0.3, [(5.9, 14.0)], 'jog')
cq = p.lob('O1', 'O2', d + 0.55, arc=3.4, over_trap=['X2'], mark='beat', speed=10.0)
p.task('X1', cq - 0.1, (4.6, 16.6), 'run', tag='too late')
p.task('X5', cq - 0.3, (4.0, 10.4), 'run')
dq = p.dribble('O2', cq + 0.35, cq + 2.05, [(5.2, 10.4)], 'run', mark='attack')
p.mark('stop', d)
reg(p, end=r3(dq + 1.2))

# 3 leaving an easy pass: the trap is set, D4 stays back with O4, the middle is empty: O3 flashes, the lob finds him
p, c, t0, d, tg = core('e2al18-easypass-bad', 'Mistake: leaving an easy pass')
p.flags['mistake'] = 'open-middle'
p.task('X1', tg + 0.35, TRAP1, 'set')
p.trap(r3(d + 0.05), 'O1', 'X1', 'X2', until=r3(d + 2.0), settle=0.45)
p.task('X5', tg + 0.25, (3.4, 11.7), 'run')
p.task('X4', tg + 0.2, p.rule('deny', 'O4', off=1.2), 'stance', tag='stays with his man (wrong)')
p.task('X3', tg + 0.3, p.rule('help', 'O3', f=0.0), 'stance', tag='ball watching (wrong)')
p.move('O4', d - 0.4, [(2.4, 24.6)], 'jog')
p.move('O3', d + 0.1, [(-1.0, 21.0), (1.4, 18.6)], 'run', tag='flashes into the empty middle')
p.mark('stop', d)
cm = p.lob('O1', 'O3', d + 1.05, arc=3.2, over_trap=['X1', 'X2'], mark='middle', speed=10.0)
p.task('X3', cm - 0.6, (0.6, 14.6), 'run', tag='late')
dm = p.dribble('O3', cm + 0.35, cm + 2.4, [(1.2, 14.0)], 'run', mark='attack')
reg(p, end=r3(dm + 1.2))

# 4 failing to rotate: O2 flashes to the middle, D3 stays with O3, D1 never runs: the jumper's man is wide open
p, c, t0, d, tg = core('e2al18-norotate-bad', 'Mistake: failing to rotate')
p.flags['mistake'] = 'no-rotation'
p.move('O2', tg + 0.15, [(2.3, 15.9)], 'cut', tag='flashes to the middle')
p.task('X1', tg + 0.35, (4.8, 20.4), 'stance', tag='stays (wrong)')
p.guard('X2', 'O1', d + 0.4, 'ball', 'stance', side=0.6, front=0.7)
p.move('O4', d - 0.4, [(2.8, 23.6)], 'jog')
cm = p.lob('O1', 'O2', d + 0.6, arc=3.2, over_trap=['X2'], mark='beat', speed=10.0)
p.task('X3', cm - 0.2, (1.2, 13.6), 'run', tag='late')
dm = p.dribble('O2', cm + 0.35, cm + 2.4, [(1.6, 11.6)], 'run', mark='attack')
p.mark('stop', d)
reg(p, end=r3(dm + 1.2))

# 5 forgetting the basket: the safety jumps too (leaves O5 for the ball), the long pass, layup
p, c, t0, d, tg = core('e2al18-basket-bad', 'Mistake: forgetting the basket')
p.flags['mistake'] = 'safety-jumps'
p.task('X1', tg + 0.35, TRAP1, 'set')
p.trap(r3(d + 0.05), 'O1', 'X1', 'X2', until=r3(d + 1.4), settle=0.45)
p.task('X4', tg + 0.2, (1.6, 18.4), 'run')
p.task('X3', tg + 0.3, (-1.7, 17.2), 'run')
p.task('X5', tg + 0.1, (4.2, 15.6), 'run', tag='jumps too (wrong)')
p.move('O4', d - 0.4, [(3.0, 23.4)], 'jog')
p.move('O5', d + 0.1, [(0.6, 4.6)], 'cut', tag='behind everybody')
p.mark('stop', d)
cl = p.lob('O1', 'O5', d + 1.05, arc=3.8, over_trap=['X1', 'X2'], mark='long', speed=11.0)  # V2 (C-018-1): arc 4.6 -> 3.8; fullcourt.lob SYS-2 flight cap
p.task('X5', cl - 0.4, (1.6, 6.0), 'sprint', tag='too late')
p.layup('O5', cl)
reg(p, end=r3(p.marks['layup_in'] + 1.0))

json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
print(len(ALL), 'plays')
