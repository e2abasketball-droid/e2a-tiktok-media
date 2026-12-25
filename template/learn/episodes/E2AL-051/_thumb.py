#!/usr/bin/env python3
"""E2AL-051 16:9 thumbnail props (one frame: the guard O1 catches in the gap between the top X1 and the wing X3 after the
reversal; Learn 'thumb' layer).
  python3 learn/episodes/E2AL-051/_thumb.py /tmp/e2al51/thumb.json && npx tsx learn/tools/stills.mts /tmp/e2al51/thumb.json OUT 0.5"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit  # noqa: E402
GOLD, WHITE = '#C9A24D', '#FFFFFF'
props = json.load(open(os.path.join(D, 'e2al051.props.json')))
ep = props['episode']
play = 'gap-shot'
tj = ep['plays'][play]['marks']['p_gap_c'] + 0.15
TX, TY, YAW, PITCH = float(os.environ.get('TX', -3.0)), float(os.environ.get('TY', 0.0)), float(os.environ.get('YAW', -25)), float(os.environ.get('PITCH', 42))
box = [(x, y, z) for x in (TX, 7.6) for y in (TY, 9.0) for z in (0.0, 2.0)]
rig = {'type': 'orbit', **fit_orbit(box, YAW, PITCH, 38, 16 / 9, safe=(0.5, 0.02, 0.05, 0.05), dmax=40)}
cam = {'at': 0, 'rig': rig, 'ease': 'inOut'}
mk = [{'type': 'marker', 'player': p, 'from': 0, 'to': 2} for p in ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']]
ov = mk + [{'type': 'ring', 'player': 'O1', 'color': GOLD, 'size': 1.2, 'pulse': False, 'from': 0, 'to': 2},
           {'type': 'ring', 'player': 'X1', 'color': WHITE, 'size': 0.95, 'pulse': False, 'from': 0, 'to': 2},
           {'type': 'ring', 'player': 'X3', 'color': WHITE, 'size': 0.95, 'pulse': False, 'from': 0, 'to': 2}]
ep.update({'shots': [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': play,
                      'remap': [[0, tj], [2.0, tj + 0.0001]], 'camera': [cam, {**cam, 'at': 2.0}], 'ov3': ov, 'screen': [], 'sfx': []}],
           'words': [{'text': 'x', 'start': 0.1, 'end': 1.9}], 'tail': 0.1})
ep.pop('music', None)
json.dump({'episode': ep, 'learn': [{'type': 'thumb', 'from': 0, 'to': 2.0, 'kicker': 'OFFENSE · AGAINST ZONE', 'badge': 'E2A LEARN 051',
                                     'title': ['HOW TO ATTACK', 'THE 1-2-2 ZONE'], 'sub': 'Two guards. Fill the corner. Catch in the gaps.'}]}, open(sys.argv[1], 'w'))
