#!/usr/bin/env python3
"""E2A LEARN 022 - DEFENDING OFF-BALL SCREENS: every play of the lesson (game speed; the edit remaps time).

Built with the reusable off-ball screen defense kit learn/lib/screenkit.py (route(): defenders as physical bodies that run
a schedule of targets AROUND screeners and bodies, slowed by the screen, never through it) on offball / spacing / mankit /
playkit. Coach frame: sx meters to the right of the basket line seen from half court, y meters from the baseline,
rim (0, 1.575).

THE PINDOWN (chapters 2-5, 7-9, mistakes). One geometry for every pindown play, so the viewer always sees the same
picture and only the defense changes:
  rim R, radial axis u toward the right wing, v = the middle side (perpendicular, toward the lane / top).
  screen S = R + 4.1 u (O4 comes down from the wing and stands still facing the baseline: a legal screen)
  O2 starts on the block, walks his defender in, and comes up the OUTER shoulder of the screen to W = R + 7.1 u, a
  catch-and-shoot spot behind the screen (beyond the arc).
  over the top (chase)    X2 trails on his hip along the same path, slowed at the screener (it costs him a step)
  under                   X2 goes through the gate G between the screener and the rim and comes out on the middle side
  curl                    O2 wraps around the top of the screen into the paint
  fade                    O2 fades from the outer shoulder to the right corner; X2 (who chased high) goes through the gap
  top-lock                X2 sits on the high side (between O2 and the screen) from a low-wing start; O2 cuts backdoor
O1 has the ball at the top, O3 left wing, O5 left dunker spot (X3 / X5 in help).

  python3 learn/episodes/E2AL-022/plays.py   -> template/tactical/plays/e2al22-*.json (+ plays-index.json)
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'lib'))
from playkit import r3, R4, RIM, ball_rules  # noqa: E402
from helpkit import smooth_tracks  # noqa: E402
from spacing import man_spot  # noqa: E402
from screenkit import OSPlay  # noqa: E402

ALL = {}
PLAYS = os.path.join(HERE, '..', '..', '..', 'tactical', 'plays')

# ------------------------------------------------------------------------------------------------ pindown geometry
_w = (5.3, 6.3)
_L = math.hypot(_w[0] - RIM[0], _w[1] - RIM[1])
U = ((_w[0] - RIM[0]) / _L, (_w[1] - RIM[1]) / _L)          # radial, toward the right wing
V = (-U[1], U[0])                                             # middle side (lane / top)


def at(a, b, base=None):
    """base + a u + b v (base defaults to the rim)"""
    o = base or RIM
    return (r3(o[0] + a * U[0] + b * V[0]), r3(o[1] + a * U[1] + b * V[1]))


S = at(4.1, 0.0)                    # the pindown screen
W = at(7.1, 0.0)                    # catch spot behind the screen (three)
G = at(-1.05, 0.0, S)               # under gate: between the screener and the rim
TOP = (-0.45, 8.85)                 # O1 with the ball
LW = (-5.05, 6.55)                  # O3
LD = (-3.0, 1.1)                    # O5 left dunker spot
BLOCK = (2.75, 1.85)                # O2 start (pindown), on the block just OUTSIDE the lane (V2, 3 s: was (2.0, 2.0))
SELL = (2.1, 1.45)                  # O2 walks his man in
O4_FROM = (4.2, 6.6)                # O4 comes down from the wing
# cutter routes (all >= 0.95 m from the screener: teammates never touch)
UP = [at(-0.55, -1.02, S), at(0.35, -1.0, S), at(1.35, -0.55, S), W]                   # outer shoulder, pop behind
CURL = [at(-0.55, -1.02, S), at(0.35, -1.05, S), at(1.3, -0.3, S), at(0.95, 1.0, S), (1.15, 3.85), (0.75, 2.75)]
CORNER = (6.75, 1.65)
WIDE = at(6.4, -1.75)                # a non-shooter pops wide to the wing (inside the arc)
FADE = [at(-0.55, -1.02, S), (4.4, 2.6), (5.6, 1.95), CORNER]
ROLES = {'O1': 'Ball handler', 'O2': 'Shooter', 'O3': 'Left wing', 'O4': 'Screener', 'O5': 'Left post'}


def reg(p, end=None, **meta):
    p.finish(end=end)
    d = p.to_dict()
    lay = [e['player'] for e in d['ball'] if e['type'] == 'layup']
    smooth_tracks(d, win=0.16, keep=['O1', 'O2', 'O3', 'O4', 'O5'] + lay)   # defenders: no acceleration spikes between targets
    ball_rules(d, p.secure_catch)
    json.dump(d, open(os.path.join(PLAYS, p.pid + '.json'), 'w'), indent=1)
    ALL[p.pid] = {'title': p.title, 'duration': p.END, 'marks': p.marks, 'calls': p.calls, **meta}
    return p


def place(p, pid, pt):
    mv = p.m[pid]
    assert len(mv.wp) == 1
    mv.wp = [[0.0, R4(pt[0]), R4(pt[1])]]
    mv.pos = tuple(pt)


def pistol(m, b, d=1.15):
    from spacing import unit
    ub, ur = unit(m, b), unit(m, RIM)
    return (r3(m[0] + ub[0] * d + ur[0] * 0.35), r3(m[1] + ub[1] * d + ur[1] * 0.35))


def new(pid, title, off, roles=None):
    r = dict(ROLES)
    r.update(roles or {})
    al = {'name': 'off-ball screens', 'ball': 'O1', 'off': off}
    p = OSPlay(pid, title, al, roles=r)
    return p


def triple(p, pid, c, dur=1.3):
    p.act(pid, {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + dur)})


def x1_spot(p, o1='O1', d=1.2, rot=32.0, away=(5.3, 6.3)):
    """the on-ball defender, shaded AWAY from where the pass of the clip goes (the lane stays clean, he is still
    between his man and the rim)"""
    q = p.m[o1].pos
    u = (RIM[0] - q[0], RIM[1] - q[1])
    n = math.hypot(*u)
    u = (u[0] / n, u[1] / n)
    best = None
    for a in (math.radians(rot), math.radians(-rot)):
        r = (u[0] * math.cos(a) - u[1] * math.sin(a), u[0] * math.sin(a) + u[1] * math.cos(a))
        pt = (q[0] + r[0] * d, q[1] + r[1] * d)
        dd = math.hypot(pt[0] - away[0], pt[1] - away[1])
        if best is None or dd > best[0]:
            best = (dd, pt)
    return best[1]


def weak_side(p, t_end, ball_at=None):
    """X1 on the ball, X3 / X5 in help the whole play (pack-line spots for the ball at the top / on the right wing)"""
    b = ball_at or TOP
    p.route('X1', 0.0, t_end, [(0.0, ('pt', x1_spot(p)))], avoid=['O1'], name='on the ball')
    p.route('X3', 0.0, t_end, [(0.0, ('man', 'O3', 'sag'))], avoid=['O3'], name='help side')
    p.route('X5', 0.0, t_end, [(0.0, ('man', 'O5', 'sag'))], avoid=['O5'], name='help side')


# ================================================================================================ the pindown start
def pindown(pid, title, t_cut=1.55):
    """O4 comes down and sets the screen (stationary from ~1.2 s), O2 walks his man in and plants. Returns (p, t_plant)."""
    off = {'O1': TOP, 'O2': BLOCK, 'O3': LW, 'O4': O4_FROM, 'O5': LD}
    p = new(pid, title, off)
    place(p, 'X2', pistol(BLOCK, TOP))
    place(p, 'X4', at(-0.9, 0.35, O4_FROM))
    place(p, 'X1', (-0.3, 7.85))
    place(p, 'X3', man_spot(LW, TOP))
    place(p, 'X5', man_spot(LD, TOP))
    p.walk('O2', 0.35, [SELL], tag='walks his man in')
    p.mark('sell', 0.35)
    return p


def screen_down(p, t_off, run=0.25):
    ts = p.set_screen('O4', S, run, 'X2', t_off, kind='pindown', cutter='O2', label='pindown')
    p.mark('set', ts)
    return ts


def x4_shadow(p, t0, t1):
    """the screener's defender: close to the screen, on the rim side (ready to help, ready to talk)"""
    return p.route('X4', t0, t1, [(t0, ('pt', at(-1.0, 0.45, S)))], avoid=['O4', 'O2', 'X2'], name='close to the screen')


