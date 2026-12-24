#!/usr/bin/env python3
"""E2AL-025 16:9 thumbnail props: the sideline trap frozen (D3 stops the ball, D1 closes from behind), Learn 'thumb' layer.
  python3 learn/episodes/E2AL-025/_thumb.py /tmp/e2al25/thumb.json && npx tsx learn/tools/stills.mts /tmp/e2al25/thumb.json OUT 1.0"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
props = json.load(open(os.path.join(D, 'e2al025.props.json')))
ep = props['episode']
s = dict(next(x for x in ep['shots'] if x['id'] == '08-close'))
T = 5.3                                   # sideline trap set: wing in front, D1 from behind, dribble picked up
s.update({'id': 'thumb', 'name': 'thumb', 'at': 0, 'remap': [[0.0, T], [20.0, T + 0.0001]], 'screen': [], 'sfx': []})
rig = dict(s['camera'][0]['rig'])
rig['target'] = [rig['target'][0], rig['target'][1] + 3.0, rig['target'][2]]   # trap right of the title block
s['camera'] = [dict(s['camera'][0], at=0.0, rig=rig), dict(s['camera'][0], at=20.0, rig=rig)]
s['ov3'] = [dict(o, **{'from': 0.0, 'to': 20.0}) for o in s['ov3'] if o.get('type') in ('marker', 'ring')]
ep.update({'shots': [s], 'words': [{'text': 'x', 'start': 0.1, 'end': 1.9}], 'tail': 0.1})
json.dump({'episode': ep, 'learn': [{'type': 'thumb', 'from': 0, 'to': 20, 'kicker': 'E2A LEARN', 'badge': '025',
                                     'title': ['THE 1-2-2', 'FULL-COURT PRESS'], 'sub': 'Influence · Trap · Protect the middle'}]}, open(sys.argv[1], 'w'))
