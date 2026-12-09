#!/usr/bin/env python3
"""E2AL-003 thumbnail props (from template/): one frozen frame of read 1 at the back-screen contact, action on the right,
the Learn thumb card on the left. Then: STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al3/thumb-props.json OUT 1.5"""
import importlib.util, json, sys
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-003/_gen-e2al003.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open('learn/episodes/E2AL-003/e2al003.props.json'))
ep = props['episode']
c = g.cam((-3.4, 4.2, 1.2, 10.2), pitch=36, yaw=-14, safe=(0.5, 0.03, 0.10, 0.08))
m = g.M['r1']; p = 2.0
ov = g.markers(0, 5) + [g.scr('r1', 'O5', 'X1', 1.22, 0, 5), g.scr('r1', 'O2', 'X5', 1.82, 0, 5), g.route('O5', 1.4, 3.3, 0, 5), g.route('O2', 2.0, 3.62, 0, 5),
                       g.route('O1', 1.0, 2.6, 0, 5), g.ring('O1', 0, 5, g.GOLD, 1.0), g.ring('O2', 0, 5, g.GOLD, 1.0), g.ring('O5', 0, 5, g.GOLD, 1.0)]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'e2al3-r1', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': [], 'sfx': []}]
ep['plays'] = {'e2al3-r1': g.PL['r1']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · OFFENSE', 'badge': '003', 'title': ['THE SPAIN', 'PICK & ROLL'], 'sub': 'Roles · spacing · timing · three reads'}]
json.dump(props, open('/tmp/e2al3/thumb-props.json', 'w'))
