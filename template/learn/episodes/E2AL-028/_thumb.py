#!/usr/bin/env python3
"""E2AL-028 thumbnail props (from template/): one frozen frame of EX 5 (baseline double team on the post: X4 from the blind
side + X5, weak side sunk to the rim), action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al28/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-028/_gen-e2al028.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-028/e2al028.props.json')))
ep = props['episode']
c = g.cam((0.4, 5.8, 0.2, 5.6), pitch=40, yaw=-10, safe=(0.56, 0.03, 0.10, 0.06))
p = float(os.environ.get('PT', str(g.M['dbl-base']['trap'] + 0.25)))
ov = g.markers(0, 5) + [g.ring('O5', 0, 5, g.WHITE, 1.0), g.ring('X4', 0, 5, g.GOLD, 1.0), g.ring('X5', 0, 5, g.GOLD, 1.0),
                       g.space(*g.RIM, 0, 5, 0.95)]
scr = [g.pin('X4', 'TRAP!', 0, 5, 'gold', 34)]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'dbl-base', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'dbl-base': g.PL['dbl-base']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · DEFENSE', 'badge': '028', 'title': ['POST DEFENSE', '& DOUBLE TEAMS'],
                   'sub': 'Protect the rim · recover to the shooters'}]
json.dump(props, open('/tmp/e2al28/thumb-props.json', 'w'))
print('/tmp/e2al28/thumb-props.json')
