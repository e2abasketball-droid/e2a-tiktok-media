#!/usr/bin/env python3
"""E2A LEARN 046 - BREAKING THE RUN AND JUMP PRESS: every play of the lesson (game speed; the edit remaps time).

Offence view of E2AL-018 "The Run and Jump Press": the defenders are the SAME simulated run-and-jump defenders
(learn/lib/runjump.py, copied unchanged from E2AL-018): D1 pushes the dribbler up the sideline, D2 (the jumper) leaves O2
and arrives set in front of the dribbler, then TRAP (D1 stays) or SWITCH (D1 runs to O2) with the rotation behind it.
The attackers are keyframed with the playkit moves; every defender reacts by rule (no teleports, keep-away, lag).

Numbering (E2AL-018): O4 inbounds after the made basket and steps in (the safety behind the ball), O1 first receiver
(right), O2 ahead up the right sideline, O3 weak side, O5 deep. X1-X5 = D1-D5, Xn starts on On.
Coach frame: offence attacks y = 0, centre line y = 14, throw-in from behind y = 28, sx > 0 = right.
Teaching mistakes are flagged (learnMeta.flags.mistake).

  python3 learn/episodes/E2AL-046/plays.py        -> template/tactical/plays/e2al46-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3  # noqa: E402
from runjump import setup_rj, pickup as rj_pickup, RJPlay  # noqa: E402
from playkit import Play, OFF, DEF  # noqa: E402

ALL = {}
PB = {'e2al46-sw-rev': {'endsInBackcourt': True}, 'e2al46-switch': {'endsInBackcourt': True}, 'e2al46-turn': {'endsInBackcourt': True},
      'e2al46-trap': {'endsInBackcourt': True}, 'e2al46-cluster': {'endsInBackcourt': True}, 'e2al46-spacing': {'endsInBackcourt': True},
      'e2al46-m-dribble': {'endsInBackcourt': True}, 'e2al46-m-ignore': {'endsInBackcourt': True}, 'e2al46-m-static': {'endsInBackcourt': True},
      'e2al46-m-turn': {'endsInBackcourt': True}, 'e2al46-m-force': {'endsInBackcourt': True}, 'e2al46-retreat': {'endsInBackcourt': True},
      'e2al46-x': {}}
STOP = (6.1, 18.8)        # where the dribbler is stopped by the jump (E2AL-018)
JUMP = (5.5, 17.85)       # the jumper's set spot: 1.1 m in front of the dribbler's path
TRAP1 = (4.95, 19.35)     # D1 closes from behind / the middle side
PATH = [(5.2, 22.9), (5.95, 20.7), STOP]
AWAY = 2.25               # engine facing angle (rad) of a dribbler who turns his back to the court (towards his backcourt
                          # sideline corner): used only in the 'turning away' mistake


def reg(p, mistake=None, **meta):
    if mistake:
        p.flags['mistake'] = mistake
    finish(p, meta.pop('end', None))
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'flags': p.flags, **meta}
    p.write()
    f = os.path.join(HERE, '..', '..', '..', 'tactical', 'plays', p.pid + '.json')
    d = json.load(open(f))
    d['pbMeta'] = {**PB.get(p.pid, {})}
    for x in DEF:
        d['tracks'][x] = ease_tail(d['tracks'][x], d['duration'])
    json.dump(d, open(f, 'w'), separators=(',', ':'))
    return p


def _lin(w, t):
    if t <= w[0][0]:
        return w[0][1], w[0][2]
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])
    return w[-1][1], w[-1][2]


def ease_tail(w, dur, T=0.7):
    """(episode-local QC) a simulated defender still moving when the play ends brakes smoothly over the last T s
    (velocity ramps linearly to 0) instead of stopping dead on the last frame (test-play acceleration check)."""
    t0 = dur - T
    if t0 <= 0.5:
        return w
    p0 = _lin(w, t0)
    q = _lin(w, t0 - 0.04)
    v = ((p0[0] - q[0]) / 0.04, (p0[1] - q[1]) / 0.04)
    if math.hypot(*v) < 0.05:
        return w
    out = [k for k in w if k[0] < t0 - 1e-6] + [[round(t0, 3), round(p0[0], 4), round(p0[1], 4)]]
    s = 0.04
    while s < T - 1e-6:
        e = s - s * s / (2 * T)
        out.append([round(t0 + s, 3), round(p0[0] + v[0] * e, 4), round(p0[1] + v[1] * e, 4)])
        s += 0.04
    e = T / 2
    out.append([round(dur, 3), round(p0[0] + v[0] * e, 4), round(p0[1] + v[1] * e, 4)])
    return out


def alive(p, k=0.06, amp=0.22, per=1.6):
    """(episode-local, E2AL-046 brief: 'defenders actively attempt to disrupt the offense') every defender sent to a
    fixed SPOT (help, middle lane, safety, recovery) keeps active feet: the spot shades k of the way to the ball and the
    defender slides +-amp m sideways in his stance (period per s). Jump / trap spots (kind 'set') stay exact (the
    run-and-jump validator measures them). Same rules as E2AL-018 otherwise."""
    orig = p.task

    def ball(tt):
        for e in p.ball:
            if e['type'] == 'pass' and e['t0'] <= tt <= e['t1'] and (e['to'] in DEF or e['from'] in DEF):
                return None
            if e['type'] == 'hold' and e['from'] <= tt <= e['to'] and e['player'] in DEF:
                return None
        if p.holder in DEF and tt >= p.tb:
            return None
        return p.ball_at(tt)

    def r(tt, x=None):  # X4 on the inbounder stays exactly as E2AL-018 during the inbound (open lane), then fades in
        return 1.0 if x != 'X4' else min(1.0, max(0.0, (tt - 1.8) / 0.6))

    def task(x, t, goal, kind='stance', tag=None):
        if isinstance(goal, tuple) and kind != 'set':
            ph = DEF.index(x) * 1.3

            def g(tt, sp=tuple(goal)):
                B = ball(max(0.0, tt - 0.15))
                bx, by = (sp if B is None else B)
                w = r(tt, x)
                return (sp[0] + w * (k * (bx - sp[0]) + amp * math.sin(2 * math.pi * tt / per + ph)), sp[1] + w * k * (by - sp[1]))
            goal = g
        elif callable(goal) and kind != 'set':
            ph = DEF.index(x) * 1.3

            def g2(tt, f=goal):
                q = f(tt)
                return (q[0] + r(tt, x) * amp * math.sin(2 * math.pi * tt / per + ph), q[1])
            goal = g2
        return orig(x, t, goal, kind, tag)
    p.task = task
    return p


def pickup(p, **kw):
    """E2AL-018 pickup; the safety plays 0.3 m tighter on O5 (with active feet he stays within 3 m of the deepest man)"""
    c = rj_pickup(p, **kw)
    p.task('X5', 0.2, p.rule('safety', 'O5', off=1.6, shade=0.18), 'stance')
    return c


def setup(pid, title, **kw):
    return alive(setup_rj(pid, title, **kw))


def finish(p, end=None, tail=1.2):
    """RJPlay.finish without the frozen tail (episode-local, E2AL-046 QC): Play.finish adds 0.4 s after the LAST sample of
    every mover, so a simulated defender still moving at the end of the simulation stopped dead 0.4 s before the end
    (acceleration spike). Here the simulation runs to the play end itself."""
    settle = max([p.tb + tail] + [p.m[o].t + 0.4 for o in OFF] + [ts[-1][0] + 2.0 for ts in p.tasks.values()])
    E = r3(max(end or 0, settle))
    # after a pass out of a trap the trappers never freeze on their trap spots: D2 guards the passer, D1 chases the ball
    for e in p.events:
        stolen = any(b['type'] == 'pass' and b['to'] in DEF and abs(b['t0'] - e.get('until', -9)) < 0.05 for b in p.ball)
        if e['type'] == 'trap' and e['until'] < E - 0.6 and not stolen:
            for x in e['by']:
                last = p.tasks[x][-1]
                if last[2] == 'set' and last[0] < e['until']:
                    if x == e['by'][1]:
                        p.task(x, e['until'] + 0.35, p.rule('ball', e['ball'], side=0.6, front=0.9), 'run')
                    else:
                        p.task(x, e['until'] + 0.35, p.rule('help', e['ball'], f=0.45), 'run')
    p.sim(E)
    for x in DEF:
        p.m[x].t = E - 0.4
    return Play.finish(p, end=E, tail=tail)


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
    """O1 attacks the right sideline with a fast dribble (the trigger), D1 on the middle-side hip pushes him"""
    t0 = r3(c + 0.45)
    p.task('X1', t0, p.rule('ball', 'O1', side=0.95, front=0.25), 'stance')
    d = p.dribble('O1', t0, t0 + dur, path, 'run', mark='push')
    return t0, d


def jump_at(p, t0, d, dist=4.3, spot=JUMP):
    tg = when(p, 'O1', spot, dist, t0, d)
    p.jump('X2', tg, spot)
    return tg


def core(pid, title, o3=(-3.3, 21.0), **kw):
    p = setup(pid, title)
    c = pickup(p)
    p.move('O3', c + 0.6, [o3], 'jog', tag='weak side, wide')
    t0, d = push(p, c, **kw)
    tg = jump_at(p, t0, d)
    p.mark('stop', d)
    return p, c, t0, d, tg


def switch(p, d, tg, deny=1.2):
    """jump SWITCH (E2AL-018): D1 runs to O2 around the inside of the jumper, D2 keeps the ball"""
    p.event('switch', r3(tg + 0.35), x1='X1', to='O2')
    p.task('X1', tg + 0.35, (4.0, 17.0), 'sprint', tag='runs to O2 (inside the jumper)')
    p.guard('X1', 'O2', tg + 1.15, 'deny', 'run', off=deny)
    p.guard('X2', 'O1', d + 0.4, 'ball', 'stance', side=0.6, front=0.7)
    p.mark('switch', tg + 0.35)


def trap(p, d, tg, until=2.6, x4=(1.6, 18.4), x4_t=0.2, x4_kind='run'):
    """D1 stays: TRAP, rotation behind it (E2AL-018): D5 shades to the line, D4 middle lane, D3 sinks weak side"""
    p.task('X1', tg + 0.35, TRAP1, 'set', tag='trap: closes from behind, middle side')
    p.trap(r3(d + 0.05), 'O1', 'X1', 'X2', until=r3(d + until), settle=0.45)
    p.event('trapset', r3(d + 0.45), by=['X1', 'X2'])
    p.task('X5', tg + 0.25, (3.4, 11.7), 'run', tag='shades to the pass up the line, still the deepest')
    p.task('X4', tg + x4_t, x4, x4_kind, tag='middle lane')
    p.task('X3', tg + 0.3, (-0.5, 10.8), 'run', tag='sinks weak side, between the ball and the basket')
    p.mark('trapset', d + 0.45)


def pivot(p, d, to=(6.4, 19.0), t=0.45):
    """the trapped player kills the dribble: pivot foot down, one pivot (<= 0.45 m) away from the trappers, ball high"""
    p.move('O1', d + t, [to], 'adjust', tag='pivot away, ball high')
    p.act('O1', {'type': 'chin', 'from': r3(d + 0.05), 'to': r3(d + t + 0.6), 'face': 'rim'})
    p.mark('pivot', d + t)


# ============================================================================================ CH1 / CH3: the two answers
# the jump switch (also the trigger 'uncontrolled dribble up the sideline'): retreat dribble, pass back
p, c, t0, d, tg = core('e2al46-switch', 'The jump switch: D2 jumps, D1 runs to O2')
switch(p, d, tg)
d2 = p.dribble('O1', d + 0.35, d + 1.6, [(5.5, 20.4)], 'jog', mark='retreat')
p.move('O4', d - 0.4, [(2.8, 23.6)], 'jog', tag='pass back')
cb = p.pass_('O1', 'O4', d2 + 0.25, style='chest', fl=0.46, mark='back')
p.guard('X2', 'O1', cb + 0.05, 'deny', 'run', off=1.0)
reg(p, end=r3(cb + 1.4))

# the trap: two defenders on the ball, the rotation behind it; the pass back is conceded
p, c, t0, d, tg = core('e2al46-trap', 'The trap: D1 stays, two defenders on the ball')
trap(p, d, tg)
p.move('O4', d - 0.4, [(3.0, 23.4)], 'jog', tag='pass back (conceded)')
pivot(p, d)
cb = p.lob('O1', 'O4', d + 1.45, arc=3.4, over_trap=['X1', 'X2'], mark='back')
reg(p, end=r3(cb + 1.3))

# ============================================================================================ CH3: turning the back
p = setup('e2al46-turn', 'Trigger: the dribbler turns his back (change of direction)')
c = pickup(p)
p.move('O3', c + 0.6, [(-3.3, 21.0)], 'jog')
t0 = r3(c + 0.45)
p.task('X1', t0, p.rule('ball', 'O1', side=0.95, front=0.25), 'stance')
d1 = p.dribble('O1', t0, t0 + 0.95, [(3.1, 23.4)], 'jog', mark='push')
d = p.dribble('O1', d1, d1 + 2.0, [(3.55, 22.55), (5.4, 21.4), (6.0, 20.2), STOP], 'run')
p.mark('cross', d1)
tg = jump_at(p, d1 + 0.2, d, dist=5.4)
switch(p, d, tg)
p.move('O4', d - 0.4, [(2.8, 23.6)], 'jog')
d2 = p.dribble('O1', d + 0.35, d + 1.6, [(5.5, 20.4)], 'jog', mark='retreat')
p.mark('stop', d)
reg(p, end=r3(d2 + 1.2))

# ============================================================================================ CH2: spacing
# width and depth: O4 behind (safety, pass back), O2 ahead up the line, O3 wide weak side, O5 deep: options everywhere
p = setup('e2al46-spacing', 'Width and depth: options back, up the line, middle and deep')
c = pickup(p)
p.move('O3', c + 0.3, [(-4.6, 20.4)], 'jog', tag='wide, weak side')
p.move('O5', c + 0.4, [(-0.9, 11.6)], 'adjust', tag='deep, stretches the safety')
p.move('O2', c + 0.5, [(5.9, 15.6)], 'adjust', tag='ahead, up the line')
d = p.dribble('O1', c + 1.6, c + 3.2, [(4.6, 22.6)], 'jog', mark='push')
p.task('X1', c + 1.6, p.rule('ball', 'O1', side=0.95, front=0.35), 'stance')
p.mark('options', c + 1.2)
reg(p, end=r3(d + 1.6))

# clustered: O2 and O3 drift towards the ball: the jump is short, the trap is easy, D3 guards two
p = setup('e2al46-cluster', 'Mistake: clustering around the ball',
             off={'O2': (5.0, 19.0), 'O3': (-0.6, 21.4)}, deff={'X2': (4.0, 20.6), 'X3': (-0.4, 19.8)})
c = pickup(p)
p.move('O3', c + 0.3, [(2.0, 21.6)], 'jog', tag='drifts to the ball (wrong)')
p.move('O2', c + 0.4, [(5.4, 20.0)], 'jog', tag='comes back towards the ball (wrong)')
p.move('O5', c + 0.4, [(1.0, 15.8)], 'jog', tag='comes up (wrong)')
t0 = r3(c + 0.45)
p.task('X1', t0, p.rule('ball', 'O1', side=0.95, front=0.25), 'stance')
d = p.dribble('O1', t0, t0 + 1.7, [(5.0, 23.2), (5.8, 22.3)], 'run', mark='push')
tg = r3(t0 + 0.55)
p.jump('X2', tg, (5.35, 21.15))
p.task('X1', tg + 0.3, (4.75, 22.95), 'set', tag='trap from behind')
p.trap(r3(d + 0.05), 'O1', 'X1', 'X2', until=r3(d + 2.4), settle=0.45)
p.event('trapset', r3(d + 0.4), by=['X1', 'X2'])
p.task('X3', tg + 0.2, (3.6, 20.2), 'run', tag='between O3 and O2: one defender guards two')
p.task('X5', tg + 0.2, (2.2, 14.4), 'run', tag='safety, deeper than O5')
p.task('X4', tg + 0.2, (2.2, 23.2), 'run', tag='takes the pass back')
p.move('O4', d - 0.4, [(1.4, 25.4)], 'jog')
p.act('O1', {'type': 'chin', 'from': r3(d + 0.05), 'to': r3(d + 2.0), 'face': 'rim'})
p.mark('stop', d)
p.mark('trapset', d + 0.4)
reg(p, mistake='clustered', end=r3(d + 2.4))

# ============================================================================================ CH4 / GAME 1: pass before the trap
p = setup('e2al46-early', 'Pass before the trap: the jumper leaves, O2 is free, the pass goes now')
c = pickup(p)
p.move('O3', c + 0.6, [(-3.3, 21.0)], 'jog')
t0, d = push(p, c, dur=1.75, path=[(5.2, 22.9), (5.95, 20.95)])
tg = jump_at(p, t0, d + 1.0, spot=(5.4, 19.5))
p.move('O2', tg + 0.05, [(6.0, 15.5)], 'adjust', tag='shows his hands, up the line')
p.move('O3', tg + 0.1, [(-1.6, 19.6)], 'cut', tag='new lane: flashes towards the middle')
t = r3(max(tg + 0.3, d + 0.12))
cq = p.lob('O1', 'O2', t, arc=3.4, over_trap=['X2'], mark='beat', speed=10.0)
p.event('beat', t, by='O1')
for e in p.rj:
    if e['type'] == 'jump':
        e['beaten'] = True     # the pass leaves before the jumper is set and before D1 can close (the offence wins)
p.mark('early', t)
p.mark('jump', tg)
dr = p.dribble('O2', cq + 0.35, cq + 3.65, [(4.9, 10.8), (3.2, 7.6)], 'run', mark='attack')
p.event('recover', r3(cq), by=['X1', 'X2', 'X3', 'X4', 'X5'])
p.task('X5', cq - 0.2, (2.4, 6.4), 'run', tag='stops the ball')
p.guard('X5', 'O2', cq + 1.6, 'ball', 'stance', side=0.2, front=0.9)
p.task('X3', cq + 0.1, (-0.3, 3.6), 'sprint', tag='basket first')
p.move('O5', cq + 1.4, [(-2.2, 4.4)], 'run', tag='post')
p.guard('X3', 'O5', cq + 2.6, 'deny', 'run', off=0.9)
p.move('O1', cq + 0.4, [(6.6, 18.0), (6.1, 12.0), (5.6, 8.4)], 'run', tag='fills the lane')
p.task('X1', cq + 0.1, (3.2, 9.6), 'sprint', tag='sprint back below the ball')
p.guard('X1', 'O1', cq + 2.2, 'deny', 'run', off=1.2)
p.move('O3', cq + 0.4, [(-3.8, 14.0), (-4.9, 7.4)], 'run', tag='fills the weak-side lane')
p.task('X4', cq + 0.15, (-1.8, 8.6), 'sprint', tag='sprint back')
p.guard('X4', 'O3', cq + 2.4, 'deny', 'run', off=1.2)
p.move('O4', cq + 0.6, [(0.8, 16.0), (0.3, 9.6)], 'run', tag='trailer')
p.guard('X2', 'O4', cq + 1.0, 'help', 'sprint', f=0.25)
reg(p, end=r3(dr + 1.6))

# ============================================================================================ CH5 / GAME 2: switch -> diagonal pass forward
p, c, t0, d, tg = core('e2al46-sw-diag', 'Switch: while D1 runs, the diagonal pass goes forward', o3=(-4.5, 16.2))
switch(p, d, tg)
p.move('O4', d - 0.4, [(2.8, 23.6)], 'jog')
t = r3(d + 0.2)
cq = p.lob('O1', 'O3', t, arc=3.6, over_trap=['X2'], mark='diag', speed=10.5)
p.mark('beat', t)
p.mark('jump', tg)
p.guard('X3', 'O3', cq - 0.3, 'ball', 'run', side=0.5, front=0.9)
dr = p.dribble('O3', cq + 0.35, cq + 3.65, [(-3.9, 11.6), (-2.6, 7.6)], 'run', mark='attack')
p.task('X4', cq - 0.6, (-0.6, 8.8), 'sprint', tag='sprint back below the ball')
p.guard('X4', 'O4', cq + 2.2, 'help', 'run', f=0.3)
p.move('O5', cq + 0.3, [(1.8, 5.2)], 'run', tag='seals ball side, opposite block')
p.task('X5', cq + 0.1, p.rule('safety', 'O5', off=1.4, shade=0.35), 'run')
p.move('O2', cq + 0.4, [(5.8, 11.0), (5.4, 7.6)], 'run', tag='fills the right lane')
p.move('O1', cq + 0.4, [(4.0, 15.6)], 'run', tag='trails')
p.guard('X2', 'O1', cq + 0.4, 'deny', 'run', off=1.4)
reg(p, end=r3(dr + 1.4))

# ============================================================================================ CH5: switch -> backdoor
p, c, t0, d, tg = core('e2al46-sw-back', 'Switch: the new defender overplays, O2 cuts backdoor')
switch(p, d, tg, deny=1.45)
p.move('O4', d - 0.4, [(2.8, 23.6)], 'jog')
p.move('O2', tg + 0.7, [(5.9, 16.1)], 'adjust', tag='steps up to the ball (sells it)')
tb = r3(tg + 1.55)
p.move('O2', tb, [(5.0, 13.4), (4.4, 11.8)], 'run', tag='backdoor behind the overplay')
p.mark('backdoor', tb)
cb = p.lob('O1', 'O2', tb + 0.35, arc=3.2, over_trap=['X2'], lead=True, mark='bd', speed=10.0)
p.mark('beat', tb + 0.35)
p.task('X1', cb - 0.2, (5.5, 13.6), 'sprint', tag='beaten by the backdoor, chases behind')
p.task('X5', cb - 0.5, (2.4, 8.2), 'run', tag='steps up to the ball (commits)')
p.move('O5', cb - 0.7, [(-0.4, 6.6), (0.2, 4.6)], 'cut', tag='behind the safety, to the rim')
p.task('X3', cb + 0.2, (-2.2, 7.6), 'sprint', tag='rotates late from the weak side')
cl = p.pass_('O2', 'O5', cb + 0.55, style='bounce', mark='two_on_one', min_hold=0.3)
p.layup('O5', cl)
p.guard('X2', 'O1', d + 0.4, 'ball', 'stance', side=0.6, front=0.7)
reg(p, end=r3(p.marks['layup_in'] + 1.0))

# ============================================================================================ CH5: switch -> middle flash
p, c, t0, d, tg = core('e2al46-sw-mid', 'Switch: O5 flashes to the middle, between the defenders')
switch(p, d, tg, deny=1.7)
p.move('O4', d - 0.4, [(2.8, 23.6)], 'jog')
tf = r3(tg + 0.05)
p.move('O5', tf, [(0.2, 15.6), (1.3, 17.6)], 'cut', tag='flash to the middle')
p.task('X5', tf + 0.3, p.rule('safety', 'O5', off=2.2, shade=0.2), 'run')
cm = p.lob('O1', 'O5', d + 0.35, arc=3.0, over_trap=['X2'], mark='middle', speed=9.0)
p.mark('beat', d + 0.35)
p.act('O5', {'type': 'face', 'face': 'rim', 'from': r3(cm + 0.15), 'to': r3(cm + 0.8)})
p.mark('turn', cm + 0.15)
dm = p.dribble('O5', cm + 0.8, cm + 1.9, [(1.4, 15.9)], 'jog', mark='attack')
ca = p.pass_('O5', 'O2', dm + 0.1, style='chest', mark='ahead')
d2 = p.dribble('O2', ca + 0.35, ca + 1.9, [(4.6, 7.6)], 'run', mark='drive')
p.guard('X5', 'O5', cm + 0.4, 'ball', 'stance', side=0.3, front=1.6)
p.move('O3', cm + 0.3, [(-4.6, 14.0), (-4.8, 9.6)], 'run', tag='fills the weak-side lane')
p.guard('X3', 'O3', cm + 0.4, 'deny', 'run', off=1.6)
p.move('O2', cm + 0.4, [(5.6, 11.4)], 'run', tag='right lane')
p.task('X4', cm + 0.1, (-0.9, 18.4), 'sprint', tag='sprint back around the receiver')
p.task('X4', cm + 0.75, (0.4, 12.2), 'sprint', tag='below the ball')
p.task('X4', cm + 1.8, (1.6, 6.4), 'sprint', tag='basket first')
p.guard('X1', 'O4', cm + 0.6, 'help', 'run', f=0.3)
p.move('O1', cm + 0.6, [(5.0, 20.8)], 'jog', tag='outlet behind the ball')
reg(p, end=r3(d2 + 1.0))

# ============================================================================================ CH5: switch -> weak-side outlet, reversal
p, c, t0, d, tg = core('e2al46-sw-rev', 'Switch: back to the outlet, reverse to the weak side', o3=(-4.9, 22.6))
switch(p, d, tg)
p.move('O4', d - 0.4, [(2.8, 23.6)], 'jog', tag='outlet behind the ball')
d2 = p.dribble('O1', d + 0.35, d + 1.4, [(5.6, 20.3)], 'jog', mark='retreat')
cb = p.pass_('O1', 'O4', d2 + 0.25, style='chest', fl=0.46, mark='back')
p.task('X4', cb - 0.3, p.rule('help', 'O4', f=0.0), 'stance')
cr = p.pass_('O4', 'O3', cb + 0.55, style='chest', mark='reverse', min_hold=0.45)
p.guard('X3', 'O3', cb + 0.3, 'ball', 'sprint', side=0.6, front=1.0)
dr = p.dribble('O3', cr + 0.4, cr + 3.7, [(-5.2, 18.6), (-4.6, 14.2)], 'run', mark='attack')
p.move('O5', cr + 0.2, [(-2.6, 10.4)], 'adjust', tag='ball side')
p.move('O1', cr + 0.3, [(4.4, 21.4)], 'jog')
p.guard('X2', 'O1', cr + 0.3, 'deny', 'run', off=1.6)
p.move('O4', cr + 0.5, [(1.2, 20.6)], 'jog', tag='trails behind the ball')
p.guard('X4', 'O4', cr + 0.6, 'help', 'run', f=0.3)
p.guard('X1', 'O2', cr + 0.3, 'help', 'run', f=0.3)
reg(p, end=r3(dr + 1.2))

# ============================================================================================ CH6: escape the trap -> back, reverse
p, c, t0, d, tg = core('e2al46-esc-back', 'Escape the trap: pivot, ball high, back to the outlet, reverse', o3=(-4.6, 19.8))
trap(p, d, tg)
p.move('O4', d - 0.4, [(3.0, 23.4)], 'jog', tag='short outlet behind the trap')
p.move('O2', d + 0.2, [(6.3, 15.9)], 'adjust', tag='up the line, short')
p.move('O5', d + 0.3, [(0.6, 12.5)], 'adjust', tag='deep')
pivot(p, d)
cb = p.lob('O1', 'O4', d + 0.95, arc=3.2, over_trap=['X1', 'X2'], mark='back')
p.move('O3', cb + 0.05, [(-4.9, 17.5)], 'cut', tag='goes to meet the reversal, forward')
cr = p.pass_('O4', 'O3', cb + 0.45, style='chest', lead=True, mark='reverse', min_hold=0.4)
p.mark('beat', cb + 0.45)
p.guard('X3', 'O3', cr - 0.3, 'ball', 'sprint', side=0.6, front=1.0)
dr = p.dribble('O3', cr + 0.35, cr + 2.6, [(-4.6, 15.4), (-4.0, 12.0)], 'run', mark='attack')
p.guard('X4', 'O4', cb + 0.1, 'help', 'run', f=0.3)
p.guard('X1', 'O1', cb + 0.2, 'deny', 'run', off=1.6)
p.task('X2', cb + 0.2, (2.6, 17.2), 'run', tag='rotates to the middle')
p.move('O1', cr + 0.2, [(5.0, 21.6)], 'jog', tag='releases behind the ball')
reg(p, end=r3(dr + 1.2))

# ============================================================================================ CH6 / CH8 / GAME 3: escape -> middle -> 3v2 -> 2v1
p, c, t0, d, tg = core('e2al46-esc-mid', 'Escape the trap: middle flash, three on two, two on one, layup')
trap(p, d, tg, x4=(1.9, 19.9), x4_t=0.2)    # D4 owns the middle lane but shades HIGH (the pass back): O3 flashes below him
p.move('O4', d - 0.4, [(3.0, 23.6)], 'jog', tag='outlet behind')
p.move('O3', d - 0.2, [(-1.2, 19.4), (0.9, 17.9)], 'cut', tag='flash to the middle, below D4')
pivot(p, d)
cm = p.lob('O1', 'O3', d + 1.3, arc=3.1, over_trap=['X1', 'X2'], mark='middle', speed=9.0)
p.mark('beat', d + 1.3)
p.act('O3', {'type': 'face', 'face': 'rim', 'from': r3(cm + 0.1), 'to': r3(cm + 0.75)})
p.task('X4', cm - 0.3, (2.8, 16.6), 'run', tag='late: the pass is already behind him')
dm = p.dribble('O3', cm + 0.85, cm + 4.15, [(1.0, 13.6), (0.4, 8.6)], 'run', mark='attack')
p.mark('three_two', cm + 2.2)
p.move('O2', cm + 0.2, [(5.9, 12.0), (5.0, 6.4)], 'run', tag='fills the right lane')
p.move('O5', cm + 0.2, [(-3.8, 10.4), (-4.4, 6.0)], 'run', tag='fills the left lane, wide')
p.task('X3', cm + 0.2, (0.0, 6.2), 'run', tag='top of the tandem')
p.task('X5', cm + 0.2, (1.4, 3.4), 'run', tag='bottom of the tandem')
p.guard('X3', 'O3', dm - 0.5, 'ball', 'run', side=0.2, front=0.8)
c2 = p.pass_('O3', 'O2', dm + 0.1, style='chest', mark='commit')
p.guard('X5', 'O2', c2 - 0.35, 'ball', 'run', side=0.3, front=1.1)
p.move('O5', c2 - 0.6, [(-2.2, 3.2)], 'cut', tag='to the rim (two on one)')
c3 = p.pass_('O2', 'O5', c2 + 0.5, style='overhead', arc=2.9, mark='two_on_one', min_hold=0.4)
p.layup('O5', c3)
for x, o in (('X1', 'O4'), ('X2', 'O1')):     # D1 (middle side of the trap) takes the middle, D2 the sideline
    p.guard(x, o, cm + 0.3, 'help', 'sprint', f=0.2)
p.move('O1', cm + 0.5, [(4.6, 14.6)], 'run', tag='trails')
p.move('O4', cm + 1.0, [(2.6, 21.2)], 'jog', tag='safety, behind the ball')
p.event('advantage', r3(cm + 2.2), off=3, deff=2)
reg(p, end=r3(p.marks['layup_in'] + 1.0))

# ============================================================================================ CH7: composure
# nobody commits: D2 stays with O2 -> controlled dribble, take the space, into the frontcourt
p = setup('e2al46-advance', 'Nobody commits: advance with a controlled dribble')
c = pickup(p)
p.move('O3', c + 0.6, [(-4.2, 20.0)], 'jog')
p.task('X2', c + 0.2, p.rule('deny', 'O2', off=1.0), 'stance', tag='stays home (no jump)')
p.task('X1', c + 0.45, p.rule('ball', 'O1', side=0.8, front=0.9), 'stance')
d = p.dribble('O1', c + 0.45, c + 4.4, [(4.0, 21.6), (3.3, 17.6), (2.8, 13.4)], 'jog', mark='push')
p.move('O2', c + 1.4, [(5.9, 11.6)], 'jog', tag='stays wide and ahead')
p.move('O5', c + 1.6, [(-1.4, 9.0)], 'jog')
p.mark('half', d - 0.6)
reg(p, end=r3(d + 1.0))

# retreat dribble -> new angle, O3 flashes into the open middle
p, c, t0, d, tg = core('e2al46-retreat', 'Angle closed: retreat dribble, O3 flashes into the open space')
switch(p, d, tg, deny=1.0)
p.move('O4', d - 0.4, [(2.4, 24.6)], 'jog')
d2 = p.dribble('O1', d + 0.35, d + 1.5, [(5.6, 21.3)], 'jog', mark='retreat')
p.move('O3', d + 0.3, [(-0.6, 21.5), (2.0, 21.0)], 'cut', tag='flash into the open space (between D4 and D3)')
p.mark('flash', d + 0.3)
cf = p.lob('O1', 'O3', d2 + 0.2, arc=2.9, over_trap=['X2'], mark='newlane', speed=10.0)
p.act('O3', {'type': 'face', 'face': 'rim', 'from': r3(cf + 0.1), 'to': r3(cf + 0.7)})
p.guard('X3', 'O3', cf - 0.3, 'ball', 'stance', side=0.4, front=1.7)
dr = p.dribble('O3', cf + 0.8, cf + 3.0, [(2.4, 17.4)], 'jog', mark='attack')
p.move('O5', cf + 0.3, [(-2.6, 10.6)], 'jog')
reg(p, end=r3(dr + 1.2))

# ============================================================================================ CH8: no advantage -> organise
p = setup('e2al46-organize', 'No advantage: pull the ball out, set up the half-court offence')
c = pickup(p)
p.move('O3', c + 0.6, [(-3.3, 21.0)], 'jog')
t0, d = push(p, c, dur=1.75, path=[(5.2, 22.9), (5.95, 20.95)])
tg = jump_at(p, t0, d + 1.0, spot=(5.45, 19.65))
p.move('O2', tg + 0.05, [(6.0, 15.5)], 'adjust')
t = r3(max(tg + 0.3, d + 0.12))
cq = p.lob('O1', 'O2', t, arc=3.4, over_trap=['X2'], mark='beat', speed=10.0)
for e in p.rj:
    if e['type'] == 'jump':
        e['beaten'] = True
p.event('recover', r3(cq), by=['X1', 'X2', 'X3', 'X4', 'X5'])
dr = p.dribble('O2', cq + 0.35, cq + 4.4, [(5.2, 11.2), (4.9, 10.0)], 'jog', mark='pullout')
p.task('X5', cq - 0.3, (3.0, 8.4), 'run', tag='stops the ball early')
p.guard('X5', 'O2', cq + 1.2, 'ball', 'stance', side=0.3, front=0.9)
p.task('X3', cq + 0.05, (-0.3, 4.2), 'sprint', tag='basket first')
p.move('O5', cq + 0.6, [(-2.8, 5.0)], 'run')
p.guard('X3', 'O5', cq + 2.0, 'deny', 'run', off=0.9)
p.move('O1', cq + 0.4, [(6.4, 17.0), (6.0, 12.6)], 'jog', tag='wide')
p.task('X1', cq + 0.1, (3.6, 11.6), 'sprint', tag='sprint back below the ball')
p.guard('X1', 'O1', cq + 1.9, 'deny', 'run', off=1.2)
p.move('O3', cq + 0.4, [(-4.0, 14.0), (-4.8, 8.6)], 'run')
p.task('X4', cq + 0.1, (-1.6, 9.0), 'sprint', tag='sprint back')
p.guard('X4', 'O3', cq + 2.0, 'deny', 'run', off=1.2)
p.move('O4', cq + 0.6, [(0.8, 16.0), (0.2, 11.4)], 'jog', tag='top')
p.guard('X2', 'O4', cq + 0.8, 'help', 'sprint', f=0.25)
p.event('settle', r3(dr - 0.4))
p.mark('settle', dr - 0.4)
reg(p, end=r3(dr + 1.4))

# ============================================================================================ CH9: mistakes
# 1 excessive dribbling: crossover after crossover in the backcourt, the jumper has all the time he needs
p = setup('e2al46-m-dribble', 'Mistake: excessive dribbling')
c = pickup(p)
p.move('O3', c + 0.6, [(-3.3, 21.0)], 'jog')
t0 = r3(c + 0.45)
p.task('X1', t0, p.rule('ball', 'O1', side=0.95, front=0.25), 'stance')
d = p.dribble('O1', t0, t0 + 5.0, [(4.6, 23.8), (5.2, 23.3), (5.1, 22.4), (5.6, 21.4), (6.0, 20.2), STOP], 'jog', mark='push')
tg = jump_at(p, t0 + 2.6, d, dist=4.0)
trap(p, d, tg)
p.move('O4', d - 0.4, [(3.0, 23.4)], 'jog')
p.act('O1', {'type': 'chin', 'from': r3(d + 0.05), 'to': r3(d + 2.0), 'face': 'rim'})
p.mark('stop', d)
reg(p, mistake='over-dribble', end=r3(d + 2.4))

# 2 ignoring the approaching defender: head down up the line, he dribbles straight into the jump (trap)
p, c, t0, d, tg = core('e2al46-m-ignore', 'Mistake: ignoring the approaching defender')
p.act('O1', {'type': 'face', 'face': 3.05, 'from': r3(t0 + 0.2), 'to': r3(d)})     # eyes on the sideline path, not the court
trap(p, d, tg)
p.move('O4', d - 0.4, [(3.0, 23.4)], 'jog')
p.act('O1', {'type': 'chin', 'from': r3(d + 0.05), 'to': r3(d + 2.0), 'face': 'rim'})
reg(p, mistake='head-down', end=r3(d + 2.5))

# 3 static teammates: nobody moves, the rotation catches up, O1 is trapped with no outlet (closely guarded count)
p, c, t0, d, tg = core('e2al46-m-static', 'Mistake: static teammates')
trap(p, d, tg, x4=(2.6, 23.2), x4_kind='stance')
p.task('X4', tg + 1.0, p.rule('deny', 'O4', off=1.0), 'stance', tag='denies the static pass back')
p.act('O1', {'type': 'chin', 'from': r3(d + 0.05), 'to': r3(d + 3.0), 'face': 'rim'})
reg(p, mistake='static', end=r3(d + 3.2))

# 4 turning away from the court: in the trap the ball handler turns his back: no vision, trap tightens
p, c, t0, d, tg = core('e2al46-m-turn', 'Mistake: turning away from the court')
trap(p, d, tg)
p.move('O4', d - 0.4, [(3.0, 23.4)], 'jog')
p.act('O1', {'type': 'face', 'face': AWAY, 'from': r3(d + 0.1), 'to': r3(d + 2.6)})
reg(p, mistake='turn-away', end=r3(d + 2.6))

# 5 forcing a difficult pass: the lob up the line over the trap, D5 reads it and steals (E2AL-018 steal)
p, c, t0, d, tg = core('e2al46-m-force', 'Mistake: forcing a difficult pass')
trap(p, d, tg)
p.move('O4', d - 0.4, [(3.0, 23.4)], 'jog')
t = r3(d + 1.25)
p.task('X5', t - 1.0, (4.55, 15.25), 'sprint', tag='reads the eyes: up the inside of O2')
p.task('X5', t - 0.15, (5.6, 16.05), 'sprint', tag='steps in front of O2')
ce = p.steal('O1', 'X5', t, style='overhead', arc=3.0, fl=0.44, over_trap=['X1', 'X2'], mark='steal')
p.ball.append({'type': 'hold', 'player': 'X5', 'from': r3(ce), 'to': r3(ce + 1.6), 'dribble': True})
p.tb, p.holder = r3(ce + 1.6), 'X5'
p.task('X5', ce + 0.35, (3.8, 16.6), 'run', tag='turnover, attack')
p.move('O2', ce + 0.3, [(6.4, 15.3)], 'jog')
p.task('X1', ce + 0.3, (4.2, 18.2), 'run', tag='turnover: runs to the ball side')
p.task('X2', ce + 0.3, (5.2, 16.9), 'run', tag='turnover: fills the lane')
reg(p, mistake='forced-pass', end=r3(ce + 1.8))

# 7 rushing after the escape: no numbers, quick contested pull-up
p = setup('e2al46-m-rush', 'Mistake: rushing after the escape')
c = pickup(p)
p.move('O3', c + 0.6, [(-3.3, 21.0)], 'jog')
t0, d = push(p, c, dur=1.75, path=[(5.2, 22.9), (5.95, 20.95)])
tg = jump_at(p, t0, d + 1.0, spot=(5.45, 19.65))
p.move('O2', tg + 0.05, [(6.0, 15.5)], 'adjust')
t = r3(max(tg + 0.3, d + 0.12))
cq = p.lob('O1', 'O2', t, arc=3.4, over_trap=['X2'], mark='beat', speed=10.0)
for e in p.rj:
    if e['type'] == 'jump':
        e['beaten'] = True
p.event('recover', r3(cq), by=['X1', 'X2', 'X3', 'X4', 'X5'])
dr = p.dribble('O2', cq + 0.35, cq + 2.7, [(5.0, 11.4), (4.4, 9.2)], 'run', mark='attack')
p.task('X5', cq - 0.3, (3.0, 8.0), 'run', tag='stops the ball')
p.guard('X5', 'O2', cq + 1.0, 'ball', 'stance', side=0.15, front=0.85)
p.task('X3', cq + 0.05, (-0.3, 4.2), 'sprint', tag='basket first')
p.move('O5', cq + 0.6, [(-2.8, 5.0)], 'run')
p.move('O1', cq + 0.4, [(6.4, 17.0)], 'jog')
p.task('X1', cq + 0.1, (3.6, 12.6), 'sprint')
p.task('X4', cq + 0.1, (-1.6, 9.0), 'sprint')
p.task('X2', cq + 0.4, (1.4, 14.4), 'sprint')
rim = p.miss('O2', dr + 0.5, hit=0.15, mark='shot')
for e in p.ball:
    if e['type'] == 'shot' and e['player'] == 'O2':
        e['contested'] = True      # the mistake: a rushed shot over the defender who stopped the ball
p.mark('rush', dr + 0.5)
reg(p, mistake='rushed-shot', end=r3(rim + 1.2))

json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
print(len(ALL), 'plays')
