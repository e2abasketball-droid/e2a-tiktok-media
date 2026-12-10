#!/usr/bin/env python3
"""E2AL-046 16:9 thumbnail props (one frame: the jump is coming, the early pass O1 -> O2 goes before the trap closes;
Learn 'thumb' layer).
  python3 learn/episodes/E2AL-046/_thumb.py /tmp/e2al46/thumb.json && npx tsx learn/tools/stills.mts /tmp/e2al46/thumb.json OUT 0.5"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
from fullcourt import fc_cam  # noqa: E402
GOLD, WHITE, RED = '#C9A24D', '#FFFFFF', '#E5483A'
props = json.load(open(os.path.join(D, 'e2al046.props.json')))
ep = props['episode']
play = 'early'
tj = ep['plays'][play]['marks']['beat'] + 0.25
rig = fc_cam((0.5, 7.6, 13.0, 25.5), pitch=48, safe=(0.03, 0.03, 0.05, 0.05))
cam = {'at': 0, 'rig': rig, 'ease': 'inOut'}
mk = [{'type': 'marker', 'player': p, 'from': 0, 'to': 2} for p in ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']]
ov = mk + [{'type': 'ring', 'player': 'X2', 'color': RED, 'size': 1.1, 'pulse': False, 'from': 0, 'to': 2},
           {'type': 'ring', 'player': 'O2', 'color': GOLD, 'size': 1.15, 'pulse': False, 'from': 0, 'to': 2},
           {'type': 'passLane', 'src': 'O1', 'dst': 'O2', 'color': GOLD, 'w': 1.4, 'from': 0, 'to': 2}]
ep.update({'shots': [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': play,
                      'remap': [[0, tj], [2.0, tj + 0.0001]], 'camera': [cam, {**cam, 'at': 2.0}], 'ov3': ov, 'screen': [], 'sfx': []}],
           'words': [{'text': 'x', 'start': 0.1, 'end': 1.9}], 'tail': 0.1})
ep.pop('music', None)
json.dump({'episode': ep, 'learn': [{'type': 'thumb', 'from': 0, 'to': 2.0, 'kicker': 'BREAKING THE PRESS', 'badge': 'E2A LEARN 046',
                                     'title': ['BREAK THE', 'RUN AND JUMP'], 'sub': 'Pass before the trap closes.'}]}, open(sys.argv[1], 'w'))
