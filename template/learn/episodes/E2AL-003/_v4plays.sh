#!/bin/bash
# E2AL-003 V4 (from template/): regenerate the plays, keep the V3 JSONs that plays.py re-creates with drift (shared lib
# changed after V2: c5-hedge, m-predetermine, r1's X5) and give them the V4 engine opt-ins; then the edit.
set -e
python3 learn/episodes/E2AL-003/plays.py
for f in e2al3-c5-hedge e2al3-m-predetermine; do git show 2874fe34:template/tactical/plays/$f.json > tactical/plays/$f.json; done
python3 - <<'P'
import json, subprocess
for f in ('e2al3-c5-hedge', 'e2al3-m-predetermine'):
    p = f'tactical/plays/{f}.json'; d = json.load(open(p)); d['v33faceUp'] = True; d['v33autoClip'] = False
    json.dump(d, open(p, 'w'), indent=1)
p = 'tactical/plays/e2al3-r1.json'; new = json.load(open(p))
old = json.loads(subprocess.check_output(['git', 'show', '2874fe34:template/' + p]))
tr = [q for q in old['tracks']['X5'] if q[0] <= new['duration'] + 1e-9]
if tr[-1][0] < new['duration']: tr.append([new['duration'], tr[-1][1], tr[-1][2]])
new['tracks']['X5'] = tr   # V3's X5 (the drop), byte-identical before the layup
json.dump(new, open(p, 'w'), indent=1)
P
