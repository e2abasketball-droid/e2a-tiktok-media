#!/usr/bin/env python3
"""E2AL-017 thumbnail props (from template/): the full possession frozen at the kick-out (X5 helped, the pass goes out,
five-out spacing), action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al17/thumb/thumb-props.json OUT 1.5"""
import importlib.util, json
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-017/_gen-e2al017.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open('learn/episodes/E2AL-017/e2al017.props.json'))
ep = props['episode']
c = g.cam((-7.3, 7.3, -0.1, 9.4), pitch=44, yaw=-8, safe=(0.47, 0.02, 0.06, 0.04))
m = g.M['game']; p = round(m['p_kick'] + 0.25, 3)
GOLD, RED = g.GOLD, g.RED
ov = g.markers(0, 5) + [g.ring('X5', 0, 5, RED, 1.0), g.ring('O5', 0, 5, GOLD, 1.0)]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'e2al17-game', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': [], 'sfx': []}]
ep['plays'] = {'e2al17-game': g.PL['game']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · OFFENSE', 'badge': '017', 'title': ['READ AND', 'REACT OFFENSE'], 'sub': 'No set plays · read the defense · react'}]
json.dump(props, open('/tmp/e2al17/thumb/thumb-props.json', 'w'))
print('thumb props ok, play time', p)
