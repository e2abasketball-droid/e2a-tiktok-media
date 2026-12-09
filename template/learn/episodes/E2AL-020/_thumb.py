#!/usr/bin/env python3
"""E2AL-020 thumbnail props (from template/): one frozen frame of EX 2 (X3 flies out, O3 has caught and drives past
his shoulder), action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al20/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-020/_gen-e2al020.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-020/e2al020.props.json')))
ep = props['episode']
c = g.cam((-7.2, -0.6, 2.4, 9.2), pitch=38, yaw=-14, safe=(0.47, 0.03, 0.08, 0.06))
p = float(os.environ.get('PT', '3.55'))
ov = g.markers(0, 5) + [g.co('ex2', 0, 5, label=True), g.route('O3', 3.24, 4.6, 0, 5, g.GOLD), g.ring('O3', 0, 5, g.GOLD, 1.0),
                       g.ring('X3', 0, 5, g.RED, 1.0)]
scr = [g.pin('X3', 'FLIES OUT', 0, 5, 'red', 34), g.pin('O3', 'GO PAST HIM', 0, 5, 'gold', 34)]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'ex2', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'ex2': g.PL['ex2']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · OFFENSE', 'badge': '020', 'title': ['ATTACKING', 'CLOSEOUTS'],
                   'sub': 'Read the defender · decide before the catch'}]
json.dump(props, open('/tmp/e2al20/thumb-props.json', 'w'))
print('/tmp/e2al20/thumb-props.json')
