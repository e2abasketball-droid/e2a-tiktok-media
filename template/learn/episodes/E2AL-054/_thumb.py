#!/usr/bin/env python3
"""E2AL-054 16:9 thumbnail props (one frame: D1 contains the ball handler on the middle shoulder with the cushion bar and
the containment wedge, assignment tethers on the other defenders; Learn 'thumb' layer).
  python3 learn/episodes/E2AL-054/_thumb.py /tmp/e2al54/thumb.json && npx tsx learn/tools/stills.mts /tmp/e2al54/thumb.json OUT 0.5"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
from fullcourt import fc_cam  # noqa: E402
GOLD, WHITE = '#C9A24D', '#FFFFFF'
props = json.load(open(os.environ.get('PROPS', os.path.join(D, 'e2al054.props.json'))))
ep = props['episode']
play = 'c3-contain'
tj = ep['plays'][play]['marks'][os.environ.get('TMARK', 'zig2')] + float(os.environ.get('TOFF', '0.35'))
cam = {**fc_cam(tuple(float(v) for v in os.environ.get('TBOX', '-2.0,7.6,13.5,25.5').split(',')), pitch=46, safe=(0.03, 0.03, 0.05, 0.05)), 'at': 0, 'ease': 'inOut'}
cam = {'at': 0, 'rig': {k: v for k, v in cam.items() if k not in ('at', 'ease')}, 'ease': 'inOut'}
mk = [{'type': 'marker', 'player': p, 'from': 0, 'to': 2} for p in ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']]
import contain as CK  # noqa: E402
ov = mk + [{'type': 'ring', 'player': 'X1', 'color': GOLD, 'size': 1.1, 'pulse': False, 'from': 0, 'to': 2},
           CK.cushion('X1', 'O1', 0, 2), CK.contain_wedge(ep['plays'][play], 'X1', tj, 0, 2)]
ov += [{**o, 'from': 0, 'to': 2} for o in CK.assignment_tethers(ep['plays'][play], 0, 2, ['X2', 'X3', 'X4'])]
for o in ov:
    o.pop('pfrom', None)
    o.pop('pto', None)
ep.update({'shots': [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'e2al54-' + play if ('e2al54-' + play) in ep['plays'] else play,
                      'remap': [[0, tj], [2.0, tj + 0.0001]], 'camera': [cam, {**cam, 'at': 2.0}], 'ov3': ov, 'screen': [], 'sfx': []}],
           'words': [{'text': 'x', 'start': 0.1, 'end': 1.9}], 'tail': 0.1})
ep.pop('music', None)
json.dump({'episode': ep, 'learn': [{'type': 'thumb', 'from': 0, 'to': 2.0, 'kicker': 'PRESS DEFENSE', 'badge': 'E2A LEARN 054',
                                     'title': ['FULL-COURT', 'MAN PRESS'], 'sub': 'Controlled pressure. Not a gamble.'}]}, open(sys.argv[1], 'w'))