# ------------------------------------------------------------------------------------------------ 1 chase (over the top)
def chase(pid='e2al22-chase', title='E2AL-022 pindown: chase over the top, show and recover', end_pass=True):
    p = pindown(pid, title)
    ts = screen_down(p, 4.6)
    tp = p.plant('O2', p.m['O2'].t)
    tc = max(tp, ts + 0.2)
    p.mark('cut', tc)
    arr = p.cut('O2', tc, UP, 'cut', name='pindown pop', tag='comes off the screen')
    p.call(ts - 0.5, 'X4', 'SCREEN LEFT!')
    # X2: pistol stance, then the chase: on the hip, over the top, slowed at the screen
    p.route('X2', 0.0, arr - 0.25, [(0.0, ('man', 'O2', 'pistol', 0.2)), (tc + 0.08, ('hip', 'O2', 0.1, 0.25))],
            avoid=['O4', 'O2'], slow=[('O4', 1.2, 4.3, ts, 4.6)], name='chase over the top', k=55.0, amax=9.5, vmax=6.6, brake='O2', stop_at=1.2)
    p.route('X2', arr - 0.25, arr + 1.6, [(arr - 0.25, ('toward', 'O2', 1.1))], avoid=['O2', 'O4'], name='contests the catch', k=22.0, keep=0.95, brake='O2')
    # X4: close to the screen, shows for a moment at the exit, back to his man
    x4_shadow(p, 0.0, tc + 0.35)
    show = at(1.0, 0.95, S)
    p.route('X4', tc + 0.35, arr + 1.6, [(tc + 0.35, ('pt', show)), (tc + 1.25, ('man', 'O4', 'straight'))],
            avoid=['O4', 'O2', 'X2'], name='show, then recover')
    p.mark('show', tc + 0.6)
    p.call(tc + 0.4, 'X2', 'I\'M OVER!')
    c = p.lead_pass('O1', 'O2', arr - 0.05, style='chest', mark='p_wing')
    p.mark('catch', c)
    triple(p, 'O2', c, 1.4)
    weak_side(p, c + 3.0)
    if end_pass:
        p.hold_to(c + 2.6)
    return reg(p, end=c + 3.0)


