#!/usr/bin/env python3
"""E2AL-022 thumbnail props (from template/): one frozen frame of the chase (X2 on the shooter's hip, over the top of
the pindown), action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al22/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-022/_gen-e2al022.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-022/e2al022.props.json')))
ep = props['episode']
c = g.cam((0.6, 6.6, 1.0, 8.2), pitch=36, yaw=14, safe=(0.47, 0.03, 0.08, 0.06))
mk = g.M['chase']
p = float(os.environ.get('PT', str(mk['pindown_hit'] + 0.05)))
ov = g.markers(0, 5) + [g.route('X2', mk['cut'], mk['catch'], 0, 5, g.GOLD), g.ring('X2', 0, 5, g.GOLD, 1.0),
                       {'type': 'screen', 'player': 'O4', 'n': 1, 'flat': True, 'from': 0, 'to': 5}]
scr = [g.pin('X2', 'OVER THE TOP', 0, 5, 'gold', 34)]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'chase', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'chase': g.PL['chase']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · DEFENSE', 'badge': '022', 'title': ['DEFENDING', 'OFF-BALL SCREENS'],
                   'sub': 'Talk early · see both · choose the right route'}]
json.dump(props, open('/tmp/e2al22/thumb-props.json', 'w'))
print('/tmp/e2al22/thumb-props.json')
