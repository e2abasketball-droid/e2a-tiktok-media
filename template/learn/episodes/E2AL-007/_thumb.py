#!/usr/bin/env python3
"""E2AL-007 thumbnail props (from template/): possession 1 frozen at the kick-out (drive in the gap, helper committed,
spaced floor), action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al7/thumb-props.json OUT 1.5"""
import importlib.util, json
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-007/_gen-e2al007.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open('learn/episodes/E2AL-007/e2al007.props.json'))
ep = props['episode']
c = g.cam((-7.3, 7.3, -0.1, 9.4), pitch=44, yaw=-8, safe=(0.47, 0.02, 0.06, 0.04))
m = g.M['g1']; p = round(m['p_kick'] - 0.32, 3)
GOLD = g.GOLD

ov = g.markers(0, 5) + [g.ring('O1', 0, 5, GOLD, 1.0), g.ring('O2', 0, 5, GOLD, 1.0), {'type': 'passLane', 'src': 'O1', 'dst': 'O2', 'color': GOLD, 'w': 1.4, 'from': 0, 'to': 5}]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'e2al7-g1', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': [], 'sfx': []}]
ep['plays'] = {'e2al7-g1': g.PL['g1']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · OFFENSE', 'badge': '007', 'title': ['EUROPEAN', 'SPACING'], 'sub': 'Alignments · penetration · drive & kick'}]
json.dump(props, open('/tmp/e2al7/thumb-props.json', 'w'))
print('thumb props ok, play time', p)