# ------------------------------------------------------------------------------------------------ 2 / 3 under
def under(pid, title, shooter):
    """X2 goes under (through the gate between the screener and the rim). shooter=False: he meets a non-shooter at the
    catch (correct). shooter=True: the shooter stops behind the screen and shoots the three (wrong decision)."""
    p = pindown(pid, title)
    ts = screen_down(p, 4.6)
    tp = p.plant('O2', p.m['O2'].t)
    tc = max(tp, ts + 0.2)
    p.mark('cut', tc)
    stop = at(6.85, 0.0) if shooter else WIDE
    route = UP[:-2] + [at(1.1, -1.25, S), stop] if not shooter else UP[:-1] + [stop]
    arr = p.cut('O2', tc, route, 'cut', name='pindown pop', tag='comes off the screen')
    p.call(ts - 0.5, 'X4', 'SCREEN LEFT!')
    if shooter:
        # he goes under and is stuck on the far side of the screener when the shooter stops behind it
        via = [G, at(0.05, 1.2, S)]
        p.route('X2', 0.0, arr + 0.5, [(0.0, ('man', 'O2', 'pistol', 0.2)), (tc + 0.1, ('via', via, ('pt', at(0.55, 1.2, S))))],
                avoid=['O4', 'O2', 'X4'], name='under the screen', vmax=5.4)
        p.route('X2', arr + 0.5, arr + 2.4, [(arr + 0.5, ('toward', 'O2', 1.2))], avoid=['O4', 'O2'], name='late closeout', brake='O2')
    else:
        # under: through the gate between the screener and the rim, then behind the cutter (he has passed) to the wing
        p.route('X2', 0.0, arr - 0.2, [(0.0, ('man', 'O2', 'pistol', 0.2)),
                                       (tc + 0.1, ('via', [G, at(-0.2, -1.55, S)], ('toward', 'O2', 1.05)))],
                avoid=['O4', 'O2', 'X4'], name='under the screen', vmax=5.6, brake='O2', stop_at=1.1)
        p.route('X2', arr - 0.2, arr + 1.8, [(arr - 0.2, ('toward', 'O2', 1.05))], avoid=['O2', 'O4'], name='meets him at the catch',
                k=24.0, brake='O2')
    p.mark('under', tc + 0.3)
    # the screener's defender gives him room to go under (one step back toward the rim), then plays his man
    p.route('X4', 0.0, tc + 0.1, [(0.0, ('pt', at(-1.0, 0.95, S)))], avoid=['O4', 'O2'], name='close to the screen')
    p.route('X4', tc + 0.1, tc + 1.3, [(tc + 0.1, ('pt', at(-1.95, 1.05, S)))], avoid=['O4', 'O2', 'X2'], name='makes room')
    p.route('X4', tc + 1.3, arr + 1.8, [(tc + 1.3, ('man', 'O4', 'straight'))], avoid=['O4', 'O2', 'X2'], name='back to his man')
    c = p.lead_pass('O1', 'O2', arr - 0.03, style='chest', mark='p_wing')
    p.mark('catch', c)
    weak_side(p, c + 3.0)
    if shooter:
        p.act('O2', {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + 0.4)})
        p.shot('O2', r3(c + 0.42), three=True)
        p.claim(type='open', player='O2', at='shot', min=1.7, says='under vs a shooter: open three behind the screen')
        return reg(p, end=c + 2.6)
    triple(p, 'O2', c, 1.4)
    p.hold_to(c + 2.6)
    return reg(p, end=c + 3.0)



# ------------------------------------------------------------------------------------------------ chase variants (mistakes)
def chase_var(pid, title, mode):
    """mode 'blind': X2 watches the ball (losing sight), O2 catches open and shoots.
       mode 'overhelp': X4 shows and STAYS with the shooter (double), O4 pops open and shoots."""
    p = pindown(pid, title)
    ts = screen_down(p, 4.6 if mode == 'blind' else 3.7)
    tp = p.plant('O2', p.m['O2'].t)
    tc = max(tp, ts + 0.2)
    p.mark('cut', tc)
    arr = p.cut('O2', tc, UP, 'cut', name='pindown pop', tag='comes off the screen')
    if mode == 'blind':
        p.route('X2', 0.0, tc + 0.75, [(0.0, ('man', 'O2', 'pistol', 0.2)), (0.6, ('man', 'O2', 'ballwatch'))],
                avoid=['O2', 'O4'], name='watches the ball')
        p.mark('blind', 0.9)
        p.route('X2', tc + 0.75, arr + 2.4, [(tc + 0.75, ('hip', 'O2', 0.25, 0.3))], avoid=['O4', 'O2'],
                slow=[('O4', 1.2, 3.2, ts, 4.6)], name='too late', vmax=4.2, brake='O2', stop_at=2.05)
        x4_shadow(p, 0.0, tc + 0.4)
        p.route('X4', tc + 0.4, arr + 2.4, [(tc + 0.4, ('pt', at(-0.6, 1.05, S)))], avoid=['O4', 'O2', 'X2'], name='stays with his man')
        c = p.lead_pass('O1', 'O2', arr - 0.05, style='chest', mark='p_wing')
        p.mark('catch', c)
        p.act('O2', {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + 0.45)})
        p.shot('O2', r3(c + 0.45), three=True)
        p.claim(type='open', player='O2', at='shot', min=1.8, says='lost sight of the shooter: open three')
        weak_side(p, c + 2.8)
        return reg(p, end=c + 2.8)
    # overhelp
    p.call(ts - 0.5, 'X4', 'SCREEN LEFT!')
    p.route('X2', 0.0, arr - 0.25, [(0.0, ('man', 'O2', 'pistol', 0.2)), (tc + 0.08, ('hip', 'O2', 0.1, 0.25))],
            avoid=['O4', 'O2'], slow=[('O4', 1.2, 4.3, ts, 3.7)], name='chase over the top', k=55.0, amax=9.5, vmax=6.6, brake='O2', stop_at=1.2)
    p.route('X2', arr - 0.25, arr + 2.6, [(arr - 0.25, ('toward', 'O2', 1.1))], avoid=['O2', 'O4', 'X4'], name='on the shooter', k=22.0, brake='O2')
    x4_shadow(p, 0.0, tc + 0.35)
    p.route('X4', tc + 0.35, arr + 1.3, [(tc + 0.35, ('pt', at(1.0, 0.95, S))), (arr - 0.4, ('pt', at(-0.6, 1.3, W)))],
            avoid=['O4', 'O2', 'X2'], name='shows and stays (two on the shooter)')
    p.mark('stays', arr - 0.4)
    pop = (1.85, 5.75)
    t_pop = p.lmove('O4', 3.75, [pop], 'run', tag='pops open')
    p.mark('pop', 3.75)
    c = p.lead_pass('O1', 'O4', t_pop + 0.05, style='chest', mark='p_pop')
    p.route('X4', arr + 1.3, c + 0.3, [(arr + 1.3, ('pt', at(-0.75, 1.25, W)))], avoid=['O2', 'X2', 'O4'], name='still on the shooter')
    p.route('X4', c + 0.3, c + 2.8, [(c + 0.3, ('toward', 'O4', 1.0))], avoid=['O2', 'X2', 'O4'], name='too late', brake='O4', stop_at=1.1, vmax=3.8)
    p.mark('catch', c)
    p.act('O4', {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + 0.4)})
    p.shot('O4', r3(c + 0.4), three=False)
    p.claim(type='open', player='O4', at='shot', min=1.8, says='overhelp: the screener pops open')
    weak_side(p, c + 2.8)
    return reg(p, end=c + 2.8)


