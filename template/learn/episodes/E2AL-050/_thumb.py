#!/usr/bin/env python3
"""E2AL-050 thumbnail props (from template/): one frozen frame of the Horns pick and roll (O5 screening on X1's hip,
O4 at the other elbow, corners filled) with the Horns formation lines, action on the right, the Learn thumb card left.
  python3 learn/episodes/E2AL-050/_thumb.py && STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al50/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-050/_gen-e2al050.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-050/e2al050.props.json')))
ep = props['episode']
R = tuple(float(v) for v in os.environ.get('REG', '-6.9,6.9,0.6,10.6').split(','))
c = g.cam(R, pitch=float(os.environ.get('PITCH', '44')), yaw=float(os.environ.get('YAW', '-10')), safe=(0.45, 0.03, 0.08, 0.06))
p = float(os.environ.get('PT', '2.3'))
line = lambda a, b: {'type': 'route', 'player': 'O1', 't0': 0, 't1': 0, 'pts': [g.E(*a), g.E(*b)], 'color': g.GOLD, 'dashed': True, 'width': 0.34,
                     'noHead': True, 'from': 0, 'to': 5}
ov = g.markers(0, 5) + [line((0.0, 9.45), (-2.45, 5.95)), line((0.0, 9.45), (2.45, 5.95)),
                       g.ring('O4', 0, 5, g.GOLD, 1.05), g.ring('O5', 0, 5, g.GOLD, 1.05), g.ring('O1', 0, 5, g.GOLD, 1.0),
                       g.space(-6.7, 1.35, 0, 5, 0.8), g.space(6.7, 1.35, 0, 5, 0.8)]
scr = [g.pin('O5', 'SCREEN', 0, 5, 'gold', 34), g.pin('O4', 'ELBOW', 0, 5, 'white', 30)]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'pnr', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'pnr': g.PL['pnr']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · OFFENSE', 'badge': '050', 'title': ['THE HORNS', 'OFFENSE'],
                   'sub': 'One start · many actions'}]
os.makedirs('/tmp/e2al50', exist_ok=True)
json.dump(props, open('/tmp/e2al50/thumb-props.json', 'w'))
print('/tmp/e2al50/thumb-props.json')
