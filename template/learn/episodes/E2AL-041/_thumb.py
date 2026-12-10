#!/usr/bin/env python3
"""E2AL-041 thumbnail props (from template/): one frozen frame of the Iverson cut (O2 coming off the second screen with
the ball on the way, both elbow screeners set and still, X2 caught behind), action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al41/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-041/_gen-e2al041.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-041/e2al041.props.json')))
ep = props['episode']
R = tuple(float(v) for v in os.environ.get('REG', '-6.4,3.4,2.2,9.0').split(','))
c = g.cam(R, pitch=float(os.environ.get('PITCH', '48')), yaw=float(os.environ.get('YAW', '-12')), safe=(0.47, 0.03, 0.08, 0.06))
p = float(os.environ.get('PT', '3.95'))
ov = g.markers(0, 5) + [g.route('O2', 1.7, 4.6, 0, 5, g.GOLD), g.ring('O2', 0, 5, g.GOLD, 1.0), g.ring('X2', 0, 5, g.RED, 1.0),
                       g.ring('O4', 0, 5, g.WHITE, 0.9), g.ring('O5', 0, 5, g.WHITE, 0.9)]
scr = [g.pin('O2', 'OFF TWO SCREENS', 0, 5, 'gold', 34), g.pin('X2', 'BEHIND', 0, 5, 'red', 34)]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'trail', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'trail': g.PL['trail']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · OFFENSE', 'badge': '041', 'title': ['THE IVERSON', 'CUT'],
                   'sub': 'One cutter · two screens · an entry into the next action'}]
os.makedirs('/tmp/e2al41', exist_ok=True)
json.dump(props, open('/tmp/e2al41/thumb-props.json', 'w'))
print('/tmp/e2al41/thumb-props.json')
