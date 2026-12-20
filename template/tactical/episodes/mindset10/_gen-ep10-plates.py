#!/usr/bin/env python3
"""E2A MINDSET EP10 - RESPECT YOUR COACH: the 3D plates (Tactical3D, E2A premium look). Plays: F = ep10-fail (no sink,
open three, the excuse), L = ep10-listen (same possession, the player who listens), X = xout2 (the correct rotation).
Camera families: PH = player height (pitch 78-82, the coach's eyes from the bench, emotions and body language);
B = elevated tactical (pitch 40-55) and TOP = overhead (pitch ~14) for spaces, routes and consequences.
Colours: WHITE offence and the coach's telestration, light BLUE = X3 the weak-side wing (the player being corrected),
GOLD = X4 the low man / correct behaviour, RED = only the mistake and the open shooter.
  python3 tactical/episodes/mindset10/_gen-ep10-plates.py --out /tmp/ep10/plates.json --meta-out /tmp/ep10/plates-meta.json"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ep10_lib import (M, GOLD, WHITE, RED, ALL, r3, key, pos, fixed, inv, ring, route, bpath, pin, episode)  # noqa: E402
import ep10_edit as XE  # noqa: E402

LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.92}
BLUE = '#8EC5F0'
E = lambda xy: [round(-xy[0], 3), round(xy[1], 3)]          # coach frame -> engine frame
RIM = (0.0, 1.575, 3.05)
F, L, X = M['F'], M['L'], M['X']
SAFE = (0.05, 0.05, 0.19, 0.23)
W = lambda w, n=1, end=False: XE.wt(w, n, end)
CORNER = (-6.85, 1.3)
X3_WING, SINK = (-4.25, 6.15), (-2.65, 5.05)


def open_corner(fr, to, r=1.25):
    return {'type': 'openSpace', 'at': E(CORNER), 'r': r, 'color': RED, 'from': r3(fr), 'to': r3(to)}


def xroute(p, t0, t1, fr, to, color, width=0.15):
    return route(p, t0, t1, fr, to, color, False, width, 30.0)


def path(p, pts, fr, to, color=WHITE, dashed=True, width=0.1, draw=0.5, **kw):
    return {'type': 'route', 'player': p, 't0': 0.0, 't1': 0.0, 'pts': pts, 'color': color, 'dashed': dashed, 'width': width, 'draw': draw,
            'from': r3(fr), 'to': r3(to), **kw}


def ph(pk, t, yaw=270, dist=4.6, fov=34, h=1.25, ids=('X3',)):
    """player-height camera on X3 (the coach's eyes from the bench side): pitch 80, target at chest height"""
    x, y = pos(pk, ids[0], t)
    return {'type': 'orbit', 'target': [round(x, 3), round(y, 3), h], 'dist': dist, 'pitch': 80, 'yaw': yaw, 'fov': fov}


def build(look=LOOK2):
    shots, MAP, cur = [], [], [0.0]

    def add(sid, name, e0, e1, pk, rm, cam, ov3, scr=()):
        d = r3(e1 - e0)
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            assert b > a, (sid, a, b)
            s = (pb - pa) / (b - a)
            assert s == 0 or 0.2 <= s <= 1.25, ('speed', sid, round(s, 3))
        assert abs(rm[-1][0] - d) < 0.02, (sid, rm[-1][0], d)
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': pk, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': ov3, 'screen': list(scr), 'sfx': []})
        MAP.append({'id': sid, 'edit': [r3(e0), r3(e1)], 'plate': r3(cur[0]), 'name': name, 'play': pk, 'remap': rm})
        cur[0] += d

    L_ = lambda rm, pt: r3(inv(rm, pt))
    lin = lambda d, p0, s: [[0, p0], [d, r3(p0 + s * d)]]
    # ------------------------------------------------ S1 HOOK 0-4.42: player height behind the weak-side wing, the skip, the three goes in
    e0, e1 = 0.0, W('watch') - 0.05
    d = r3(e1 - e0)
    rm = lin(d, 2.35, 0.75)
    cH1 = fixed('F', ['X3', 'O4', 'X4', 'O3'], [3.0, 4.3, 5.0], yaw=300, pitch=72, fov=40, safe=SAFE, dmin=5.0, extra=[RIM])
    cH1b = dict(cH1, dist=r3(cH1['dist'] * 0.9))
    add('s1', 'HOOK (low, behind the weak side): skip pass, the wing defender is late, open corner three goes in', e0, e1, 'F', rm,
        [key(0, cH1), key(d, cH1b, 'inOut')],
        [bpath('O2', 'O4', r3(L_(rm, F['kick']) - 0.05), r3(L_(rm, F['kick_c']) + 0.4), WHITE, 0.35), open_corner(r3(L_(rm, F['kick_c']) - 0.3), d)])
    # ------------------------------------------------ S2 4.42-12.06: the whole possession, camera B (weak side): low man helps, wing stays, skip, open three
    e0, e1 = e1, W('three', 1, end=True) + 0.14
    d = r3(e1 - e0)
    rm = lin(d, 0.35, r3((5.35 - 0.35) / d))
    cB2 = fixed('F', ['O2', 'X2', 'X4', 'O4', 'X3', 'O3'], [0.4, 2.3, 3.7], yaw=-18, pitch=50, fov=38, safe=SAFE, dmin=7.0, extra=[RIM])
    tsink, tdoesnt = r3(W('sink') - e0), r3(W("doesn't") - e0)
    add('s2', 'THE MISTAKE (camera B): X4 helps on the drive, X3 stays on his man, skip, open corner three', e0, e1, 'F', rm,
        [key(0, cB2), key(d, dict(cB2, dist=r3(cB2['dist'] * 0.95), yaw=r3(cB2['yaw'] - 5)), 'inOut')],
        [ring('X3', 0.2, d, BLUE, 1.15), ring('X4', r3(W('low') - e0 - 0.1), r3(L_(rm, F['kick']) + 0.3), GOLD, 1.1),
         path('X3', [E(X3_WING), E(SINK)], r3(tsink - 0.05), r3(tdoesnt + 0.25), WHITE, True, 0.1, 0.4),
         bpath('O2', 'O4', r3(L_(rm, F['kick']) - 0.05), r3(L_(rm, F['kick_c']) + 0.4), WHITE, 0.35), open_corner(r3(L_(rm, F['kick_c']) - 0.3), d)],
        scr=[pin('X3', 'WEAK-SIDE WING', 0.3, r3(tsink - 0.1), tone='tag'), pin('X3', 'NO SINK', r3(tdoesnt), r3(L_(rm, F['kick_c']) + 0.2), tone='tagRed'),
             pin('O4', 'WIDE OPEN', r3(L_(rm, F['shot']) - 0.3), d, tone='tagRed')])
    # ------------------------------------------------ S3 12.06-16.10: the coach's correction (overhead freeze at the pick-up, telestration)
    e0, e1 = e1, W('catch', 1, end=True) + 0.18
    d = r3(e1 - e0)
    pt = 2.45
    rm = [[0, pt], [d, pt]]
    cT3 = fixed('F', ['X3', 'X4', 'O3', 'O4', 'O2'], [pt], yaw=0, pitch=16, fov=38, safe=(0.25, 0.06, 0.1, 0.26), dmin=7.0)
    ts = r3(W('sink', 2) - e0)
    add('s3', "COACH'S CORRECTION (overhead freeze at the pick-up): sink early, before the pass", e0, e1, 'F', rm,
        [key(0, dict(cT3, dist=r3(cT3['dist'] * 1.04))), key(d, cT3, 'inOut')],
        [ring('X3', 0.0, d, BLUE, 1.15), ring('O2', 0.1, d, WHITE, 1.0),
         path('X3', [E(pos('F', 'X3', pt)), E(SINK)], r3(ts - 0.05), d, WHITE, True, 0.12, 0.5, label='SINK', labelSize=0.5)],
        scr=[pin('O2', 'BALL STILL HERE', r3(W('wait') - e0), d, tone='tag')])
    # ------------------------------------------------ S4 16.10-18.50: player height (the coach's eyes): back turned, breath out, the excuse
    e0, e1 = e1, W('man', 2, end=True) + 0.18
    d = r3(e1 - e0)
    p0 = r3(F['REACT_START'] - 0.15)
    rm = lin(d, p0, 1.0)
    add('s4', 'THE EXCUSE (player height, from the bench): back to the coach, breath out, turns, hands open', e0, e1, 'F', rm,
        [key(0, ph('F', p0, dist=6.4, h=1.0)), key(d, ph('F', p0, dist=5.6, h=1.0), 'inOut')], [],
        scr=[pin('X3', '"HE WAS MY MAN."', r3(W('was') - e0 - 0.05), d, dy=-60, tone='tagRed')])
    # ------------------------------------------------ S5 18.50-21.84: next possession, same mistake (overhead, real speed)
    e0, e1 = e1, W('three', 2, end=True) + 0.14
    d = r3(e1 - e0)
    rm = lin(d, 1.45, r3((5.3 - 1.45) / d))
    cT5 = fixed('F', ['X3', 'X4', 'O3', 'O4', 'O2', 'X2'], [1.5, 3.0, 4.5], yaw=0, pitch=18, fov=40, safe=(0.25, 0.06, 0.1, 0.26), dmin=8.0)
    add('s5', 'NEXT POSSESSION (overhead, real speed): same rotation, same open three', e0, e1, 'F', rm, [key(0, cT5), key(d, dict(cT5, dist=r3(cT5['dist'] * 0.96)))],
        [ring('X3', 0.1, d, RED, 1.1), xroute('X3', F['CORNER_CATCH'], F['shot'], L_(rm, F['CORNER_CATCH']), d, RED, 0.12),
         bpath('O2', 'O4', r3(L_(rm, F['kick']) - 0.05), r3(L_(rm, F['kick_c']) + 0.3), WHITE, 0.35), open_corner(r3(L_(rm, F['kick_c']) - 0.3), d)],
        scr=[pin('X3', 'SAME MISTAKE', r3(W('rotation') - e0), r3(L_(rm, F['kick_c']) + 0.1), tone='tagRed'),
             pin('O4', 'OPEN', r3(L_(rm, F['shot']) - 0.25), d, tone='tagRed')])
    # ------------------------------------------------ S6 21.84-26.76: a different player, player height: listens, taps his chest, asks
    e0, e1 = e1, W('question', end=True) + 0.15
    d = r3(e1 - e0)
    p0 = r3(L['REACT_START'] - 0.35)
    rm = lin(d, p0, 1.0)
    add('s6', 'THE PLAYER WHO LISTENS (player height): chest to the coach, taps his chest, asks one question', e0, e1, 'L', rm,
        [key(0, ph('L', p0, dist=6.6, yaw=262, h=1.0)), key(d, ph('L', p0, dist=5.6, yaw=272, h=1.0), 'inOut')], [],
        scr=[pin('X3', 'LISTENS', r3(W('listens') - e0), r3(W('asks') - e0 - 0.1), dy=-60, tone='tag'),
             pin('X3', 'ASKS', r3(W('asks') - e0), d, dy=-60, tone='tag')])
    # ------------------------------------------------ S7 26.76-30.02: the answer: sink BEFORE the pass (camera B, slow, the successful branch)
    e0, e1 = e1, W('before', 2, end=True) + 0.15
    d = r3(e1 - e0)
    rm = lin(d, 0.95, r3((2.68 - 0.95) / d))
    cB7 = fixed('X', ['X3', 'O3', 'O4', 'X4', 'O2'], [0.95, 2.6], yaw=-22, pitch=52, fov=37, safe=SAFE, dmin=6.0)
    add('s7', 'BEFORE THE PASS (camera B, slow): X3 sinks while O2 still has the ball', e0, e1, 'X', rm,
        [key(0, cB7), key(d, dict(cB7, yaw=r3(cB7['yaw'] + 4), dist=r3(cB7['dist'] * 0.96)), 'inOut')],
        [ring('X3', 0.0, d, BLUE, 1.15), ring('O2', 0.0, d, WHITE, 1.0),
         xroute('X3', X['WEAK_WING_SINK_START'], X['WEAK_WING_SINK_ESTABLISHED'], L_(rm, X['WEAK_WING_SINK_START']), d, GOLD, 0.13)],
        scr=[pin('X3', 'BEFORE', r3(W('before', 2) - e0), d, tone='tag')])
    # ------------------------------------------------ S8 30.02-35.0: next possession, the correct rotation (camera A, real speed)
    e0, e1 = e1, W('three', 3, end=True) + 0.12
    d = r3(e1 - e0)
    rm = lin(d, 0.75, r3((5.6 - 0.75) / d))
    cA8 = fixed('X', ['O2', 'X4', 'X3', 'O4', 'O3'], [1.0, 2.8, 4.6, 5.5], yaw=-34, pitch=42, fov=38, safe=SAFE, dmin=6.5, extra=[RIM])
    add('s8', 'NEXT POSSESSION (camera A): sink early, sprint on the pass, the corner is covered, no open three', e0, e1, 'X', rm,
        [key(0, cA8), key(d, dict(cA8, yaw=r3(cA8['yaw'] - 6)), 'inOut')],
        [ring('X3', 0.0, d, GOLD, 1.15), bpath('O2', 'O4', r3(L_(rm, X['kick']) - 0.05), r3(L_(rm, X['kick_c']) + 0.4), WHITE, 0.35),
         xroute('X3', X['CORNER_ROTATION_START'], X['CORNER_CLOSEOUT'], L_(rm, X['CORNER_ROTATION_START']), d, GOLD, 0.13)],
        scr=[pin('X3', 'SINK', r3(W('sinks') - e0), r3(W('sprints') - e0 - 0.1), tone='tag'),
             pin('X3', 'ON THE PASS', r3(W('sprints') - e0), r3(L_(rm, X['CORNER_CLOSEOUT']) + 0.1), tone='tag'),
             pin('O4', 'CONTESTED', r3(L_(rm, X['CORNER_CLOSEOUT']) - 0.1), d, tone='tag')])
    # ------------------------------------------------ S9 35.0-41.1: respect != silence: the whole correct possession from above (the X)
    e0, e1 = e1, W('defend', end=True) + 0.26
    d = r3(e1 - e0)
    rm = lin(d, 0.25, r3((6.25 - 0.25) / d))
    cT9 = fixed('X', ALL, [0.3, 2.5, 4.0, 5.6], yaw=0, pitch=20, fov=40, safe=(0.27, 0.06, 0.1, 0.26), dmin=9.0, extra=[RIM])
    add('s9', 'GAME SPEED (overhead): the corrected possession, both rotations drawn from the real tracks', e0, e1, 'X', rm,
        [key(0, cT9), key(d, dict(cT9, dist=r3(cT9['dist'] * 0.94), yaw=6), 'inOut')],
        [xroute('X3', X['CORNER_ROTATION_START'], X['CORNER_CLOSEOUT'], L_(rm, X['CORNER_ROTATION_START']), d, GOLD),
         xroute('X4', X['WING_ROTATION_START'], X['WING_RECOVERY_COMPLETE'], L_(rm, X['WING_ROTATION_START']), d, GOLD)])
    # ------------------------------------------------ S10 close (after the photos): the covered possession held, wide, slow push
    e0, e1 = W('after', end=True) + 0.02, XE.DUR
    d = r3(e1 - e0)
    rm = [[0, 6.1], [d, 6.1]]
    cA10 = fixed('X', ALL, [6.1], yaw=24, pitch=46, fov=38, safe=(0.06, 0.06, 0.34, 0.16), dmin=9.0, extra=[RIM])
    add('s10', 'CLOSE: the covered possession, held, slow push in', e0, e1, 'X', rm,
        [key(0, dict(cA10, dist=r3(cA10['dist'] * 1.06))), key(d, cA10, 'inOut')], [])
    dur = r3(cur[0])
    props = {'episode': episode(shots, dur, 'e2a-mindset10-plates', 'E2A MINDSET EP10 RESPECT YOUR COACH (3D plates)', look=look)}
    return props, {'duration': dur, 'map': MAP}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta-out')
    a = ap.parse_args()
    props, meta = build()
    json.dump(props, open(a.out, 'w'))
    if a.meta_out:
        json.dump(meta, open(a.meta_out, 'w'), indent=1)
    print(meta['duration'], [(m['id'], m['edit']) for m in meta['map']])
