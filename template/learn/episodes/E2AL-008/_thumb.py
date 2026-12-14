#!/usr/bin/env python3
"""E2AL-008 thumbnail props: corner catch vs the 3-2 (04-catch, frozen after the catch while the low defender closes
out), camera pushed so the Learn thumb card sits on the left; only the 'thumb' item in the graphic layer.
  python3 learn/episodes/E2AL-008/_thumb.py > /tmp/e2al8/thumb-props.json
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al8/thumb-props.json /tmp/e2al8/thumb 0"""
import json, copy, sys, os
E = 'learn/episodes/E2AL-008'
p = json.load(open(f'{E}/e2al008.props.json'))
s = copy.deepcopy([x for x in p['episode']['shots'] if x['id'] == '04-catch'][0])
pt = float(os.environ.get('PT', '2.2'))
s.update(at=0.0, remap=[[0.0, pt], [8.0, pt + 0.0001]], screen=[], sfx=[])
tx = float(os.environ.get('TX', '-7.6'))
rig = {'type': 'orbit', 'target': [tx, float(os.environ.get('TY', '4.6')), 0.6], 'dist': float(os.environ.get('DIST', '21.0')), 'pitch': 40, 'yaw': 0, 'fov': 38}
s['camera'] = [{'at': 0.0, 'rig': rig, 'ease': 'inOut'}, {'at': 8.0, 'rig': rig, 'ease': 'inOut'}]
ov = []
for o in s['ov3']:
    if o.get('type') in ('marker', 'zoneLinks'):
        o = dict(o); o['from'] = 0.0; o['to'] = 8.0; ov.append(o)
s['ov3'] = ov
p['episode']['shots'] = [s]
p['learn'] = [{'type': 'thumb', 'from': 0, 'to': 8, 'badge': '008', 'kicker': 'E2A LEARN',
               'title': ['HOW TO ATTACK', 'A 3-2 ZONE'], 'sub': 'Corners · baseline · high post · reversal'}]
json.dump(p, sys.stdout)
