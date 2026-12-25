#!/usr/bin/env python3
"""E2AL-040 V3: post catches before a layup took 3 plants on the new bodies (travel): overload O5 (L,L,R) and m-post O5 (R,L,L).
Fix (as E2AL-037): one power dribble right after the catch, so the pick-up lands just before the last plant. Post-pass on
tactical/plays/e2al40-{overload,m-post}.json (run after plays.py). Idempotent."""
import json, os
T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
FIX = {'overload': ('O5', 0.15, -1), 'm-post': ('O5', 0.22, 1)}   # player, delay after the catch, dribble hand (away from the defender)
for pid, (who, d0, hand) in FIX.items():
    f = os.path.join(T, 'tactical/plays', f'e2al40-{pid}.json'); p = json.load(open(f)); ball = p['ball']
    lay = next(b for b in ball if b['type'] == 'layup' and b['player'] == who)
    holds = [b for b in ball if b['type'] == 'hold' and b['player'] == who and b['to'] <= lay['t0'] + 1e-6 and b['to'] > lay['t0'] - 2.5]
    if any(b.get('dribble') for b in holds):
        continue
    c = min(b['from'] for b in holds); end = lay['t0']
    keep = [b for b in ball if b not in holds]
    new = [{'type': 'hold', 'player': who, 'from': round(c, 3), 'to': round(c + d0, 3), 'pocket': True, 'secure': True},
           {'type': 'hold', 'player': who, 'from': round(c + d0, 3), 'to': round(end - 0.3, 3), 'dribble': True, 'hand': hand, 'tag': 'power dribble'},
           {'type': 'hold', 'player': who, 'from': round(end - 0.3, 3), 'to': round(end, 3)}]
    i = keep.index(lay); p['ball'] = keep[:i] + new + keep[i:]
    json.dump(p, open(f, 'w'), indent=1)
    print(pid, who, 'catch', c, 'dribble', round(c + d0, 3), '->', round(end - 0.3, 3), 'layup', end)
