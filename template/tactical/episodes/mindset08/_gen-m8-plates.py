#!/usr/bin/env python3
"""E2A MINDSET EP08 - MAKE YOUR TEAMMATES BETTER - the 3D plates (Tactical3D, E2A visual standard look2).
Plays: F = m8-fail (ball-stopper), C = m8-cut (read 1: back-cut, bounce pass, layup), H = m8-help (read 2: help on the
cutter, skip to the open corner three). Two camera families: PLAYER HEIGHT (pitch 64-74: emotion, body language, the big's
view) and TACTICAL (pitch 20-45: spaces, the help, consequences). Colours: GOLD = the big (O5), WHITE = offence,
ICE = defenders' attention, RED = defensive error / forced shot.
  python3 tactical/episodes/mindset08/_gen-m8-plates.py --out /tmp/m8/plates.json --meta-out /tmp/m8/plates-meta.json --look2
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from m8_lib import (M, GOLD, WHITE, RED, ALL, r3, key, fixed, inv, tmc, ring, route, bpath, pin, episode)  # noqa: E402
import m8_edit as XE  # noqa: E402

LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.92}
ICE = '#8EC5F0'
E = lambda xy: [round(-xy[0], 3), round(xy[1], 3)]
RIM = (0.0, 1.575, 3.05)
F, C, H = M['F'], M['C'], M['H']
SAFE = (0.05, 0.05, 0.19, 0.23)
W = lambda w, n=1, end=False: XE.wt(w, n, end)
CORNER = (-6.85, 1.3)
OFF4 = ['O1', 'O2', 'O3', 'O4']


def open_corner(fr, to, r=1.25):
    return {'type': 'openSpace', 'at': E(CORNER), 'r': r, 'color': RED, 'from': r3(fr), 'to': r3(to)}


def build(clean=False, look=None):
    shots, MAP, cur = [], [], [0.0]

    def add(sid, name, e0, e1, pk, rm, cam, ov3, scr=()):
        d = r3(e1 - e0)
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            s = (pb - pa) / (b - a)
            assert s == 0 or 0.2 <= s <= 1.21, ('speed', sid, round(s, 3))
        assert abs(rm[-1][0] - d) < 0.02, (sid, rm[-1][0], d)
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': pk, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': [] if clean else ov3, 'screen': [] if clean else list(scr), 'sfx': []})
        MAP.append({'id': sid, 'edit': [r3(e0), r3(e1)], 'plate': r3(cur[0]), 'name': name, 'play': pk, 'remap': rm})
        cur[0] += d

    L = lambda rm, pt: r3(inv(rm, pt))
    lin = lambda d, p0, p1: [[0, p0], [d, p1]]
    # ------------------------------------------------ S1 HOOK 0-4.0: read 2 at game speed (catch, cut, help, skip, swish)
    e0, e1 = 0.0, 4.0; d = r3(e1 - e0); rm = lin(d, 1.0, 5.75)
    cA = fixed('H', ALL, [1.0, 3.3, 4.6], yaw=24, pitch=46, fov=38, safe=SAFE, dmin=8.0, extra=[RIM])
    add('s1', 'HOOK (tactical): the big at the high post creates the open corner three', e0, e1, 'H', rm,
        [key(0, dict(cA, dist=r3(cA['dist'] * 1.06))), key(d, cA, 'inOut')],
        [ring('O5', 0.0, d, GOLD, 1.1), bpath('O5', 'O4', r3(L(rm, H['skip']) - 0.05), r3(L(rm, H['skip_c']) + 0.4), GOLD, 0.35)])
    # ------------------------------------------------ S2 4.0-7.5 "Watch this. Our best player catches at the high post." (player height)
    e0, e1 = 4.0, 7.5; d = r3(e1 - e0); rm = lin(d, 0.0, 1.95)
    cP0 = fixed('F', ['O5', 'X5', 'O1'], [0.0, 0.5, 0.9], yaw=55, pitch=66, fov=40, safe=SAFE, dmin=5.0)
    cP = fixed('F', ['O5', 'X5'], [1.2, 1.95], yaw=55, pitch=70, fov=40, safe=SAFE, dmin=4.2)
    add('s2', 'THE BEST PLAYER (player height): flash to the high post, the catch', e0, e1, 'F', rm,
        tmc('F', rm, 0.0, d, ['O5', 'X5'], 55, 66, fov=40, safe=SAFE, look=(0.0, 0.25), dmin=4.6, max_speed=2.5, max_zoom=0.25, widen_only=False),
        [ring('O5', r3(W('player', 2) - e0), d, GOLD, 1.1)],
        scr=[pin('O5', 'BEST PLAYER', r3(W('player', 2) - e0), d, tone='tag')])
    # ------------------------------------------------ S3 7.5-9.6 "Three defenders turn their heads." (tactical)
    e0, e1 = 7.5, 9.6; d = r3(e1 - e0); rm = lin(d, 1.45, 2.35)
    cT = fixed('F', ALL, [1.5, 2.35], yaw=10, pitch=28, fov=38, safe=SAFE, dmin=8.0)
    add('s3', 'THREE HEADS (tactical): X1, X2, X3 turn to the ball', e0, e1, 'F', rm, [key(0, cT), key(d, cT)],
        [ring('O5', 0.0, d, GOLD, 1.1)] + [ring(x, r3(W('three') - e0 + 0.15 * k), d, ICE, 1.0) for k, x in enumerate(('X2', 'X3', 'X1'))])
    # ------------------------------------------------ S4 9.6-11.65 "And he forces the shot anyway." (player height, game speed)
    e0, e1 = 9.6, 11.65; d = r3(e1 - e0); rm = lin(d, 2.35, 4.75)
    cF = fixed('F', ['O5', 'X5', 'X2', 'X3'], [2.4, 3.8], yaw=30, pitch=64, fov=40, safe=SAFE, dmin=5.0, extra=[RIM])
    add('s4', 'FORCED (player height): drives into three defenders, contested miss', e0, e1, 'F', rm,
        [key(0, cF), key(d, dict(cF, yaw=r3(cF['yaw'] + 8)), 'inOut')],
        [ring('O5', 0.0, d, RED, 1.1)], scr=[pin('O5', 'FORCED', r3(L(rm, F['shot']) - 0.2), d, tone='tagRed')])
    # ------------------------------------------------ S5 11.65-14.0 "Four teammates, just watching." (tactical, slow)
    e0, e1 = 11.65, 14.0; d = r3(e1 - e0); rm = lin(d, 3.85, 4.55)
    cW = fixed('F', ALL, [3.9, 4.5], yaw=-8, pitch=32, fov=38, safe=SAFE, dmin=8.0)
    add('s5', 'JUST WATCHING (tactical): four teammates left without a role', e0, e1, 'F', rm, [key(0, cW), key(d, dict(cW, dist=r3(cW['dist'] * 0.96)))],
        [ring(o, r3(W('four') - e0 + 0.12 * k), d, WHITE, 1.0) for k, o in enumerate(OFF4)])
    # ------------------------------------------------ S6 14.0-16.4 "Same catch. Different mindset." (rewind, player height behind the big)
    e0, e1 = 14.0, 16.4; d = r3(e1 - e0); rm = lin(d, 0.85, 1.95)
    cB = fixed('C', ['O5', 'X5', 'O2', 'X2'], [1.0, 1.95], yaw=-35, pitch=68, fov=42, safe=SAFE, dmin=5.5)
    add('s6', 'SAME CATCH (player height): the catch again, eyes up', e0, e1, 'C', rm, [key(0, cB), key(d, dict(cB, dist=r3(cB['dist'] * 0.93)), 'inOut')],
        [ring('O5', 0.0, d, GOLD, 1.1)])
    # ------------------------------------------------ S7 16.4-20.05 "First read: his teammate's defender turns to watch the ball."
    e0, e1 = 16.4, 20.05; d = r3(e1 - e0); rm = lin(d, 1.6, 2.75)
    cR = fixed('C', ['O2', 'X2', 'O5'], [1.6, 2.75], yaw=150, pitch=62, fov=40, safe=SAFE, dmin=5.5)
    add('s7', 'READ 1 (player height, slow): the wing defender turns his head to the ball', e0, e1, 'C', rm, [key(0, cR), key(d, dict(cR, yaw=r3(cR['yaw'] - 6)), 'inOut')],
        [ring('O5', 0.0, d, GOLD, 1.1), ring('X2', r3(W('defender') - e0), d, ICE, 1.0)],
        scr=[pin('X2', 'HEAD TURNED', r3(W('turns') - e0), d, tone='tagRed')])
    # ------------------------------------------------ S8 20.05-22.2 "Cut. Bounce pass. Layup." (cinematic, game speed)
    e0, e1 = 20.05, 22.2; d = r3(e1 - e0); rm = lin(d, 2.75, 5.3)
    cL = fixed('C', ['O2', 'O5', 'X2', 'X5'], [2.8, 4.0, 5.3], yaw=40, pitch=52, fov=38, safe=SAFE, dmin=6.0, extra=[RIM])
    add('s8', 'CUT, BOUNCE PASS, LAYUP (cinematic, game speed)', e0, e1, 'C', rm, [key(0, cL), key(d, dict(cL, dist=r3(cL['dist'] * 0.94)), 'inOut')],
        [ring('O5', 0.0, d, GOLD, 1.1), route('O2', C['BACKDOOR_CUT'], C['layup'], 0.0, d, WHITE, False, 0.12, 30.0),
         bpath('O5', 'O2', r3(L(rm, C['assist']) - 0.05), r3(L(rm, C['assist_c']) + 0.4), GOLD, 0.35)],
        scr=[pin('O2', 'CUT', 0.0, r3(W('bounce') - e0), tone='tag'), pin('O2', 'LAYUP', r3(W('layup') - e0), d, tone='tag')])
    # ------------------------------------------------ S9 22.2-25.4 "Second read: the help steps over to stop the cutter." (tactical)
    e0, e1 = 22.2, 25.4; d = r3(e1 - e0); rm = lin(d, 2.2, 3.45)
    cH = fixed('H', ['O2', 'X4', 'O4', 'O5', 'X5'], [2.2, 3.45], yaw=-20, pitch=30, fov=38, safe=SAFE, dmin=7.0, extra=[RIM])
    add('s9', 'READ 2 (tactical): the low man steps over to stop the cutter', e0, e1, 'H', rm, [key(0, cH), key(d, cH)],
        [ring('O5', 0.0, d, GOLD, 1.1), route('O2', H['BACKDOOR_CUT'], 4.0, 0.0, d, WHITE, False, 0.11, 30.0),
         ring('X4', r3(W('help') - e0), d, RED, 1.05), route('X4', H['HELP_STEPS_OVER'], 4.2, r3(W('help') - e0), d, RED, False, 0.13, 30.0)],
        scr=[pin('X4', 'HELP', r3(W('steps') - e0), d, tone='tagRed')])
    # ------------------------------------------------ S10 25.4-29.05 "Now the corner is open. One pass. Wide-open three."
    e0, e1 = 25.4, 29.05; d = r3(e1 - e0); rm = lin(d, 3.2, 5.8)
    cO = fixed('H', ['O5', 'O4', 'X4', 'O2'], [3.2, 4.2, 5.6], yaw=-48, pitch=50, fov=38, safe=SAFE, dmin=6.5)
    add('s10', 'OPEN CORNER (cinematic): skip pass, wide-open three', e0, e1, 'H', rm, [key(0, cO), key(d, dict(cO, yaw=r3(cO['yaw'] - 6)), 'inOut')],
        [ring('O5', 0.0, d, GOLD, 1.1), open_corner(0.0, r3(L(rm, H['shot']))),
         bpath('O5', 'O4', r3(L(rm, H['skip']) - 0.05), r3(L(rm, H['skip_c']) + 0.4), GOLD, 0.35)],
        scr=[pin('O4', 'WIDE OPEN', r3(W('wide-open') - e0), d, tone='tag')])
    # ------------------------------------------------ S11 29.05-32.5 "He didn't take the shot. He created two better ones." (game speed, high)
    e0, e1 = 29.05, 32.5; d = r3(e1 - e0); rm = lin(d, 1.3, 4.75)
    cG = fixed('H', ALL, [1.3, 3.0, 4.7], yaw=0, pitch=22, fov=38, safe=(0.06, 0.06, 0.24, 0.23), dmin=8.0, extra=[RIM])
    add('s11', 'TWO BETTER SHOTS (tactical, game speed): the whole read from above', e0, e1, 'H', rm, [key(0, cG), key(d, dict(cG, dist=r3(cG['dist'] * 0.96)))],
        [ring('O5', 0.0, d, GOLD, 1.1), route('O2', H['BACKDOOR_CUT'], 4.0, 0.3, d, WHITE, False, 0.11, 30.0),
         bpath('O5', 'O4', r3(L(rm, H['skip']) - 0.05), d, GOLD, 0.35)])
    # ------------------------------------------------ S12 53.5-57.95 recreation: the big's view of the cut (player height, behind O5)
    e0, e1 = 53.5, 57.95; d = r3(e1 - e0); rm = lin(d, 1.45, 3.9)
    cV = fixed('C', ['O5', 'O2', 'X2'], [1.6, 2.8, 3.9], yaw=230, pitch=72, fov=44, safe=SAFE, dmin=5.0)
    add('s12', "RECREATION (player height, behind the big): he sees the cut before it happens", e0, e1, 'C', rm,
        [key(0, cV), key(d, dict(cV, yaw=r3(cV['yaw'] + 10)), 'inOut')],
        [route('O2', C['BACKDOOR_CUT'], C['assist_c'], r3(L(rm, C['BACKDOOR_CUT'])), d, WHITE, False, 0.11, 30.0),
         bpath('O5', 'O2', r3(L(rm, C['assist']) - 0.05), d, GOLD, 0.35)])
    dur = r3(cur[0])
    props = {'episode': episode(shots, dur, 'e2a-mindset08-plates', 'E2A MINDSET EP08 (3D plates)', look=look)}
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
