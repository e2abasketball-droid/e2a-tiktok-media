#!/usr/bin/env python3
"""E2AL-042 thumbnail props (from template/): one frozen frame of the high-post attack (hp-base: the high post has the
ball, a low defender stepped up, the baseline cutter is open behind him; chasers locked on the targets, white triangle),
action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al42/thumb-props.json OUT 1.5"""
import importlib.util, json, os
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-042/_gen-e2al042.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(os.environ.get('PROPS', 'learn/episodes/E2AL-042/e2al042.props.json')))
ep = props['episode']
R = tuple(float(v) for v in os.environ.get('REG', '-7.0,3.0,0.0,8.0').split(','))
c = g.cam(R, pitch=float(os.environ.get('PITCH', '40')), yaw=float(os.environ.get('YAW', '-24')), safe=(0.47, 0.03, 0.08, 0.06))
p = float(os.environ.get('PT', '3.0'))
PLAY = os.environ.get('PLAY', 'hp-base')
ov = g.markers(0, 5) + [g.tri(0, 5, 0.75)] + g.chase_ov(0, 5) + [g.ring('O5', 0, 5, g.GOLD, 1.0), g.ring('O4', 0, 5, g.GOLD, 1.0), g.space(-3.0, 1.2, 0, 5, 1.0)]
scr = []
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': PLAY, 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': scr, 'sfx': []}]
ep['plays'] = {PLAY: g.PL[PLAY]}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · OFFENSE', 'badge': '042', 'title': ['BEAT THE', 'TRIANGLE', 'AND TWO'],
                   'sub': 'Two chasers. Three in a zone. Attack with five.'}]
os.makedirs('/tmp/e2al42', exist_ok=True)
json.dump(props, open('/tmp/e2al42/thumb-props.json', 'w'))
print('/tmp/e2al42/thumb-props.json')
