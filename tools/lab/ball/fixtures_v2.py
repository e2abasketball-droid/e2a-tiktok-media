#!/usr/bin/env python3
"""E2A INNOVATION LAB - ball: deterministic fixtures V2 for the ball STATE MACHINE + FIBA travel (2026-12-20).

Same idea and dump format as tools/lab/ball_fixtures.py (the 12 A2 fixtures stay untouched): small synthetic plays and
engine-shaped dumps built WITHOUT the 3D engine, each saying which legality codes must FAIL (everything else must not
FAIL). Some fixtures also ship a synthetic FEET file (dump_feet33.mts format) to test the feet mode of fiba_travel.

  python3 -I tools/lab/ball/fixtures_v2.py --out /tmp/lab/ball/fx     # <id>.play.json, <id>.dump.json, [<id>.feet.json], expect.json
"""
import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ball_fixtures import Path, lerp  # noqa: E402  (reuse the A2 path model)

FPS = 60
HOOP = (0.0, 1.575)
RIM_Z = 3.05
DOWN = -math.pi / 2


def S(*k):
    return Path(list(k))


def to_rim(x, y):
    return math.atan2(HOOP[1] - y, HOOP[0] - x)


def hand(path, t, e=None):
    x, y, _, _, hd, _ = path.at(t)
    side = (e or {}).get('hand', 1) or 1
    for c in (e or {}).get('cross', []):
        if t >= c:
            side = -side
    a = hd - 0.6 * side
    z = 1.0
    if e and e.get('dribble'):
        z = 0.12 + 0.88 * abs(math.cos(math.pi * (e['to'] - t) / 0.5))
    return [x + 0.35 * math.cos(a), y + 0.35 * math.sin(a), z]


def build(fid, desc, paths, ball, duration, must_fail, override=None, feet=None, actions=None, need_states=(),
          extra=None):
    players = list(paths)
    play = {'id': fid, 'title': desc, 'duration': duration, 'players': [{'id': p, 'team': p[0]} for p in players],
            'ball': ball, 'marks': {}, 'actions': actions or {}}
    frames = []
    for i in range(int(round(duration * FPS)) + 1):
        t = i / FPS
        P = {p: paths[p].at(t) for p in players}
        B, h, fl = None, None, None
        for e in ball:
            ty = e['type']
            if ty == 'hold' and e['from'] <= t <= e['to']:
                h, B = e['player'], hand(paths[e['player']], t, e)
            elif ty == 'pass' and e['t0'] < t < e['t1']:
                u = (t - e['t0']) / (e['t1'] - e['t0'])
                a = hand(paths[e['from']], e['t0']); b = hand(paths[e['to']], e['t1'])
                xy = lerp(a[:2], e.get('aim', b[:2]), u)
                st = e.get('style', 'chest')
                if st == 'bounce':
                    k = 0.62
                    z = 1.0 * (1 - u / k) + 0.12 * (u / k) if u < k else 0.12 + 0.88 * math.sin((u - k) / (1 - k) * math.pi / 2)
                elif st == 'overhead':
                    z = 2.2 + 0.6 * math.sin(math.pi * u)
                else:
                    z = 1.0 + 0.3 * math.sin(math.pi * u)
                B, h, fl = xy + [z], None, 'pass'
            elif ty == 'reb' and e['t0'] < t < e['t1']:
                u = (t - e['t0']) / (e['t1'] - e['t0'])
                b = hand(paths[e['player']], e['t1'])
                xy = lerp([HOOP[0], HOOP[1] + 0.25], b[:2], u)
                B, h, fl = xy + [RIM_Z + 0.1 + (2.4 - RIM_Z - 0.1) * u + 1.0 * math.sin(math.pi * u)], None, 'shot'
            elif ty in ('shot', 'layup') and e['t0'] < t <= e['t1']:
                u = (t - e['t0']) / (e['t1'] - e['t0'])
                a = hand(paths[e['player']], e['t0'])
                aim = [HOOP[0], HOOP[1]] if e.get('make') else [HOOP[0], HOOP[1] + 0.25]
                B = lerp(a[:2], aim, u) + [1.0 + (RIM_Z + 0.05 - 1.0) * u + 1.2 * math.sin(math.pi * u)]
                h, fl = None, ty
            elif ty in ('shot', 'layup') and t > e['t1'] and B is None:
                dt = t - e['t1']
                if e.get('make'):
                    B = [HOOP[0], HOOP[1], max(0.12, RIM_Z - 4 * dt)]
                else:      # off the ring, drops and bounces towards miss_to, then rolls (loose ball)
                    tgt = e.get('miss_to', [1.5, 4.0])
                    u = min(1.0, dt / 1.2)
                    xy = lerp([HOOP[0], HOOP[1] + 0.25], tgt, u)
                    z = max(0.12, RIM_Z + 0.1 - 5 * dt) if dt < 0.6 else 0.12 + 0.5 * abs(math.sin(math.pi * (dt - 0.6) / 0.45)) * math.exp(-2 * (dt - 0.6))
                    B = xy + [z]
        if B is None:
            B = [0.0, 0.0, 0.12]
        if override:
            B, h, fl = override(t, P, B, h, fl)
        frames.append({'t': round(t, 4), 'P': P, 'B': B, 'h': h, 'fl': fl})
    exp = {'title': desc, 'must_fail': sorted(must_fail), 'need_states': sorted(need_states)}
    exp.update(extra or {})
    return fid, play, {'play': fid, 'fps': FPS, 'frames': frames}, feet, exp


