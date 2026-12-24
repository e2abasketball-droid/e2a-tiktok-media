#!/usr/bin/env python3
"""E2AL-015 V3 (owner review 20 Dec: D1/D2 legs 0:52-0:53, D1 1:25, D2 3:24, D5 4:04): every e2al15-* play gets the
opt-in engine flag v33legs (src/t3d/realism-v3-3, built for E2AL-006 V4: braking cadence + reach guarantee, defender
footwork pieces). Idempotent. Run after plays.py:
  python3 learn/episodes/E2AL-015/plays.py && python3 learn/episodes/E2AL-015/_v3legs.py
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
idx = json.load(open(os.path.join(HERE, 'plays-index.json')))
for k in idx:
    f = os.path.join(T, 'tactical', 'plays', f'{k}.json')
    p = json.load(open(f))
    p['v33legs'] = True
    json.dump(p, open(f, 'w'), indent=1)
print('v33legs on', len(idx), 'plays')
