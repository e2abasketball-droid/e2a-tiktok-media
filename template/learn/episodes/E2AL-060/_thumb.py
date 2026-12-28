#!/usr/bin/env python3
"""E2AL-060 thumbnail props (from template/): one frozen frame of the scram switch (X4 arriving to front the post, X1
sprinting out) with the exchange arrows, the call bubble and the before/after links; the Learn thumb card left.
  python3 learn/episodes/E2AL-060/_thumb.py && STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al60/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-060/_gen-e2al060.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
fx = g.fx
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-060/e2al060.props.json')))
ep = props['episode']
c = g.cam((-1.2, 7.0, 0.4, 10.2), pitch=float(os.environ.get('PITCH', '46')), yaw=float(os.environ.get('YAW', '-8')), safe=(0.46, 0.03, 0.08, 0.06))
ev = g.EX['scram'][0]
p = float(os.environ.get('PT', str(round(ev['t_arrive'] - 0.25, 2))))
pl = g.PL['scram']
static = lambda o: {k: v for k, v in o.items() if k not in ('pfrom', 'pto')} | {'from': 0, 'to': 5}
arrows = [{**static(a), 't0': a['t0'] - 0.0, 't1': a['t1'], 'consume': False} for a in fx.exchange_arrows(pl, ev)]
ov = g.markers(0, 5) + arrows + [g.cov('X1', 'O5', 0, 5, g.RED), g.ring('X4', 0, 5, g.GOLD, 1.05, True), g.ring('X1', 0, 5, g.WHITE, 1.0)]
scr = [g.pin('X4', 'SCRAM!', 0, 5, 'gold', 40), {**g.pin('X1', 'GO', 0, 5, 'white', 32), 'z': 0.0, 'dy': 78}]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'scram', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'scram': pl}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · DEFENSE', 'badge': '060', 'title': ['THE SCRAM', 'SWITCH'],
                   'sub': 'Kill the mismatch before the entry'}]
os.makedirs('/tmp/e2al60', exist_ok=True)
json.dump(props, open('/tmp/e2al60/thumb-props.json', 'w'))
print('/tmp/e2al60/thumb-props.json')
