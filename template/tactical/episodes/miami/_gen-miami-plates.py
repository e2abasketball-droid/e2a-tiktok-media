#!/usr/bin/env python3
"""MIAMI ACTION - the 3D plates (owner brief 17 Dec 2026 11:47Z). Plays: R = miami-rim, P = miami-roller, C = miami-corner.
Two camera families only (owner): A = PLAYER HEIGHT (pitch 74-80, the eye of a player: handoff, screen, separation) and
B = OVERHEAD / cenital (pitch 8-16, basket up: alignment, the three reads, the spaces each defensive reaction opens).
Graphics follow the real events and tracks: GOLD = the attacker who matters now, white floor tags for the two actions
(HANDOFF = gold exchange ring on O1 + O2, BALL SCREEN = flat screen marker on O5: the two actions look different), red lite
rings only on the defender whose reaction creates the read, open-space discs where the defence opens the floor.
  python3 tactical/episodes/miami/_gen-miami-plates.py --out /tmp/mia/plates.json --meta-out /tmp/mia/plates-meta.json [--clean] [--look2]
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from miami_lib import (M, GOLD, WHITE, RED, ALL, r3, key, pos, fixed, inv, ring, route, bpath, pin, episode)  # noqa: E402
import miami_edit as ME  # noqa: E402

LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.92}
E = lambda xy: [round(-xy[0], 3), round(xy[1], 3)]          # coach frame -> engine frame
RIM = (0.0, 1.575, 3.05)
R, P, C = M['R'], M['P'], M['C']
SAFE = (0.05, 0.05, 0.19, 0.23)          # titles above, white subtitles below (subY 1480)
SAFE_TOP = (0.05, 0.05, 0.24, 0.23)
W = lambda w, n=1, end=False: ME.wt(w, n, end)
HY = float(os.environ.get('HOOK_YAW', '-40'))
PA = 77                                   # player-height pitch
PB = 12                                   # overhead pitch


def screen_mark(p, fr, to):
    return {'type': 'screen', 'player': p, 'n': 2, 'flat': True, 'from': r3(fr), 'to': r3(to)}


def open_space(xy, fr, to, r=1.2, color=GOLD):
    return {'type': 'openSpace', 'at': E(xy), 'r': r, 'color': color, 'from': r3(fr), 'to': r3(to)}


def path(p, pts, fr, to, color=WHITE, dashed=True, width=0.1, draw=0.5, **kw):
    return {'type': 'route', 'player': p, 't0': 0.0, 't1': 0.0, 'pts': pts, 'color': color, 'dashed': dashed, 'width': width, 'draw': draw,
            'from': r3(fr), 'to': r3(to), **kw}


def sep(a, b, fr, to):
    return {'type': 'separation', 'a': a, 'b': b, 'meters': False, 'from': r3(fr), 'to': r3(to)}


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
    # ------------------------------------------------------------ S1 HOOK 0-4.1 (read 1 at REAL SPEED: handoff, screen, layup)
    e0, e1 = 0.0, 4.1
    d = r3(e1 - e0)
    rm = [[0, 1.15], [d, r3(1.15 + d)]]
    cA1 = fixed('R', ['O1', 'O2', 'X2', 'O5', 'X5', 'X1'], [1.2, 2.0, 2.6], yaw=HY, pitch=PA, fov=40, safe=SAFE, dmin=7.0)
    cA1b = fixed('R', ['O2', 'X2', 'O5', 'X5'], [3.0, 4.0, 4.9], yaw=-4, pitch=PA - 4, fov=40, safe=SAFE, dmin=6.5, extra=[RIM])
    tho, tset, thit, tlay = L(rm, R['HANDOFF']), L(rm, R['ballscreen']), L(rm, R['ballscreen_hit']), L(rm, R['layup'])
    add('s1', 'HOOK (player height): dribble handoff + ball screen at real speed, X2 trails twice, layup', e0, e1, 'R', rm,
        [key(0, cA1), key(r3(thit - 0.2), cA1), key(r3(thit + 0.9), cA1b, 'inOut'), key(d, cA1b)],
        [ring('O2', 0.1, d, GOLD, 1.05), ring('O1', r3(tho - 0.6), r3(tho + 0.35), GOLD, 1.0), screen_mark('O5', r3(tset), r3(thit + 0.45))],
        scr=[pin('O1', 'HANDOFF', r3(tho - 0.45), r3(tho + 0.5), tone='tag'), pin('O5', 'BALL SCREEN', r3(thit - 0.35), r3(thit + 0.6), tone='mark')])
    # ------------------------------------------------------------ S2 4.1-6.4 "This is Miami Action." (overhead: the alignment)
    e0, e1 = 4.1, 6.4
    d = r3(e1 - e0)
    rm = [[0, 0.0], [d, r3(0.27 * d)]]
    cB = fixed('C', ALL, [0.0, 0.6, 2.0], yaw=0, pitch=PB, fov=46, safe=SAFE_TOP, dmin=8.0)
    add('s2', 'ALIGNMENT (overhead, basket up): 1 top with the ball, 2 right 45, 3 and 4 corners, 5 right elbow', e0, e1, 'C', rm,
        [key(0, dict(cB, dist=r3(cB['dist'] * 1.06))), key(d, cB, 'inOut')],
        [ring(o, 0.15 + 0.08 * i, d, GOLD if o in ('O1', 'O2', 'O5') else WHITE, 0.95) for i, o in enumerate(['O1', 'O2', 'O5', 'O3', 'O4'])],
        scr=[pin(o, n, r3(0.3 + 0.08 * i), d, tone='tag') for i, (o, n) in enumerate((('O1', '1'), ('O2', '2'), ('O5', '5'), ('O3', '3'), ('O4', '4')))])
    # ------------------------------------------------------------ S3 6.4-10.0 "A dribble handoff, immediately followed by a ball screen."
    e0, e1 = 6.4, 10.0
    d = r3(e1 - e0)
    rm = [[0, 0.55], [d, r3(0.55 + 0.75 * d)]]
    th_w, bs_w = r3(W('handoff') - e0), r3(W('ball') - e0)
    tho, tset, thit = L(rm, C['HANDOFF']), L(rm, C['ballscreen']), L(rm, C['ballscreen_hit'])
    add('s3', 'THE TWO ACTIONS (overhead): O1 dribbles at O2 -> HANDOFF (gold) -> O5 already set -> BALL SCREEN, O1 opens to the wing', e0, e1, 'C', rm,
        [key(0, cB), key(d, dict(cB, dist=r3(cB['dist'] * 0.93)), 'inOut')],
        [ring('O1', 0.0, r3(tho + 0.3), GOLD, 1.0), ring('O2', 0.2, d, GOLD, 1.05),
         route('O1', 0.0, C['HANDOFF'], 0.0, r3(tho + 0.6), GOLD, True, 0.11, 30.0),
         route('O2', 1.1, C['TURN_CORNER'] + 0.2, 0.4, d, WHITE, False, 0.12, 30.0),
         screen_mark('O5', r3(tset), d), ring('O5', r3(bs_w - 0.1), d, WHITE, 1.0),
         route('O1', C['dho_c'] + 0.1, C['dho_c'] + 1.6, r3(L(rm, C['dho_c'])), d, WHITE, True, 0.09, 30.0)],
        scr=[pin('O1', 'HANDOFF', r3(max(th_w, tho - 0.4)), r3(tho + 0.9), tone='tag'), pin('O5', 'BALL SCREEN', r3(bs_w), d, tone='mark')])
    # ------------------------------------------------------------ S4 10.0-12.45 "The first action creates the advantage." (player height, slow)
    e0, e1 = 10.0, 12.45
    d = r3(e1 - e0)
    rm = [[0, 1.68], [d, r3(1.68 + 0.32 * d)]]
    cA4 = fixed('C', ['O1', 'O2', 'X2', 'O5'], [1.7, 2.1, 2.45], yaw=-30, pitch=PA, fov=38, safe=SAFE, dmin=5.0)
    add('s4', 'ADVANTAGE 1 (player height, slow): O2 takes the handoff shoulder to shoulder, X2 has to go over O1: one step behind', e0, e1, 'C', rm,
        [key(0, cA4), key(d, dict(cA4, yaw=r3(cA4['yaw'] + 6), dist=r3(cA4['dist'] * 0.96)), 'inOut')],
        [ring('O2', 0.0, d, GOLD, 1.05), ring('X2', 0.6, d, RED, 1.0), sep('O2', 'X2', 0.9, d)],
        scr=[pin('X2', 'BEHIND', r3(W('advantage') - e0), d, tone='tagRed')])
    # ------------------------------------------------------------ S5 12.45-14.65 "The second makes it even bigger." (X2 hits the screen)
    e0, e1 = 12.45, 14.65
    d = r3(e1 - e0)
    rm = [[0, 2.47], [d, r3(2.47 + 0.36 * d)]]
    cA5 = fixed('C', ['O2', 'X2', 'O5', 'X5'], [2.5, 3.0, 3.25], yaw=-18, pitch=PA, fov=38, safe=SAFE, dmin=5.2)
    thit = L(rm, C['ballscreen_hit'])
    add('s5', 'ADVANTAGE 2 (player height, slow): X2 runs into O5 - the separation grows', e0, e1, 'C', rm,
        [key(0, cA5), key(d, dict(cA5, dist=r3(cA5['dist'] * 0.95)), 'inOut')],
        [ring('O2', 0.0, d, GOLD, 1.05), ring('X2', 0.0, d, RED, 1.0), sep('O2', 'X2', 0.0, d), screen_mark('O5', 0.0, r3(thit + 0.6))],
        scr=[pin('O5', 'BALL SCREEN', 0.1, r3(thit - 0.05), tone='mark'), pin('X2', 'SCREENED', r3(thit), d, tone='tagRed')])
    # ------------------------------------------------------------ S6 14.65-18.75 READ 1 "Defense trailing? Attack the rim." (overhead)
    e0, e1 = 14.65, 18.75
    d = r3(e1 - e0)
    rm = [[0, 2.3], [1.55, 2.95], [d, r3(2.95 + (d - 1.55))]]
    cR = fixed('R', ['O2', 'X2', 'O5', 'X5'], [2.3, 3.6, 4.9], yaw=0, pitch=PB, fov=40, safe=SAFE_TOP, dmin=7.0, extra=[RIM])
    tc, tl = L(rm, R['TURN_CORNER']), L(rm, R['layup'])
    add('s6', 'READ 1 (overhead): X2 trailing, X5 deep with the roller: the lane is open, O2 attacks the rim', e0, e1, 'R', rm,
        [key(0, cR), key(d, dict(cR, dist=r3(cR['dist'] * 0.95)), 'inOut')],
        [ring('O2', 0.0, d, GOLD, 1.05), ring('X2', 0.1, r3(tl), RED, 1.0), ring('X5', r3(W('trailing') - e0), r3(tl), RED, 1.0),
         open_space((-0.35, 4.3), r3(W('trailing') - e0), r3(tl - 0.2), 1.35),
         route('O2', R['TURN_CORNER'], R['layup'], r3(tc), d, GOLD, False, 0.14, 30.0)],
        scr=[pin('X2', 'TRAILING', r3(W('trailing') - e0 - 0.2), r3(tc + 0.6), tone='tagRed')])
    # ------------------------------------------------------------ S7 18.75-22.75 READ 2 "The big steps up? Hit the roller." (overhead)
    e0, e1 = 18.75, 22.75
    d = r3(e1 - e0)
    rm = [[0, 2.45], [1.7, 3.75], [2.7, 4.4], [d, r3(4.4 + (d - 2.7) * 1.19)]]
    cP = fixed('P', ['O2', 'X2', 'O5', 'X5'], [2.5, 4.0, 5.9], yaw=0, pitch=PB, fov=40, safe=SAFE_TOP, dmin=7.0, extra=[RIM])
    tpk, tpc = L(rm, P['pocket']), L(rm, P['pocket_c'])
    add('s7', 'READ 2 (overhead): X5 steps up to the level, O5 rolls behind him: pocket pass, catch, two steps, layup', e0, e1, 'P', rm,
        [key(0, cP), key(d, dict(cP, dist=r3(cP['dist'] * 0.95)), 'inOut')],
        [ring('X5', 0.0, r3(tpc), RED, 1.0), ring('O2', 0.0, r3(tpk + 0.3), GOLD, 1.0), ring('O5', r3(W('hit') - e0 - 0.3), d, GOLD, 1.05),
         open_space((1.15, 4.6), r3(W('up') - e0), r3(tpc - 0.1), 1.3),
         route('O5', P['ROLL'], P['layup'], 0.2, d, WHITE, False, 0.13, 30.0),
         bpath('O2', 'O5', r3(tpk - 0.05), r3(tpc + 0.4), GOLD, 0.35)],
        scr=[pin('X5', 'STEPS UP', r3(W('steps') - e0), r3(tpk), tone='tagRed')])
    # ------------------------------------------------------------ S8 22.75-27.3 READ 3 "Help comes from the corner? Find the open shooter."
    e0, e1 = 22.75, 27.3
    d = r3(e1 - e0)
    rm = [[0, 3.05], [1.6, 4.75], [2.5, 5.25], [d, r3(5.25 + (d - 2.5) * 1.14)]]
    cC = fixed('C', ['O2', 'O5', 'X5', 'X4', 'O4'], [3.1, 5.2, 6.5], yaw=0, pitch=PB, fov=40, safe=SAFE_TOP, dmin=7.0, extra=[RIM, (7.75, 1.3, 0.0), (7.75, 0.3, 0.0), (7.75, 1.3, 2.2)])
    tsk, tcc = L(rm, C['skip']), L(rm, C['CORNER_CATCH'])
    add('s8', 'READ 3 (overhead): X4 leaves the left corner to tag the roller, O2 skips it to O4: corner three', e0, e1, 'C', rm,
        [key(0, dict(cC, dist=r3(cC['dist'] * 0.97))), key(d, cC, 'inOut')],
        [ring('X4', 0.0, r3(tcc), RED, 1.0), route('X4', C['HELP_FROM_CORNER'], C['SKIP_PASS'], 0.0, d, RED, False, 0.12, 30.0),
         ring('O2', 0.0, r3(tsk + 0.3), GOLD, 1.0), open_space((-6.6, 1.55), r3(W('corner') - e0), r3(tcc + 0.2), 1.25),
         ring('O4', r3(W('open') - e0 - 0.2), d, GOLD, 1.05), bpath('O2', 'O4', r3(tsk - 0.05), r3(tcc + 0.4), GOLD, 0.35)],
        scr=[pin('X4', 'HELP', r3(W('help') - e0), r3(tsk), tone='tagRed')])
    # ------------------------------------------------------------ S9 27.3-35.2 recap: two actions, three reads (overhead) + question + close
    e0, e1 = 27.3, ME.DUR
    d = r3(e1 - e0)
    tq = r3(W('three') - e0)
    rm = [[0, 2.0], [tq, 3.1], [d, 3.1]]
    cQ = fixed('C', ALL, [2.0, 3.1], yaw=0, pitch=PB, fov=46, safe=(0.06, 0.06, 0.24, 0.30), dmin=8.0, extra=[RIM])
    o2 = pos('C', 'O2', 3.1)
    o2c = (-o2[0], o2[1])
    add('s9', 'RECAP (overhead): handoff (gold) + ball screen, then the three reads A rim / B roller / C corner; question; close', e0, e1, 'C', rm,
        [key(0, cQ), key(d, dict(cQ, dist=r3(cQ['dist'] * 1.03)), 'inOut')],
        [route('O1', 0.0, C['HANDOFF'], 0.0, d, GOLD, True, 0.1, 30.0), route('O2', 1.4, 3.1, 0.0, d, WHITE, False, 0.11, 30.0),
         screen_mark('O5', 0.0, d), ring('O2', 0.2, d, GOLD, 1.05),
         path('O2', [E(o2c), E((-0.3, 1.9))], r3(tq + 0.05), d, GOLD, True, 0.1, 0.35, label='A', labelSize=0.5),
         path('O2', [E(o2c), E((1.0, 4.0))], r3(tq + 0.35), d, GOLD, True, 0.1, 0.35, label='B', labelSize=0.5),
         path('O2', [E(o2c), E((-6.5, 1.5))], r3(tq + 0.65), d, GOLD, True, 0.1, 0.35, label='C', labelSize=0.5),
         ring('X2', r3(W('guard') - e0 - 0.1), d, RED, 1.0), ring('X5', r3(W('guard') - e0), d, RED, 1.0), ring('X4', r3(W('guard') - e0 + 0.1), d, RED, 1.0)],
        scr=[])
    dur = r3(cur[0])
    props = {'episode': episode(shots, dur, 'e2a-miami-plates', 'MIAMI ACTION (3D plates)', look=look)}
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
