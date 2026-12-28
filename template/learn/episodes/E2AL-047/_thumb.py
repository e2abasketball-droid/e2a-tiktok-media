#!/usr/bin/env python3
"""E2AL-047 thumbnail props (from template/): one frozen frame of the exchange (O5 hands it to O2 shoulder to shoulder,
X2 runs into the giver's body), action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al47/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-047/_gen-e2al047.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-047/e2al047.props.json')))
ep = props['episode']
R = tuple(float(v) for v in os.environ.get('REG', '-5.2,-0.6,6.4,10.4').split(','))
c = g.cam(R, pitch=float(os.environ.get('PITCH', '44')), yaw=float(os.environ.get('YAW', '-14')), safe=(0.47, 0.03, 0.08, 0.06))
p = float(os.environ.get('PT', '2.0'))
ov = g.markers(0, 5) + [g.ring('O2', 0, 5, g.GOLD, 1.05), g.ring('O5', 0, 5, g.GOLD, 1.0), g.ring('X2', 0, 5, g.RED, 1.0)]
scr = [g.pin('O2', 'HANDOFF', 0, 5, 'gold', 34), {'type': 'screen', 'player': 'O5', 'n': 1, 'flat': True, 'from': 0, 'to': 5}]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'base', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'base': g.PL['base']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · OFFENSE', 'badge': '047', 'title': ['THE DRIBBLE', 'HANDOFF'],
                   'sub': 'Run it · read it · keep it legal'}]
os.makedirs('/tmp/e2al47', exist_ok=True)
json.dump(props, open('/tmp/e2al47/thumb-props.json', 'w'))
print('/tmp/e2al47/thumb-props.json')
