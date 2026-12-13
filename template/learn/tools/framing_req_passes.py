#!/usr/bin/env python3
"""E2A Learn: build a tactical_framing.py requirement file from an E2ALearn props file (2026-12-13, E2AL-008 V3, C-008-3):
for every shot that shows a pass, the passer and the receiver must be in frame from 0.3 s before the release to the catch.
  python3 learn/tools/framing_req_passes.py props.json req.json
  python3 scripts/tactical_framing.py check props.json --req req.json --aspect 1.7778"""
import json, sys

p = json.load(open(sys.argv[1]))['episode']
req = {}
for s in p['shots']:
    pl, rm = p['plays'][s['play']], s['remap']
    if len(rm) < 2 or rm[-1][1] - rm[0][1] < 0.05:
        continue

    def g(pt):
        for (a, pa), (b, pb) in zip(rm, rm[1:]):
            if pa <= pt <= pb and pb > pa:
                return a + (pt - pa) * (b - a) / (pb - pa)
        return None
    ph = []
    for e in pl['ball']:
        if e['type'] != 'pass':
            continue
        a, b = g(max(rm[0][1], e['t0'] - 0.3)), g(min(rm[-1][1], e['t1']))
        if a is None or b is None or b <= a:
            continue
        ph.append({'ids': [x for x in (e['from'], e['to']) if x.startswith('O')], 'from': round(a, 3), 'to': round(b, 3)})
    if ph:
        req[s['id']] = ph
json.dump(req, open(sys.argv[2], 'w'), indent=1)
print(len(req), 'shots with passes')
