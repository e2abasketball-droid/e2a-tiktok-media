#!/usr/bin/env python3
"""E2AL-044 thumbnail props (from template/): one frozen frame of the Spain action from the defense's side (the back screen
hits the roller's defender X5 as O1 comes off the ball screen: three threats ringed red, the three defenders who must talk
ringed white), action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al44/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-044/_gen-e2al044.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-044/e2al044.props.json')))
ep = props['episode']
R = tuple(float(v) for v in os.environ.get('REG', '-3.0,4.2,0.6,10.2').split(','))
c = g.cam(R, pitch=float(os.environ.get('PITCH', '40')), yaw=float(os.environ.get('YAW', '-10')), safe=(0.47, 0.03, 0.08, 0.06))
p = float(os.environ.get('PT', str(g.M['problem']['backscreen_hit'] + 0.1)))
ov = g.markers(0, 5) + [g.ring(p, 0, 5, g.RED, 1.05) for p in ('O1', 'O5', 'O2')] + [g.ring(p, 0, 5, g.WHITE, 0.95) for p in ('X1', 'X5', 'X2')] \
    + [{'type': 'screen', 'player': 'O5', 'n': 1, 'flat': True, 'from': 0, 'to': 5}, {'type': 'screen', 'player': 'O2', 'n': 1, 'flat': True, 'from': 0, 'to': 5}]
scr = [g.pin('O1', 'THREAT 1', 0, 5, 'red', 30), g.pin('O5', 'THREAT 2', 0, 5, 'red', 30), g.pin('O2', 'THREAT 3', 0, 5, 'red', 30)]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'problem', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'problem': g.PL['problem']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · DEFENSE', 'badge': '044', 'title': ['DEFEND THE', 'SPAIN PNR'],
                   'sub': 'Drop · switch · blitz · the low man'}]
os.makedirs('/tmp/e2al44', exist_ok=True)
json.dump(props, open('/tmp/e2al44/thumb-props.json', 'w'))
print('/tmp/e2al44/thumb-props.json')
