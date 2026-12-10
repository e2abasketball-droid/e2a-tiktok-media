#!/usr/bin/env python3
"""E2AL-052 thumbnail props (from template/): one frozen frame of the box-out (X5 sealing O5, X2 and X4
holding their men) with the shot/rebound flight, action on the right, the Learn thumb card left.
  python3 learn/episodes/E2AL-052/_thumb.py && STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al52/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-052/_gen-e2al052.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-052/e2al052.props.json')))
ep = props['episode']
R = tuple(float(v) for v in os.environ.get('REG', '-5.2,5.2,-0.2,7.4').split(','))
c = g.cam(R, pitch=float(os.environ.get('PITCH', '40')), yaw=float(os.environ.get('YAW', '-10')), safe=(0.45, 0.03, 0.08, 0.06))
p = float(os.environ.get('PT', str(g.M['box']['hold'] + 0.25)))
cov = lambda a, b: {**g.cov(a, b, 0, 5, g.GOLD)}
ov = g.markers(0, 5) + [cov('X5', 'O5'), cov('X2', 'O2'), cov('X4', 'O4'), g.ring('X5', 0, 5, g.GOLD, 1.05), g.ring('X2', 0, 5, g.GOLD, 1.05)]
s = next(e for e in g.PL['box']['ball'] if e['type'] == 'shot'); r = next(e for e in g.PL['box']['ball'] if e['type'] == 'reb')
ov += [{'type': 'rebArc', 't0': s['t0'], 't1': r['t1'], 'ahead': 2.0, 'rim': True, 'color': g.GOLD, 'size': 0.05, 'from': 0, 'to': 5}]
scr = [g.pin('X5', 'BOX OUT', 0, 5, 'gold', 34)]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'box', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'box': g.PL['box']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · DEFENSE', 'badge': '052', 'title': ['DEFENSIVE', 'REBOUNDING'],
                   'sub': 'Find · Hit · Hold · Secure'}]
os.makedirs('/tmp/e2al52', exist_ok=True)
json.dump(props, open('/tmp/e2al52/thumb-props.json', 'w'))
print('/tmp/e2al52/thumb-props.json')
