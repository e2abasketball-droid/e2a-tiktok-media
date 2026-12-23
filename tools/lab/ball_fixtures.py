#!/usr/bin/env python3
"""E2A INNOVATION LAB - A2 deterministic ball/pass/body FIXTURES (2026-12-19).

Builds small synthetic plays + engine-format dumps (same shape as scripts/dump-play-frames.mts: frames[t, P{id:[x,y,vx,vy,
heading,facing]}, B[x,y,z], h, fl]) WITHOUT the 3D engine, so the validators themselves can be tested: each fixture says
which checks must PASS and which must FAIL (intentional violations). Owner coordinates: basket at (0, 1.575), y from the
endline, heading -pi/2 = facing the basket.

  python3 -I tools/lab/ball_fixtures.py --out /tmp/lab_fixtures      # writes <id>.play.json + <id>.dump.json + expect.json
"""
import argparse
import json
import math
import os

FPS = 60
HOOP = (0.0, 1.575)
DOWN = -math.pi / 2


def lerp(a, b, u):
    return [a[i] + (b[i] - a[i]) * u for i in range(len(a))]


class Path:
    """Piecewise-linear player path: [(t, x, y, heading or None)]; heading None = travel direction (or last)."""

    def __init__(self, keys):
        self.k = keys

    def at(self, t):
        k = self.k
        if t <= k[0][0]:
            a = b = k[0]
        elif t >= k[-1][0]:
            a = b = k[-1]
        else:
            i = max(j for j in range(len(k)) if k[j][0] <= t)
            a, b = k[i], k[i + 1]
        u = 0 if b[0] == a[0] else (t - a[0]) / (b[0] - a[0])
        x, y = lerp(a[1:3], b[1:3], u)
        dt = (b[0] - a[0]) or 1
        vx, vy = ((b[1] - a[1]) / dt, (b[2] - a[2]) / dt) if a is not b else (0.0, 0.0)
        if a[3] is not None and b[3] is not None:      # eased turn between two given headings (no snap)
            h = a[3] + ((b[3] - a[3] + math.pi) % (2 * math.pi) - math.pi) * u
        else:
            h = a[3] if a[3] is not None else (math.atan2(vy, vx) if (vx or vy) else DOWN)
        return [x, y, vx, vy, h, h]


def hand(path, t, e):
    """Ball in the right hand: 0.35 m in front-right of the body; a dribble bounces (period 0.5 s) and is at the top
    of its bounce at the end of the hold, so passes/shots start from the hand without a jump."""
    x, y, _, _, hd, _ = path.at(t)
    bx, by = x + 0.35 * math.cos(hd - 0.6), y + 0.35 * math.sin(hd - 0.6)
    z = 0.12 + 0.88 * abs(math.cos(math.pi * (e['to'] - t) / 0.5)) if (e and e.get('dribble')) else 1.0
    return [bx, by, z]


def build(fid, desc, players, paths, ball, duration, expect, ball_override=None):
    play = {'id': fid, 'title': desc, 'duration': duration,
            'players': [{'id': p, 'team': p[0]} for p in players], 'ball': ball, 'marks': {}}
    frames = []
    for i in range(int(round(duration * FPS)) + 1):
        t = i / FPS
        P = {p: paths[p].at(t) for p in players}
        B, h, fl = [0, 0, 0.1], None, None
        for e in ball:
            if e['type'] == 'hold' and e['from'] <= t <= e['to']:
                h = e['player']
                B = hand(paths[h], t, e)
            elif e['type'] == 'pass' and e['t0'] < t < e['t1']:
                u = (t - e['t0']) / (e['t1'] - e['t0'])
                a = hand(paths[e['from']], e['t0'], None)
                b = hand(paths[e['to']], e['t1'], None)
                tgt = e.get('aim', b[:2])
                B = lerp(a[:2], tgt, u) + [1.0 + 0.4 * math.sin(math.pi * u)]
                h, fl = None, 'pass'
            elif e['type'] in ('shot', 'layup') and e['t0'] < t <= e['t1']:
                u = (t - e['t0']) / (e['t1'] - e['t0'])
                a = hand(paths[e['player']], e['t0'], None)
                z = 1.0 + (3.15 - 1.0) * u + 1.2 * math.sin(math.pi * u)
                B = lerp(a[:2], [HOOP[0], HOOP[1]], u) + [z]
                h, fl = None, e['type']
            elif e['type'] in ('shot', 'layup') and t > e['t1']:
                B, h, fl = [HOOP[0], HOOP[1], max(0.12, 3.05 - 4 * (t - e['t1']))], None, None
        if ball_override:
            B, h, fl = ball_override(t, P, B, h, fl)
        frames.append({'t': round(t, 4), 'P': P, 'B': B, 'h': h, 'fl': fl})
    dump = {'play': fid, 'fps': FPS, 'frames': frames}
    return fid, play, dump, expect


