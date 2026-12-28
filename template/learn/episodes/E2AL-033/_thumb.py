#!/usr/bin/env python3
"""E2AL-033 thumbnail props (from template/): one frozen frame of the decoy cut (O2 runs through the lane, X1 glued to him,
the four in the box linked in white), action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al33/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-033/_gen-e2al033.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-033/e2al033.props.json')))
ep = props['episode']
R = tuple(float(v) for v in os.environ.get('REG', '-3.6,3.4,1.2,8.2').split(','))
c = g.cam(R, pitch=float(os.environ.get('PITCH', '42')), yaw=float(os.environ.get('YAW', '-10')), safe=(0.47, 0.03, 0.08, 0.06))
p = float(os.environ.get('PT', '4.1'))
ov = g.markers(0, 5) + [g.cov(a, b, 0, 5, g.WHITE) for a, b in [('X2', 'X3'), ('X3', 'X5'), ('X5', 'X4'), ('X4', 'X2')]] + \
     [g.ring('O2', 0, 5, g.GOLD, 1.0), g.ring('X1', 0, 5, g.RED, 1.0)]
scr = [g.pin('X1', 'CHASER', 0, 5, 'red', 34)]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'decoy-weak', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'decoy-weak': g.PL['decoy-weak']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · OFFENSE VS ZONE', 'badge': '033', 'title': ['ATTACK THE', 'BOX-AND-ONE'],
                   'sub': 'Four in a box · one chaser · make them pay'}]
os.makedirs('/tmp/e2al33', exist_ok=True)
json.dump(props, open('/tmp/e2al33/thumb-props.json', 'w'))
print('/tmp/e2al33/thumb-props.json')
