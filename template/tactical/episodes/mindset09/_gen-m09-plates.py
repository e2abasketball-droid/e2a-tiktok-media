#!/usr/bin/env python3
"""E2A MINDSET EP09 - THE DIFFERENCE BETWEEN A LEADER AND A BOSS: the 3D plates (Tactical3D, v33 athletes, look2).
Plays: B = m09-boss, L = m09-leader (X-Out V2 failed possession + the reaction, opt-in v33gesture), X = xout2 (the correct
rotation). Shots are anchored to the words of the ONE voice take (m09_edit.wt); remaps are piecewise play-time keys.
Two camera families: TACTICAL (elevated, pitch 40-60: the possession) and HUMAN (player height, pitch ~78-80: body language).
Colours: GOLD = the captain / the correct defender, light BLUE = X3 (the weak-side wing), RED = the open shooter / blame.
  python3 tactical/episodes/mindset09/_gen-m09-plates.py --out /tmp/m9/plates.json --meta-out /tmp/m9/plates-meta.json
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from m09_lib import M, GOLD, WHITE, RED, BLUE, ALL, RIM, r3, key, pos, fixed, ring, route, bpath, pin, open_space, episode  # noqa: E402
import m09_edit as ED  # noqa: E402
import plays_mindset09 as PM  # noqa: E402

LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.92}
E = lambda xy: [round(-xy[0], 3), round(xy[1], 3)]
SAFE = (0.06, 0.06, 0.2, 0.26)
HSAFE = (0.08, 0.08, 0.16, 0.3)             # human shots: room for titles above and subtitles below
B, L, X = M['B'], M['L'], M['X']
W = ED.wt
CORNER = E((-6.85, 1.3))
SINK = E(PM.SINK)


def build(look=None):
    shots, MAP, cur = [], [], [0.0]

    def add(sid, name, e0, e1, pk, keys, cam, ov3=(), scr=()):
        """keys = [[edit t, play t], ...] in EDIT seconds; stored as shot-local remap"""
        d = r3(e1 - e0)
        rm = [[r3(a - e0), r3(b)] for a, b in keys]
        assert abs(rm[0][0]) < 1e-6 and abs(rm[-1][0] - d) < 1e-3, (sid, rm, d)
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            s = (pb - pa) / (b - a)
            assert s == 0 or 0.2 <= s <= 1.25, ('speed', sid, round(s, 3))
        shots.append({'id': sid, 'name': name, 'at': r3(cur[0]), 'play': pk, 'remap': rm, 'camera': cam,
                      'ov3': list(ov3), 'screen': list(scr), 'sfx': []})
        MAP.append({'id': sid, 'edit': [r3(e0), r3(e1)], 'plate': r3(cur[0]), 'name': name, 'play': pk, 'remap': rm})
        cur[0] += d

    def lt(keys, e0, pt):
        """play time -> shot-local time through the piecewise keys"""
        for (a, pa), (b, pb) in zip(keys, keys[1:]):
            if pb > pa and pa - 1e-6 <= pt <= pb + 1e-6:
                return r3(a + (b - a) * (pt - pa) / (pb - pa) - e0)
        raise ValueError(pt)

    # ------------------------------------------------ S1 HOOK: the captain points (human, slow)
    e0, e1 = 0.0, r3(W('watch') - 0.06)
    k = [[e0, 7.2], [e1, 9.35]]
    c1 = fixed('B', ['X1', 'X3'], [7.4, 9.3], yaw=-60, pitch=79, fov=30, safe=HSAFE, dmin=3.2)
    add('s1', 'HOOK (human): the best player points at a teammate', e0, e1, 'B', k,
        [key(0, c1), key(r3(e1 - e0), dict(c1, dist=r3(c1['dist'] * 0.9)), 'inOut')])
    # ------------------------------------------------ S2 the possession (tactical): help, skip, nobody rotates, three
    e0, e1 = e1, r3(W('now') - 0.04)
    k = [[e0, 0.6], [W('stopped'), B['LOW_MAN_HELP_ESTABLISHED']], [W('skipped'), B['kick']], [W('nobody'), r3(B['kick_c'] + 0.2)],
         [W('three'), B['shot_in']], [e1, r3(B['shot_in'] + 0.4)]]
    cA = fixed('B', ['O2', 'X2', 'X4', 'X5'], [0.6, 2.3], yaw=38, pitch=42, fov=36, safe=SAFE, dmin=4.8, extra=[RIM])
    cB = fixed('B', ['O2', 'X4', 'O4', 'X3', 'O3'], [3.0, 4.6], yaw=12, pitch=46, fov=38, safe=SAFE, dmin=5.5, extra=[RIM])
    tk, tc = lt(k, e0, B['kick']), lt(k, e0, B['kick_c'])
    add('s2', 'THE POSSESSION (tactical): X4 stops the drive, skip to the corner, X3 late, three', e0, e1, 'B', k,
        [key(0, cA), key(r3(tk - 0.2), cA), key(r3(tc + 0.3), cB, 'inOut'), key(r3(e1 - e0), cB)],
        [ring('X4', 0.0, r3(tk + 0.4), GOLD, 1.1), bpath('O2', 'O4', r3(tk - 0.05), r3(tc + 0.4)), open_space(CORNER, r3(tc - 0.5), r3(e1 - e0)),
         ring('X3', r3(W('nobody') - e0 - 0.1), r3(e1 - e0), BLUE, 1.1)],
        [pin('X4', 'STOPS THE DRIVE', r3(W('stopped') - e0 - 0.1), r3(tk + 0.3)), pin('X3', 'LATE', r3(W('nobody') - e0), r3(e1 - e0), tone='tagRed'),
         pin('O4', 'THREE.', r3(W('three') - e0 - 0.1), r3(e1 - e0), tone='tagRed')])
    # ------------------------------------------------ S3 the boss: walks over, points, blames (human)
    e0, e1 = e1, r3(W('his', 1) - 0.04)
    k = [[e0, 5.9], [W('points', 2), r3(B['POINT'] + 0.2)], [e1, 8.5]]
    c3a = fixed('B', ['X3', 'X4'], [6.0, 7.0], yaw=-60, pitch=76, fov=32, safe=HSAFE, dmin=4.0)
    c3a = dict(c3a, dist=min(c3a['dist'], 10.5))   # the captain walks INTO the frame (a wide fit put the camera in the stands)
    c3b = fixed('B', ['X1', 'X3'], [7.6, 8.5], yaw=-62, pitch=79, fov=30, safe=HSAFE, dmin=3.2)
    add('s3', 'THE BOSS (human): the captain walks over and points at X3 in front of everyone', e0, e1, 'B', k,
        [key(0, c3a), key(r3(W('points', 2) - e0 - 0.2), c3b, 'inOut'), key(r3(e1 - e0), dict(c3b, dist=r3(c3b['dist'] * 0.93)))],
        [ring('X1', 0.1, r3(W('points', 2) - e0), GOLD, 1.05)],
        [pin('X1', 'CAPTAIN', 0.2, r3(W('points', 2) - e0 - 0.1)), pin('X1', 'BLAMES', r3(W('blames') - e0 - 0.1), r3(e1 - e0), tone='tagRed')])
    # ------------------------------------------------ S4 the response: head down, nobody talks (human, on X3's face)
    e0, e1 = e1, r3(W('same') - 0.04)
    k = [[e0, 8.35], [W('drops'), 8.95], [e1, 11.6]]
    c4 = fixed('B', ['X3', 'X1'], [8.4, 11.4], yaw=30, pitch=80, fov=30, safe=HSAFE, dmin=3.0)
    add('s4', 'THE RESPONSE (human): X3 drops his head, X4 / X5 hands on hips, nobody talks', e0, e1, 'B', k,
        [key(0, c4), key(r3(e1 - e0), dict(c4, dist=r3(c4['dist'] * 1.12), yaw=r3(c4['yaw'] + 8)), 'inOut')])
    # ------------------------------------------------ S5 same mistake (tactical, overhead): the leader's possession
    e0, e1 = e1, r3(W('he', 3) - 0.04)
    k = [[e0, 3.2], [e1, r3(3.2 + 0.92 * (e1 - e0))]]
    c5 = fixed('L', ['O2', 'X4', 'O4', 'X3', 'O3'], [3.2, 5.2], yaw=0, pitch=18, fov=38, safe=(0.22, 0.06, 0.08, 0.26), dmin=6.0)
    add('s5', 'SAME MISTAKE (overhead): the same skip, the same open three', e0, e1, 'L', k, [key(0, c5), key(r3(e1 - e0), c5)],
        [open_space(CORNER, 0.0, r3(e1 - e0)), ring('X3', 0.0, r3(e1 - e0), BLUE, 1.1)])
    # ------------------------------------------------ S6a the leader: walks over, names the problem, shows the spot
    e0, e1 = e1, r3(W('owns') - 0.25)
    t_shows = W('shows')
    k = [[e0, 6.0], [t_shows, r3(L['SHOWS_SPOT'] + 0.25)], [e1, r3(L['OWNS_IT'] - 0.1)]]
    c6a = fixed('L', ['X1', 'X3', 'X4'], [6.2, 8.8], yaw=-112, pitch=62, fov=34, safe=HSAFE, dmin=4.2, extra=[(SINK[0], SINK[1], 0.0)])
    add('s6a', 'THE LEADER (elevated): walks over, names the problem, shows the sink spot', e0, e1, 'L', k,
        [key(0, c6a), key(r3(e1 - e0), dict(c6a, dist=r3(c6a['dist'] * 0.95)), 'inOut')],
        [ring('X1', 0.1, r3(e1 - e0), GOLD, 1.05), open_space(SINK, r3(W('sink') - e0 - 0.1), r3(e1 - e0), r=0.9, color=GOLD)],
        [pin('X1', 'SINK EARLIER', r3(W('sink') - e0 - 0.1), r3(e1 - e0))])
    # ------------------------------------------------ S6b owns his part, claps (human)
    e0, e1 = e1, r3(W('now', 2) - 0.04)
    k = [[e0, r3(L['OWNS_IT'] - 0.1)], [W('claps'), r3(L['CLAP'] + 0.25)], [e1, r3(L['CLAP'] + 1.25)]]
    c6b = fixed('L', ['X1', 'X3'], [9.3, 11.9], yaw=-110, pitch=80, fov=30, safe=HSAFE, dmin=3.0)
    add('s6b', 'THE LEADER (human): hand on the chest (owns it), then claps: next one', e0, e1, 'L', k,
        [key(0, c6b), key(r3(e1 - e0), dict(c6b, dist=r3(c6b['dist'] * 0.92)), 'inOut')],
        [], [pin('X1', 'OWNS IT', r3(W('owns') - e0), r3(W('claps') - e0 - 0.2)), pin('X1', 'NEXT ONE', r3(W('next', 2) - e0 - 0.1), r3(e1 - e0))])
    # ------------------------------------------------ S7 the team talks: the X-out (tactical)
    e0, e1 = e1, r3(W('with') - 0.04)
    k = [[e0, 1.3], [W('rotate'), r3(X['CORNER_ROTATION_START'])], [W('gone'), X['covered']], [e1, r3(X['covered'] + 0.3)]]
    c7 = fixed('X', ['O2', 'X4', 'X3', 'O4', 'O3'], [1.3, 3.6, 5.2], yaw=-34, pitch=42, fov=38, safe=SAFE, dmin=6.0, extra=[RIM])
    tk7, tc7 = lt(k, e0, X['kick']), lt(k, e0, X['kick_c'])
    add('s7', 'THE TEAM TALKS (tactical): X3 sinks, calls it, both rotate on the pass, the shot is gone', e0, e1, 'X', k,
        [key(0, c7), key(r3(e1 - e0), dict(c7, yaw=-40), 'inOut')],
        [bpath('O2', 'O4', r3(tk7 - 0.05), r3(tc7 + 0.5)),
         route('X3', X['CORNER_ROTATION_START'], X['CORNER_CLOSEOUT'], lt(k, e0, X['CORNER_ROTATION_START']), r3(e1 - e0), BLUE, False, 0.13),
         route('X4', X['WING_ROTATION_START'], X['WING_RECOVERY_COMPLETE'], lt(k, e0, X['WING_ROTATION_START']), r3(e1 - e0), GOLD, False, 0.13)],
        [pin('X3', 'X-OUT!', 0.1, r3(tk7)), pin('O3', 'CONTESTED', r3(W('gone') - e0 - 0.1), r3(e1 - e0), tone='tag')])
    # ------------------------------------------------ S9 the close: the leader's group together (human, slow)
    e0 = W('a', 3) - 0.25
    e1 = ED.DUR
    k = [[e0, 10.8], [e1, r3(10.8 + 0.25 * (e1 - e0))]]
    c9 = fixed('L', ['X1', 'X3', 'X4'], [10.8, 12.3], yaw=-125, pitch=78, fov=32, safe=(0.1, 0.1, 0.3, 0.3), dmin=3.5)
    add('s9', 'CLOSE (human): the group around the captain', r3(e0), e1, 'L', [[r3(e0), 10.8], [e1, r3(10.8 + 0.25 * (e1 - r3(e0)))]],
        [key(0, c9), key(r3(e1 - e0), dict(c9, dist=r3(c9['dist'] * 0.9)), 'inOut')])
    dur = r3(cur[0])
    props = {'episode': episode(shots, dur, 'e2a-m09-plates', 'E2A MINDSET EP09 (3D plates)', look=look)}
    return props, {'duration': dur, 'map': MAP}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta-out')
    a = ap.parse_args()
    props, meta = build(LOOK2)
    json.dump(props, open(a.out, 'w'))
    if a.meta_out:
        json.dump(meta, open(a.meta_out, 'w'), indent=1)
    print(meta['duration'], [(m['id'], m['edit'], m['plate']) for m in meta['map']])
