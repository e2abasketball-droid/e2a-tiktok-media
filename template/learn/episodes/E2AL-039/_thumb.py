#!/usr/bin/env python3
"""E2AL-039 thumbnail props (from template/): one frozen frame of the 'area' play at the screen contact (O5 holds X2,
X4 has to come up to the wing), action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al39/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-039/_gen-e2al039.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-039/e2al039.props.json')))
ep = props['episode']
c = g.cam((0.6, 7.3, 0.6, 9.4), pitch=40, yaw=14, safe=(0.47, 0.03, 0.08, 0.06))
p = float(os.environ.get('PT', '3.2'))
ov = g.markers(0, 5) + [g.scr('area', 0, 5), g.ring('O5', 0, 5, g.GOLD, 1.0), g.ring('X2', 0, 5, g.RED, 1.0), g.space(6.8, 1.2, 0, 5, 0.85, g.GOLD)]
scr = [g.pin('X2', 'HELD', 0, 5, 'red', 34), g.pin('O5', 'SCREEN THE PATH', 0, 5, 'gold', 34)]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'area', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'area': g.PL['area']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · OFFENSE', 'badge': '029', 'title': ['SCREENING', 'THE ZONE'],
                   'sub': 'Screen the path, not the man'}]
json.dump(props, open('/tmp/e2al39/thumb-props.json', 'w'))
print('/tmp/e2al39/thumb-props.json')
