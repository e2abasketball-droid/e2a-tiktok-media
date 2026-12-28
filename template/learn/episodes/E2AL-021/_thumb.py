#!/usr/bin/env python3
"""E2AL-021 thumbnail props (from template/): one frozen frame of the base Hammer: the pass in the air over the buried
helper, the shooter set in the corner; action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al21/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-021/_gen-e2al021.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-021/e2al021.props.json')))
ep = props['episode']
c = g.cam((-7.6, 3.2, -0.3, 6.4), pitch=float(os.environ.get('PITCH', '40')), yaw=float(os.environ.get('YAW', '8')), safe=(0.47, 0.03, 0.08, 0.06))
M = g.M['base']
p = float(os.environ.get('PT', str(M['hammer'] + 0.5)))
ov = g.markers(0, 5) + [g.scr('base', 0, 5), g.route('O2', M['fade'], M['fade_end'], 0, 5, g.GOLD), g.ring('O2', 0, 5, g.GOLD, 1.0),
                       g.ring('X2', 0, 5, g.RED, 1.0)] + g.passes('base', 0, 5, g.GOLD)
scr = [g.pin('X2', 'BURIED', 0, 5, 'red', 34), g.pin('O2', 'OPEN CORNER', 0, 5, 'gold', 34)]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'base', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'base': g.PL['base']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · OFFENSE', 'badge': '021', 'title': ['THE HAMMER', 'ACTION'],
                   'sub': 'Drive · back screen · pass to the corner'}]
os.makedirs('/tmp/e2al21', exist_ok=True)
json.dump(props, open('/tmp/e2al21/thumb-props.json', 'w'))
print('/tmp/e2al21/thumb-props.json')
