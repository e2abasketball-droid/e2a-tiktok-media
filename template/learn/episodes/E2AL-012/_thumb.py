#!/usr/bin/env python3
"""E2AL-012 thumbnail props: the corner rotation (03-corner, frozen at the end of the rotation), camera pushed
to the right half so the Learn thumb card sits on the left; only the 'thumb' item in the graphic layer.
  python3 learn/episodes/E2AL-012/_thumb.py > /tmp/e2al12/thumb-props.json
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al12/thumb-props.json /tmp/e2al12/thumb 0"""
import json, copy, sys
E = 'learn/episodes/E2AL-012'
p = json.load(open(f'{E}/e2al012.props.json'))
s = copy.deepcopy([x for x in p['episode']['shots'] if x['id'] == '03-corner'][0])
pt = s['remap'][-1][1]
s.update(at=0.0, remap=[[0.0, pt], [8.0, pt + 0.0001]], screen=[], sfx=[])
rig = {'type': 'orbit', 'target': [4.4, 5.2, 0.6], 'dist': 21.5, 'pitch': 40, 'yaw': 0, 'fov': 38}
s['camera'] = [{'at': 0.0, 'rig': rig, 'ease': 'inOut'}, {'at': 8.0, 'rig': rig, 'ease': 'inOut'}]
ov = []
for o in s['ov3']:
    if o.get('type') in ('marker', 'zoneLinks', 'coverage'):
        o = dict(o); o['from'] = 0.0; o['to'] = 8.0; ov.append(o)
s['ov3'] = ov
p['episode']['shots'] = [s]


p['learn'] = [{'type': 'thumb', 'from': 0, 'to': 8, 'badge': '012', 'kicker': 'E2A LEARN',
               'title': ['THE 3-2 ZONE', 'DEFENSE'], 'sub': 'Roles · corners · high post · rotations'}]
json.dump(p, sys.stdout)
