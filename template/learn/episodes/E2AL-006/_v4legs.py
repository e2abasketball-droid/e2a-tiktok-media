#!/usr/bin/env python3
"""E2AL-006 V4 (owner review 16 Dec: legs / falls / spins). Post-process of the V3 plays, deterministic, no re-run of
plays.py (it drifts some plays: shared lib changes since V1).

  1. every e2al6-* play gets the opt-in engine flag v33legs (src/t3d/realism-v3-3: braking cadence + reach guarantee in
     library33, defender footwork pieces in compile33): no planted foot is left behind the hips (falls), no defender
     turns 180 deg at every stance shuffle (spins).
  2. learn/lib/retreat.py: the beaten top defenders of the two full possessions retreat at a jog to about half court
     instead of shuffling on the spot behind the play (owner error 02: p2-reversal X1/X2/X3; same situation in
     p1-middle X1/X2).
  3. the same changes are written into e2al006.props.json (plays embedded): durations, cuts and camera unchanged.

  python3 learn/episodes/E2AL-006/_v4legs.py            (from template/; idempotent: starts from the V3 JSONs in git)
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
from retreat import retreat  # noqa: E402

V3 = '5bb699cc'   # media commit of the V3 master
IDX = json.load(open(os.path.join(HERE, 'plays-index.json')))
git = lambda path: json.loads(subprocess.check_output(['git', 'show', f'{V3}:template/{path}'], cwd=T))
RETREAT = {   # play: (defenders, t0 = the first key after the ball has passed them, target y)
    'e2al6-p2-reversal': (['X1', 'X2', 'X3'], 8.0, {'X1': 15.6, 'X2': 15.2, 'X3': 16.8}),
    'e2al6-p1-middle': (['X1', 'X2'], 6.0, {'X1': 15.4, 'X2': 16.2}),
}
plays = {}
for k in IDX:
    p = git(f'tactical/plays/{k}.json')
    p['v33legs'] = True
    if k in RETREAT:
        ids, t0, ty = RETREAT[k]
        for r in retreat(p, ids, t0, target_y=ty):
            print(k, r)
    plays[k] = p
    json.dump(p, open(os.path.join(T, 'tactical', 'plays', f'{k}.json'), 'w'), indent=1)
P = os.path.join(HERE, 'e2al006.props.json')
props = git('learn/episodes/E2AL-006/e2al006.props.json')
ep = props['episode']
n = 0
for key, pl in ep['plays'].items():
    ep['plays'][key] = plays[pl['id']]
    n += 1
json.dump(props, open(P, 'w'))
print('props: plays replaced', n)
