#!/usr/bin/env python3
"""E2AL-027 thumbnail props (from template/): one frozen frame of the CURL (O2 curls tight around the double screen,
X2 stuck behind two bodies), action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al27/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-027/_gen-e2al027.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-027/e2al027.props.json')))
ep = props['episode']
c = g.cam((-0.6, 5.4, 0.2, 6.2), pitch=36, yaw=14, safe=(0.47, 0.03, 0.08, 0.06))
M = g.M['curl']
p = float(os.environ.get('PT', str(M['curl'] + 0.25)))
ov = g.markers(0, 5) + g.screens('curl', 0, 5, single=False) + [g.route('O2', M['double_hit'] - 0.3, M['p_curl_c'], 0, 5, g.GOLD), g.ring('O2', 0, 5, g.GOLD, 1.0),
                                                                g.ring('X2', 0, 5, g.RED, 1.0)]
scr = [g.pin('X2', 'STUCK', 0, 5, 'red', 34), g.pin('O2', 'CURL', 0, 5, 'gold', 34)]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'curl', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {'curl': g.PL['curl']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · OFFENSE', 'badge': '027', 'title': ['THE FLOPPY', 'ACTION'],
                   'sub': 'Read your defender · straight, curl, fade or backdoor'}]
os.makedirs('/tmp/e2al27', exist_ok=True)
json.dump(props, open('/tmp/e2al27/thumb-props.json', 'w'))
print('/tmp/e2al27/thumb-props.json')
