#!/usr/bin/env python3
"""E2AL-031 thumbnail props (from template/): one frozen frame of the seal after the switch (O5 seals the small X1 deep on
the right block, the big X5 is stuck on the guard at the top), action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al31/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-031/_gen-e2al031.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-031/e2al031.props.json')))
ep = props['episode']
R = tuple(float(v) for v in os.environ.get('REG', '-1.0,4.6,0.2,10.6').split(','))
c = g.cam(R, pitch=float(os.environ.get('PITCH', '40')), yaw=float(os.environ.get('YAW', '-10')), safe=(0.47, 0.03, 0.08, 0.06))
p = float(os.environ.get('PT', str(g.M['seal']['seal'] + 0.4)))
ov = g.markers(0, 5) + [g.ring('O5', 0, 5, g.GOLD, 1.0), g.ring('X1', 0, 5, g.RED, 1.0), g.ring('X5', 0, 5, g.RED, 1.0), g.ring('O1', 0, 5, g.GOLD, 1.0),
                       g.cov('X1', 'O5', 0, 5, g.RED), g.cov('X5', 'O1', 0, 5, g.RED)]
scr = [g.pin('O5', 'BIG', 0, 5, 'gold', 34), {**g.pin('X1', 'SMALL', 0, 5, 'red', 34), 'z': 0.0, 'dy': 90},
       g.pin('O1', 'QUICK', 0, 5, 'gold', 34), {**g.pin('X5', 'SLOW BIG', 0, 5, 'red', 34), 'z': 0.0, 'dy': 90}]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'seal', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'seal': g.PL['seal']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · OFFENSE', 'badge': '031', 'title': ['ATTACK', 'THE SWITCH'],
                   'sub': 'Slip · ghost · seal · re-screen · punish the help'}]
os.makedirs('/tmp/e2al31', exist_ok=True)
json.dump(props, open('/tmp/e2al31/thumb-props.json', 'w'))
print('/tmp/e2al31/thumb-props.json')
