#!/usr/bin/env python3
"""E2AL-007 V4 (owner review 16 Dec, error 1: D5 legs at 0:12 + "find every similar error"): every e2al7-* play gets the
opt-in engine flag v33legs (src/t3d/realism-v3-3, built for E2AL-006 V4: braking cadence + reach guarantee, defender
footwork pieces). Idempotent. Run after plays.py:
  python3 learn/episodes/E2AL-007/plays.py && git checkout tactical/plays/e2al7-ws-cut.json && python3 learn/episodes/E2AL-007/_v4legs.py
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
# PnR plays: the ball handler's push dribble after the hedge spun 306 deg (leg audit SPIN) -> opt-in v33faceUp (E2AL-003 V4).
FACEUP = ('pr-', 'g3')
for k in json.load(open(os.path.join(HERE, 'plays-index.json'))):
    f = os.path.join(T, 'tactical', 'plays', f'{k}.json')
    p = json.load(open(f))
    p['v33legs'] = True
    if k.replace('e2al7-', '').startswith(FACEUP):
        p['v33faceUp'] = True
    json.dump(p, open(f, 'w'), indent=1)
print('v33legs on', len(json.load(open(os.path.join(HERE, 'plays-index.json')))), 'plays')
