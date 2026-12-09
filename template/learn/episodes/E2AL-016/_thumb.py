#!/usr/bin/env python3
"""E2AL-016 thumbnail props (from template/): one frozen frame of the X-out (kick-out in the air, both closeouts crossing),
action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al16/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-016/_gen-e2al016.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', '/tmp/e2al16/props.json')))
ep = props['episode']
c = g.cam((-7.3, 4.2, -0.1, 8.6), pitch=40, yaw=-12, safe=(0.47, 0.03, 0.08, 0.06))
p = 3.75
ov = g.markers(0, 5) + [g.route('X3', 2.85, 4.4, 0, 5, g.GOLD, True), g.route('X4', 3.15, 4.6, 0, 5, g.GOLD, True), g.route('O2', 0.8, 2.6, 0, 5),
                       g.dash('O2', 'O4', 2.83, 4.26, 0, 5), g.ring('X3', 0, 5, g.GOLD, 1.0), g.ring('X4', 0, 5, g.GOLD, 1.0), g.ring('O3', 0, 5, g.WHITE, 0.9),
                       g.ring('O4', 0, 5, g.WHITE, 0.9)]
scr = [g.pin('X4', 'X-OUT!', 0, 5, 'gold', 34)]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'xout', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'xout': g.PL['xout']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · DEFENSE', 'badge': '016', 'title': ['CLOSEOUTS', '& DEFENSIVE FOOTWORK'],
                   'sub': 'Stance · slides · controlled closeouts · recover'}]
json.dump(props, open('/tmp/e2al16/thumb-props.json', 'w'))
print('/tmp/e2al16/thumb-props.json')
