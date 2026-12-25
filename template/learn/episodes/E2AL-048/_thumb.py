#!/usr/bin/env python3
"""E2AL-048 thumbnail props (from template/): one frozen frame of the wing denial (X2 one arm away, hand and foot in the
passing lane, O1 at the top cannot make the entry), action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al48/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-048/_gen-e2al048.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-048/e2al048.props.json')))
ep = props['episode']
R = tuple(float(v) for v in os.environ.get('REG', '0.2,6.8,5.4,9.4').split(','))
c = g.cam(R, pitch=float(os.environ.get('PITCH', '44')), yaw=float(os.environ.get('YAW', '12')), safe=(0.47, 0.03, 0.08, 0.06))
p = float(os.environ.get('PT', str(g.M['deny']['denied'] + 0.2)))
ov = g.markers(0, 5) + [g.ring('X2', 0, 5, g.GOLD, 1.0), g.ring('O2', 0, 5, g.WHITE, 1.0), g.dny('X2', g.TOP, 0, 5),
                       g.plane('O1', 'O2', 0, 5, g.RED), g.vis('X2', 'O2', 0, 5)]
scr = [g.pin('X2', 'DENY', 0, 5, 'gold', 34), {**g.pin('O2', 'NO CATCH', 0, 5, 'red', 34), 'z': 0.0, 'dy': 90}]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'deny', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'deny': g.PL['deny']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · DEFENSE', 'badge': '048', 'title': ['DENIAL', '& TOP LOCK'],
                   'sub': 'Take away the catch · take away the route'}]
os.makedirs('/tmp/e2al48', exist_ok=True)
json.dump(props, open('/tmp/e2al48/thumb-props.json', 'w'))
print('/tmp/e2al48/thumb-props.json')