# ------------------------------------------------------------------------------------------------ curl
def curl(pid, title, bad=False):
    p = pindown(pid, title)
    ts = screen_down(p, 4.8 if not bad else 3.0)
    tp = p.plant('O2', p.m['O2'].t)
    tc = max(tp, ts + 0.2)
    p.mark('cut', tc)
    p.call(ts - 0.5, 'X4', 'SCREEN LEFT!')
    if not bad:
        # the curl is met: X2 on the hip around the screen, X4 bumps the curl (one step into his path), O2 flattens out
        path = CURL[:4] + [at(1.05, 1.55, S)]
        arr = p.cut('O2', tc, path, 'cut', name='curl', tag='curls around the screen')
        p.route('X2', 0.0, arr + 1.8, [(0.0, ('man', 'O2', 'pistol', 0.2)), (tc + 0.08, ('hip', 'O2', 0.1, 0.25))],
                avoid=['O4', 'O2', 'X4'], slow=[('O4', 1.2, 4.4, ts, 4.8)], name='trails the curl on his hip', k=40.0, amax=8.5, vmax=6.4,
                brake='O2', stop_at=0.95)
        x4_shadow(p, 0.0, tc + 0.3)
        bump = at(0.05, 2.15, S)
        p.route('X4', tc + 0.3, arr + 0.9, [(tc + 0.3, ('pt', bump))], avoid=['O4', 'O2', 'X2'], name='bumps the curl', brake='O2', stop_at=1.0)
        p.mark('bump', tc + 0.9)
        p.route('X4', arr + 0.9, arr + 1.8, [(arr + 0.9, ('man', 'O4', 'straight'))], avoid=['O4', 'O2', 'X2'], name='recovers')
        p.call(tc + 0.5, 'X4', 'CURL!')
        weak_side(p, arr + 1.8)
        p.hold_to(arr + 1.8)
        return reg(p, end=arr + 2.0)
    arr = p.cut('O2', tc, CURL[:5], 'cut', name='curl', tag='curls into the paint')
    p.lmove('O4', tc + 1.2, [(5.9, 2.45)], 'run', tag='steps out after the screen')
    # X2 cuts under (expects the pop to the wing) and loses him; X4 stays with his man
    p.route('X2', 0.0, arr + 2.6, [(0.0, ('man', 'O2', 'pistol', 0.2)), (tc + 0.1, ('via', [G, at(-0.2, -1.55, S)], ('pt', at(1.0, -1.2, S))))],
            avoid=['O4', 'O2', 'X4'], name='cuts under: loses the shooter', vmax=5.4)
    p.mark('lost', tc + 0.6)
    # the screener steps out after the screen and X4 goes with him: nobody bumps the curl, the paint is empty
    x4_shadow(p, 0.0, tc + 0.2)
    p.route('X4', tc + 0.2, arr + 2.6, [(tc + 0.2, ('man', 'O4', 'straight'))], avoid=['O4', 'O2', 'X2'], name='goes with his man: no bump')
    fin = (0.55, 2.05)
    t_top = next(w[0] for w in p.m['O2'].wp if w[0] > tc and math.hypot(w[1] - CURL[3][0], w[2] - CURL[3][1]) < 0.35)
    tcatch = p.catch_on_run('O2', t_top, fin, 1.9)
    c = p.lead_pass('O1', 'O2', tcatch, style='chest', mark='p_curl')
    p.layup('O2', c, finish=fin)
    p.claim(type='open', player='O2', at='p_curl_c', min=1.5, says='under on a curl: layup')
    p.route('X2', arr + 2.6, c + 2.4, [(arr + 2.6, ('pt', (1.6, 2.6)))], avoid=['O2', 'O4', 'X4'], name='too late')
    p.route('X5', 0.0, c + 0.3, [(0.0, ('man', 'O5', 'sag'))], avoid=['O5'], name='help side')
    p.route('X5', c + 0.3, c + 2.0, [(c + 0.3, ('pt', (-0.55, 2.35)))], avoid=['O2', 'O5'], name='late help')
    p.route('X1', 0.0, c + 2.0, [(0.0, ('man', 'O1', 'onball'))], avoid=['O1'], name='on the ball')
    p.route('X3', 0.0, c + 2.0, [(0.0, ('man', 'O3', 'sag'))], avoid=['O3'], name='help side')
    return reg(p, end=c + 2.4)


