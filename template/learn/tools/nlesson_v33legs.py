#!/usr/bin/env python3
"""E2A Learn new lessons (V005): set the opt-in engine flag v33legs (src/t3d/realism-v3-3) on every play of an episode
plays-index.json (same as E2AL-015 V3 _v3legs.py, branch co3t5b). Idempotent.
  python3 learn/tools/nlesson_v33legs.py learn/episodes/E2AL-N01/plays-index.json"""
import json, os, sys
T = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
idx = json.load(open(sys.argv[1]))
for k in idx:
    f = os.path.join(T, 'tactical', 'plays', f'{k}.json')
    p = json.load(open(f)); p['v33legs'] = True
    json.dump(p, open(f, 'w'), indent=1)
print('v33legs on', len(idx), 'plays')
