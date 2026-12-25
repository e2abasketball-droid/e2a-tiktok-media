"""E2AL-051 gev2 remake (25 Dec): V3 props + bridge fixes found in the 031-060 remake.

1. Corner spot: attackers stood at |x| 6.85 m (centre of the body 0.25 m outside the 6.60 corner line), so a foot of
   the new bodies touched the line on the corner threes (gap-corner, hp-kick, ov-weak). Same fix as E2AL-017: 6.95 m.
2. 0:46 floor word HIGH POST (y 5.0) sat under the standing post's head on the new high camera: moved to y 4.6.
3. ~5:01 (known V3 nit) pins "HIGH, AT THE ELBOW" (O5) and "STAYS WITH THE POST" (X5) touched for ~1 s: the O5 pin
   now ends before the X5 pin starts (X5 still lands on "the low defender stays with the post").
4. Layups the new engine's ball validator (tools/gev2/ball/validate.py) flagged:
   - cb-hilo / hp-low (short-corner catch, ch5 high-low + ch6 low steps up): O4 walked 1.45 m from the catch with no dribble
     (TRAVEL, pivot relanded 1.1 m) and finished under the rim (HOOP: never above the iron). Now hp-low: catch, gather, two
     short steps; cb-hilo: catch, one dribble, gather, two steps (its turn to the rim moved the pivot). Layup from r ~1.0 m.
     Same catch and release times (edit, pins and voice unchanged).
   - g1: O1's crossover dribble lost the hand on the new engine (RHYTHM/GRAVITY): plain dribble.
   - gap-drop / g1 (drop-off to O5 on the baseline, ch4 + possession 1): O5 walked 1.7 m with no dribble (TRAVEL). Now: catch,
     one dribble toward the rim, gather, two steps, layup from r ~0.8 m. Same times.
5. m-static (mistake #1): the authored three-point miss went in (HOOP): lateral miss on the same side as the other misses.
Usage: python3 learn/episodes/E2AL-051/gev2/fix_props.py  -> learn/episodes/E2AL-051/gev2/e2al051.gev2.props.json
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'e2al051.props.json')
OUT = os.path.join(HERE, 'e2al051.gev2.props.json')
CORNER_OLD, CORNER_NEW = 6.85, 6.95

p = json.load(open(SRC))
n = 0
for play in p['episode']['plays'].values():
    for pid, keys in play['tracks'].items():
        if not pid.startswith('O'):
            continue
        for k in keys:
            if abs(abs(k[1]) - CORNER_OLD) < 1e-6 and k[2] < 3.0:
                k[1] = CORNER_NEW if k[1] > 0 else -CORNER_NEW
                n += 1
P = p['episode']['plays']


def retrack(tr, after, pts):
    return [q for q in tr if q[0] <= after + 1e-6] + [list(q) for q in pts]


def reball(ball, player, t_catch, parts):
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


# short-corner catch -> layup
# hp-low (catch 3.471, release 4.538): catch, gather, two short steps
d = P['hp-low']
d['tracks']['O4'] = retrack(d['tracks']['O4'], 3.471, [
    (4.088, 1.85, 1.35), (4.538, 1.05, 1.32), (4.868, 0.9, 1.30), (5.368, 0.85, 1.30), (d['duration'], 0.85, 1.30)])
d['ball'] = reball(d['ball'], 'O4', 3.471, [
    {'type': 'hold', 'player': 'O4', 'from': 3.471, 'to': 3.721, 'pocket': True, 'secure': True},
    {'type': 'hold', 'player': 'O4', 'from': 3.721, 'to': 4.538}])
# cb-hilo (catch 6.21, release 7.258): the turn to the rim moved the pivot foot, so one dribble first, then gather + two steps
d = P['cb-hilo']
d['tracks']['O4'] = retrack(d['tracks']['O4'], 6.21, [
    (6.41, 1.74, 1.35), (6.9, 1.45, 1.33), (7.258, 0.95, 1.32), (7.588, 0.85, 1.30), (8.088, 0.8, 1.30), (d['duration'], 0.8, 1.30)])
d['ball'] = reball(d['ball'], 'O4', 6.21, [
    {'type': 'hold', 'player': 'O4', 'from': 6.21, 'to': 6.41, 'pocket': True, 'secure': True},
    {'type': 'hold', 'player': 'O4', 'from': 6.41, 'to': 6.9, 'dribble': True},
    {'type': 'hold', 'player': 'O4', 'from': 6.9, 'to': 7.258}])

# baseline drop-off -> one dribble -> layup (gap-drop: catch 3.849, release 5.05; g1 = same play +1.818 s)
for k, tc, tr_ in (('gap-drop', 3.849, 5.05), ('g1', 5.667, 6.868)):
    d = P[k]
    end = d['duration']
    d['tracks']['O5'] = retrack(d['tracks']['O5'], tc, [
        (tc + 0.2, -2.29, 0.96), (tc + 0.7, -1.35, 1.22), (tr_, -0.78, 1.36), (tr_ + 0.33, -0.66, 1.38), (tr_ + 0.83, -0.55, 1.40),
        (end, -0.55, 1.40)])
    d['ball'] = reball(d['ball'], 'O5', tc, [
        {'type': 'hold', 'player': 'O5', 'from': tc, 'to': round(tc + 0.2, 3), 'pocket': True, 'secure': True},
        {'type': 'hold', 'player': 'O5', 'from': round(tc + 0.2, 3), 'to': round(tc + 0.7, 3), 'dribble': True},
        {'type': 'hold', 'player': 'O5', 'from': round(tc + 0.7, 3), 'to': tr_}])

# g1: O1's crossover dribble lost the hand (RHYTHM + GRAVITY ERROR on the new engine): plain dribble, same path
for e in P['g1']['ball']:
    if e.get('dribble') and e.get('player') == 'O1':
        e.pop('cross', None)

for e in P['m-static']['ball']:
    if e['type'] == 'shot':
        e['hitLat'] = 0.3

shots = {s.get('id'): s for s in p['episode']['shots']}
for o in shots['01-gaps']['ov3']:
    if o['type'] == 'floorText' and o['text'] == 'HIGH POST':
        o['at'] = [o['at'][0], 4.6]
for o in shots['09-g2-an']['screen']:
    if o.get('type') == 'pin' and o['player'] == 'O5':
        o['to'] = 2.1
    if o.get('type') == 'pin' and o['player'] == 'X5':
        o['from'] = 2.2
json.dump(p, open(OUT, 'w'), separators=(',', ':'))
print(f'corner keys moved {n} -> {OUT}')