# ------------------------------------------------------------------------------------------------ fade
def fade(pid='e2al22-fade', title='E2AL-022 pindown fade: through the gap under the screen, stunt, controlled closeout'):
    p = pindown(pid, title)
    ts = screen_down(p, 4.4)
    tp = p.plant('O2', p.m['O2'].t)
    tc = max(tp, ts + 0.2)
    p.mark('cut', tc)
    p.call(ts - 0.5, 'X4', 'SCREEN LEFT!')
    up = p.cut('O2', tc, [FADE[0]], 'cut', name='comes up', tag='comes up: reads the high chase')
    p.plant('O2', up, 0.1)
    arr = p.cut('O2', p.m['O2'].t, FADE[1:], 'cut', name='fade', tag='fades to the corner')
    p.mark('fade', up)
    # X2 cheats over the top (expects the curl), then goes through the gap under the screen to the corner
    p.route('X2', 0.0, up + 0.25, [(0.0, ('man', 'O2', 'pistol', 0.2)), (tc + 0.05, ('pt', at(-0.35, 1.15, S)))],
            avoid=['O4', 'O2', 'X4'], name='chases high (expects the curl)', vmax=5.0)
    p.mark('high', up)
    co = (5.95, 2.35)
    p.route('X2', up + 0.25, arr + 2.0, [(up + 0.25, ('via', [G, (3.2, 2.2)], ('toward', 'O2', 1.0)))],
            avoid=['O4', 'O2', 'X4'], name='through the gap, under the screen', vmax=6.2, k=40, brake='O2', stop_at=1.05)
    p.mark('gap', up + 0.4)
    p.route('X4', 0.0, up + 0.1, [(0.0, ('pt', at(-0.95, -0.55, S)))], avoid=['O4', 'O2', 'X2'], name='close to the screen')
    stunt = at(0.1, -1.45, S)
    p.route('X4', up + 0.1, up + 1.0, [(up + 0.1, ('pt', stunt))], avoid=['O4', 'O2', 'X2'], name='stunts at the shooter', brake='O2', stop_at=1.0)
    p.mark('stunt', up + 0.4)
    p.route('X4', up + 1.0, arr + 2.0, [(up + 1.0, ('man', 'O4', 'straight'))], avoid=['O4', 'O2', 'X2'], name='recovers')
    p.call(up + 0.15, 'X4', 'FADE!')
    c = p.lead_pass('O1', 'O2', arr + 0.1, style='overhead', mark='p_corner', arc=3.2)
    p.mark('catch', c)
    triple(p, 'O2', c, 1.4)
    weak_side(p, c + 2.4)
    p.hold_to(c + 1.6)
    return reg(p, end=c + 2.4)


# ------------------------------------------------------------------------------------------------ top-lock
T_LOW = (4.75, 2.35)                   # the shooter waits on the low wing
S_T = (3.55, 4.45)                     # pindown screen for him
TL_SLOT = (1.35, 8.35)                 # O1 on the right slot


def toplock(pid, title, help_home=True):
    off = {'O1': TL_SLOT, 'O2': T_LOW, 'O3': LW, 'O4': O4_FROM, 'O5': LD}
    p = new(pid, title, off)
    from spacing import unit
    u = unit(T_LOW, S_T)
    lock = (r3(T_LOW[0] + u[0] * 0.95), r3(T_LOW[1] + u[1] * 0.95))
    place(p, 'X2', pistol(T_LOW, TL_SLOT, 1.0))
    place(p, 'X4', at(-0.9, 0.35, O4_FROM))
    place(p, 'X1', (1.2, 7.35))
    place(p, 'X3', man_spot(LW, TL_SLOT))
    place(p, 'X5', man_spot(LD, TL_SLOT))
    ts = p.set_screen('O4', S_T, 0.25, 'X2', 4.6, kind='pindown', cutter='O2', label='pindown')
    p.mark('set', ts)
    p.route('X2', 0.0, ts + 0.5, [(0.0, ('man', 'O2', 'pistol', 0.2)), (0.5, ('pt', lock))], avoid=['O2', 'O4'], name='top-lock: high side')
    p.mark('lock', 0.9)
    p.call(0.6, 'X2', 'TOP!')
    tb = r3(ts + 0.55)
    path = [(3.85, 1.35), (2.3, 1.0), (0.95, 1.05)]
    if help_home:
        path += [(-0.55, 1.0), (-2.95, 0.95)]      # V2 (3 s): the backdoor is taken away, so he clears out of the lane
        p.lmove('O5', tb + 0.6, [(-3.35, 2.6)], 'jog', tag='clears the block')
    arr = p.cut('O2', tb, path, 'cut', name='backdoor', tag='backdoor cut')
    p.mark('backdoor', tb)
    if help_home:
        home = (1.65, 2.75)
        p.route('X4', 0.0, tb, [(0.0, ('pt', home))], avoid=['O4', 'O2', 'X2'], name='stays home, near the rim')
        p.route('X4', tb, tb + 1.3, [(tb, ('pt', (0.8, 2.25)))], avoid=['O2', 'X2', 'O4'], name='meets the backdoor', brake='O2', stop_at=1.1)
        p.mark('help', tb + 0.3)
        p.call(tb + 0.1, 'X4', 'BACKDOOR!')
        p.route('X4', tb + 1.3, arr + 2.0, [(tb + 1.3, ('man', 'O4', 'straight'))], avoid=['O2', 'X2', 'O4'], name='back to his man')
        p.route('X2', ts + 0.5, arr + 2.0, [(ts + 0.5, ('pt', lock)), (tb + 0.12, ('hip', 'O2', 0.15, 0.0)), (arr - 0.3, ('man', 'O2', 'straight'))],
                avoid=['O2', 'O4', 'X4'], name='turns and recovers', k=50, amax=9.5, vmax=6.4, brake='O2', stop_at=1.0)
        p.mark('recover', tb + 1.2)
        weak_side(p, arr + 2.0, TL_SLOT)
        p.hold_to(arr + 2.0)
        return reg(p, end=arr + 2.3)
    # no help: X4 attached to his man up high; the lob / bounce to the rim is open
    p.route('X4', 0.0, arr + 2.0, [(0.0, ('man', 'O4', 'onball'))], avoid=['O4', 'O2', 'X2'], name='no help behind')
    p.route('X2', ts + 0.5, arr + 2.0, [(ts + 0.5, ('pt', lock)), (tb + 0.3, ('hip', 'O2', 0.3, 0.0))],
            avoid=['O2', 'O4'], name='beaten backdoor', vmax=5.6, brake='O2', stop_at=1.2)
    fin = (0.4, 1.5)                       # V2: with the capped (shorter) lob the catch is solved again (V1 (0.55, 1.6), 2.4)
    tcatch = p.catch_on_run('O2', tb + 0.3, fin, 2.45)
    c = p.lead_pass('O1', 'O2', tcatch, style='overhead', mark='p_bd', arc=3.1)
    p.layup('O2', c, finish=fin)
    p.claim(type='open', player='O2', at='p_bd_c', min=1.4, says='top-lock with no help: layup')
    weak_side(p, c + 2.0, TL_SLOT)
    return reg(p, end=c + 2.4)


