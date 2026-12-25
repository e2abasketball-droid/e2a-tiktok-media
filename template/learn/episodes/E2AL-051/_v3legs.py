#!/usr/bin/env python3
"""E2AL-051 V3 (owner review 20 Dec, error 1: O5 legs at 2:41 + "common cause"): every e2al51-* play gets the opt-in
engine flag v33legs (src/t3d/realism-v3-3, built for E2AL-006 V4: braking cadence + reach guarantee, closing step,
auto pivots, defender footwork pieces). Root cause of 2:41: the O5 flash cut to the high post brakes from a cut into a
catch; without v33legs the cadence follows the current speed, the steps get sparse while braking and the planted foot
stays ~1 m behind the hips, the reach cap drags the pelvis down (leg_audit33 FALL/SINK). Same class on every play that
brakes into a catch or a stance. Idempotent. Run after plays.py:
  python3 learn/episodes/E2AL-051/plays.py && python3 learn/episodes/E2AL-051/_v3legs.py      (from template/)
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
n = 0
for k in json.load(open(os.path.join(HERE, 'plays-index.json'))):
    f = os.path.join(T, 'tactical', 'plays', f'{k}.json')
    p = json.load(open(f))
    p['v33legs'] = True
    json.dump(p, open(f, 'w'), indent=1)
    n += 1
print('v33legs on', n, 'plays')
