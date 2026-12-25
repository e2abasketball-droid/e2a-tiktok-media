#!/usr/bin/env python3
"""E2AL-039 V3 (Graphics Engine V3 remake): fixes on top of the V2 props, applied to the plays inside the props JSON.

Same lesson, cuts, voice and timings as V2. Only the plays change where the new engine's validators (tools/gev2/ball/validate.py)
or the series rules found an error:
  1. corner spots x +-6.85 -> +-6.95 (series value, as 017/042: clear of the corner 3-pt line at 6.6)
  2. o32 (3-2 dive, 7 shots incl. possession 2): O3 caught 2 m from the rim and walked to the layup with no dribble (TRAVEL,
     pivot foot relanded 1.07 m) and finished almost under the rim (r 0.36 m: the layup never rose above the iron, HOOP).
     Now: catch, one dribble, gather, two steps, finish at r ~0.8 m like p1/o131.
  3. hilo (high-low, 3 shots): O5 moved 0.95 m after the catch (TRAVEL, pivot relanded 0.58 m) and the ball went 8 cm into the
     board. Now: catch on the spot, power layup straight up from r ~1.5 m (no step).
  5. floor labels (respMap) on the new floor painter: the gold labels of the overload side sat at the top of the key under the
     players (0:48 FOUR THREATS, 2:52, 3:16, summary) and the long ones ran off the floor canvas ("...DEFENDERS CAN" without
     GUARD at 0:05, "(ON)E DEFENDER" at 3:19). Gold labels move beyond the arc (y 8.9), long labels move toward the middle.
  4. tight (mistake #2): lobbed top -> wing pass snapped out of the hand (SNAP 9.7 m/s): a normal chest pass.

  python3 learn/episodes/E2AL-039/gev3/patch_props.py      (from template/)  -> learn/episodes/E2AL-039/gev3/e2al039.gev3.props.json
"""
import json, os

D = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(D, '..', 'e2al039.props.json')
OUT = os.path.join(D, 'e2al039.gev3.props.json')
p = json.load(open(SRC))
P = p['episode']['plays']

# 1. corners
moved = 0
for k, d in P.items():
    for pid, tr in d['tracks'].items():
        if not pid.startswith('O'):
            continue
        for q in tr:
            if abs(abs(q[1]) - 6.85) < 0.005 and q[2] < 2.5:
                q[1] = 6.95 if q[1] > 0 else -6.95
                moved += 1


def retrack(tr, after, pts):
    keep = [q for q in tr if q[0] <= after]
    return keep + [list(q) for q in pts]


def reball(ball, player, t_catch, parts):
    """replace the holds of `player` from t_catch to the finish by `parts` (list of hold dicts)"""
    out, done = [], False
    for e in ball:
        if e['type'] == 'hold' and e.get('player') == player and e['from'] >= t_catch - 0.01:
            if not done:
                out += parts
                done = True
            continue
        out.append(e)
    assert done
    return out


# 2. o32
d = P['o32']
d['tracks']['O3'] = retrack(d['tracks']['O3'], 6.1, [(6.62, -0.80, 2.40), (7.22, -0.74, 1.34), (7.55, -0.66, 1.30), (8.05, -0.55, 1.30), (8.82, -0.55, 1.30)])
d['ball'] = reball(d['ball'], 'O3', 5.862, [
    {'type': 'hold', 'player': 'O3', 'from': 5.862, 'to': 6.05, 'pocket': True, 'secure': True},
    {'type': 'hold', 'player': 'O3', 'from': 6.05, 'to': 6.62, 'dribble': True},
    {'type': 'hold', 'player': 'O3', 'from': 6.62, 'to': 7.22}])

# 3. hilo
d = P['hilo']
d['tracks']['O5'] = retrack(d['tracks']['O5'], 3.65, [(4.244, -1.45, 1.43), (4.57, -1.30, 1.40), (5.07, -1.10, 1.36), (5.844, -1.10, 1.36)])
d['ball'] = reball(d['ball'], 'O5', 3.65, [
    {'type': 'hold', 'player': 'O5', 'from': 3.646, 'to': 3.85, 'pocket': True, 'secure': True},
    {'type': 'hold', 'player': 'O5', 'from': 3.85, 'to': 4.244}])

# 4. tight
for e in P['tight']['ball']:
    if e['type'] == 'pass' and e['from'] == 'O1' and e['to'] == 'O2':
        e.pop('lobbed', None)
        e.pop('arc', None)
        e['style'] = 'chest'

# 5. floor labels
for s in p['episode']['shots']:
    for o in s['ov3']:
        if o['type'] != 'respMap':
            continue
        for z in o['zones']:
            la = z.get('labelAt')
            if not la or abs(la[1] - 7.35) > 1e-6:
                continue
            if z.get('color') == '#C9A24D':
                la[1] = 8.9
            lim = 7.2 - 0.135 * len(z['label'])
            if abs(la[0]) > lim:
                la[0] = round(lim if la[0] > 0 else -lim, 2)

# corner spots in floor graphics follow the players
for s in p['episode']['shots']:
    for o in s['ov3']:
        a = o.get('at')
        if isinstance(a, list) and len(a) == 2 and abs(abs(a[0]) - 6.85) < 0.005:
            a[0] = 6.95 if a[0] > 0 else -6.95

json.dump(p, open(OUT, 'w'), separators=(',', ':'))
print(f'corner points moved {moved}; wrote {OUT}')