# ------------------------------------------------------------------------------------------------ baseline (horizontal) screen
BL_O4 = (2.95, 1.6)                    # V2 (3 s, C-022-1): both bigs wait OUTSIDE the lane (short corners)
BL_O5 = (-2.95, 1.6)
BL_S = (0.25, 2.5)                     # in the lane, on X4's path (he plays the high side of his man)
BL_TOP = (-1.9, 8.55)
BL_RUN = 0.55                          # V2: O5 starts his run later (he is outside until then)
BL_CUT = [(1.5, 1.3), (0.3, 1.18), (-1.0, 1.35), (-2.2, 1.85), (-2.95, 2.05)]   # V2: the cut ends outside the lane


def baseline(pid, title, switch=True):
    off = {'O1': BL_TOP, 'O2': (5.25, 6.4), 'O3': LW, 'O4': BL_O4, 'O5': BL_O5}
    p = new(pid, title, off, roles={'O4': 'Cutter (big)', 'O5': 'Screener (big)', 'O3': 'Ball handler', 'O1': 'Top', 'O2': 'Right wing'})
    p.holder = 'O3'
    p.ball = []
    x4 = (1.75, 2.6)
    place(p, 'X4', x4)
    place(p, 'X5', pistol(BL_O5, LW, 0.95))
    place(p, 'X3', (-4.35, 5.95))
    place(p, 'X1', man_spot(BL_TOP, LW))
    place(p, 'X2', (2.45, 5.75))
    # V2 (3 s, C-022-1): O5 runs in from the short corner and arrives just in time (set ~1.64 s, as in V1, so the cut time
    # tc and every later event keep their V1 timing); he leaves the screen earlier so he is never 2.8 s in the lane
    t_off = 2.55 if switch else 2.75
    ts = p.set_screen('O5', BL_S, BL_RUN, 'X4', t_off, kind='baseline', cutter='O4', label='baseline', run='run')
    p.mark('set', ts)
    tc = r3(ts + 0.15)
    arr = p.cut('O4', tc, BL_CUT, 'cut', name='baseline cut', tag='cuts under the basket, off the screen')
    p.mark('cut', tc)
    p.route('X4', 0.0, tc, [(0.0, ('pt', x4))], avoid=['O4', 'O5'], name='guards the cutter (high side)')
    p.route('X5', 0.0, tc, [(0.0, ('man', 'O5', 'pistol', 0.2, 0.95))], avoid=['O5', 'O4', 'X4'], name='follows his man (high side)', k=26)
    p.route('X3', 0.0, arr + 2.6, [(0.0, ('pt', x1_spot(p, 'O3', away=(0.15, 3.75))))], avoid=['O3'], name='on the ball')
    p.route('X1', 0.0, arr + 2.5, [(0.0, ('pt', man_spot(BL_TOP, LW)))], avoid=['O1'], name='help')
    p.route('X2', 0.0, arr + 2.5, [(0.0, ('pt', (2.45, 5.75)))], avoid=['O2'], name='help side')
    if switch:
        p.call(ts - 0.4, 'X5', 'SWITCH!')
        p.mark('call', ts - 0.4)
        p.guard('X5', 'O4', tc + 0.2)
        p.guard('X4', 'O5', tc + 0.2)
        p.route('X5', tc, arr + 2.5, [(tc, ('pt', (-1.85, 2.85))), (arr - 0.4, ('man', 'O4', 'deny', 0.1))], avoid=['O4', 'O5', 'X4'],
                name='switch: takes the cutter', brake='O4', stop_at=0.95, k=26)
        out = (2.95, 2.15)                 # V2: after the switch the screener steps out of the lane (V1 sealed in the paint)
        p.lmove('O5', t_off, [out], 'run', tag='steps out of the lane')
        p.route('X4', tc, arr + 2.5, [(tc, ('pt', (1.0, 3.2))), (tc + 0.8, ('man', 'O5', 'pistol', 0.1, 0.95))], avoid=['O5', 'O4', 'X5'],
                name='switch: takes the screener', brake='O5', stop_at=0.95, k=26)
        p.hold_to(arr + 1.3)
        p.pass_('O3', 'O1', arr + 1.3, style='chest', mark='reverse')
        return reg(p, end=arr + 2.5)
    # mistake: no call, both defenders go with the cutter, the screener slips to the rim
    p.route('X5', tc, arr + 2.6, [(tc, ('pt', (-1.85, 2.85))), (arr - 0.4, ('man', 'O4', 'deny', 0.1))], avoid=['O4', 'O5', 'X4'],
            name='takes the cutter', brake='O4', stop_at=0.95, k=26)
    p.route('X4', tc, arr + 2.6, [(tc, ('via', [(0.95, 3.35), (-0.6, 3.3)], ('man', 'O4', 'straight')))], avoid=['O4', 'O5', 'X5'],
            name='fights over: also takes the cutter', slow=[('O5', 1.2, 3.6, ts, t_off)], k=30)
    slip = [(1.0, 3.6)]                    # V2: slips earlier, a step right of V1 (0.15, 3.75): X4's route over the top stays clear
    # V2: the slip starts as soon as both defenders have gone with the cutter (V1: arr - 0.2), so the screener's lane time
    # until the shot gesture stays under 2.8 s
    t_s = p.lmove('O5', t_off, slip, 'run', tag='slips: nobody has him')
    p.mark('slip', t_off)
    c = p.lead_pass('O3', 'O5', t_s + 0.05, style='chest', mark='p_slip')
    p.shot('O5', r3(c + 0.5), three=False)
    p.act('O5', {'type': 'shotready', 'face': 'rim', 'from': r3(c - 0.3), 'to': r3(c + 0.5)})
    p.claim(type='open', player='O5', at='shot', min=1.6, says='switch without communication: the screener is free')
    return reg(p, end=c + 2.6)


