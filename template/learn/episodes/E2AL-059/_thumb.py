#!/usr/bin/env python3
"""E2AL-059 16:9 thumbnail props (one frame: the planned recovery of possession 1, the diamond press defenders arriving in
their 2-3 zone spots, routes from the press to the zone; Learn 'thumb' layer).
  python3 learn/episodes/E2AL-059/_thumb.py /tmp/e2al59/thumb.json && npx tsx learn/tools/stills.mts /tmp/e2al59/thumb.json OUT 0.5"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
from fullcourt import fc_cam  # noqa: E402
GOLD, WHITE = '#C9A24D', '#FFFFFF'
props = json.load(open(os.path.join(D, 'e2al059.props.json')))
ep = props['episode']
play = 'zone'
m = ep['plays'][play]['marks']
tj = m['set'] - 0.2
cam = fc_cam((-6.4, 6.4, -0.3, 30.0), pitch=46, safe=(0.03, 0.03, 0.05, 0.05))
cam = {'at': 0, 'rig': {k: v for k, v in cam.items() if k not in ('at', 'ease')}, 'ease': 'inOut'}
mk = [{'type': 'marker', 'player': p, 'from': 0, 'to': 2} for p in ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']]
ov = mk + [{'type': 'ring', 'player': x, 'color': GOLD, 'size': 1.05, 'pulse': False, 'from': 0, 'to': 2} for x in ['X1', 'X2', 'X3', 'X4', 'X5']] + \
     [{'type': 'route', 'player': x, 't0': m['back'], 't1': tj, 'color': GOLD, 'dashed': False, 'from': 0, 'to': 2} for x in ['X1', 'X2', 'X4']]
ep.update({'shots': [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': play,
                      'remap': [[0, tj], [2.0, tj + 0.0001]], 'camera': [cam, {**cam, 'at': 2.0}], 'ov3': ov, 'screen': [], 'sfx': []}],
           'words': [{'text': 'x', 'start': 0.1, 'end': 1.9}], 'tail': 0.1})
ep.pop('music', None)
json.dump({'episode': ep, 'learn': [{'type': 'thumb', 'from': 0, 'to': 2.0, 'kicker': 'PRESS DEFENSE', 'badge': 'E2A LEARN 059',
                                     'title': ['THE PRESS', 'INTO HALF COURT'], 'sub': 'Two systems. One defense.'}]}, open(sys.argv[1], 'w'))
