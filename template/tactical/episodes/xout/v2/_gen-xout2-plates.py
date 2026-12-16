#!/usr/bin/env python3
"""THE X-OUT V2 - the 3D plates (owner brief 16 Dec 2026 23:03Z). Plays: F = xout2-fail (correct help, late weak side, open
three), X = xout2 (sink early, both rotations on the pass), Q = xout2-read (quiz, held at the pick-up).
Two camera families only: A = cinematic three-quarter (pitch 34-44: drive, help, closeouts) and B = elevated tactical /
overhead (pitch 50-90: responsibilities, sink, the X, game speed). Graphics follow the real events and the REAL tracks:
assignment tether X4-O4 (fades when he commits), ABANDONED CORNER (red open space at O4 from the help start), route trails
drawn from the defenders' actual paths (the X emerges from the movement), ball path of the actual pass.
Colours: WHITE offence, GOLD = X4 the low man, light BLUE = X3 the wing defender, RED = the open shooter / the error.
  python3 tactical/episodes/xout/v2/_gen-xout2-plates.py --out /tmp/xo2/plates.json --meta-out /tmp/xo2/plates-meta.json [--clean] [--look2]
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from xout2_lib import (M, GOLD, WHITE, RED, ALL, r3, key, pos, fixed, inv, ring, route, bpath, pin, episode)  # noqa: E402
import xout2_edit as XE  # noqa: E402

LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.92}
BLUE = '#8EC5F0'
E = lambda xy: [round(-xy[0], 3), round(xy[1], 3)]          # coach frame -> engine frame
RIM = (0.0, 1.575, 3.05)
F, X, Q = M['F'], M['X'], M['Q']
SAFE = (0.05, 0.05, 0.19, 0.23)          # titles above, white subtitles below (subY 1480)
W = lambda w, n=1, end=False: XE.wt(w, n, end)
CORNER = (-6.85, 1.3)


def tether(a, b, fr, to, color=GOLD):
    return {'type': 'tether', 'a': a, 'b': b, 'assign': True, 'color': color, 'w': 0.05, 'from': r3(fr), 'to': r3(to)}


def open_corner(fr, to, r=1.25):
    return {'type': 'openSpace', 'at': E(CORNER), 'r': r, 'color': RED, 'from': r3(fr), 'to': r3(to)}


def xroute(p, t0, t1, fr, to, color, width=0.15):
    """route drawn from the player's REAL track; long decay so both routes stay on the floor and the X appears"""
    return route(p, t0, t1, fr, to, color, False, width, 30.0)


def path(p, pts, fr, to, color=WHITE, dashed=True, width=0.1, draw=0.5, **kw):
    return {'type': 'route', 'player': p, 't0': 0.0, 't1': 0.0, 'pts': pts, 'color': color, 'dashed': dashed, 'width': width, 'draw': draw,
            'from': r3(fr), 'to': r3(to), **kw}


