#!/usr/bin/env python3
"""E2AL-053 thumbnail props (from template/): one frozen frame of the pin-down switch by area (X3, the screener's
defender, takes the cutter; X4 takes the screener), action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al53/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-053/_gen-e2al053.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-053/e2al053.props.json')))
ep = props['episode']
c = g.cam((-6.2, 3.0, 0.4, 8.6), pitch=40, yaw=-12, safe=(0.47, 0.03, 0.08, 0.06))
p = float(os.environ.get('PT', str(g.M['pin-good']['arrive'] - 0.6)))
ov = g.markers(0, 5) + [g.areas(0, 5, select=['X3', 'X4'], labels=False), g.cov('X3', 'O4', 0, 5, g.GOLD), g.cov('X4', 'O3', 0, 5, g.GOLD), g.ring('X3', 0, 5, g.GOLD, 1.0), g.ring('X4', 0, 5, g.GOLD, 1.0)]
scr = [g.pin('X3', 'SWITCH!', 0, 5, 'gold', 40)]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'pin-good', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'pin-good': g.PL['pin-good']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · DEFENSE', 'badge': '053', 'title': ['2-3', 'MATCHUP'],
                   'sub': 'Assignments · Exchanges · Screens'}]
os.makedirs('/tmp/e2al53', exist_ok=True)
json.dump(props, open('/tmp/e2al53/thumb-props.json', 'w'))
print('/tmp/e2al53/thumb-props.json')
