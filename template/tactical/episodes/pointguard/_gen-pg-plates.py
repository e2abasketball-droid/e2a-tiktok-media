#!/usr/bin/env python3
"""THE POINT GUARD (Master Your Position EP01) - the 3D plates (owner brief 18 Dec 2026 11:38Z).
Plays: D drop / S show / H help / U under / L lead (one pick-and-roll possession), B break (3 v 2, full court), I iso (skills),
P protect (ball security), T transdef (full court, our team defends), O onball (our team defends).
Two camera families only (owner §3): A = PLAYER HEIGHT (pitch ~76, the eye of a player) and B = OVERHEAD / cenital
(pitch ~12, basket up). The three pick-and-roll reads share ONE overhead framing (cR) from the same play instant (owner §18).
Graphics follow the real events and tracks: GOLD = the protagonist / the read we teach, white = context, red lite rings only
on the defender whose decision creates the read, gold open-space discs where the defence opens the floor, dashed = passes,
solid = player movement (owner §17). Graphics appear when they help and leave when they stop helping.
  python3 tactical/episodes/pointguard/_gen-pg-plates.py --out /tmp/pg/plates.json --meta-out /tmp/pg/plates-meta.json [--clean] [--look2]
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pg_lib import (M, PL, GOLD, WHITE, RED, ALL, r3, key, pos, fixed, inv, ring, route, bpath, pin, episode, pts_at)  # noqa: E402
import pg_edit as ED  # noqa: E402

LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.92, 'fog': [44, 120]}
E = lambda xy: [round(-xy[0], 3), round(xy[1], 3)]          # coach frame -> engine frame
RIM = (0.0, 1.575, 3.05)
SAFE = (0.05, 0.05, 0.22, 0.25)          # titles above (<= ~420 px), white subtitles below (subY 1480)
SAFE_TOP = (0.05, 0.05, 0.25, 0.25)
PA = 76                                   # player-height pitch
CLOSE_YAW = float(__import__('os').environ.get('PG_CLOSE_YAW', '15'))
PB = 12                                   # overhead pitch
W = ED.wt
OFFS = ['O1', 'O2', 'O3', 'O4', 'O5']
DEFS = ['X1', 'X2', 'X3', 'X4', 'X5']


def screen_mark(p, fr, to):
    return {'type': 'screen', 'player': p, 'n': 2, 'flat': True, 'from': r3(fr), 'to': r3(to)}


def open_space(xy, fr, to, r=1.2, color=GOLD):
    return {'type': 'openSpace', 'at': E(xy), 'r': r, 'color': color, 'from': r3(fr), 'to': r3(to)}


def path(p, pts, fr, to, color=WHITE, dashed=True, width=0.1, draw=0.5, **kw):
    return {'type': 'route', 'player': p, 't0': 0.0, 't1': 0.0, 'pts': pts, 'color': color, 'dashed': dashed, 'width': width, 'draw': draw,
            'from': r3(fr), 'to': r3(to), **kw}


def P(pk, pid, t):
    q = pos(pk, pid, t)
    return (-q[0], q[1])                  # coach frame


def build(clean=False, look=None):
    shots, MAP, cur = [], [], [0.0]

    def add(sid, name, e0, e1, pk, rm, cam, ov3, scr=()):
        d = r3(e1 - e0)
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            assert b > a, (sid, a, b)
            s = (pb - pa) / (b - a)
            assert s == 0 or 0.2 <= s <= 1.2, ('speed', sid, round(s, 3))
        assert abs(rm[-1][0] - d) < 0.02, (sid, rm[-1][0], d)
        assert rm[-1][1] <= PL[pk]['duration'] + 1e-6, ('past the play end', sid, rm[-1][1], PL[pk]['duration'])
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': pk, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': [] if clean else ov3, 'screen': [] if clean else list(scr), 'sfx': []})
        MAP.append({'id': sid, 'edit': [r3(e0), r3(e1)], 'plate': r3(cur[0]), 'name': name, 'play': pk, 'remap': rm})
        cur[0] += d

    L = lambda rm, pt: r3(inv(rm, pt))
    H, D, S_, U, Ld = M['H'], M['D'], M['S'], M['U'], M['L']
    # the shared overhead framing of the whole pick-and-roll family (same instant, same camera in the three reads)
    cR = fixed('H', ALL, [2.8, 4.6, 6.6], yaw=0, pitch=PB, fov=44, safe=SAFE_TOP, dmin=9.0, extra=[RIM, (7.35, 1.3, 0.0), (-7.35, 1.3, 0.0)])
    # ------------------------------------------------------------ S1 HOOK A 0-1.55 player height: 1 at the top, 9 players moving
    e0, e1 = 0.0, 1.55
    d = r3(e1 - e0)
    rm = [[0, 1.05], [d, r3(1.05 + d)]]
    cA = fixed('H', ['O1', 'X1', 'O5', 'X5'], [1.0, 1.8, 2.6], yaw=0, pitch=PA, fov=40, safe=SAFE, dmin=6.0, extra=[RIM])
    cA0 = dict(cA, dist=r3(cA['dist'] * 0.86))
    add('s1', 'HOOK A (player height): 1 dribbles at the top, X1 in front, the other eight moving', e0, e1, 'H', rm,
        [key(0, cA0), key(d, cA, 'inOut')],
        [ring('O1', 0.05, d, GOLD, 1.05)])
    # ------------------------------------------------------------ S2 HOOK B 1.55-4.39 FREEZE, crane to overhead, four possible reads
    e0, e1 = 1.55, 4.39
    d = r3(e1 - e0)
    tf = 2.6
    rm = [[0, tf], [d, tf]]
    o1, o2, o4, o5 = P('H', 'O1', tf), P('H', 'O2', tf), P('H', 'O4', tf), P('H', 'O5', tf)
    k1 = 1.05
    add('s2', 'HOOK B (freeze -> overhead): THINK TWO MOVES AHEAD - drive / screen / shooter / cutter as thin possibilities', e0, e1, 'H', rm,
        [key(0, cA), key(k1, cR, 'inOut'), key(d, dict(cR, dist=r3(cR['dist'] * 0.97)))],
        [ring('O1', 0.0, d, GOLD, 1.1),
         path('O1', [E(o1), E((1.6, 8.6)), E((1.4, 4.6)), E((0.45, 2.3))], r3(k1 + 0.05), d, GOLD, True, 0.08, 0.35, label='DRIVE', labelSize=0.42),
         path('O1', [E(o1), E((o5[0] + 0.6, o5[1] + 1.0)), E((2.2, 8.4))], r3(k1 + 0.35), d, GOLD, True, 0.08, 0.35, label='SCREEN', labelSize=0.42),
         path('O1', [E(o1), E(o2)], r3(k1 + 0.65), d, GOLD, True, 0.07, 0.35, label='SHOOTER', labelSize=0.42),
         path('O4', [E(o4), E((-3.2, 4.6)), E((-1.0, 2.4))], r3(k1 + 0.95), d, WHITE, True, 0.07, 0.35),
         path('O1', [E(o1), E((-1.6, 3.4))], r3(k1 + 1.05), d, GOLD, True, 0.07, 0.35, label='CUTTER', labelSize=0.42)],
        scr=[])
    # ------------------------------------------------------------ S3 SCAN 4.39-10.84 slow motion: up the floor, head up
    e0, e1 = 4.39, 10.84
    d = r3(e1 - e0)
    rm = [[0, 0.15], [d, 2.7]]
    # pitch 64 (not PA): at player height from behind 1 the camera sat past the half-court line (dark void in the lower half)
    cS0 = fixed('H', ['O1', 'X1'], [0.15, 0.5], yaw=0, pitch=64, fov=40, safe=SAFE, dmin=5.0, extra=[RIM, (5.5, 2.0, 0.0), (-5.5, 2.0, 0.0)])
    cS1 = fixed('H', ALL, [1.4, 2.0], yaw=0, pitch=40, fov=42, safe=SAFE_TOP, dmin=8.0, extra=[RIM])
    tm, th, tc = r3(W('teammates') - e0), r3(W('help') - e0), r3(W('shot') - e0)
    add('s3', 'SCAN (slow motion): head up over half court - the defender, the big, the help, the shooters, the clock', e0, e1, 'H', rm,
        [key(0, cS0), key(r3(tm - 0.9), dict(cS0, dist=r3(cS0['dist'] * 1.06))), key(r3(tm + 0.3), cS1, 'inOut'), key(d, dict(cS1, dist=r3(cS1['dist'] * 0.96)))],
        [ring('O1', 0.0, d, GOLD, 1.05), ring('X1', 0.6, r3(tm - 0.2), WHITE, 1.0),
         *[ring(o, r3(tm + 0.08 * i), d, WHITE, 0.95) for i, o in enumerate(['O2', 'O3', 'O4', 'O5'])],
         ring('X5', r3(th - 0.1), d, RED, 1.0), ring('X3', r3(th + 0.1), d, RED, 1.0),
         open_space((-3.0, 3.1), r3(th), r3(tc + 0.3), 1.3, RED)],
        scr=[pin('X1', 'X1', 0.8, r3(tm - 0.25), tone='tag'),
             *[pin(o, o[1], r3(tm + 0.1 + 0.08 * i), r3(th + 0.6), tone='tag') for i, o in enumerate(['O2', 'O3', 'O4', 'O5'])],
             pin('X3', 'HELP', r3(th + 0.15), d, tone='tagRed'), pin('X5', 'BIG', r3(th), d, tone='tagRed')])
    # ------------------------------------------------------------ S4 PUSH 10.84-16.75 3 v 2 (full court, overhead family, high)
    e0, e1 = 10.84, 16.75
    d = r3(e1 - e0)
    B = M['B']
    rm = [[0, 0.6], [d, r3(0.6 + d * 1.16)]]
    cB0 = fixed('B', ['O1', 'O2', 'O3', 'X1', 'X2', 'O4'], [0.6, 1.6], yaw=0, pitch=30, fov=46, safe=SAFE_TOP, dmin=10.0, dmax=70.0)
    cB1 = fixed('B', ['O1', 'O2', 'O3', 'X1', 'X2'], [3.6, 4.6, 6.0], yaw=0, pitch=PB + 6, fov=44, safe=SAFE_TOP, dmin=9.0, dmax=70.0, extra=[RIM])
    tk, tl = L(rm, B['kick']), L(rm, B['layup'])
    add('s4', 'PUSH (overhead, high): outlet, 1 pushes the middle, 2 and 3 fill the wings, X1 stops the ball, kick to 3, layup', e0, e1, 'B', rm,
        [key(0, cB0), key(r3(tk - 1.2), cB1, 'inOut'), key(d, dict(cB1, dist=r3(cB1['dist'] * 0.97)))],
        [ring('O1', 0.0, r3(tk + 0.4), GOLD, 1.05), ring('O2', 0.6, r3(tk), WHITE, 0.95), ring('O3', 0.6, d, WHITE, 0.95),
         ring('X1', r3(tk - 1.6), r3(tk + 0.3), RED, 1.0), ring('X2', r3(tk - 1.6), r3(tk + 0.5), RED, 1.0),
         route('O2', 1.4, 4.4, 0.4, r3(tk + 0.2), WHITE, False, 0.11, 30.0), route('O3', 1.6, 5.0, 0.4, r3(tk + 0.6), WHITE, False, 0.11, 30.0),
         bpath('O1', 'O3', r3(tk - 0.05), r3(tk + 0.9), GOLD, 0.35), ring('O3', r3(tk + 0.6), d, GOLD, 1.05)],
        scr=[pin('O1', '3 v 2', r3(tk - 2.0), r3(tk - 0.2), tone='mark')])
    # ------------------------------------------------------------ S5 ORGANIZE 16.75-19.75 (overhead): no advantage, slow down, 5 comes up
    e0, e1 = 16.75, 19.75
    d = r3(e1 - e0)
    rm = [[0, 1.25], [d, 2.75]]
    add('s5', 'ORGANIZE (overhead): five defenders set, 1 slows down, keeps the ball alive, 5 comes up to screen', e0, e1, 'S', rm,
        [key(0, dict(cR, dist=r3(cR['dist'] * 1.04))), key(d, cR, 'inOut')],
        [ring('O1', 0.0, d, GOLD, 1.05), *[ring(x, r3(0.15 + 0.06 * i), r3(d - 0.3), WHITE, 0.9) for i, x in enumerate(DEFS)],
         route('O5', 1.0, 2.82, 0.6, d, WHITE, False, 0.11, 30.0)],
        scr=[pin('O5', 'BALL SCREEN', r3(d - 1.2), d, tone='mark')])
    # ------------------------------------------------------------ S6 PNR 19.75-22.8 (overhead, cR): the screen; three defenders decide
    e0, e1 = 19.75, 22.8
    d = r3(e1 - e0)
    rm = [[0, 2.55], [1.9, 2.95], [d, 2.95]]
    tch = r3(W('choose') - e0)
    add('s6', 'MAKE THE DEFENSE CHOOSE (overhead, the shared framing): the screen is set, X1 / X5 / X3 will decide the read', e0, e1, 'H', rm,
        [key(0, cR), key(d, dict(cR, dist=r3(cR['dist'] * 0.98)), 'inOut')],
        [ring('O1', 0.0, d, GOLD, 1.05), screen_mark('O5', 0.25, d),
         ring('X1', r3(tch - 0.5), d, RED, 1.0), ring('X5', r3(tch - 0.3), d, RED, 1.0), ring('X3', r3(tch - 0.1), d, RED, 1.0)],
        scr=[pin('O5', 'BALL SCREEN', 0.3, r3(tch - 0.6), tone='mark'),
             pin('X1', 'X1', r3(tch - 0.5), d, tone='tagRed'), pin('X5', 'X5', r3(tch - 0.3), d, tone='tagRed'), pin('X3', 'X3', r3(tch - 0.1), d, tone='tagRed')])
    # ------------------------------------------------------------ S7 READ A 22.8-26.4 DROP: attack the space, pull-up
    e0, e1 = 22.8, 26.4
    d = r3(e1 - e0)
    rm = [[0, 2.8], [d, r3(2.8 + d * 0.9)]]
    ts, tsh = L(rm, D['SPACE']), L(rm, D['shot'])
    add('s7', 'READ A (overhead, cR): X5 drops with the roller, X1 trails: 1 attacks the space, balanced pull-up', e0, e1, 'D', rm,
        [key(0, cR), key(d, dict(cR, dist=r3(cR['dist'] * 0.97)), 'inOut')],
        [ring('O1', 0.0, d, GOLD, 1.05), screen_mark('O5', 0.0, r3(L(rm, D['ballscreen_hit']) + 0.5)),
         ring('X5', r3(W('big') - e0), r3(tsh + 0.4), RED, 1.0), open_space((1.9, 7.3), r3(W('stays') - e0), r3(tsh), 1.25),
         route('O1', D['TURN_CORNER'] - 0.6, D['shot'], 0.3, d, GOLD, False, 0.13, 30.0)],
        scr=[pin('X5', 'DROP', r3(W('back') - e0), r3(tsh), tone='tagRed')])
    # ------------------------------------------------------------ S8 READ B 26.4-30.25 SHOW: pocket pass to the roller
    e0, e1 = 26.4, 30.25
    d = r3(e1 - e0)
    rm = [[0, 2.8], [d, r3(2.8 + d * 1.0)]]
    tpk, tpc = L(rm, S_['pocket']), L(rm, S_['pocket_c'])
    add('s8', 'READ B (overhead, cR): X5 steps up to contain, 5 rolls behind him: pocket pass, catch, layup', e0, e1, 'S', rm,
        [key(0, cR), key(d, dict(cR, dist=r3(cR['dist'] * 0.97)), 'inOut')],
        [ring('O1', 0.0, r3(tpk + 0.3), GOLD, 1.0), screen_mark('O5', 0.0, r3(L(rm, S_['ballscreen_hit']) + 0.4)),
         ring('X5', r3(W('steps') - e0 - 0.1), r3(tpc), RED, 1.0), open_space((0.6, 5.0), r3(W('steps') - e0 + 0.3), r3(tpc), 1.2),
         route('O5', S_['ROLL'], S_['layup'], 0.3, d, WHITE, False, 0.12, 30.0),
         bpath('O1', 'O5', r3(tpk - 0.05), r3(tpc + 0.5), GOLD, 0.35), ring('O5', r3(tpk - 0.2), d, GOLD, 1.05)],
        scr=[pin('X5', 'STEPS UP', r3(W('steps') - e0), r3(tpk), tone='tagRed')])
    # ------------------------------------------------------------ S9 READ C 30.25-34.8 HELP: skip to the weak-side corner
    e0, e1 = 30.25, 34.8
    d = r3(e1 - e0)
    rm = [[0, 2.8], [d, r3(2.8 + d * 1.14)]]
    tsk, tcc, tsh = L(rm, H['skip']), L(rm, H['CORNER_CATCH']), L(rm, H['shot'])
    add('s9', 'READ C (overhead, cR): X3 leaves the weak-side corner to tag the roller; 4 holds the 45; skip to 3: corner three', e0, e1, 'H', rm,
        [key(0, cR), key(d, dict(cR, dist=r3(cR['dist'] * 0.98)), 'inOut')],
        [ring('O1', 0.0, r3(tsk + 0.3), GOLD, 1.0), screen_mark('O5', 0.0, r3(L(rm, H['ballscreen_hit']) + 0.4)),
         ring('X3', r3(W('weak-side') - e0 - 0.1), r3(tcc), RED, 1.0),
         route('X3', H['WEAK_SIDE_HELP'], H['SKIP_PASS'], 0.0, r3(tcc), RED, False, 0.12, 30.0),
         ring('O4', r3(tsk - 0.2), r3(tsh), WHITE, 0.9),
         open_space((-6.55, 1.5), r3(W('helps') - e0), r3(tcc + 0.2), 1.2),
         bpath('O1', 'O3', r3(tsk - 0.05), r3(tcc + 0.4), GOLD, 0.35), ring('O3', r3(W('open') - e0 - 0.2), d, GOLD, 1.05)],
        scr=[pin('X3', 'HELP', r3(W('helps') - e0), r3(tsk), tone='tagRed'), pin('O4', 'EXTRA PASS', r3(tsk - 0.2), r3(tcc), tone='tag')])
    # ------------------------------------------------------------ S10 THREAT A 34.8-37.6 (player height): X1 under -> pull-up three
    e0, e1 = 34.8, 37.6
    d = r3(e1 - e0)
    rm = [[0, 2.6], [d, r3(2.6 + d * 0.92)]]
    tsh = L(rm, U['shot'])
    cU = fixed('U', ['O1', 'X1', 'O5', 'X5'], [2.8, 3.6, 4.1], yaw=-12, pitch=PA, fov=40, safe=SAFE, dmin=5.5, extra=[RIM])
    add('s10', 'BE A THREAT (player height): X1 goes under the screen and concedes the shot: 1 rises for a pull-up three', e0, e1, 'U', rm,
        [key(0, dict(cU, dist=r3(cU['dist'] * 1.04))), key(d, dict(cU, dist=r3(cU['dist'] * 0.94)), 'inOut')],
        [ring('O1', 0.0, d, GOLD, 1.05), ring('X1', 0.6, r3(tsh + 0.2), RED, 1.0), screen_mark('O5', 0.0, 1.2)],
        scr=[pin('X1', 'UNDER', 0.9, r3(tsh), tone='tagRed')])
    # ------------------------------------------------------------ S11 THREAT B 37.6-39.8 (player height): two on the ball -> 5 is open
    e0, e1 = 37.6, 39.8
    d = r3(e1 - e0)
    rm = [[0, 3.55], [d, r3(3.55 + d * 0.9)]]
    tp1, tp1c = L(rm, Ld['p1']), L(rm, Ld['p1_c'])
    cL = fixed('L', ['O1', 'X1', 'X5', 'O5'], [3.6, 4.4, 5.4], yaw=-8, pitch=PA, fov=40, safe=SAFE, dmin=5.5)
    add('s11', 'CREATE ADVANTAGES (player height): X1 and X5 both jump the shooter - 5 is open on the short roll', e0, e1, 'L', rm,
        [key(0, cL), key(d, dict(cL, dist=r3(cL['dist'] * 0.95)), 'inOut')],
        [ring('O1', 0.0, d, GOLD, 1.05), ring('X1', 0.2, r3(tp1c), RED, 1.0), ring('X5', 0.2, r3(tp1c), RED, 1.0),
         bpath('O1', 'O5', r3(tp1 - 0.05), r3(tp1c + 0.5), GOLD, 0.35), ring('O5', r3(tp1 - 0.1), d, WHITE, 1.0)],
        scr=[pin('X5', '2 ON THE BALL', 0.3, r3(tp1), tone='tagRed')])
    # ------------------------------------------------------------ S12 SKILLS montage (player height, close) 39.8-45.1
    I_, Pp = M['I'], M['P']
    cuts = [(39.8, r3(W('change') - 0.12)), (r3(W('change') - 0.12), r3(W('shoot') - 0.12)), (r3(W('shoot') - 0.12), r3(W('protect') - 0.12)), (r3(W('protect') - 0.12), 45.1)]
    srcs = [('I', 0.35, ['O1', 'X1'], -18, 'BOTH HANDS: left hand going left, crossover to the right hand'),
            ('I', 1.55, ['O1', 'X1'], 16, 'CHANGE OF PACE: hesitation, X1 rises, burst past his hip'),
            ('I', 3.0, ['O1', 'X1'], 32, 'PULL-UP: two-foot stop, balanced jumper'),
            ('P', 0.5, ['O1', 'X1'], -20, 'BALL SECURITY: body between the ball and the pressure, retreat, safe outlet')]
    for j, ((e0, e1), (pk, p0, ids, yaw, name)) in enumerate(zip(cuts, srcs)):
        d = r3(e1 - e0)
        sp = min(1.15, (PL[pk]['duration'] - 0.2 - p0) / d)
        rm = [[0, p0], [d, r3(p0 + d * sp)]]
        cK = fixed(pk, ids, [p0, p0 + d * sp * 0.5, p0 + d * sp], yaw=yaw, pitch=PA + 2, fov=36, safe=SAFE, dmin=4.2,
                   extra=())
        ov = [ring('O1', 0.0, d, GOLD, 1.05)]
        if pk == 'P':
            ov += [ring('X1', 0.0, r3(L(rm, Pp['outlet'])), RED, 1.0), bpath('O1', 'O4', r3(L(rm, Pp['outlet']) - 0.05), d, GOLD, 0.35)]
        add(f's12{"abcd"[j]}', name, e0, e1, pk, rm, [key(0, cK), key(d, dict(cK, dist=r3(cK['dist'] * 0.95)), 'inOut')], ov)
    # ------------------------------------------------------------ S13 DEFENSE 45.1-51.0 (our team in the navy kit = X ids)
    O_, T_ = M['O'], M['T']
    e0, e1 = 45.1, r3(W('communicate') - 0.15)
    d = r3(e1 - e0)
    rm = [[0, 0.1], [d, r3(0.1 + d * 0.95)]]
    cO = fixed('O', ['O1', 'X1'], [0.1, 0.9, 1.6], yaw=0, pitch=PA, fov=38, safe=SAFE, dmin=5.0, extra=[RIM])
    add('s13a', 'CONTAIN (player height, behind the ball handler): X1 slides, cuts off the drive, keeps his distance', e0, e1, 'O', rm,
        [key(0, cO), key(d, dict(cO, dist=r3(cO['dist'] * 0.96)), 'inOut')],
        [ring('X1', 0.0, d, GOLD, 1.05)])
    e0, e1 = e1, 48.65
    d = r3(e1 - e0)
    p0 = rm[-1][1]
    rm = [[0, p0], [d, r3(min(O_['swing'] + 0.2, p0 + d * 1.15))]]
    sp = (rm[-1][1] - p0) / d
    assert 0.2 <= sp <= 1.2, sp
    cO2 = fixed('O', ['O1', 'X1', 'O5', 'X5'], [p0, p0 + 1.0, rm[-1][1]], yaw=0, pitch=PA - 4, fov=40, safe=SAFE, dmin=5.5, extra=[RIM])
    tcall = L(rm, O_['COMMUNICATE'])
    add('s13b', 'COMMUNICATE (player height): X1 calls the screen, X5 answers and shows, X1 goes over: together', e0, e1, 'O', rm,
        [key(0, cO), key(1.0, cO2, 'inOut'), key(d, cO2)],
        [ring('X1', 0.0, d, GOLD, 1.05), ring('X5', r3(tcall + 0.2), d, WHITE, 1.0), screen_mark('O5', r3(max(0.0, L(rm, O_['ballscreen']) - 0.1)), d)],
        scr=[pin('X1', 'SCREEN LEFT!', r3(max(0.05, tcall)), r3(tcall + 1.0), tone='mark'), pin('X5', 'I GOT YOU!', r3(tcall + 0.45), r3(tcall + 1.4), tone='tag')])
    e0, e1 = 48.65, 51.0
    d = r3(e1 - e0)
    rm = [[0, 0.1], [d, r3(0.1 + d * 1.15)]]
    cT0 = fixed('T', ['O1', 'X1', 'X2', 'X3', 'X4', 'X5'], [0.1, 0.8], yaw=0, pitch=34, fov=46, safe=SAFE_TOP, dmin=10.0, dmax=70.0)
    cT1 = fixed('T', ALL, [2.0, 2.8], yaw=0, pitch=PB + 8, fov=46, safe=SAFE_TOP, dmin=10.0, dmax=70.0, extra=[RIM])
    add('s13c', 'TRANSITION (overhead, high): turnover - X1 sprints back first and stops the ball, the other four sprint to the paint', e0, e1, 'T', rm,
        [key(0, cT0), key(d, cT1, 'inOut')],
        [ring('X1', 0.0, d, GOLD, 1.05), *[route(x, 0.25, 3.0, 0.15, d, WHITE, False, 0.1, 30.0) for x in ('X2', 'X3', 'X4', 'X5')],
         route('X1', 0.1, T_['STOP_THE_BALL'], 0.1, d, GOLD, False, 0.12, 30.0)],
        scr=[pin('X1', 'BALL!', r3(L(rm, T_['STOP_THE_BALL']) - 0.6), d, tone='mark')])
    # ------------------------------------------------------------ S14 LEAD 51.0-59.95 (overhead): two on the ball -> 3 passes -> three
    e0, e1 = 51.0, 59.95
    d = r3(e1 - e0)
    rm = [[0, 2.55], [d, r3(2.55 + d * 0.99)]]
    t1, t1c, t2, t2c, t3, t3c, tsh = (L(rm, Ld[k]) for k in ('p1', 'p1_c', 'p2', 'p2_c', 'p3', 'p3_c', 'shot'))
    cLd = fixed('L', ALL, [3.0, 5.5, 8.4], yaw=0, pitch=PB, fov=44, safe=SAFE_TOP, dmin=9.0, extra=[RIM, (-7.75, 1.3, 0.0)])
    add('s14', 'MAKE EVERYONE BETTER (overhead): 1 draws two, short roll, 4 v 3, X4 steps in, 5 -> 4, X3 flies out, extra pass -> 3 scores', e0, e1, 'L', rm,
        [key(0, cR), key(1.4, cLd, 'inOut'), key(d, dict(cLd, dist=r3(cLd['dist'] * 0.97)))],
        [ring('O1', 0.0, d, GOLD, 1.05), screen_mark('O5', 0.1, r3(L(rm, Ld['ballscreen_hit']) + 0.5)),
         ring('X1', 1.2, r3(t1c + 0.3), RED, 1.0), ring('X5', 1.3, r3(t1c + 0.3), RED, 1.0),
         bpath('O1', 'O5', r3(t1 - 0.05), r3(tsh + 1.0), GOLD, 0.35),
         ring('X4', r3(t1c - 0.1), r3(t2c), RED, 1.0), bpath('O5', 'O4', r3(t2 - 0.05), r3(tsh + 1.0), GOLD, 0.35),
         ring('X3', r3(t2), r3(t3c), RED, 1.0), bpath('O4', 'O3', r3(t3 - 0.05), r3(tsh + 1.0), GOLD, 0.35),
         ring('O3', r3(t3 - 0.2), d, GOLD, 1.05)],
        scr=[pin('X5', '2 ON THE BALL', 1.4, r3(t1), tone='tagRed'), pin('O4', 'EXTRA PASS', r3(t3 - 0.15), r3(t3c + 0.3), tone='tag')])
    # ------------------------------------------------------------ S15 CLOSE 59.95-64.0 (player height): recognition, then the end card
    e0, e1 = 59.95, ED.DUR
    d = r3(e1 - e0)
    p0 = 9.25
    rm = [[0, p0], [2.0, r3(p0 + 2.0 * 0.8)], [d, r3(p0 + 2.0 * 0.8)]]
    cE = fixed('L', ['O1', 'O5', 'O4', 'O3'], [9.3, 10.4], yaw=CLOSE_YAW, pitch=PA, fov=40, safe=(0.05, 0.05, 0.3, 0.3), dmin=6.0, extra=[RIM])
    add('s15', 'CLOSE (player height): teammates recognise each other; freeze under MAKE EVERYONE BETTER + logo + CTA', e0, e1, 'L', rm,
        [key(0, dict(cE, dist=r3(cE['dist'] * 1.05))), key(2.0, cE, 'inOut'), key(d, dict(cE, dist=r3(cE['dist'] * 1.02)))],
        [ring('O1', 0.0, d, GOLD, 1.05)])
    dur = r3(cur[0])
    props = {'episode': episode(shots, dur, 'e2a-pg-plates', 'THE POINT GUARD (3D plates)', look=look)}
    return props, {'duration': dur, 'map': MAP}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta-out')
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--look2', action='store_true')
    a = ap.parse_args()
    props, meta = build(a.clean, LOOK2 if a.look2 else None)
    json.dump(props, open(a.out, 'w'))
    if a.meta_out:
        json.dump(meta, open(a.meta_out, 'w'), indent=1)
    print(meta['duration'], [(m['id'], m['edit']) for m in meta['map']])
