#!/usr/bin/env python3
"""THE X-OUT (E2A original version of an owner Instagram reference, 16 Dec 2026) - the 3D PLATES of the edit.

Plays (plays_xout.py, helpkit): F = xout-fault (the low man stops the layup, nobody rotates, corner three), X = xout (the
wing defender sinks between two, takes the corner on the pass, the low man sprints to the wing: the paths cross = the X),
Q = xout-read (same drive, held at the pick-up for the quiz). YOU = X4 (the low man, guards the corner shooter O4).

Graphic language: WHITE = offence, E2A GOLD = YOU (X4) / the correct rotation, light BLUE = the wing defender X3,
RED = the defensive error / the shooters left open. Max 2 tactical graphics at a time; pins one or two words.
Plates are laid one after the other; _gen-xout-cinematic.py places them on the edit by the shot map.

  python3 tactical/episodes/xout/_gen-xout-plates.py --out /tmp/xo/plates.json --meta-out /tmp/xo/plates-meta.json [--look2]
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from xout_lib import (PL, M, GOLD, WHITE, RED, ALL, r3, key, pos, fixed, inv, ring, route, bpath, pin, focus, episode)  # noqa: E402
import xout_edit as XE  # noqa: E402

LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.92}
BLUE = '#8EC5F0'
E = lambda xy: [round(-xy[0], 3), round(xy[1], 3)]          # coach frame -> engine frame
RIM = (0.0, 1.575, 3.05)
F_M, X_M = M['F'], M['X']
SPLIT = (-3.05, 5.0)
MYAW, MPITCH = 0, 52        # tactical master: from half court, basket at the top
SAFE = (0.07, 0.07, 0.22, 0.25)
W = lambda w, n=1, end=False: XE.wt(w, n, end)


def path(p, pts, fr, to, color=WHITE, dashed=True, width=0.1, draw=0.5, **kw):
    return {'type': 'route', 'player': p, 't0': 0.0, 't1': 0.0, 'pts': pts, 'color': color, 'dashed': dashed, 'width': width, 'draw': draw,
            'from': r3(fr), 'to': r3(to), **kw}


def build(clean=False, look=None):
    shots, MAP, cur = [], [], [0.0]

    def add(sid, name, e0, e1, pk, rm, cam, ov3, scr=(), lo=0.0, hi=1.36):
        d = r3(e1 - e0)
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            assert b > a, (sid, a, b)
            s = (pb - pa) / (b - a)
            assert s == 0 or lo <= s <= hi, ('speed', sid, round(s, 3))
        assert abs(rm[-1][0] - d) < 0.02, (sid, rm[-1][0], d)
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': pk, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
                      'ov3': [] if clean else ov3, 'screen': [] if clean else list(scr), 'sfx': []})
        MAP.append({'id': sid, 'edit': [r3(e0), r3(e1)], 'plate': r3(cur[0]), 'name': name, 'play': pk, 'remap': rm})
        cur[0] += d

    still = lambda cam, d: [key(0, cam), key(d, cam)]
    # ------------------------------------------------ h0 HOOK 0-6.85 (fault play) "I stopped the layup! ... corner three on me?"
    e0, e1 = 0.0, 6.85
    d = e1 - e0
    rm = [[0, 0.2], [4.3, 5.6], [d, 6.3]]
    c_drive = fixed('F', ['O2', 'X2', 'X4', 'X5'], [0.8, 2.6], yaw=MYAW + 35, pitch=62, fov=36, safe=(0.1, 0.1, 0.24, 0.27), dmin=5.0, extra=[RIM])
    c_shot = fixed('F', ['O2', 'X4', 'O4', 'X3', 'O3'], [2.8, 4.4], yaw=MYAW - 10, pitch=60, fov=40, safe=SAFE, dmin=6.0, extra=[RIM])
    tk = inv(rm, F_M['kick'])
    ts = inv(rm, F_M['shot'])
    add('h0', 'HOOK: baseline drive, YOU (X4) wall it - layup stopped; skip to the corner, nobody rotated: corner three', e0, e1, 'F', rm,
        [key(0, c_drive), key(r3(tk - 0.2), c_drive), key(r3(tk + 0.9), c_shot, 'inOut'), key(d, c_shot)],
        [ring('X4', 0.3, r3(tk + 0.1), GOLD, 1.1), route('O2', 0.8, 2.6, 0.4, r3(tk), WHITE, False, 0.12, 1.4),
         bpath('O2', 'O4', r3(tk - 0.05), r3(tk + 1.0), WHITE, 0.4), ring('O4', r3(tk + 0.6), d, RED, 1.1)],
        scr=[pin('X4', 'YOU', 0.4, r3(tk), tone='tag'), pin('O4', 'WIDE OPEN', r3(ts - 0.4), d, tone='tagRed')])
    # ------------------------------------------------ fw 6.85-10.35 "Nobody's blaming you. Look at your teammate on the wing." (fault play, frame before the kick)
    e0, e1 = 6.85, 10.35
    d = e1 - e0
    rm = [[0, 2.45], [d, 2.62]]
    c_left = fixed('F', ['X3', 'O3', 'O4', 'X4'], [2.45, 2.62], yaw=MYAW - 30, pitch=56, fov=36, safe=(0.1, 0.1, 0.24, 0.27), dmin=5.5)
    c_left2 = dict(c_left, yaw=r3(c_left['yaw'] - 6), dist=r3(c_left['dist'] * 0.94))
    tl = r3(W('look') - e0)
    add('fw', 'REWIND: the wing defender X3 glued to O3 on the wing (attention), O4 alone in the corner', e0, e1, 'F', rm,
        [key(0, c_left), key(d, c_left2, 'inOut')],
        [ring('X3', r3(tl - 0.2), d, BLUE, 1.15), focus('X3', r3(tl - 0.2), d, 420, 0.35), ring('O4', 0.0, d, RED, 1.0)],
        scr=[pin('X3', 'YOUR TEAMMATE', r3(tl), d, tone='tag')])
    # ------------------------------------------------ fl 10.35-12.95 "Hold on, he's supposed to leave his man?"
    e0, e1 = 10.35, 12.95
    d = e1 - e0
    rm = [[0, 2.62], [d, 2.7]]
    add('fl', 'LEAVE HIS MAN? X3 between O3 (his man) and O4 (the corner)', e0, e1, 'F', rm, [key(0, c_left2), key(d, dict(c_left2, yaw=r3(c_left2['yaw'] - 4)), 'inOut')],
        [ring('X3', 0.0, d, BLUE, 1.15), ring('O3', 0.3, d, WHITE, 1.0),
         path('X3', [E(pos('F', 'X3', 2.62)), E((-5.6, 2.2))], 0.6, d, BLUE, True, 0.1, 0.5)],
        scr=[pin('O3', 'HIS MAN', 0.4, d, tone='mark')])
    # ------------------------------------------------ ft 12.95-16.2 "Yep. That's the X-out." (title in the edit) top view, the two paths cross
    e0, e1 = 12.95, 16.2
    d = e1 - e0
    rm = [[0, 2.7], [d, 4.6]]
    c_top = fixed('X', ['X3', 'X4', 'O3', 'O4', 'O2'], [2.7, 4.6], yaw=MYAW, pitch=16, fov=40, safe=(0.3, 0.08, 0.1, 0.25), dmin=6.0)
    add('ft', 'THE X-OUT: from above, X3 down to the corner, X4 up to the wing - the paths cross', e0, e1, 'X', rm, still(c_top, d),
        [route('X3', 2.85, 4.4, 0.2, d, BLUE, False, 0.14, 3.0), route('X4', 3.1, 4.6, 0.5, d, GOLD, False, 0.14, 3.0)])
    # ------------------------------------------------ r1 16.2-18.75 "Rewind. You start on the corner shooter."
    e0, e1 = 16.2, 18.75
    d = e1 - e0
    rm = [[0, 0.0], [d, 0.55]]
    mcam = fixed('X', ALL, [0.0, 1.5, 3.0], yaw=MYAW, pitch=MPITCH, fov=40, safe=SAFE, dmin=8.0, extra=[RIM])
    tc = r3(W('corner', 2) - e0)
    add('r1', 'REWIND: tactical master, YOU (X4) on the left-corner shooter O4', e0, e1, 'X', rm, still(mcam, d),
        [ring('X4', 0.3, d, GOLD, 1.1), ring('O4', r3(tc - 0.2), d, WHITE, 1.0)],
        scr=[pin('X4', 'YOU', 0.4, d, tone='tag'), pin('O4', 'CORNER SHOOTER', r3(tc), d, tone='mark')])
    # ------------------------------------------------ r2 18.75-23.15 "The drive gets past us on the baseline, so you slide over and stop the ball."
    e0, e1 = 18.75, 23.15
    d = e1 - e0
    rm = [[0, 0.55], [d, 2.6]]
    mcam2 = fixed('X', ['O2', 'X2', 'X4', 'X5', 'O5', 'O4', 'X3'], [0.8, 2.6], yaw=MYAW + 12, pitch=MPITCH, fov=38, safe=SAFE, dmin=7.0, extra=[RIM])
    tsl = r3(W('slide') - e0)
    add('r2', 'DRIVE: O2 beats X2 baseline; YOU (X4) slide over and stop the ball', e0, e1, 'X', rm, [key(0, mcam), key(d, mcam2, 'inOut')],
        [route('O2', 0.8, 2.6, 0.3, d, WHITE, False, 0.12, 2.4), route('X4', 1.0, 2.2, r3(tsl - 0.1), d, GOLD, False, 0.12, 2.4)],
        scr=[pin('O2', 'BASELINE', 0.6, r3(tsl), tone='mark'), pin('X4', 'STOP THE BALL', r3(tsl + 0.3), d, tone='tag')])
    # ------------------------------------------------ r3 23.15-27.55 "Now your wing defender is guarding two shooters. So where does he stand?" (X play before the sink)
    e0, e1 = 23.15, 27.55
    d = e1 - e0
    rm = [[0, 1.05], [d, 1.17]]
    c_two = fixed('X', ['X3', 'O3', 'O4', 'X4', 'O2'], [1.05, 1.17], yaw=MYAW - 22, pitch=50, fov=38, safe=(0.1, 0.1, 0.24, 0.27), dmin=6.0)
    t2 = r3(W('two') - e0)
    add('r3', 'TWO SHOOTERS: X3 (light blue) between O3 and O4 (red rings) - where does he stand?', e0, e1, 'X', rm, [key(0, mcam2), key(1.0, c_two, 'inOut'), key(d, c_two)],
        [ring('X3', 0.2, d, BLUE, 1.15), ring('O3', r3(t2 - 0.1), d, RED, 1.0), ring('O4', r3(t2 - 0.1), d, RED, 1.0)],
        scr=[pin('X3', 'WING DEFENDER', 0.4, r3(t2 - 0.1), tone='tag'), pin('X3', 'WHERE?', r3(W('where') - e0), d, tone='tag')])
    # ------------------------------------------------ r4 27.55-29.25 "Right in the middle of them?" (the split spot appears)
    e0, e1 = 27.55, 29.25
    d = e1 - e0
    rm = [[0, 1.17], [d, 1.2]]
    add('r4', 'THE MIDDLE: dashed line O3 - O4 and the split spot', e0, e1, 'X', rm, still(c_two, d),
        [ring('X3', 0.0, d, BLUE, 1.15), path('O3', [E(pos('X', 'O3', 1.2)), E(pos('X', 'O4', 1.2))], 0.15, d, WHITE, True, 0.08, 0.4),
         {'type': 'openSpace', 'at': list(SPLIT), 'r': 0.9, 'color': GOLD, 'from': 0.45, 'to': r3(d)}],
        scr=[])
    # ------------------------------------------------ r5 29.25-32.55 "Exactly. He sinks while the driver still has the ball."
    e0, e1 = 29.25, 32.55
    d = e1 - e0
    rm = [[0, 1.2], [d, 2.75]]
    add('r5', 'SINK: X3 sinks to the split while O2 still dribbles', e0, e1, 'X', rm, [key(0, c_two), key(d, dict(c_two, dist=r3(c_two['dist'] * 1.05)), 'inOut')],
        [ring('X3', 0.0, d, BLUE, 1.15), route('X3', 1.2, 2.4, 0.4, d, BLUE, False, 0.12, 2.4), ring('O2', r3(W('driver') - e0 - 0.1), d, WHITE, 1.0)],
        scr=[pin('X3', 'SINK', r3(W('sinks') - e0), d, tone='tag')])
    # ------------------------------------------------ r6 32.55-35.7 "The second that pass is thrown, he flies to the corner."
    e0, e1 = 32.55, 35.7
    d = e1 - e0
    rm = [[0, 2.7], [d, 4.05]]
    c_cor = fixed('X', ['X3', 'O4', 'O2', 'X4', 'O3'], [2.8, 4.05], yaw=MYAW - 26, pitch=54, fov=38, safe=SAFE, dmin=6.0)
    tp = inv(rm, X_M['kick'])
    add('r6', 'ON THE PASS: the skip leaves, X3 flies down to the corner', e0, e1, 'X', rm, [key(0, c_two), key(0.8, c_cor, 'inOut'), key(d, c_cor)],
        [bpath('O2', 'O4', r3(tp - 0.05), r3(tp + 1.4), WHITE, 0.4), route('X3', 2.83, 4.05, r3(tp), d, BLUE, False, 0.13, 2.4)],
        scr=[pin('X3', 'CORNER', r3(W('corner', 3) - e0 - 0.2), d, tone='tag')])
    # ------------------------------------------------ r7 35.7-39.65 "And I pick up his man? You got it. Call it out and sprint to the wing."
    e0, e1 = 35.7, 39.65
    d = e1 - e0
    rm = [[0, 2.95], [d, 4.75]]
    c_wing = fixed('X', ['X4', 'O3', 'X3', 'O4'], [3.0, 4.75], yaw=MYAW - 30, pitch=52, fov=38, safe=SAFE, dmin=6.0)
    add('r7', 'X-OUT: YOU (X4) call it and sprint up to the wing (O3)', e0, e1, 'X', rm, [key(0, c_cor), key(1.0, c_wing, 'inOut'), key(d, c_wing)],
        [ring('X4', 0.0, d, GOLD, 1.1), route('X4', 3.1, 4.75, 0.6, d, GOLD, False, 0.13, 2.4), ring('O3', 0.2, d, WHITE, 1.0)],
        scr=[pin('X4', 'X-OUT!', r3(W('call') - e0 - 0.1), r3(W('sprint') - e0), tone='tag'), pin('X4', 'WING', r3(W('sprint') - e0), d, tone='tag')])
    # ------------------------------------------------ r8 39.65-44.15 "Don't wait for the catch. Move while the ball is in the air. See the X?" top view, both paths
    e0, e1 = 39.65, 44.15
    d = e1 - e0
    rm = [[0, 2.6], [d, 4.8]]
    tx = r3(W('see') - e0)
    add('r8', 'BALL IN THE AIR: both move on the pass, from above: the two paths cross = the X', e0, e1, 'X', rm, [key(0, c_top), key(d, dict(c_top, dist=r3(c_top['dist'] * 0.92)), 'inOut')],
        [bpath('O2', 'O4', r3(inv(rm, X_M['kick']) - 0.05), r3(inv(rm, X_M['kick_c']) + 0.3), WHITE, 0.4),
         route('X3', 2.85, 4.4, r3(inv(rm, 2.85)), d, BLUE, False, 0.15, 4.0), route('X4', 3.1, 4.6, r3(inv(rm, 3.1)), d, GOLD, False, 0.15, 4.0)],
        scr=[])
    # ------------------------------------------------ gs 44.15-50.6 "Now at game speed. Corner. Wing. Already there." (real speed)
    e0, e1 = 44.15, 50.6
    d = e1 - e0
    p0 = r3(X_M['covered'] - (W('already') - e0))          # the swing catch lands on "Already there."
    rm = [[0, p0], [d, r3(p0 + d)]]
    gcam = fixed('X', ALL, [p0, 3.0, 5.0, r3(p0 + d)], yaw=MYAW + 20, pitch=48, fov=40, safe=SAFE, dmin=8.0, extra=[RIM])
    add('gs', 'GAME SPEED: the whole possession at real speed, the X-out covers corner and wing', e0, e1, 'X', rm, [key(0, gcam), key(d, dict(gcam, yaw=r3(gcam['yaw'] - 12)), 'inOut')],
        [ring('X3', r3(W('corner', 4) - e0 - 0.2), d, BLUE, 1.1), ring('X4', r3(W('wing', 4) - e0 - 0.2), d, GOLD, 1.1)],
        scr=[pin('X3', 'CORNER', r3(W('corner', 4) - e0), d, tone='tag'), pin('X4', 'WING', r3(W('wing', 4) - e0), d, tone='tag')])
    # ------------------------------------------------ q1 50.6-59.0 "Now flip it. You're the driver... What's your read? Comment A, B or C." (quiz)
    e0, e1 = 50.6, 59.0
    d = e1 - e0
    rm = [[0, 0.45], [2.4, 2.55], [d, 2.75]]
    qcam = fixed('Q', ['O2', 'X2', 'X4', 'X3', 'O3', 'O4', 'O5', 'X5'], [1.5, 2.6], yaw=MYAW + 40, pitch=56, fov=40, safe=(0.08, 0.08, 0.2, 0.42), dmin=6.0, extra=[RIM])
    qcam0 = fixed('Q', ['O2', 'X2', 'X4'], [0.45, 1.6], yaw=MYAW + 40, pitch=60, fov=36, safe=(0.1, 0.1, 0.24, 0.42), dmin=5.0, extra=[RIM])
    tr = r3(W('read') - e0 - 0.4)
    o2 = pos('Q', 'O2', 2.6)
    add('q1', "QUIZ: you're the driver (gold), the low man steps up; three options A rim / B corner / C wing", e0, e1, 'Q', rm,
        [key(0, qcam0), key(2.4, qcam, 'inOut'), key(d, qcam)],
        [ring('O2', 0.2, d, GOLD, 1.1), ring('X4', r3(W('low') - e0 - 0.1), d, RED, 1.05),
         path('O2', [E(o2), E((0.9, 1.6))], tr, d, WHITE, True, 0.1, 0.4, label='A', labelSize=0.5),
         path('O2', [E(o2), E(pos('Q', 'O4', 2.6))], r3(tr + 0.35), d, WHITE, True, 0.1, 0.4, label='B', labelSize=0.5),
         path('O2', [E(o2), E(pos('Q', 'O3', 2.6))], r3(tr + 0.7), d, WHITE, True, 0.1, 0.4, label='C', labelSize=0.5)],
        scr=[pin('O2', 'YOU', 0.3, r3(W('low') - e0), tone='tag'), pin('X4', 'STEPS UP', r3(W('steps') - e0), r3(tr), tone='tagRed')])
    dur = r3(cur[0])
    props = {'episode': episode(shots, dur, 'e2a-xout-plates', 'THE X-OUT (3D plates)', look=look)}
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