def S(*keys):
    return Path(list(keys))


def fixtures():
    out = []
    X = lambda *k: S(*k)  # noqa: E731
    base_def = {'X1': X((0, 0.5, 7.6, math.pi / 2)), 'X2': X((0, 4.8, 5.3, math.pi / 2))}

    # F01 clean: O1 dribbles to the wing, chest pass to O2 (open lane), O2 catches, settles, layup facing the rim.
    p = {'O1': S((0, 0, 9, None), (1.5, 0, 7.2, None), (2.4, 0, 7.2, None)),
         'O2': S((0, 3.0, 4.0, DOWN), (5, 3.0, 4.0, None)), **base_def}
    p['O1'] = S((0, 0, 9, DOWN), (1.5, 0, 7.2, DOWN), (1.8, 0, 7.2, math.atan2(-3.2, 3.0)), (2.4, 0, 7.2, math.atan2(-3.2, 3.0)))
    p['O2'] = S((0, 3.0, 4.0, math.atan2(HOOP[1] - 4.0, -3.0)), (3.0, 3.0, 4.0, math.atan2(HOOP[1] - 4.0, -3.0)))
    p['X2'] = X((0, 5.0, 6.0, math.pi / 2))
    clean_ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.9, 'dribble': True},
                  {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.9, 't1': 2.4, 'style': 'chest'},
                  {'type': 'hold', 'player': 'O2', 'from': 2.4, 'to': 2.7},
                  {'type': 'layup', 'player': 'O2', 't0': 2.7, 't1': 3.1, 'make': True}]
    allpass = {}
    out.append(build('F01_clean_dribble_pass_finish', 'Legal dribble, clear chest pass, controlled catch, finish facing the rim',
                     ['O1', 'O2', 'X1', 'X2'], p, clean_ball, 3.5, allpass))

    # F02 carry: O1 runs 4 m holding the ball with no dribble.
    p2 = dict(p); p2['O1'] = S((0, 0, 9, DOWN), (1.6, 0, 5.0, DOWN), (2.4, 0, 5.0, DOWN))
    b2 = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 2.4}]
    out.append(build('F02_carry_without_dribble', 'Runs 4 m holding the ball: travel', ['O1', 'O2', 'X1', 'X2'], p2, b2, 2.4,
                     {'NO_TRAVEL': False}))

    # F03 dribble with no floor contact while moving (ball glued at hip height): pocket carry.
    def glued(t, P, B, h, fl):
        if h == 'O1':
            B = [B[0], B[1], 0.95]
        return B, h, fl
    out.append(build('F03_dribble_never_touches_floor', 'Dribble flag on but the ball never reaches the floor',
                     ['O1', 'O2', 'X1', 'X2'], p, clean_ball, 3.5, {'DRIBBLE_POCKET': False, '_known_gap': ['DRIBBLE_CONTACT']},
                     ball_override=glued))

    # F04 teleport: the ball jumps 3 m in one frame during the hold.
    def tele(t, P, B, h, fl):
        if 1.0 <= t < 1.02:
            B = [B[0] + 3.0, B[1], B[2]]
        return B, h, fl
    out.append(build('F04_ball_teleport', 'Ball jumps 3 m in one frame', ['O1', 'O2', 'X1', 'X2'], p, clean_ball, 3.5,
                     {'BALL_CONTINUITY': False, 'HOLDER_DISTANCE': False}, ball_override=tele))

    # F05 pass through a defender standing on the line O1 -> O2.
    p5 = dict(p); p5['X2'] = X((0, 1.5, 5.6, math.pi / 2))
    out.append(build('F05_pass_through_defender', 'Chest pass flies through X2', ['O1', 'O2', 'X1', 'X2'], p5, clean_ball, 3.5,
                     {'PASS_LANE_CLEAR': False}))

    # F06 pass to a defender.
    b6 = [dict(clean_ball[0]), {'type': 'pass', 'from': 'O1', 'to': 'X2', 't0': 1.9, 't1': 2.4, 'style': 'chest'},
          {'type': 'hold', 'player': 'X2', 'from': 2.4, 'to': 3.0}]
    p6 = dict(p); p6['O1'] = S((0, 0, 9, DOWN), (1.4, 0, 7.4, DOWN), (1.5, 0, 7.2, math.atan2(-1.2, 5.0)),
                               (2.4, 0, 7.2, math.atan2(-1.2, 5.0)))
    out.append(build('F06_pass_to_defender', 'O1 passes straight to X2', ['O1', 'O2', 'X1', 'X2'], p6, b6, 3.0,
                     {'PASS_TARGET_TEAMMATE': False}))

    # F07 backwards pass: O1 keeps facing the basket (down) while passing to the right wing (90 deg off).
    p7 = dict(p); p7['O1'] = S((0, 0, 9, DOWN), (1.5, 0, 7.2, DOWN), (2.4, 0, 7.2, DOWN + 0.0))
    p7['O2'] = S((0, 4.5, 7.2, math.pi), (5, 4.5, 7.2, math.pi))
    b7 = [dict(clean_ball[0]), dict(clean_ball[1]), {'type': 'hold', 'player': 'O2', 'from': 2.4, 'to': 3.0}]
    out.append(build('F07_pass_without_squaring_up', 'Pass 90 deg away from the body heading', ['O1', 'O2', 'X1', 'X2'], p7, b7,
                     3.0, {'PASS_ORIENTATION': False, 'PASS_LOWER_BODY': False}))

    # F08 catch miss: the ball is aimed 2 m in front of the receiver, ownership snaps to him anyway.
    b8 = [dict(clean_ball[0]), dict(clean_ball[1], aim=[3.0, 6.0]), dict(clean_ball[2]), dict(clean_ball[3])]
    out.append(build('F08_catch_not_completed', 'Ball arrives 2 m from the receiver, then snaps to his hands',
                     ['O1', 'O2', 'X1', 'X2'], p, b8, 3.5, {'CATCH_ARRIVAL': False, 'BALL_CONTINUITY': False}))

    # F09 body overlap: X2 walks through O2's body.
    p9 = dict(p); p9['X2'] = X((0, 3.0, 6.0, math.pi / 2), (1.0, 3.05, 4.05, math.pi / 2), (1.6, 3.05, 4.05, math.pi / 2),
                               (2.4, 4.5, 4.5, math.pi / 2))
    out.append(build('F09_bodies_interpenetrate', 'X2 stands inside O2 for 0.6 s', ['O1', 'O2', 'X1', 'X2'], p9, clean_ball, 3.5,
                     {'BODY_OVERLAP': False}))

    # F10 shot with the back to the rim, and catch-and-shoot in one frame (no control).
    p10 = dict(p); p10['O2'] = S((0, 3.0, 4.0, math.pi / 2), (3.0, 3.0, 4.0, math.pi / 2))
    b10 = [dict(clean_ball[0]), dict(clean_ball[1]), {'type': 'hold', 'player': 'O2', 'from': 2.4, 'to': 2.43},
           {'type': 'shot', 'player': 'O2', 't0': 2.43, 't1': 3.2, 'make': True}]
    out.append(build('F10_shot_back_to_rim_no_control', 'Catch-and-shoot in 0.03 s with the back to the basket',
                     ['O1', 'O2', 'X1', 'X2'], p10, b10, 3.5, {'SHOT_ORIENTATION': False, 'CATCH_CONTROL': False}))

    # F11 legal stationary dribble (pound dribble, standing), then pass: everything PASS.
    p11 = dict(p); p11['O1'] = S((0, 0, 7.2, DOWN), (1.2, 0, 7.2, DOWN), (1.8, 0, 7.2, math.atan2(-3.2, 3.0)),
                                 (2.4, 0, 7.2, math.atan2(-3.2, 3.0)))
    out.append(build('F11_stationary_dribble_legal', 'Standing pound dribble then a squared pass', ['O1', 'O2', 'X1', 'X2'], p11,
                     clean_ball, 3.5, {}))

    # F12 floating ball: holder is O1 but the ball sits 1.5 m away from him.
    def floaty(t, P, B, h, fl):
        if h == 'O1' and 0.5 <= t <= 1.2:
            B = [P['O1'][0] + 1.5, P['O1'][1], B[2]]
        return B, h, fl
    out.append(build('F12_floating_ball', 'Holder O1, ball 1.5 m away from his body', ['O1', 'O2', 'X1', 'X2'], p, clean_ball, 3.5,
                     {'HOLDER_DISTANCE': False, 'BALL_CONTINUITY': False}, ball_override=floaty))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    exp = {}
    for fid, play, dump, expect in fixtures():
        json.dump(play, open(os.path.join(a.out, f'{fid}.play.json'), 'w'), indent=1)
        json.dump(dump, open(os.path.join(a.out, f'{fid}.dump.json'), 'w'))
        exp[fid] = {'title': play['title'], 'must_fail': sorted(k for k, v in expect.items() if v is False),
                    'known_gap': expect.get('_known_gap', [])}
    json.dump(exp, open(os.path.join(a.out, 'expect.json'), 'w'), indent=1)
    print(f'wrote {len(exp)} fixtures to {a.out}')


if __name__ == '__main__':
    main()
