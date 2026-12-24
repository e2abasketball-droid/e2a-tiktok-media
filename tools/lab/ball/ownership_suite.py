#!/usr/bin/env python3
"""E2A INNOVATION LAB - ball OWNERSHIP test suite (session 2, motion6, 2026-12-21).

An explicit positive + negative test for each ownership situation, on the Ball State V2 machine (ball_state.py) with the
deterministic fixtures V2 (fixtures_v2.py, reused untouched) plus 7 new fixtures for the missing negatives/positives:

  category          positive (must be clean)               negative (must FAIL with exactly these codes)
  dribble           FX01_pound_dribble_legal                FX10_double_dribble [DOUBLE_DRIBBLE], OS01_dribble_no_floor [DRIBBLE_NO_FLOOR]
  crossover         FX02_crossover_hand_change              OS02_crossover_in_the_air [HAND_CHANGE_NO_FLOOR]  (new opt-in check)
  pass              FX05_overhead_skip, FX04_bounce_pass     FX12_pass_through_defender [PASS_THROUGH_DEFENDER]
  catch             FX06_catch_and_shoot (CATCH state)      OS03_catch_miss [CATCH_MISS]
  shot              FX06_catch_and_shoot (SCORED)           OS04_phantom_score [PHANTOM_SCORE]
  layup             FX07_layup_gather_two_steps             FX08_layup_three_steps [TRAVEL]
  rebound           FX13_rebound                            OS05_rebound_wrong_player [WRONG_RECEIVER]
  possession change OS06_steal_intercept (intercept pass)   OS07_possession_teleport [TELEPORT]

HAND_CHANGE_NO_FLOOR (new, this file, opt-in: not in ball_state's default FAIL list): inside one dribble, the ball may only
change hands within +-0.10 s of a floor contact (crossover = hand -> floor -> other hand; switching hands with the ball in
the air is a carry / an impossible ball jump).

  python3 -I tools/lab/ball/ownership_suite.py            # prints the matrix, exit 1 if any row misbehaves
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import ball_state as bs  # noqa: E402
import fixtures_v2 as fx  # noqa: E402

S, DOWN, HOOP, build = fx.S, fx.DOWN, fx.HOOP, fx.build
HAND_WIN = 0.10


SIDE_MARGIN = 0.12   # m: the ball must be clearly on the other side of the body (no flips from a ball in front of the body)


def hand_change_no_floor(play, dump, frames=None):
    """-> list of error dicts (ball_state format) for hand changes away from a floor contact. The hand is the side of
    the body the ball is on (signed lateral offset, hysteresis SIDE_MARGIN); the change runs from the last frame clearly on
    the old side to the first frame clearly on the new side; a floor contact must fall inside it (+-HAND_WIN)."""
    frames = frames or bs.classify(play, dump)
    F = dump['frames']
    fps = dump['fps']
    win = int(round(HAND_WIN * fps))
    out = []
    side, last_clear, owner = None, None, None
    for i, (r, f) in enumerate(zip(frames, F)):
        if r['s'] != 'DRIBBLE':
            side, last_clear, owner = None, None, None
            continue
        if r['o'] != owner:
            side, last_clear, owner = None, None, r['o']
        p = f['P'][r['o']]
        hd = p[4]
        off = math.cos(hd) * (f['B'][1] - p[1]) - math.sin(hd) * (f['B'][0] - p[0])   # > 0 = ball on the LEFT
        cur = 'L' if off > SIDE_MARGIN else 'R' if off < -SIDE_MARGIN else None
        if cur is None:
            continue
        if side is not None and cur != side:
            lo, hi = max(0, last_clear - win), min(len(frames) - 1, i + win)
            if not any(frames[k].get('floor') for k in range(lo, hi + 1)):
                z = min(F[k]['B'][2] for k in range(last_clear, i + 1))
                out.append({'code': 'HAND_CHANGE_NO_FLOOR', 't': round(r['t'], 3), 'who': r['o'], 'level': 'FAIL',
                            'basis': 'provable', 'info': f'hand {side}->{cur}, lowest ball {z:.2f} m during the switch, '
                            f'no floor contact within {HAND_WIN} s'})
        side, last_clear = cur, i
    return out


def run(play, dump, feet=None):
    r = bs.run(play, dump, feet)
    extra = hand_change_no_floor(play, dump)
    r['fail'] = sorted(set(r['fail']) | {e['code'] for e in extra})
    r['extra'] = extra
    return r


def new_fixtures():
    out = []
    dfn = {'X1': S((0, -0.5, 7.0, math.pi / 2)), 'X2': S((0, 5.5, 3.0, math.pi / 2))}
    sq = lambda ax, ay, bx, by: math.atan2(by - ay, bx - ax)  # noqa: E731
    h12 = sq(0, 7.2, 3.0, 4.0)
    p = {'O1': S((0, 0, 7.2, h12), (3, 0, 7.2, h12)), 'O2': S((0, 3.0, 4.0, sq(3, 4, 0, 7.2)), (3, 3.0, 4.0, sq(3, 4, 0, 7.2))), **dfn}
    b = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.8, 'dribble': True},
         {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.8, 't1': 2.3, 'style': 'chest'},
         {'type': 'hold', 'player': 'O2', 'from': 2.3, 'to': 3.0}]

    # OS01 dribble whose ball never comes down (held at hip height while "dribbling" and walking)
    pw = dict(p); pw['O1'] = S((0, 0, 7.2, DOWN), (1.8, 0, 5.4, DOWN), (3, 0, 5.4, DOWN))
    b1 = [dict(b[0]), {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.8, 't1': 2.3, 'style': 'chest'}, dict(b[2])]

    def no_floor(t, P, B, h, fl):
        if h == 'O1' and t < 1.8:
            B = B[:2] + [1.0]
        return B, h, fl
    out.append(build('OS01_dribble_no_floor', 'Dribble while walking, the ball never touches the floor', pw, b1, 3.0,
                     ['DRIBBLE_NO_FLOOR'], override=no_floor))

    # OS02 crossover at the TOP of the bounce (hand change with the ball at hip height, no floor contact)
    p2 = {'O1': S((0, 2.0, 9.0, DOWN), (2.5, -2.0, 6.0, DOWN)), **dfn}
    b2 = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 2.5, 'dribble': True, 'hand': 1, 'cross': [1.5]}]
    out.append(build('OS02_crossover_in_the_air', 'Crossover with the ball in the air (hand switch at the top)', p2, b2, 2.5,
                     ['HAND_CHANGE_NO_FLOOR'], need_states=['DRIBBLE']))

    # OS03 catch miss: the pass is aimed 1.6 m beside the receiver, who still "catches" it (ownership snaps)
    b3 = [dict(b[0]), dict(b[1], aim=[4.6, 4.0]), dict(b[2])]
    out.append(build('OS03_catch_miss', 'Pass aimed 1.6 m beside the receiver, ownership snaps', p, b3, 3.0, ['CATCH_MISS']))

    # OS04 phantom score: a 'made' shot whose ball ends 2 m from the ring
    hr = fx.to_rim(3.0, 4.0)
    p4 = {'O1': S((0, 0, 7.2, h12), (3, 0, 7.2, h12)), 'O2': S((0, 3.0, 4.0, hr), (4, 3.0, 4.0, hr)), **dfn}
    b4 = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.0},
          {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.0, 't1': 1.5, 'style': 'chest'},
          {'type': 'hold', 'player': 'O2', 'from': 1.5, 'to': 1.95},
          {'type': 'shot', 'player': 'O2', 't0': 1.95, 't1': 3.0, 'make': True}]

    def wide(t, P, B, h, fl):
        if t >= 1.95:
            u = min(1.0, (t - 1.95) / 1.05)
            B = [B[0] + 2.0 * u, B[1], B[2]]
        return B, h, fl
    out.append(build('OS04_phantom_score', 'Made shot, but the ball finishes 2 m from the ring', p4, b4, 4.0,
                     ['PHANTOM_SCORE'], override=wide))

    # OS05 rebound scripted for X1, but X2 ends up owning it
    p13 = {'O1': S((0, 0, 7.2, h12)), 'O2': S((0, 3.0, 4.0, hr)), 'X1': S((0, 0.3, 2.4, math.pi / 2), (4, 0.3, 2.4, math.pi / 2)),
           'X2': S((0, 0.9, 2.6, math.pi / 2))}
    b5 = [{'type': 'hold', 'player': 'O2', 'from': 0, 'to': 1.0},
          {'type': 'shot', 'player': 'O2', 't0': 1.0, 't1': 2.0, 'make': False},
          {'type': 'reb', 'player': 'X1', 't0': 2.0, 't1': 2.5},
          {'type': 'hold', 'player': 'X2', 'from': 2.5, 'to': 3.5}]
    out.append(build('OS05_rebound_wrong_player', 'Rebound for X1, owned by X2', p13, b5, 3.5, ['WRONG_RECEIVER']))

    # OS06 steal: the pass O1 -> O2 is intercepted by X2 standing on the line (intercept flag) = legal change of possession
    p6 = {'O1': S((0, 0, 7.2, h12), (3, 0, 7.2, h12)), 'O2': S((0, 3.0, 4.0, sq(3, 4, 0, 7.2))),
          'X1': S((0, -0.5, 7.0, math.pi / 2)), 'X2': S((0, 1.6, 5.4, sq(1.6, 5.4, 0, 7.2)))}
    b6 = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.0},
          {'type': 'pass', 'from': 'O1', 'to': 'X2', 't0': 1.0, 't1': 1.3, 'style': 'chest', 'intercept': True},
          {'type': 'hold', 'player': 'X2', 'from': 1.3, 'to': 3.0, 'dribble': True}]
    out.append(build('OS06_steal_intercept', 'Pass intercepted by X2 (intercept flag), X2 dribbles away', p6, b6, 3.0, [],
                     need_states=['PASS_FLIGHT', 'DRIBBLE']))

    # OS07 possession teleports from O1 to X1 (no pass, steal, rebound or loose ball)
    b7 = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1.0}, {'type': 'hold', 'player': 'X1', 'from': 1.0 + 1 / 60, 'to': 2.0}]
    out.append(build('OS07_possession_teleport', 'Owner changes O1 -> X1 with no event', p, b7, 2.0, ['TELEPORT']))
    return out


MATRIX = [
    ('dribble', '+', 'FX01_pound_dribble_legal'), ('dribble', '-', 'FX10_double_dribble'), ('dribble', '-', 'OS01_dribble_no_floor'),
    ('crossover', '+', 'FX02_crossover_hand_change'), ('crossover', '-', 'OS02_crossover_in_the_air'),
    ('pass', '+', 'FX05_overhead_skip'), ('pass', '+', 'FX04_bounce_pass'), ('pass', '-', 'FX12_pass_through_defender'),
    ('catch', '+', 'FX06_catch_and_shoot'), ('catch', '-', 'OS03_catch_miss'),
    ('shot', '+', 'FX06_catch_and_shoot'), ('shot', '-', 'OS04_phantom_score'),
    ('layup', '+', 'FX07_layup_gather_two_steps'), ('layup', '-', 'FX08_layup_three_steps'),
    ('rebound', '+', 'FX13_rebound'), ('rebound', '-', 'OS05_rebound_wrong_player'),
    ('possession', '+', 'OS06_steal_intercept'), ('possession', '-', 'OS07_possession_teleport'),
]
NEED = {'catch': 'CATCH', 'shot': 'SCORED', 'rebound': 'REBOUND', 'dribble': 'DRIBBLE', 'crossover': 'DRIBBLE',
        'pass': 'PASS_FLIGHT', 'possession': 'DRIBBLE'}


def all_fixtures():
    return {fid: (play, dump, feet, e) for fid, play, dump, feet, e in fx.fixtures() + new_fixtures()}


def matrix():
    FX = all_fixtures()
    rows = []
    for cat, pol, fid in MATRIX:
        play, dump, feet, e = FX[fid]
        r = run(play, dump, feet)
        why = []
        if set(r['fail']) != set(e['must_fail']):
            why.append(f"FAIL {r['fail']} != expected {e['must_fail']}")
        if pol == '+' and r['fail']:
            why.append('positive case not clean')
        if pol == '-' and not r['fail']:
            why.append('negative case not caught')
        if pol == '+' and NEED.get(cat) and not r['state_frames'].get(NEED[cat]):
            why.append(f'state {NEED[cat]} never reached')
        if cat == 'crossover' and pol == '+':
            hc = sum(s.get('hand_changes', 0) for s in r['segments'] if s['state'] == 'DRIBBLE')
            if hc < 1:
                why.append('no hand change detected')
        rows.append({'category': cat, 'polarity': pol, 'fixture': fid, 'expected': e['must_fail'], 'got': r['fail'],
                     'ok': not why, 'why': '; '.join(why)})
    return rows


def main():
    rows = matrix()
    print('| category | +/- | fixture | expected FAIL | got | ok |\n|---|---|---|---|---|---|')
    for r in rows:
        print(f"| {r['category']} | {r['polarity']} | {r['fixture']} | {', '.join(r['expected']) or '-'} | "
              f"{', '.join(r['got']) or 'clean'} | {'PASS' if r['ok'] else 'FAIL ' + r['why']} |")
    bad = [r for r in rows if not r['ok']]
    print(f"\n{len(rows) - len(bad)}/{len(rows)} ownership rows behave")
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
