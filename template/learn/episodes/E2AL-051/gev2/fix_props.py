"""E2AL-051 gev2 remake (25 Dec): V3 props + bridge fixes found in the 031-060 remake.

1. Corner spot: attackers stood at |x| 6.85 m (centre of the body 0.25 m outside the 6.60 corner line), so a foot of
   the new bodies touched the line on the corner threes (gap-corner, hp-kick, ov-weak). Same fix as E2AL-017: 6.95 m.
2. 0:46 floor word HIGH POST (y 5.0) sat under the standing post's head on the new high camera: moved to y 4.6.
3. ~5:01 (known V3 nit) pins "HIGH, AT THE ELBOW" (O5) and "STAYS WITH THE POST" (X5) touched for ~1 s: the O5 pin
   now ends before the X5 pin starts (X5 still lands on "the low defender stays with the post").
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
