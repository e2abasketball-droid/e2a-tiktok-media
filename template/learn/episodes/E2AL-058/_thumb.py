#!/usr/bin/env python3
"""E2AL-058 16:9 thumbnail props (one frame: the selective sideline trap BEFORE half court, X1 + X3 on O1, trap zone, the
middle lane owned by X2, the deep pair at home; Learn 'thumb' layer).
  python3 learn/episodes/E2AL-058/_thumb.py /tmp/e2al58/thumb.json && npx tsx learn/tools/stills.mts /tmp/e2al58/thumb.json OUT 0.5"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit  # noqa: E402
GOLD, WHITE = '#C9A24D', '#FFFFFF'
props = json.load(open(os.path.join(D, 'e2al058.props.json')))
ep = props['episode']
play = 'trap'
tj = ep['plays'][play]['marks']['trap'] + 0.9
TX, TY, YAW, PITCH = float(os.environ.get('TX', -1.5)), float(os.environ.get('TY', 7.0)), float(os.environ.get('YAW', -28)), float(os.environ.get('PITCH', 42))
box = [(-x, y, z) for x in (TX, 7.8) for y in (TY, 20.5) for z in (0.0, 2.0)]
rig = {'type': 'orbit', **fit_orbit(box, YAW, PITCH, 38, 16 / 9, safe=(0.5, 0.02, 0.05, 0.05), dmax=40)}
cam = {'at': 0, 'rig': rig, 'ease': 'inOut'}
mk = [{'type': 'marker', 'player': p, 'from': 0, 'to': 2} for p in ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']]
ov = mk + [{'type': 'trapZone', 'ball': 'O1', 'defenders': ['X1', 'X3'], 'on': 0, 'from': 0, 'to': 2},
           {'type': 'ring', 'player': 'X2', 'color': GOLD, 'size': 1.1, 'pulse': False, 'from': 0, 'to': 2},
           {'type': 'groupBand', 'ids': ['X4', 'X5'], 'color': GOLD, 'w': 1.25, 'opacity': 0.22, 'from': 0, 'to': 2},
           {'type': 'passLane', 'src': 'O1', 'dst': 'O3', 'color': GOLD, 'w': 1.4, 'from': 0, 'to': 2}]
ep.update({'shots': [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': play,
                      'remap': [[0, tj], [2.0, tj + 0.0001]], 'camera': [cam, {**cam, 'at': 2.0}], 'ov3': ov, 'screen': [], 'sfx': []}],
           'words': [{'text': 'x', 'start': 0.1, 'end': 1.9}], 'tail': 0.1})
ep.pop('music', None)
json.dump({'episode': ep, 'learn': [{'type': 'thumb', 'from': 0, 'to': 2.0, 'kicker': 'PRESS DEFENSE', 'badge': 'E2A LEARN 058',
                                     'title': ['THE 2-1-2', '3/4 COURT PRESS'], 'sub': 'Two in front. One in the middle. Two at home.'}]}, open(sys.argv[1], 'w'))
