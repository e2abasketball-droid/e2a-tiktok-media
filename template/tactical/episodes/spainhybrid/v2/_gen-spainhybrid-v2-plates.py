#!/usr/bin/env python3
"""E2A SPAIN PnR HYBRID V002: the 3D plates (Tactical3D look2 + env 'cinema' with courtLook.matte = 1: satin, low-reflection
parquet, cool counter-rim -> players separate from the floor; both are EXISTING opt-ins, no engine default changed).
Same plays as V001 (plays_spainhybrid.py: R = the real possession / roller, S = the theoretical pop, identical until 2.3 s).
V002 changes vs V001 plates: tighter fitted cameras (players bigger), ONE focal player per shot (gold), red only for the defender
whose decision creates the read, no small pin labels (the edit carries one heading per act), the three threats revealed one at a
time from the SAME overhead framing (shooter, roller, handler), and a new HANDLER shot (#17 caught on the ball screen, #13's real
downhill drive). Two cameras only: overhead (basket up) and player height; the broadcast match camera only for the transition.
  python3 v2/_gen-spainhybrid-v2-plates.py --out /tmp/sp2/plates.json --meta-out /tmp/sp2/plates-meta.json --bc /tmp/sp/fit/broadcast-fit.json
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
from spainhybrid_lib import (M, GOLD, WHITE, RED, r3, key, pos, fixed, inv, ring, route, bpath, episode)  # noqa: E402
import spainhybrid_edit_v2 as SE  # noqa: E402

LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.9}
COURT_LOOK = {'matte': 1.0, 'logoFlip': True}      # logo reads upright from the basket-up overhead
E = lambda xy: [round(-xy[0], 3), round(xy[1], 3)]
RIM = (0.0, 1.575, 3.05)
R, S = M['R'], M['S']
SAFE = (0.06, 0.06, 0.2, 0.24)
SAFE_TOP = (0.06, 0.06, 0.25, 0.24)       # top 25 % = heading zone, bottom 24 % = subtitles
PA, PB = 72, 12
FORK_PT = 2.3
POP_SPOT = (-1.95, 9.05)
ROLL_SPOT = (0.55, 2.0)
DRIVE_SPOT = (-3.1, 5.3)


def screen_mark(p, fr, to):
    return {'type': 'screen', 'player': p, 'n': 2, 'flat': True, 'from': r3(fr), 'to': r3(to)}


def open_space(xy, fr, to, r=1.2, color=GOLD):
    return {'type': 'openSpace', 'at': E(xy), 'r': r, 'color': color, 'from': r3(fr), 'to': r3(to)}


def path(p, pts, fr, to, color=WHITE, dashed=True, width=0.1, draw=0.5, **kw):
    return {'type': 'route', 'player': p, 't0': 0.0, 't1': 0.0, 'pts': pts, 'color': color, 'dashed': dashed, 'width': width, 'draw': draw,
            'from': r3(fr), 'to': r3(to), **kw}


def fork_arrows(pk, pt, fr, to):
    o5, o2 = pos(pk, 'O5', pt), pos(pk, 'O2', pt)
    return [path('O5', [[r3(o5[0]), r3(o5[1])], E(ROLL_SPOT)], fr, to, GOLD, False, 0.13, 0.4),
            path('O2', [[r3(o2[0]), r3(o2[1])], E(POP_SPOT)], r3(fr + 0.3), to, WHITE, True, 0.11, 0.4)]


def build(bc, look=LOOK2):
    shots, MAP, cur = [], [], [0.0]
    T = SE.T

    def add(sid, name, d, pk, rm, cam, ov3, scr=()):
        d = r3(d)
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            assert b > a, (sid, a, b)
            s = (pb - pa) / (b - a)
            assert s == 0 or 0.2 <= s <= 1.2, ('speed', sid, round(s, 3))
        assert abs(rm[-1][0] - d) < 0.02, (sid, rm[-1][0], d)
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': pk, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': ov3, 'screen': list(scr), 'sfx': []})
        MAP.append({'id': sid, 'plate': r3(cur[0]), 'dur': d, 'name': name, 'play': pk, 'remap': rm, 'camera': cam})
        cur[0] += d

    L = lambda rm, pt: r3(inv(rm, pt))
    BC = dict(bc['orbit'], type='orbit')
    KEY = ['O1', 'O5', 'O2', 'X1', 'X5', 'X2']
    cBS = fixed('R', ['O1', 'O5', 'X1', 'X5', 'O2'], [1.0, 1.4, 1.85], yaw=0, pitch=PB, fov=40, safe=SAFE_TOP, dmin=6.0)
    XT = [(-POP_SPOT[0], POP_SPOT[1], 0.0), (-ROLL_SPOT[0], ROLL_SPOT[1], 0.0)]
    cOV = fixed('R', KEY, [2.3, 2.9, 3.3], yaw=0, pitch=PB, fov=40, safe=SAFE_TOP, dmin=6.5, extra=XT)
    cOVS = fixed('S', KEY, [2.3, 3.4, 3.9], yaw=0, pitch=PB, fov=40, safe=SAFE_TOP, dmin=6.5, extra=XT)
    cOV = dict(cOV, dist=r3(max(cOV['dist'], cOVS['dist'])))          # threats 1-3 share ONE framing (branch comparison)
    # ---- TO3D: frozen on the hook freeze (clip 1.833), broadcast match camera -> rises to the ball-screen overhead
    d = 0.8
    add('to3d', 'TO3D: same instant as the real freeze, broadcast camera rises to the overhead (basket up)', d, 'R',
        [[0, SE.FREEZE_SRC], [d, SE.FREEZE_SRC]], [key(0, BC), key(0.3, BC), key(d, cBS, 'inOut')], [ring('O2', 0.0, 0.5, GOLD, 1.05)])
    # ---- BALL SCREEN (overhead, tight on the two-man game)
    d = T['scr1'][1] - T['scr1'][0]
    rm = [[0, 0.5], [d, 1.85]]
    tset, thit = L(rm, R['ballscreen']), L(rm, R['ballscreen_hit'])
    add('scr1', 'BALL SCREEN (overhead): #42 screens #17, #13 turns the corner', d, 'R', rm,
        [key(0, cBS), key(d, dict(cBS, dist=r3(cBS['dist'] * 0.95)), 'inOut')],
        [ring('O1', 0.0, d, GOLD, 1.05), screen_mark('O5', r3(tset), d), route('O1', 0.9, 2.2, r3(thit - 0.1), d, GOLD, False, 0.12, 30.0)])
    # ---- BACK SCREEN (player height, slow motion): focal = the back-screener #10
    d = T['scr2'][1] - T['scr2'][0]
    rm = [[0, 1.75], [0.7, 2.05], [2.9, 2.5], [d, 2.8]]
    cA = fixed('R', ['O2', 'X5', 'O5', 'X2'], [1.8, 2.3, 2.75], yaw=58, pitch=PA, fov=38, safe=SAFE, dmin=5.5)
    bset, bhit = L(rm, R['backscreen']), L(rm, R['backscreen_hit'])
    add('scr2', 'BACK SCREEN (player height, slow): #10 screens #21, #42 rolls behind it', d, 'R', rm,
        [key(0, cA), key(d, dict(cA, yaw=r3(cA['yaw'] - 8), dist=r3(cA['dist'] * 0.94)), 'inOut')],
        [ring('O2', 0.0, d, GOLD, 1.05), screen_mark('O2', r3(bset), d), ring('X5', r3(bhit - 0.3), d, RED, 1.0),
         route('O5', 1.8, 3.3, r3(bhit + 0.2), d, WHITE, False, 0.12, 30.0)])
    # ---- THE DILEMMA (overhead, frozen at the last shared instant): #11 has to choose
    d = T['fork'][1] - T['fork'][0]
    add('fork', 'THE DILEMMA (overhead, frozen): roll (solid gold) or pop (dashed white), #11 has to choose', d, 'R', [[0, FORK_PT], [d, FORK_PT]],
        [key(0, cOV), key(d, dict(cOV, dist=r3(cOV['dist'] * 0.97)), 'inOut')],
        [ring('X2', 0.15, d, RED, 1.05)] + fork_arrows('R', FORK_PT, 0.4, d))
    # ---- THREAT 1: THE SHOOTER (theoretical read: #11 sinks, #10 pops)
    d = T['optb'][1] - T['optb'][0]
    rm = [[0, FORK_PT], [d, 4.5]]
    tk, tcat, tsh = L(rm, S['KICK']), L(rm, S['CATCH']), L(rm, S['shot'])
    add('optb', 'THREAT 1 SHOOTER (overhead, theoretical): #11 protects the rim, #10 pops, kick-out three', d, 'S', rm,
        [key(0, cOV), key(d, dict(cOV, dist=r3(cOV['dist'] * 0.97)), 'inOut')],
        [ring('X2', 0.0, r3(tsh), RED, 1.0), route('X2', S['X2_SINKS'], S['KICK'] + 0.2, 0.2, r3(tsh), RED, False, 0.1, 30.0),
         ring('O2', 0.2, d, GOLD, 1.05), route('O2', S['POP'], S['CATCH'], 0.2, d, GOLD, True, 0.11, 30.0),
         open_space(POP_SPOT, 0.5, r3(tcat + 0.2), 1.1), bpath('O1', 'O2', r3(tk - 0.05), r3(tcat + 0.5), GOLD, 0.35)])
    # ---- THREAT 2: THE ROLLER (what happened: #11 stays home, pass to the roller)
    d = T['opta'][1] - T['opta'][0]
    rm = [[0, FORK_PT], [d, 4.45]]
    tp, tc = L(rm, R['PASS']), L(rm, R['CATCH'])
    add('opta', 'THREAT 2 ROLLER (overhead, the real read): #11 stays home, #21 caught by the back screen, pass to #42', d, 'R', rm,
        [key(0, cOV), key(d, dict(cOV, dist=r3(cOV['dist'] * 0.97)), 'inOut')],
        [ring('X2', 0.0, r3(tp), RED, 1.0), ring('O5', 0.2, d, GOLD, 1.05), route('O5', 1.8, 3.3, 0.0, d, GOLD, False, 0.13, 30.0),
         open_space((1.2, 3.0), 0.4, r3(tc + 0.2), 1.1), bpath('O1', 'O5', r3(tp - 0.05), r3(tc + 0.5), GOLD, 0.35)])
    # ---- THREAT 3: THE HANDLER (#17 caught on the ball screen, #13 downhill: the real drive line until his pass)
    d = T['handler'][1] - T['handler'][0]
    rm = [[0, 1.2], [d, 2.85]]
    thit = L(rm, R['ballscreen_hit'])
    add('handler', "THREAT 3 HANDLER (overhead): the ball-handler's defender #17 caught on the ball screen, #13 attacks downhill", d, 'R', rm,
        [key(0, cOV), key(d, dict(cOV, dist=r3(cOV['dist'] * 0.96)), 'inOut')],
        [ring('X1', r3(thit - 0.2), d, RED, 1.05), ring('O1', 0.0, d, GOLD, 1.1), screen_mark('O5', 0.0, r3(thit + 0.9)),
         route('O1', 1.45, 2.85, r3(thit + 0.2), d, GOLD, False, 0.13, 30.0), open_space(DRIVE_SPOT, r3(thit + 0.6), d, 1.2)])
    dur = r3(cur[0])
    props = {'episode': episode(shots, dur, 'e2a-spainhybrid-v2-plates', 'SPAIN PICK & ROLL HYBRID V002 (3D plates)', env='cinema', look=look)}
    for k in props['episode']['plays'].values():
        k['courtRules'] = 'nba'
        k['courtLook'] = COURT_LOOK
    return props, {'duration': dur, 'map': MAP}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta-out')
    ap.add_argument('--bc', required=True)
    a = ap.parse_args()
    props, meta = build(json.load(open(a.bc)))
    json.dump(props, open(a.out, 'w'))
    if a.meta_out:
        json.dump(meta, open(a.meta_out, 'w'), indent=1)
    print(meta['duration'], round(meta['duration'] * 30), [(m['id'], m['plate'], m['dur']) for m in meta['map']])