def build(clean=False, look=None):
    shots, MAP, cur = [], [], [0.0]

    def add(sid, name, e0, e1, pk, rm, cam, ov3, scr=()):
        d = r3(e1 - e0)
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            assert b > a, (sid, a, b)
            s = (pb - pa) / (b - a)
            assert s == 0 or 0.2 <= s <= 1.2, ('speed', sid, round(s, 3))
        assert abs(rm[-1][0] - d) < 0.02, (sid, rm[-1][0], d)
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': pk, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': [] if clean else ov3, 'screen': [] if clean else list(scr), 'sfx': []})
        MAP.append({'id': sid, 'edit': [r3(e0), r3(e1)], 'plate': r3(cur[0]), 'name': name, 'play': pk, 'remap': rm})
        cur[0] += d

    L = lambda rm, pt: r3(inv(rm, pt))        # play time -> shot-local time
    # ---------------------------------------------------------------- S1 HOOK 0-4.55 (fail, real speed from mid-drive)
    e0, e1 = 0.0, 4.55
    d = r3(e1 - e0)
    rm = [[0, 1.0], [d, 1.0 + d]]
    cA1 = fixed('F', ['O2', 'X2', 'X4', 'X5'], [1.0, 2.3], yaw=38, pitch=40, fov=36, safe=SAFE, dmin=4.6, extra=[RIM])
    cA2 = fixed('F', ['O2', 'X4', 'O4', 'X3', 'O3'], [3.4, 4.6], yaw=12, pitch=44, fov=38, safe=SAFE, dmin=5.5, extra=[RIM])
    tk, tc, ts = L(rm, F['kick']), L(rm, F['kick_c']), L(rm, F['shot'])
    add('s1', 'HOOK (camera A): baseline burst, the low man walls the drive (layup stopped), skip, the corner is open: three', e0, e1, 'F', rm,
        [key(0, cA1), key(r3(tk - 0.15), cA1), key(r3(tc + 0.25), cA2, 'inOut'), key(d, cA2)],
        [ring('X4', 0.0, r3(tk + 0.2), GOLD, 1.1), bpath('O2', 'O4', r3(tk - 0.05), r3(tc + 0.4), WHITE, 0.35),
         open_corner(r3(tc - 0.35), d)],
        scr=[pin('O4', 'WIDE OPEN', r3(ts - 0.3), d, tone='tagRed')])
    # ---------------------------------------------------------------- S2 4.55-7.0 "Because the rotation wasn't finished." (wing defender late)
    e0, e1 = 4.55, 7.0
    d = r3(e1 - e0)
    rm = [[0, 3.5], [d, 4.3]]
    cB2 = fixed('F', ['X3', 'O3', 'O4', 'X4'], [3.5, 4.3], yaw=-24, pitch=54, fov=36, safe=SAFE, dmin=5.5)
    add('s2', 'NOT FINISHED (camera B, slow): the wing defender X3 is still on the wing and only leaves on the catch', e0, e1, 'F', rm,
        [key(0, cA2), key(0.6, cB2, 'inOut'), key(d, dict(cB2, dist=r3(cB2['dist'] * 0.96)))],
        [ring('X3', 0.3, d, BLUE, 1.15), open_corner(0.0, d)],
        scr=[pin('X3', 'LATE', r3(L(rm, F['kick_c']) + 0.1), d, tone='tagRed')])
    # ---------------------------------------------------------------- S3 7.0-9.0 "This is the X-Out." (overhead: the X from the real routes)
    e0, e1 = 7.0, 9.0
    d = r3(e1 - e0)
    rm = [[0, 2.65], [d, 4.95]]
    rm = [[0, 2.65], [d, r3(2.65 + 1.15 * d)]]
    cTop = fixed('X', ['X3', 'X4', 'O3', 'O4', 'O2'], [2.7, 3.6, 5.1], yaw=0, pitch=14, fov=38, safe=(0.25, 0.06, 0.08, 0.24), dmin=6.0)
    add('s3', 'THE X-OUT (camera B overhead): X3 down to the corner, X4 up to the wing on the pass - the routes cross', e0, e1, 'X', rm, [key(0, cTop), key(d, cTop)],
        [xroute('X3', X['CORNER_ROTATION_START'], X['CORNER_CLOSEOUT'], 0.0, d, BLUE), xroute('X4', X['WING_ROTATION_START'], X['WING_RECOVERY_COMPLETE'], 0.0, d, GOLD)])
    # ---------------------------------------------------------------- S4 9.0-12.9 "Watch the low man. He leaves the corner to stop the baseline drive."
    e0, e1 = 9.0, 12.9
    d = r3(e1 - e0)
    rm = [[0, 0.0], [d, 2.5]]
    cB4 = fixed('F', ['O2', 'X2', 'X4', 'O4', 'X5', 'X3'], [0.0, 1.4, 2.5], yaw=14, pitch=52, fov=36, safe=SAFE, dmin=6.5, extra=[RIM])
    th, te = L(rm, F['LOW_MAN_HELP_START']), L(rm, F['LOW_MAN_HELP_ESTABLISHED'])
    add('s4', 'LOW MAN (camera B): X4 guards the corner (assignment line), the drive beats X2, X4 leaves the corner and walls the drive', e0, e1, 'F', rm,
        [key(0, cB4), key(d, dict(cB4, yaw=r3(cB4['yaw'] + 6)), 'inOut')],
        [tether('X4', 'O4', 0.15, r3(th + 0.35)), ring('X4', 0.15, d, GOLD, 1.1), open_corner(r3(th + 0.1), d),
         xroute('X4', F['LOW_MAN_HELP_START'], F['LOW_MAN_HELP_ESTABLISHED'], th, d, GOLD, 0.13)],
        scr=[pin('X4', 'LOW MAN', 0.3, r3(th), tone='tag'), pin('X4', 'STOPS THE DRIVE', r3(te - 0.2), d, tone='tag')])
    # ---------------------------------------------------------------- S5 12.9-15.6 "Now the wing defender has two shooters to cover."
    e0, e1 = 12.9, 15.6
    d = r3(e1 - e0)
    rm = [[0, 2.15], [d, 2.55]]
    rm = [[0, 2.1], [d, r3(2.1 + 0.25 * d)]]
    cB5 = fixed('F', ['X3', 'O3', 'O4', 'X4'], [2.1, 2.8], yaw=-26, pitch=52, fov=36, safe=SAFE, dmin=5.5)
    tw = r3(W('two') - e0)
    add('s5', 'TWO SHOOTERS (camera B, weak side): X3 alone between O3 and O4', e0, e1, 'F', rm,
        [key(0, cB4), key(0.8, cB5, 'inOut'), key(d, dict(cB5, dist=r3(cB5['dist'] * 0.95)))],
        [ring('X3', 0.4, d, BLUE, 1.15), ring('O3', r3(tw - 0.1), d, RED, 1.0), ring('O4', r3(tw - 0.1), d, RED, 1.0)],
        scr=[pin('X3', 'WING DEFENDER', 0.5, r3(tw), tone='tag')])
    # ---------------------------------------------------------------- S6 15.6-18.2 "So what does he do? Sink early." (rewind: the successful branch)
    e0, e1 = 15.6, 18.2
    d = r3(e1 - e0)
    rm = [[0, 0.95], [d, 2.15]]
    rm = [[0, 0.9], [d, r3(0.9 + 0.48 * d)]]
    cB6 = fixed('X', ['X3', 'O3', 'O4', 'X4', 'O2'], [0.9, 2.15], yaw=-22, pitch=54, fov=37, safe=SAFE, dmin=6.0)
    add('s6', 'SINK EARLY (camera B, same side): X3 sinks while O2 still dribbles', e0, e1, 'X', rm, [key(0, cB6), key(d, dict(cB6, yaw=r3(cB6['yaw'] + 4)), 'inOut')],
        [ring('X3', 0.0, d, BLUE, 1.15), xroute('X3', X['WEAK_WING_SINK_START'], X['WEAK_WING_SINK_ESTABLISHED'], L(rm, X['WEAK_WING_SINK_START']), d, BLUE, 0.13)],
        scr=[pin('X3', 'SINK', r3(W('sink') - e0), d, tone='tag')])
    # ---------------------------------------------------------------- S7 18.2-24.1 the pass, both rotations (camera A, editorial slow motion)
    e0, e1 = 18.2, 24.1
    d = r3(e1 - e0)
    rm = [[0, 2.15], [d, r3(2.15 + 0.53 * d)]]
    cA7 = fixed('X', ['O2', 'X4', 'X3', 'O4', 'O3'], [2.2, 3.6, 5.2], yaw=-34, pitch=40, fov=38, safe=SAFE, dmin=6.0, extra=[RIM])
    cA7b = fixed('X', ['X4', 'X3', 'O4', 'O3'], [3.8, 5.3], yaw=-40, pitch=42, fov=38, safe=SAFE, dmin=5.5)
    tk7, tc7 = L(rm, X['kick']), L(rm, X['kick_c'])
    add('s7', 'BALL IN THE AIR (camera A, slow): the skip leaves, X3 sprints to the corner and X4 recovers to the wing at the same time', e0, e1, 'X', rm,
        [key(0, cA7), key(r3(tc7), cA7), key(d, cA7b, 'inOut')],
        [bpath('O2', 'O4', r3(tk7 - 0.05), r3(tc7 + 0.5), WHITE, 0.35),
         xroute('X3', X['CORNER_ROTATION_START'], X['CORNER_CLOSEOUT'], L(rm, X['CORNER_ROTATION_START']), d, BLUE, 0.13),
         xroute('X4', X['WING_ROTATION_START'], X['WING_RECOVERY_COMPLETE'], L(rm, X['WING_ROTATION_START']), d, GOLD, 0.13)],
        scr=[pin('X3', 'CORNER', r3(W('sprints') - e0), d, tone='tag'), pin('X4', 'WING', r3(W('recovers') - e0), d, tone='tag')])
    # ---------------------------------------------------------------- S8 24.1-27.2 "Two defenders. Two crossing rotations." (overhead: the X)
    e0, e1 = 24.1, 27.2
    d = r3(e1 - e0)
    rm = [[0, 2.55], [d, r3(2.55 + 0.9 * d)]]
    add('s8', 'THE X (camera B overhead): both real routes drawn as they happen; they cross', e0, e1, 'X', rm, [key(0, cTop), key(d, dict(cTop, dist=r3(cTop['dist'] * 0.95)), 'inOut')],
        [bpath('O2', 'O4', r3(L(rm, X['kick']) - 0.05), r3(L(rm, X['kick_c']) + 0.3), WHITE, 0.35),
         xroute('X3', X['CORNER_ROTATION_START'], X['CORNER_CLOSEOUT'], L(rm, X['CORNER_ROTATION_START']), d, BLUE),
         xroute('X4', X['WING_ROTATION_START'], X['WING_RECOVERY_COMPLETE'], L(rm, X['WING_ROTATION_START']), d, GOLD)])
    # ---------------------------------------------------------------- S9 27.2-30.9 "Don't wait for the catch. Move while the ball is in the air." (replay at the release)
    e0, e1 = 27.2, 30.9
    d = r3(e1 - e0)
    rm = [[0, 2.5], [d, r3(2.5 + 0.32 * d)]]
    cA9 = fixed('X', ['X3', 'X4', 'O4', 'O3'], [2.5, 3.7], yaw=-48, pitch=36, fov=36, safe=SAFE, dmin=5.0)
    add('s9', 'REPLAY at the release (camera A low, slow): both defenders accelerate before the catch', e0, e1, 'X', rm, [key(0, cA9), key(d, dict(cA9, yaw=r3(cA9['yaw'] + 6)), 'inOut')],
        [bpath('O2', 'O4', r3(L(rm, X['kick']) - 0.05), d, WHITE, 0.35),
         xroute('X3', X['CORNER_ROTATION_START'], X['CORNER_CLOSEOUT'], L(rm, X['CORNER_ROTATION_START']), d, BLUE, 0.13),
         xroute('X4', X['WING_ROTATION_START'], X['WING_RECOVERY_COMPLETE'], L(rm, X['WING_ROTATION_START']), d, GOLD, 0.13)])
    # ---------------------------------------------------------------- S10 30.9-36.4 game speed (camera B, minimal graphics)
    e0, e1 = 30.9, 36.4
    d = r3(e1 - e0)
    rm = [[0, 0.55], [d, r3(0.55 + d)]]
    gcam = fixed('X', ALL, [0.55, 2.5, 4.0, 5.6], yaw=10, pitch=50, fov=38, safe=SAFE, dmin=8.0, extra=[RIM])
    add('s10', 'GAME SPEED (camera B): the whole possession at real speed', e0, e1, 'X', rm, [key(0, gcam), key(d, dict(gcam, yaw=r3(gcam['yaw'] - 10)), 'inOut')],
        [ring('X3', r3(W('corner', 3) - e0 - 0.15), d, BLUE, 1.1), ring('X4', r3(W('wing', 3) - e0 - 0.15), d, GOLD, 1.1)])
    # ---------------------------------------------------------------- S11 36.4-43.7 quiz (you're the driver)
    e0, e1 = 36.4, XE.DUR
    d = r3(e1 - e0)
    tp = r3(W('up', 1) - e0)                      # "steps up." -> the pick-up
    rm = [[0, 0.6], [tp, Q['LOW_MAN_HELP_ESTABLISHED'] + 0.1], [r3(tp + 1.6), r3(Q['LOW_MAN_HELP_ESTABLISHED'] + 0.75)], [d, r3(Q['LOW_MAN_HELP_ESTABLISHED'] + 0.75)]]
    qcam0 = fixed('Q', ['O2', 'X2', 'X4'], [0.6, 1.6], yaw=40, pitch=42, fov=36, safe=SAFE, dmin=4.8, extra=[RIM])
    qcam = fixed('Q', ['O2', 'X2', 'X4', 'X3', 'O3', 'O4', 'O5', 'X5'], [2.3, 3.0], yaw=34, pitch=50, fov=38, safe=(0.06, 0.06, 0.19, 0.42), dmin=6.0, extra=[RIM])
    tr = r3(W('finish') - e0)
    pq = Q['LOW_MAN_HELP_ESTABLISHED'] + 0.75
    o2 = pos('Q', 'O2', pq)
    add('s11', "QUIZ: you're the driver (gold), the low man steps up; finish / corner / wing", e0, e1, 'Q', rm,
        [key(0, qcam0), key(r3(tp - 0.3), qcam, 'inOut'), key(d, qcam)],
        [ring('O2', 0.2, d, GOLD, 1.1), ring('X4', r3(W('low', 3) - e0 - 0.1), d, RED, 1.05),
         path('O2', [E(o2), E((0.9, 1.6))], tr, d, WHITE, True, 0.1, 0.35, label='A', labelSize=0.5),
         path('O2', [E(o2), E(pos('Q', 'O4', pq))], r3(tr + 0.45), d, WHITE, True, 0.1, 0.35, label='B', labelSize=0.5),
         path('O2', [E(o2), E(pos('Q', 'O3', pq))], r3(tr + 1.0), d, WHITE, True, 0.1, 0.35, label='C', labelSize=0.5)],
        scr=[pin('O2', 'YOU', 0.3, r3(tp - 0.4), tone='tag'), pin('X4', 'STEPS UP', r3(W('steps') - e0), r3(tr), tone='tagRed')])
    dur = r3(cur[0])
    props = {'episode': episode(shots, dur, 'e2a-xout2-plates', 'THE X-OUT V2 (3D plates)', look=look)}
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