def feet_file(pid, duration, spots, script, fps=30):
    """Synthetic dump_feet33 file. spots: initial [[x,y],[x,y]] (both planted). script: [(t, foot, 'lift'|'land', [x,y])]."""
    st = [[spots[0][0], spots[0][1], 1, 1.0], [spots[1][0], spots[1][1], 1, 1.0]]
    script = sorted(script)
    frames, k = [], 0
    for i in range(int(round(duration * fps)) + 1):
        t = i / fps
        while k < len(script) and script[k][0] <= t + 1e-9:
            _, foot, what, xy = script[k]
            st[foot] = [xy[0], xy[1], 1, 1.0] if what == 'land' else [st[foot][0], st[foot][1], 0, 0.0]
            k += 1
        frames.append({'t': round(t, 3), 'h': pid, 'feet': {pid: [list(st[0]), list(st[1])]}})
    return {'play': 'fixture', 'fps': fps, 'source': 'synthetic', 'frames': frames}


def fixtures():
    out = []
    dfn = {'X1': S((0, -0.5, 7.0, math.pi / 2)), 'X2': S((0, 5.5, 3.0, math.pi / 2))}
    sq = lambda ax, ay, bx, by: math.atan2(by - ay, bx - ax)  # noqa: E731

    # FX01 pound dribble standing, squared chest pass, catch and hold
    h12 = sq(0, 7.2, 3.0, 4.0)
    p = {'O1': S((0, 0, 7.2, h12), (3, 0, 7.2, h12)), 'O2': S((0, 3.0, 4.0, sq(3, 4, 0, 7.2)), (3, 3.0, 4.0, sq(3, 4, 0, 7.2))), **dfn}
    b = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.8, 'dribble': True},
         {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.8, 't1': 2.3, 'style': 'chest'},
         {'type': 'hold', 'player': 'O2', 'from': 2.3, 'to': 3.0}]
    out.append(build('FX01_pound_dribble_legal', 'Standing pound dribble, squared chest pass, catch', p, b, 3.0, [],
                     need_states=['DRIBBLE', 'PASS_FLIGHT', 'CATCH', 'HELD']))

    # FX02 crossover: moving dribble right hand, crossover to the left at 1.25 s
    p2 = {'O1': S((0, 2.0, 9.0, DOWN), (2.5, -2.0, 6.0, DOWN)), **dfn}
    b2 = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 2.5, 'dribble': True, 'hand': 1, 'cross': [1.25]}]
    out.append(build('FX02_crossover_hand_change', 'Moving dribble with one crossover (hand change R->L)', p2, b2, 2.5, [],
                     need_states=['DRIBBLE'], extra={'hand_changes': 1}))

    # FX03 pocket pass off a ball screen: O5 screens, O1 turns the corner dribbling, one-hand pass at ~55 deg to the
    # body to the rolling O5 (spain-a-roll geometry); O5 lays it in. Legal; the base chest limit (35) flags it.
    o1 = S((0, 0, 9.0, DOWN), (1.0, -0.8, 8.6, DOWN), (2.3, -2.9, 6.3, -1.8), (4.2, -3.0, 6.0, -1.8))
    o5 = S((0, -0.8, 7.8, math.pi / 2), (1.4, -0.8, 7.8, math.pi / 2), (3.0, 0.4, 2.6, DOWN), (4.2, 0.4, 2.6, DOWN))
    p3 = {'O1': o1, 'O5': o5, 'X1': S((0, 0, 7.6, math.pi / 2)), 'X5': S((0, -1.0, 5.0, math.pi / 2), (3.6, -1.5, 4.8, math.pi / 2))}
    b3 = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 2.3, 'dribble': True},
          {'type': 'pass', 'from': 'O1', 'to': 'O5', 't0': 2.3, 't1': 3.0, 'style': 'chest'},
          {'type': 'hold', 'player': 'O5', 'from': 3.0, 'to': 3.25},
          {'type': 'layup', 'player': 'O5', 't0': 3.25, 't1': 3.6, 'make': True}]
    out.append(build('FX03_pocket_pass_ball_screen', 'Pocket pass to the roller off a ball screen (55 deg to the body)',
                     p3, b3, 4.2, [], actions={'O5': [{'type': 'screen', 'from': 0.85, 'to': 1.4, 'face': 'X1'}]},
                     need_states=['DRIBBLE', 'PASS_FLIGHT', 'SCORED'], extra={'pocket': True}))

    # FX04 bounce pass: the ball touches the floor during the PASS (not a loose ball)
    b4 = [dict(b[0]), dict(b[1], style='bounce'), dict(b[2])]
    out.append(build('FX04_bounce_pass', 'Bounce pass: floor contact inside the pass flight', p, b4, 3.0, [],
                     need_states=['PASS_FLIGHT'], extra={'floor_in_pass': True}))

    # FX05 overhead skip over a defender standing on the line (ball > 2.3 m there): legal
    hsk = sq(-4.5, 6.5, 4.5, 6.5)
    p5 = {'O1': S((0, -4.5, 6.5, hsk), (3, -4.5, 6.5, hsk)), 'O2': S((0, 4.5, 6.5, math.pi), (3, 4.5, 6.5, math.pi)),
          'X1': S((0, 0.0, 6.5, math.pi / 2)), 'X2': S((0, 5.5, 3.0, math.pi / 2))}
    b5 = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.0},
          {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.0, 't1': 2.0, 'style': 'overhead'},
          {'type': 'hold', 'player': 'O2', 'from': 2.0, 'to': 3.0}]
    out.append(build('FX05_overhead_skip', 'Overhead skip pass over the help defender', p5, b5, 3.0, [],
                     need_states=['PASS_FLIGHT', 'HELD']))

    # FX06 catch-and-shoot, standing, squared to the rim
    hr = to_rim(3.0, 4.0)
    p6 = {'O1': S((0, 0, 7.2, h12), (3, 0, 7.2, h12)), 'O2': S((0, 3.0, 4.0, hr), (4, 3.0, 4.0, hr)), **dfn}
    b6 = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.0},
          {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.0, 't1': 1.5, 'style': 'chest'},
          {'type': 'hold', 'player': 'O2', 'from': 1.5, 'to': 1.95},
          {'type': 'shot', 'player': 'O2', 't0': 1.95, 't1': 3.0, 'make': True}]
    out.append(build('FX06_catch_and_shoot', 'Standing catch-and-shoot, made', p6, b6, 4.0, [],
                     need_states=['CATCH', 'SHOT_RELEASE', 'SHOT_FLIGHT', 'SCORED']))

    # FX07/08 layup: dribble drive at 4 m/s, pick-up (gather) at 1.5 s, steps at ~3.2 m/s, jump 0.30 s, release
    def layup(ground, fid, desc, must):
        tg = 1.5
        y0, yg = 9.0, 9.0 - 4.0 * tg
        yl = yg - 3.2 * ground
        ya = yl - 1.2 * 0.30
        path = S((0, 0.0, y0, DOWN), (tg, 0.0, yg, DOWN), (tg + ground, 0.0, yl, DOWN), (tg + ground + 0.30, 0.0, ya, DOWN),
                 (tg + ground + 1.0, 0.0, ya, DOWN))
        tr = tg + ground + 0.30
        bl = [{'type': 'hold', 'player': 'O2', 'from': 0, 'to': tg, 'dribble': True},
              {'type': 'hold', 'player': 'O2', 'from': tg, 'to': tr},
              {'type': 'layup', 'player': 'O2', 't0': tr, 't1': tr + 0.4, 'make': True}]
        # feet: foot 0 planted at the gather (0-step); then alternate landings every 0.30 s; take-off before the release
        n = round(ground / 0.30)
        script, foot = [], 1
        for k in range(n):
            tl = tg + 0.30 * (k + 1) - 0.05
            yk = yg - 3.2 * (tl - tg)
            script += [(tl - 0.22, foot, 'lift', None), (tl, foot, 'land', [0.15 * (1 if foot else -1), yk])]
            foot = 1 - foot
        script += [(tr - 0.28, 0, 'lift', None), (tr - 0.28, 1, 'lift', None)]
        ff = feet_file('O2', tr + 1.0, [[-0.15, yg], [0.15, yg + 0.5]], [(t, f, w, xy or [0, 0]) for t, f, w, xy in script])
        return build(fid, desc, {'O2': path, **dfn}, bl, tr + 1.0, must, feet=ff, need_states=['DRIBBLE', 'HELD', 'SCORED'])
    out.append(layup(0.60, 'FX07_layup_gather_two_steps', 'Drive, gather (0-step) + 2 steps, layup: legal', []))
    out.append(layup(0.90, 'FX08_layup_three_steps', 'Drive, gather + 3 steps, layup: travel', ['TRAVEL']))

    # FX09 pivot then travel: standing catch, pivots (0.3 m), then walks 1.8 m holding the ball, passes
    h29 = sq(3.0, 4.0, 0, 7.2)
    o2 = S((0, 3.0, 4.0, h29), (1.5, 3.0, 4.0, h29), (2.2, 3.2, 4.2, DOWN), (3.7, 3.2, 6.0, math.pi), (4.5, 3.2, 6.0, math.pi))
    p9 = {'O1': S((0, 0, 7.2, h12), (4.5, 0, 7.2, h12)), 'O2': o2, 'X1': S((0, -0.5, 7.0, math.pi / 2)),
          'X2': S((0, 5.5, 2.0, math.pi / 2))}
    b9 = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.0},
          {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.0, 't1': 1.5, 'style': 'chest'},
          {'type': 'hold', 'player': 'O2', 'from': 1.5, 'to': 3.8},
          {'type': 'pass', 'from': 'O2', 'to': 'O1', 't0': 3.8, 't1': 4.4, 'style': 'chest'},
          {'type': 'hold', 'player': 'O1', 'from': 4.4, 'to': 4.5}]
    ff9 = feet_file('O2', 4.5, [[2.85, 4.0], [3.15, 4.0]],
                    [(1.8, 1, 'lift', [0, 0]), (2.0, 1, 'land', [3.4, 4.3]), (2.6, 0, 'lift', [0, 0]), (2.9, 0, 'land', [3.0, 5.0])])
    out.append(build('FX09_pivot_then_travel', 'Standing catch, pivot, then the pivot foot walks away', p9, b9, 4.5,
                     ['TRAVEL'], feet=ff9, need_states=['CATCH', 'HELD']))

    # FX10 double dribble: dribble, hold (dribble ended), dribble again
    b10 = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.2, 'dribble': True},
           {'type': 'hold', 'player': 'O1', 'from': 1.2, 'to': 1.8},
           {'type': 'hold', 'player': 'O1', 'from': 1.8, 'to': 3.0, 'dribble': True}]
    out.append(build('FX10_double_dribble', 'Dribble, pick up, dribble again', {'O1': S((0, 0, 7.2, DOWN), (3, 0, 7.2, DOWN)), **dfn},
                     b10, 3.0, ['DOUBLE_DRIBBLE'], need_states=['DRIBBLE', 'HELD']))

    # FX11 floating ball: owner O1 but the ball sits 1.5 m from him for 0.7 s
    def floaty(t, P, B, h, fl):
        if h == 'O1' and 0.5 <= t <= 1.2:
            B = [P['O1'][0] + 1.5, P['O1'][1], B[2]]
        return B, h, fl
    out.append(build('FX11_floating_ball', 'Holder O1, ball 1.5 m away', p, b, 3.0, ['FLOATING_BALL'], override=floaty))

    # FX12 pass through a defender on the chest-pass line
    p12 = dict(p); p12['X2'] = S((0, 1.5, 5.6, math.pi / 2))
    out.append(build('FX12_pass_through_defender', 'Chest pass flies through X2', p12, b, 3.0, ['PASS_THROUGH_DEFENDER']))

    # FX13 rebound: O2 misses a standing shot, X1 rebounds under the rim
    hx = DOWN
    p13 = {'O1': S((0, 0, 7.2, h12)), 'O2': S((0, 3.0, 4.0, hr)), 'X1': S((0, 0.3, 2.4, math.pi / 2), (4, 0.3, 2.4, math.pi / 2)),
           'X2': S((0, 5.5, 3.0, hx))}
    b13 = [{'type': 'hold', 'player': 'O2', 'from': 0, 'to': 1.0},
           {'type': 'shot', 'player': 'O2', 't0': 1.0, 't1': 2.0, 'make': False},
           {'type': 'reb', 'player': 'X1', 't0': 2.0, 't1': 2.5},
           {'type': 'hold', 'player': 'X1', 'from': 2.5, 'to': 3.5}]
    out.append(build('FX13_rebound', 'Missed shot, defensive rebound', p13, b13, 3.5, [],
                     need_states=['SHOT_FLIGHT', 'REBOUND', 'CATCH']))

    # FX14 loose ball: missed shot, nobody catches it, X1 picks it up where it rolls to (1.5, 4.0)
    p14 = dict(p13); p14['X1'] = S((0, 0.3, 2.4, math.pi / 2), (2.6, 1.5, 3.7, math.pi / 2), (4, 1.5, 3.7, math.pi / 2))
    b14 = [b13[0], b13[1], {'type': 'hold', 'player': 'X1', 'from': 3.25, 'to': 4.0}]

    def pick(t, P, B, h, fl):     # once X1 holds it, the ball is in his hands
        return B, h, fl
    out.append(build('FX14_loose_ball', 'Missed shot, loose ball, recovered at the ball', p14, b14, 4.0, [],
                     override=pick, need_states=['LOOSE', 'HELD']))
    # FX15 the same but X1 "recovers" it 3 m away from the ball
    p15 = dict(p13); p15['X1'] = S((0, -3.0, 5.0, math.pi / 2))
    out.append(build('FX15_loose_recovery_far', 'Loose ball "recovered" by a player 3 m away', p15, b14, 4.0,
                     ['RECOVERY_FAR'], need_states=['LOOSE']))

    # FX16 scored: catch-and-finish layup made, the ball drops through the ring
    out.append(build('FX16_scored', 'Made layup: SCORED state after the ring', p3, b3, 4.2, [], need_states=['SCORED']))

    # FX17 teleport: O1 holds, then O2 owns the ball with no pass
    b17 = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.0}, {'type': 'hold', 'player': 'O2', 'from': 1.0 + 1 / 60, 'to': 2.0}]
    out.append(build('FX17_teleport', 'Owner changes O1 -> O2 without a pass', p, b17, 2.0, ['TELEPORT', 'FLOATING_BALL'][:1]))

    # FX18 legal standing pivot: catch, rotate on the pivot (centre moves 0.35 m), pass
    o2b = S((0, 3.0, 4.0, h29), (1.6, 3.0, 4.0, h29), (2.3, 3.25, 4.25, DOWN), (3.0, 3.25, 4.25, sq(3.25, 4.25, 0, 7.2)),
            (4.5, 3.25, 4.25, sq(3.25, 4.25, 0, 7.2)))
    p18 = dict(p9); p18['O2'] = o2b
    ff18 = feet_file('O2', 4.5, [[2.85, 4.0], [3.15, 4.0]], [(1.8, 1, 'lift', [0, 0]), (2.0, 1, 'land', [3.5, 4.4])])
    out.append(build('FX18_standing_pivot_legal', 'Standing catch, legal pivot, pass', p18, b9, 4.5, [], feet=ff18))

    # FX19 dribble started after the pivot foot lifted: catch, walk 1.2 m, then dribble
    o2c = S((0, 3.0, 4.0, h29), (1.6, 3.0, 4.0, h29), (2.6, 3.0, 5.2, math.pi / 2), (4.0, 3.0, 7.0, math.pi / 2))
    p19 = dict(p9); p19['O2'] = o2c
    b19 = [b9[0], b9[1], {'type': 'hold', 'player': 'O2', 'from': 1.5, 'to': 2.6},
           {'type': 'hold', 'player': 'O2', 'from': 2.6, 'to': 4.0, 'dribble': True}]
    out.append(build('FX19_dribble_after_pivot_lift', 'Catch, walk 1.2 m, then start the dribble: travel', p19, b19, 4.0,
                     ['TRAVEL']))

    # FX20 / FX21 (playfix 2026-12-20, horns-rp-b-stay O5): standing catch with ONE foot on the floor, the other in the air.
    # FX20: the planted foot (the only possible pivot) lifts and relands 0.39 m away before the pass, while the centre runs
    # 0.75 m at ~1.5 m/s = travel in both modes (the feet mode used to call the airborne foot the pivot: LEGAL).
    o2d = S((0, 3.0, 4.0, h29), (1.8, 3.0, 4.0, h29), (2.3, 3.0, 4.75, math.pi / 2), (4.5, 3.0, 4.75, math.pi / 2))
    p20 = dict(p9); p20['O2'] = o2d
    ff20 = feet_file('O2', 4.5, [[2.85, 4.0], [3.15, 4.0]], [(0.0, 1, 'lift', [0, 0]), (1.8, 0, 'lift', [0, 0]), (2.1, 0, 'land', [3.1, 4.3])])
    out.append(build('FX20_one_foot_catch_pivot_relands', 'Catch on one foot, that pivot relands 0.39 m away: travel', p20, b9, 4.5,
                     ['TRAVEL'], feet=ff20, need_states=['CATCH', 'HELD']))
    # FX21 control: same one-foot catch, the AIRBORNE foot lands (free-foot step), the pivot stays: legal
    ff21 = feet_file('O2', 4.5, [[2.85, 4.0], [3.15, 4.0]], [(0.0, 1, 'lift', [0, 0]), (1.7, 1, 'land', [3.4, 4.3])])
    out.append(build('FX21_one_foot_catch_free_step', 'Catch on one foot, the free foot lands, pivot stays: legal', p18, b9, 4.5,
                     [], feet=ff21))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    exp = {}
    for fid, play, dump, feet, e in fixtures():
        json.dump(play, open(os.path.join(a.out, f'{fid}.play.json'), 'w'), indent=1)
        json.dump(dump, open(os.path.join(a.out, f'{fid}.dump.json'), 'w'))
        if feet:
            json.dump(feet, open(os.path.join(a.out, f'{fid}.feet.json'), 'w'))
            e['feet'] = True
        exp[fid] = e
    json.dump(exp, open(os.path.join(a.out, 'expect.json'), 'w'), indent=1)
    print(f'wrote {len(exp)} fixtures to {a.out}')


if __name__ == '__main__':
    main()
