#!/usr/bin/env python3
"""E2AL-034 thumbnail props (from template/): one frozen frame of the pocket pass beating the blitz (X1 + X5 on the ball,
O5 catching in the space behind), action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al34/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-034/_gen-e2al034.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-034/e2al034.props.json')))
ep = props['episode']
R = tuple(float(v) for v in os.environ.get('REG', '-3.2,3.6,3.0,11.4').split(','))
c = g.cam(R, pitch=float(os.environ.get('PITCH', '40')), yaw=float(os.environ.get('YAW', '-12')), safe=(0.47, 0.03, 0.08, 0.06))
p = float(os.environ.get('PT', '4.25'))
ov = g.markers(0, 5) + [g.ring('O5', 0, 5, g.GOLD, 1.05), g.ring('X1', 0, 5, g.RED, 1.0), g.ring('X5', 0, 5, g.RED, 1.0),
                       g.band(['X1', 'X5'], 0, 5, g.RED, 0.22), g.space(0.5, 6.35, 0, 5, 1.0),
                       g.dash('O1', 'O5', 3.836, 4.494, 0, 5, g.WHITE)]
scr = [g.pin('O5', 'SHORT ROLL', 0, 5, 'gold', 34), g.pin('X5', 'TRAP', 0, 5, 'red', 34)]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'r2', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'r2': g.PL['r2']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · OFFENSE', 'badge': '034', 'title': ['THE SHORT', 'ROLL'],
                   'sub': 'Beat the blitz · play 4 on 3'}]
os.makedirs('/tmp/e2al34', exist_ok=True)
json.dump(props, open('/tmp/e2al34/thumb-props.json', 'w'))
print('/tmp/e2al34/thumb-props.json')
