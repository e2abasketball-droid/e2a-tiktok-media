#!/usr/bin/env python3
"""E2AL-038 16:9 thumbnail props (one frame: the live-ball turnover of possession 1, the first defender back sprinting to
the paint, the next one stopping the ball; Learn 'thumb' layer).
  python3 learn/episodes/E2AL-038/_thumb.py /tmp/e2al38/thumb.json && npx tsx learn/tools/stills.mts /tmp/e2al38/thumb.json OUT 0.5"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
from fullcourt import fc_cam  # noqa: E402
GOLD, WHITE = '#C9A24D', '#FFFFFF'
props = json.load(open(os.path.join(D, 'e2al038.props.json')))
ep = props['episode']
play = 'p1'
m = ep['plays'][play]['marks']
tj = m['change'] + 1.7
cam = {**fc_cam((-6.0, 6.0, 4.0, 38.0), pitch=46, safe=(0.03, 0.03, 0.05, 0.05)), 'at': 0, 'ease': 'inOut'}
cam = {'at': 0, 'rig': {k: v for k, v in cam.items() if k not in ('at', 'ease')}, 'ease': 'inOut'}
mk = [{'type': 'marker', 'player': p, 'from': 0, 'to': 2} for p in ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']]
ov = mk + [{'type': 'ring', 'player': 'X4', 'color': GOLD, 'size': 1.1, 'pulse': False, 'from': 0, 'to': 2},
           {'type': 'ring', 'player': 'X1', 'color': GOLD, 'size': 1.1, 'pulse': False, 'from': 0, 'to': 2},
           {'type': 'route', 'player': 'X4', 't0': m['change'], 't1': m['change'] + 3.4, 'color': GOLD, 'dashed': False, 'from': 0, 'to': 2},
           {'type': 'route', 'player': 'X2', 't0': m['change'], 't1': m['change'] + 3.4, 'color': GOLD, 'dashed': False, 'from': 0, 'to': 2},
           {'type': 'route', 'player': 'X3', 't0': m['change'], 't1': m['change'] + 3.4, 'color': GOLD, 'dashed': False, 'from': 0, 'to': 2}]
ep.update({'shots': [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'e2al38-' + play if ('e2al38-' + play) in ep['plays'] else play,
                      'remap': [[0, tj], [2.0, tj + 0.0001]], 'camera': [cam, {**cam, 'at': 2.0}], 'ov3': ov, 'screen': [], 'sfx': []}],
           'words': [{'text': 'x', 'start': 0.1, 'end': 1.9}], 'tail': 0.1})
ep.pop('music', None)
json.dump({'episode': ep, 'learn': [{'type': 'thumb', 'from': 0, 'to': 2.0, 'kicker': 'DEFENSE', 'badge': 'E2A LEARN 038',
                                     'title': ['TRANSITION', 'DEFENSE'], 'sub': 'Basket first. Then the ball.'}]}, open(sys.argv[1], 'w'))
