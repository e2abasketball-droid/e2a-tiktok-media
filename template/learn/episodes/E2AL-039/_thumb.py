#!/usr/bin/env python3
"""E2AL-039 thumbnail props (from template/): one frozen frame of possession 1 ('p1', 2-3 strong-side overload) at the
corner catch: four threats on one side, X4 has to choose, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al39/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-039/_gen-e2al039.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-039/e2al039.props.json')))
ep = props['episode']
c = g.cam((-1.0, 7.6, 0.0, 9.0), pitch=40, yaw=14, safe=(0.47, 0.03, 0.08, 0.06))
p = float(os.environ.get('PT', str(g.M['p1']['p_corner'] + 0.25)))
ov = g.markers(0, 5) + [g.OVL_AREA(0, 5, 'OVERLOAD')] + [g.ring(o, 0, 5, g.GOLD, 1.0) for o in ('O4', 'O5', 'O3')] + [g.ring('X4', 0, 5, g.RED, 1.0)]
scr = [g.pin('X4', 'TWO JOBS', 0, 5, 'red', 34)]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'p1', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'p1': g.PL['p1']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · OFFENSE', 'badge': '039', 'title': ['ZONE', 'OVERLOAD'],
                   'sub': 'Make one defender choose'}]
json.dump(props, open('/tmp/e2al39/thumb-props.json', 'w'))
print('/tmp/e2al39/thumb-props.json')