# ------------------------------------------------------------------------------------------------ stagger
# V2 (3 s, C-022-2): the low screen moves out of the lane in the same direction (V1 at(2.45, -0.15) = (1.93, 3.09), inside),
# the high screen moves up the same line so the two screens keep ~1.9 m between them, and the shooter catches a step
# higher (still behind the screen, beyond the arc). O2 starts on the block OUTSIDE the lane (V1 (0.75, 1.8), inside).
S1 = at(3.45, -0.3)                    # (2.78, 3.65)
S2 = at(5.3, 0.15)                     # (3.86, 5.22)
ST_W = at(7.6, 0.0)
ST_O2 = (2.75, 1.45)
ST_SELL = (1.9, 1.3)
STAG = [at(-0.45, -1.0, S1), at(0.35, -1.0, S1), at(-0.35, -1.02, S2), at(0.4, -1.0, S2), ST_W]


def stagger(pid='e2al22-stagger', title='E2AL-022 stagger: chase through both screens, low defender stays low, high defender shows'):
    off = {'O1': TOP, 'O2': ST_O2, 'O3': LW, 'O4': O4_FROM, 'O5': (1.55, 6.55)}
    p = new(pid, title, off, roles={'O5': 'Low screener', 'O4': 'High screener'})
    place(p, 'X2', pistol(ST_O2, TOP, 1.0))
    place(p, 'X4', at(-0.9, 0.35, O4_FROM))
    place(p, 'X5', at(-0.95, -0.2, (1.55, 6.55)))
    place(p, 'X1', (-0.3, 7.85))
    place(p, 'X3', man_spot(LW, TOP))
    t1 = p.set_screen('O5', S1, 0.2, 'X2', 4.6, kind='stagger low', cutter='O2', label='stagger1')
    t2 = p.set_screen('O4', S2, 0.35, 'X2', 4.8, kind='stagger high', cutter='O2', label='stagger2')
    p.walk('O2', 0.35, [ST_SELL], tag='walks his man in')
    tp = p.plant('O2', p.m['O2'].t)
    tc = r3(max(tp, t1 + 0.15, t2 - 0.1))
    p.mark('cut', tc)
    arr = p.cut('O2', tc, STAG, 'cut', name='stagger', tag='comes off both screens')
    p.call(t1 - 0.4, 'X5', 'STAGGER!')
    p.route('X2', 0.0, arr - 0.25, [(0.0, ('man', 'O2', 'pistol', 0.2)), (tc + 0.08, ('hip', 'O2', 0.1, 0.25))],
            avoid=['O4', 'O5', 'O2'], slow=[('O5', 1.2, 4.4, t1, 4.6), ('O4', 1.2, 4.4, t2, 4.8)], name='chases through both screens', k=55.0,
            amax=9.5, vmax=6.6, brake='O2', stop_at=1.2)
    p.route('X2', arr - 0.25, arr + 1.8, [(arr - 0.25, ('toward', 'O2', 1.1))], avoid=['O2', 'O4'], name='contests the catch', k=22.0, brake='O2')
    low = at(-0.55, 1.15, S1)
    p.route('X5', 0.0, arr + 1.8, [(0.0, ('man', 'O5', 'straight')), (t1 - 0.2, ('pt', low)), (arr + 0.3, ('man', 'O5', 'straight'))],
            avoid=['O5', 'O2', 'X2'], name='stays low: stops the curl')
    p.mark('low', t1 + 0.3)
    p.route('X4', 0.0, tc + 0.6, [(0.0, ('man', 'O4', 'straight')), (t2 - 0.2, ('pt', at(-1.0, 0.45, S2)))], avoid=['O4', 'O2', 'X2', 'X5'], name='close to the screen')
    show = at(0.9, 0.1, S2)                # V2: S2 moved up, so the show spot comes in (stays out of the O1 -> O2 passing lane)
    p.route('X4', tc + 0.6, arr + 1.8, [(tc + 0.6, ('pt', show)), (arr - 0.25, ('man', 'O4', 'straight'))], avoid=['O4', 'O2', 'X2', 'X5'],
            name='shows at the exit, recovers')
    p.mark('show', tc + 1.0)
    p.call(tc + 0.7, 'X4', 'SHOW!')
    c = p.lead_pass('O1', 'O2', arr - 0.05, style='chest', mark='p_wing')
    p.mark('catch', c)
    triple(p, 'O2', c, 1.4)
    p.route('X1', 0.0, c + 2.6, [(0.0, ('man', 'O1', 'onball'))], avoid=['O1'], name='on the ball')
    p.route('X3', 0.0, c + 2.6, [(0.0, ('man', 'O3', 'sag'))], avoid=['O3'], name='help side')
    p.hold_to(c + 2.4)
    return reg(p, end=c + 2.6)


# ------------------------------------------------------------------------------------------------ back screen
BW = (5.25, 6.35)
BS_O5 = (3.55, 1.85)


