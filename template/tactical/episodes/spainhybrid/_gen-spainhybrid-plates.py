#!/usr/bin/env python3
"""E2A FILM BREAKDOWN - SPAIN PICK & ROLL: the 3D plates (Tactical3D, look2) for Version A (hybrid) and Version B (original).
Plays: R = spr-real (the real possession = OPTION A roller), S = spr-shooter (OPTION B pop, theoretical, same start).
Play time == clip time of the real broadcast (see plays_spainhybrid.py), so the 3D can pick up the real footage on the same instant.
Cameras: BROADCAST (the real camera, fitted to the clip's court homography at frame 55: tools/film_breakdown/fbk_camera.py ->
broadcast-fit.json; used for the match cut and for Version B's "real" acts), OVERHEAD (pitch 12, basket up: alignment, both
options from the same frame, recap) and PLAYER HEIGHT (pitch ~74: the back screen in slow motion).
Graphics: GOLD = the attacker who matters now, white = secondary path / pop, RED lite ring = the defender whose decision
creates the read. Each act one visual idea; the roll arrow (solid gold) and the pop arrow (dashed white) look different.
  python3 tactical/episodes/spainhybrid/_gen-spainhybrid-plates.py --out /tmp/sp/plates.json --meta-out /tmp/sp/plates-meta.json \
      --bc /tmp/sp/fit/broadcast-fit.json [--look2] [--clean]
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from spainhybrid_lib import (M, GOLD, WHITE, RED, ALL, r3, key, pos, fixed, inv, ring, route, bpath, pin, focus, episode)  # noqa: E402
import spainhybrid_edit as SE  # noqa: E402

LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.92}
E = lambda xy: [round(-xy[0], 3), round(xy[1], 3)]          # coach frame -> engine frame
RIM = (0.0, 1.575, 3.05)
R, S = M['R'], M['S']
SAFE = (0.05, 0.05, 0.19, 0.23)
SAFE_TOP = (0.05, 0.05, 0.24, 0.23)
PA, PB = 74, 12
FORK_PT = 2.3                     # last instant where the real possession and the theoretical read are identical
POP_SPOT = (-1.95, 9.05)
ROLL_SPOT = (0.55, 2.0)


def screen_mark(p, fr, to):
    return {'type': 'screen', 'player': p, 'n': 2, 'flat': True, 'from': r3(fr), 'to': r3(to)}


def open_space(xy, fr, to, r=1.2, color=GOLD):
    return {'type': 'openSpace', 'at': E(xy), 'r': r, 'color': color, 'from': r3(fr), 'to': r3(to)}


def path(p, pts, fr, to, color=WHITE, dashed=True, width=0.1, draw=0.5, **kw):
    return {'type': 'route', 'player': p, 't0': 0.0, 't1': 0.0, 'pts': pts, 'color': color, 'dashed': dashed, 'width': width, 'draw': draw,
            'from': r3(fr), 'to': r3(to), **kw}


def fork_arrows(pk, pt, fr, to, labels=True):
    o5, o2 = pos(pk, 'O5', pt), pos(pk, 'O2', pt)
    a = path('O5', [[r3(o5[0]), r3(o5[1])], E(ROLL_SPOT)], fr, to, GOLD, False, 0.13, 0.4, **({'label': 'A', 'labelSize': 0.55} if labels else {}))
    b = path('O2', [[r3(o2[0]), r3(o2[1])], E(POP_SPOT)], r3(fr + 0.25), to, WHITE, True, 0.11, 0.4, **({'label': 'B', 'labelSize': 0.55} if labels else {}))
    return [a, b]


def build(bc, clean=False, look=None):
    shots, MAP, cur = [], [], [0.0]

    def add(sid, name, d, pk, rm, cam, ov3, scr=(), use='AB'):
        d = r3(d)
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            assert b > a, (sid, a, b)
            s = (pb - pa) / (b - a)
            assert s == 0 or 0.2 <= s <= 1.2, ('speed', sid, round(s, 3))
        assert abs(rm[-1][0] - d) < 0.02, (sid, rm[-1][0], d)
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': pk, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': [] if clean else ov3, 'screen': [] if clean else list(scr), 'sfx': []})
        MAP.append({'id': sid, 'plate': r3(cur[0]), 'dur': d, 'name': name, 'play': pk, 'remap': rm, 'use': use, 'camera': cam})
        cur[0] += d

    L = lambda rm, pt: r3(inv(rm, pt))
    BC = dict(bc['orbit'], type='orbit')
    # Version B broadcast camera: same side and height as the real camera, framed for 9:16 (players bigger)
    cBB = fixed('R', ['O1', 'O5', 'O2', 'X1', 'X5', 'X2'], [0.6, 1.2, 1.833], yaw=BC['yaw'], pitch=PA - 8, fov=34, safe=SAFE_TOP, dmin=6.0, dmax=19.0)
    cBP = fixed('R', ['O1', 'O5', 'O2', 'X5', 'X2'], [1.9, 2.75, 3.3, 4.2], yaw=BC['yaw'], pitch=PA - 8, fov=34, safe=SAFE_TOP, dmin=6.0, dmax=19.0, extra=[RIM])
    KEY = ['O1', 'O5', 'O2', 'X1', 'X5', 'X2']
    cOV = fixed('R', KEY, [0.9, 1.5, 1.85, 2.3], yaw=0, pitch=PB, fov=40, safe=SAFE_TOP, dmin=7.0, extra=[RIM])
    cOV2 = fixed('R', KEY + ['X3'], [2.3, 3.3, 4.4], yaw=0, pitch=PB, fov=40, safe=SAFE_TOP, dmin=7.0, extra=[RIM, (-POP_SPOT[0], POP_SPOT[1], 0.0)])
    # ------------------------------------------------ B only: HOOK in 3D (real possession, broadcast side), held on the last frame by the edit
    rm = [[0, 0.0], [1.9, 1.833], [1.967, 1.833]]
    add('b_hook', 'B HOOK (3D broadcast side): ball screen at real speed, frozen on the instant before the back screen', 1.967, 'R', rm,
        [key(0, cBB), key(1.967, dict(cBB, dist=r3(cBB['dist'] * 0.97)), 'inOut')],
        [ring('O2', 1.6, 1.967, GOLD, 1.05), focus('O2', 1.6, 1.967, 430, 0.38)], scr=[pin('O2', '#10', 1.6, 1.967, tone='mark')], use='B')   # frozen into the B freeze
    # ------------------------------------------------ TO3D: frozen at the hook frame, broadcast camera -> rises to the overhead
    for sid, cam0, use in (('to3d_a', BC, 'A'), ('to3d_b', cBB, 'B')):
        rm = [[0, SE.FREEZE_SRC], [1.0, SE.FREEZE_SRC]]
        add(sid, f'TO3D ({use}): same instant as the frozen broadcast frame, camera rises to the overhead (basket up)', 1.0, 'R', rm,
            [key(0, cam0), key(0.3, cam0), key(1.0, cOV, 'inOut')],
            [ring('O2', 0.0, 1.0, GOLD, 1.05)], use=use)
    # ------------------------------------------------ SCREEN 01: the ball screen (overhead, 0.5x)
    d = SE.T['scr1'][1] - SE.T['scr1'][0]
    rm = [[0, 0.35], [d, 1.85]]
    tset, thit = L(rm, R['ballscreen']), L(rm, R['ballscreen_hit'])
    add('scr1', 'SCREEN 01 - BALL SCREEN (overhead): #42 sets it on #17, #13 turns the corner to his left', d, 'R', rm,
        [key(0, cOV), key(d, dict(cOV, dist=r3(cOV['dist'] * 0.95)), 'inOut')],
        [ring('O1', 0.0, d, GOLD, 1.05), screen_mark('O5', r3(tset), d), ring('X1', r3(thit - 0.2), d, RED, 1.0),
         route('O1', 0.9, 2.3, r3(thit - 0.1), d, GOLD, False, 0.12, 30.0)],
        scr=[pin('O5', 'BALL SCREEN', r3(tset + 0.1), d, tone='mark')])
    # ------------------------------------------------ SCREEN 02: the back screen (player height, slow motion)
    d = SE.T['scr2'][1] - SE.T['scr2'][0]
    rm = [[0, 1.75], [0.6, 2.05], [2.4, 2.45], [d, 2.75]]
    cA = fixed('R', ['O2', 'X5', 'O5', 'X2'], [1.8, 2.3, 2.75], yaw=58, pitch=PA, fov=38, safe=SAFE, dmin=6.0)
    bset, bhit = L(rm, R['backscreen']) if R['backscreen'] >= 1.75 else 0.0, L(rm, R['backscreen_hit'])
    o2 = pos('R', 'O2', 2.62)
    add('scr2', 'SCREEN 02 - BACK SCREEN (player height, slow): #10 screens #21, #42 rolls behind it; roll arrow vs pop arrow', d, 'R', rm,
        [key(0, cA), key(d, dict(cA, yaw=r3(cA['yaw'] - 8), dist=r3(cA['dist'] * 0.95)), 'inOut')],
        [ring('O2', 0.0, d, GOLD, 1.05), screen_mark('O2', r3(bset), r3(d)), ring('X5', r3(bhit - 0.3), d, RED, 1.0),
         route('O5', 1.8, 3.3, r3(bhit + 0.2), d, GOLD, False, 0.13, 30.0),
         path('O2', [[r3(o2[0]), r3(o2[1])], E(POP_SPOT)], r3(d - 0.75), d, WHITE, True, 0.11, 0.4)],
        scr=[pin('O2', 'BACK SCREEN', r3(bhit - 0.35), r3(d - 0.8), tone='mark')])
    # ------------------------------------------------ FORK: the dilemma, both arrows from the same frame (overhead, frozen)
    d = SE.T['fork'][1] - SE.T['fork'][0]
    rm = [[0, FORK_PT], [d, FORK_PT]]
    add('fork', 'THE DILEMMA (overhead, frozen at the last shared instant): A roll (solid gold) / B pop (dashed white), #11 has to choose', d, 'R', rm,
        [key(0, cOV), key(d, dict(cOV, dist=r3(cOV['dist'] * 0.96)), 'inOut')],
        [ring('X2', 0.2, d, RED, 1.05), ring('O5', 0.0, d, GOLD, 1.0), ring('O2', 0.0, d, WHITE, 1.0)] + fork_arrows('R', FORK_PT, 0.35, d),
        scr=[pin('X2', '#11', 0.4, d, tone='tagRed')])
    # ------------------------------------------------ OPTION B - SHOOTER (theoretical read: #11 sinks, #10 pops)
    d = SE.T['optb'][1] - SE.T['optb'][0]
    rm = [[0, FORK_PT], [d, 4.75]]
    tk, tcat, tsh = L(rm, S['KICK']), L(rm, S['CATCH']), L(rm, S['shot'])
    add('optb', 'OPTION B - SHOOTER (overhead, theoretical): #11 sinks to protect the rim, #10 pops behind the arc, kick-out three', d, 'S', rm,
        [key(0, cOV2), key(d, dict(cOV2, dist=r3(cOV2['dist'] * 0.96)), 'inOut')],
        [ring('X2', 0.0, r3(tsh), RED, 1.0), route('X2', S['X2_SINKS'], S['KICK'] + 0.2, 0.2, r3(tsh), RED, False, 0.11, 30.0),
         ring('O2', 0.3, d, GOLD, 1.05), route('O2', S['POP'], S['CATCH'], 0.2, d, WHITE, True, 0.11, 30.0),
         open_space(POP_SPOT, 0.5, r3(tcat + 0.2), 1.1), bpath('O1', 'O2', r3(tk - 0.05), r3(tcat + 0.5), GOLD, 0.35)],
        scr=[pin('X2', 'PROTECTS THE RIM', r3(L(rm, S['X2_SINKS']) + 0.2), r3(tk), tone='tagRed'), pin('O2', 'OPEN', r3(tcat), r3(tsh + 0.5), tone='mark')])
    # ------------------------------------------------ OPTION A - ROLLER (what happened: #11 stays home, pass to the roller)
    d = SE.T['opta'][1] - SE.T['opta'][0]
    rm = [[0, FORK_PT], [d, 4.45]]
    tp, tc = L(rm, R['PASS']), L(rm, R['CATCH'])
    add('opta', 'OPTION A - ROLLER (overhead, the real read): #11 stays home with #10, #21 is caught by the back screen, pass to #42', d, 'R', rm,
        [key(0, cOV2), key(d, dict(cOV2, dist=r3(cOV2['dist'] * 0.95)), 'inOut')],
        [ring('X2', 0.0, d, RED, 1.0), ring('X5', 0.0, r3(tc), RED, 1.0), ring('O5', 0.2, d, GOLD, 1.05),
         route('O5', 1.8, 3.3, 0.0, d, GOLD, False, 0.13, 30.0), open_space((1.2, 3.0), 0.4, r3(tc + 0.2), 1.1),
         bpath('O1', 'O5', r3(tp - 0.05), r3(tc + 0.5), GOLD, 0.35)],
        scr=[pin('X2', 'STAYS HOME', 0.3, r3(tp), tone='tagRed'), pin('O5', 'ROLLER', r3(tc - 0.1), r3(tc + 0.9), tone='mark')])
    # ------------------------------------------------ B only: the REAL act in 3D (broadcast side), same time map as the real footage
    rm = [[a, b] for a, b in SE.PAY]
    add('b_pay', 'B REAL ACT (3D broadcast side): #11 stays home (frozen), pass to the roller, finish at the rim', SE.PAY[-1][0], 'R', rm,
        [key(0, cBP), key(SE.PAY[-1][0], dict(cBP, dist=r3(cBP['dist'] * 0.95)), 'inOut')],
        [ring('X2', 0.85, 2.9, RED, 1.0), ring('O2', 0.85, 2.9, WHITE, 1.0), ring('O5', 2.6, SE.PAY[-1][0], GOLD, 1.05),
         route('O5', 1.8, 3.3, 2.75, SE.PAY[-1][0], GOLD, False, 0.13, 30.0), bpath('O1', 'O5', 2.9, 3.6, GOLD, 0.35)],
        scr=[pin('X2', 'STAYS HOME', 0.95, 2.75, tone='tagRed')], use='B')
    # ------------------------------------------------ RECAP: two screens, three threats (overhead, frozen at the fork)
    d = SE.T['recap'][1] - SE.T['recap'][0]
    rm = [[0, FORK_PT], [d, FORK_PT]]
    tt = r3(SE.wt('three') - SE.T['recap'][0])
    add('recap', 'RECAP (overhead): two screens (#42 ball screen, #10 back screen), three threats (handler, roller, shooter)', d, 'R', rm,
        [key(0, dict(cOV, dist=r3(cOV['dist'] * 0.96))), key(d, dict(cOV, dist=r3(cOV['dist'] * 0.92)), 'inOut')],
        [ring('O1', tt, d, GOLD, 1.05), ring('O5', r3(tt + 0.2), d, GOLD, 1.05), ring('O2', r3(tt + 0.4), d, GOLD, 1.05)]
        + fork_arrows('R', FORK_PT, r3(tt + 0.6), d, labels=False),
        scr=[pin('O1', '1', tt, d, tone='tag'), pin('O5', '2', r3(tt + 0.2), d, tone='tag'), pin('O2', '3', r3(tt + 0.4), d, tone='tag')])
    dur = r3(cur[0])
    props = {'episode': episode(shots, dur, 'e2a-spainhybrid-plates', 'SPAIN PICK & ROLL - FILM BREAKDOWN (3D plates)', look=look)}
    for k in props['episode']['plays'].values():
        k['courtRules'] = 'nba'
    return props, {'duration': dur, 'map': MAP}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta-out')
    ap.add_argument('--bc', required=True)
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--look2', action='store_true')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.bc)), a.clean, LOOK2 if a.look2 else None)
    json.dump(props, open(a.out, 'w'))
    if a.meta_out:
        json.dump(meta, open(a.meta_out, 'w'), indent=1)
    print(meta['duration'], round(meta['duration'] * 30), [(m['id'], m['plate'], m['dur']) for m in meta['map']])
