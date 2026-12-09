#!/usr/bin/env python3
"""E2AL-014 thumbnail props: skip pass over the 1-3-1 (08-skip, frozen with the ball in the air over the zone,
out), camera pushed so the Learn thumb card sits on the left; only the 'thumb' item in the graphic layer.
  python3 learn/episodes/E2AL-014/_thumb.py > /tmp/e2al14/thumb-props.json
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al14/thumb-props.json /tmp/e2al14/thumb 0"""
import json, copy, sys, os
E = 'learn/episodes/E2AL-014'
p = json.load(open(f'{E}/e2al014.props.json'))
s = copy.deepcopy([x for x in p['episode']['shots'] if x['id'] == '08-skip'][0])
pt = float(os.environ.get('PT', '1.9'))
s.update(at=0.0, remap=[[0.0, pt], [8.0, pt + 0.0001]], screen=[], sfx=[])
tx = float(os.environ.get('TX', '4.5'))
rig = {'type': 'orbit', 'target': [tx, float(os.environ.get('TY', '5.0')), 0.6], 'dist': float(os.environ.get('DIST', '22.0')), 'pitch': 40, 'yaw': 0, 'fov': 38}
s['camera'] = [{'at': 0.0, 'rig': rig, 'ease': 'inOut'}, {'at': 8.0, 'rig': rig, 'ease': 'inOut'}]
ov = []
for o in s['ov3']:
    if o.get('type') in ('marker', 'zoneLinks'):
        o = dict(o); o['from'] = 0.0; o['to'] = 8.0; ov.append(o)
s['ov3'] = ov
p['episode']['shots'] = [s]
p['learn'] = [{'type': 'thumb', 'from': 0, 'to': 8, 'badge': '014', 'kicker': 'E2A LEARN',
               'title': ['HOW TO ATTACK', 'A 1-3-1 ZONE'], 'sub': 'Two guards · corners · high post · traps'}]
json.dump(p, sys.stdout)