def back(pid, title, help_=True):
    off = {'O1': TOP, 'O2': BW, 'O3': LW, 'O4': (-6.7, 1.3), 'O5': BS_O5}
    p = new(pid, title, off, roles={'O5': 'Back screener', 'O2': 'Cutter', 'O4': 'Left corner'})
    x2 = pistol(BW, TOP, 0.95)
    place(p, 'X2', x2)
    place(p, 'X5', (2.6, 2.35))
    place(p, 'X1', (-0.3, 7.85))
    place(p, 'X3', man_spot(LW, TOP))
    place(p, 'X4', man_spot((-6.7, 1.3), TOP))
    from spacing import unit
    ur = unit(x2, RIM)
    B = (r3(x2[0] + ur[0] * 1.05), r3(x2[1] + ur[1] * 1.05))
    ts = p.set_screen('O5', B, 0.2, 'X2', 4.2, kind='back', cutter='O2', label='backscreen', run='run')
    p.mark('set', ts)
    p.walk('O2', 0.5, [(5.55, 6.85)], tag='sells: a step up')
    tp = p.plant('O2', max(p.m['O2'].t, ts + 0.1))
    tc = r3(tp)
    p.mark('cut', tc)
    p.route('X2', 0.0, tc + 0.05, [(0.0, ('man', 'O2', 'pistol', 0.2, 0.95))], avoid=['O2', 'O5'], name='one step off')
    p.route('X4', 0.0, 9.0, [(0.0, ('man', 'O4', 'sag'))], avoid=['O4'], name='help side')
    p.route('X3', 0.0, 9.0, [(0.0, ('man', 'O3', 'sag'))], avoid=['O3'], name='help side')
    if help_:
        path = [(5.05, 5.55), (4.25, 4.55)]
        arr = p.cut('O2', tc, path, 'cut', name='back cut', tag='cuts off the back screen')
        p.call(ts - 0.4, 'X5', 'BACK SCREEN!')
        p.mark('call', ts - 0.4)
        H = (3.05, 4.3)
        p.route('X5', 0.0, tc, [(0.0, ('man', 'O5', 'straight')), (ts - 0.2, ('pt', (2.75, 5.05)))], avoid=['O5', 'O2'], name='opens to the cut')
        p.route('X5', tc, arr + 0.6, [(tc, ('pt', H))], avoid=['O5', 'O2', 'X2'], name='steps into the cut: stops it', brake='O2', stop_at=1.05)
        p.mark('help', tc + 0.5)
        # the cut is stopped: O2 flattens to the right block, O5 pops to the top, X5 recovers (short closeout)
        blk = (3.15, 2.45)
        e2 = p.lmove('O2', arr + 0.15, [(3.75, 3.45), blk], 'run', tag='cut stopped: clears to the block')
        p.route('X2', tc + 0.05, e2 + 1.5, [(tc + 0.05, ('hip', 'O2', 0.15, 0.3)), (arr + 0.4, ('man', 'O2', 'straight'))],
                avoid=['O5', 'O2', 'X5'], slow=[('O5', 1.25, 3.2, ts, 4.2)], name='fights over, back to his man', k=48, vmax=6.2, brake='O2', stop_at=1.0)
        pop = (2.75, 7.45)
        tpop = p.lmove('O5', 4.25, [pop], 'run', tag='pops out')
        p.mark('pop', 4.25)
        p.route('X5', arr + 0.6, tpop + 2.0, [(arr + 0.6, ('toward', 'O5', 1.0))], avoid=['O2', 'X2', 'O5'], name='recovers to the screener', vmax=5.8,
                brake='O5', stop_at=1.05)
        p.mark('recover', arr + 0.7)
        c = p.lead_pass('O1', 'O5', tpop + 0.05, style='chest', mark='p_pop')
        p.mark('catch', c)
        triple(p, 'O5', c, 1.4)
        p.route('X1', 0.0, c + 2.2, [(0.0, ('pt', x1_spot(p)))], avoid=['O1'], name='on the ball')
        p.hold_to(c + 1.6)
        return reg(p, end=c + 2.2)
    # no call: X2 runs into the screen, X5 stays with his man, layup
    path = [(5.05, 5.55), (4.25, 4.55), (2.9, 3.35), (1.6, 2.55)]
    arr = p.cut('O2', tc, path, 'cut', name='back cut', tag='cuts off the back screen')
    p.route('X5', 0.0, tc + 3.0, [(0.0, ('man', 'O5', 'straight')), (ts - 0.2, ('pt', (2.5, 6.0)))], avoid=['O5', 'O2', 'X2'], name='no call: stays')
    p.route('X2', tc + 0.05, tc + 3.4, [(tc + 0.05, ('hip', 'O2', 0.25, 0.3))], avoid=['O5', 'O2'], slow=[('O5', 1.0, 0.6, ts, 4.2)],
            name='runs into the screen', vmax=6.0, brake='O2', stop_at=1.2)
    fin = (0.5, 2.0)
    tcatch = p.catch_on_run('O2', tc + 0.4, fin, 2.0)
    c = p.lead_pass('O1', 'O2', tcatch, style='chest', mark='p_cut')
    p.layup('O2', c, finish=fin)
    p.claim(type='open', player='O2', at='p_cut_c', min=1.4, says='nobody called the back screen: layup')
    p.route('X1', 0.0, c + 2.2, [(0.0, ('pt', x1_spot(p)))], avoid=['O1'], name='on the ball')
    return reg(p, end=c + 2.4)


if __name__ == '__main__':
    chase()
    under('e2al22-under', 'E2AL-022 pindown: going under against a non-shooter, meet him at the catch', False)
    under('e2al22-under-bad', 'E2AL-022 MISTAKE: going under against a shooter, open three behind the screen', True)
    chase_var('e2al22-blind', 'E2AL-022 MISTAKE: losing sight of the shooter', 'blind')
    chase_var('e2al22-overhelp', 'E2AL-022 MISTAKE: overhelping, the screener pops open', 'overhelp')
    curl('e2al22-curl', 'E2AL-022 curl: trail on the hip, the screener\'s defender bumps the curl')
    curl('e2al22-curl-bad', 'E2AL-022 MISTAKE: cutting under a curl, layup', bad=True)
    fade()
    toplock('e2al22-toplock', 'E2AL-022 top-lock with the help home: backdoor taken away, recover')
    toplock('e2al22-toplock-bad', 'E2AL-022 MISTAKE: top-lock with no help behind it, backdoor layup', help_home=False)
    baseline('e2al22-switch', 'E2AL-022 baseline screen: called switch')
    baseline('e2al22-noswitch', 'E2AL-022 MISTAKE: switching without communication, the screener is free', switch=False)
    stagger()
    back('e2al22-back', 'E2AL-022 back screen: call, help first, then recover')
    back('e2al22-back-bad', 'E2AL-022 MISTAKE: no communication on the back screen, layup', help_=False)
    json.dump(ALL, open(os.path.join(HERE, 'plays-index.json'), 'w'), indent=1)
    print('\n'.join(f"{k}: {v['duration']:.2f} s" for k, v in ALL.items()))
