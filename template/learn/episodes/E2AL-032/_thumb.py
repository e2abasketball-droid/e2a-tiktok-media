#!/usr/bin/env python3
"""E2AL-032 thumbnail props (from template/): one frozen frame of the denial (X1 the chaser denies the target O2 on the
right wing, the four-man box behind him), action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al32/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-032/_gen-e2al032.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-032/e2al032.props.json')))
ep = props['episode']
R = tuple(float(v) for v in os.environ.get('REG', '-5.0,7.3,-0.1,9.0').split(','))
c = g.cam(R, pitch=float(os.environ.get('PITCH', '40')), yaw=float(os.environ.get('YAW', '-10')), safe=(0.47, 0.03, 0.08, 0.06))
p = float(os.environ.get('PT', '3.3'))
ov = g.markers(0, 5) + [{'type': 'zoneLinks', 'chains': [['X2', 'X3'], ['X4', 'X5']], 'links2': [['X2', 'X4'], ['X3', 'X5']], 'color': g.WHITE,
                         'opacity': 0.6, 'width': 0.08, 'gap': 0.55, 'hull': True, 'hullOpacity': 0.08, 'from': 0, 'to': 5},
                        {'type': 'lockRing', 'player': 'X1', 'color': g.GOLD, 'size': 1.0, 'from': 0, 'to': 5},
                        {'type': 'tether', 'a': 'X1', 'b': 'O2', 'rest': 2.2, 'snap': 4.6, 'from': 0, 'to': 5}, g.ring('O2', 0, 5, g.RED, 1.0)]
scr = [{**g.pin('X1', 'CHASER', 0, 5, 'gold', 34), 'z': 0.0, 'dy': 70}, g.pin('O2', 'TARGET', 0, 5, 'red', 34)]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'deny', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'deny': g.PL['deny']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · DEFENSE', 'badge': '032', 'title': ['BOX-AND-ONE', 'DEFENSE'],
                   'sub': 'Four guard space · one guards the star'}]
os.makedirs('/tmp/e2al32', exist_ok=True)
json.dump(props, open('/tmp/e2al32/thumb-props.json', 'w'))
print('/tmp/e2al32/thumb-props.json')
