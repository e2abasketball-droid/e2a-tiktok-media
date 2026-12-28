#!/usr/bin/env python3
"""E2AL-023 thumbnail props (from template/): one frozen frame of the exchange (the cutter O1 at the lane line, X1 lets
him go "YOURS!", X4 picks him up "GOT HIM!"), action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al23/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-023/_gen-e2al023.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-023/e2al023.props.json')))
ep = props['episode']
c = g.cam((-7.2, 1.2, 0.6, 9.4), pitch=40, yaw=-14, safe=(0.47, 0.03, 0.08, 0.06))
p = float(os.environ.get('PT', str(g.M['id-mu']['handoff'] + 0.1)))
ov = g.markers(0, 5) + [g.route('O1', g.M['id-mu']['cut'], p + 0.6, 0, 5, g.GOLD), g.ring('X1', 0, 5, g.GOLD, 1.0), g.ring('X4', 0, 5, g.GOLD, 1.0)] + g.areas(0, 5, ('X1', 'X4'))
scr = [g.pin('X1', '"YOURS!"', 0, 5, 'gold', 34), g.pin('X4', '"GOT HIM!"', 0, 5, 'gold', 34)]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'id-mu', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'id-mu': g.PL['id-mu']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · OFFENSE', 'badge': '023', 'title': ['ATTACK THE', 'MATCHUP ZONE'],
                   'sub': 'Follows, then lets go · attack the exchange'}]
json.dump(props, open('/tmp/e2al23/thumb-props.json', 'w'))
print('/tmp/e2al23/thumb-props.json')
