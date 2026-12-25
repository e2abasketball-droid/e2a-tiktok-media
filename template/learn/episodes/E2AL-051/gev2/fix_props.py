"""E2AL-051 gev2 remake (25 Dec): V3 props + bridge fixes found in the 031-060 remake.

1. Corner spot: attackers stood at |x| 6.85 m (centre of the body 0.25 m outside the 6.60 corner line), so a foot of
   the new bodies touched the line on the corner threes (gap-corner, hp-kick, ov-weak). Same fix as E2AL-017: 6.95 m.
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
json.dump(p, open(OUT, 'w'), separators=(',', ':'))
print(f'corner keys moved {n} -> {OUT}')
