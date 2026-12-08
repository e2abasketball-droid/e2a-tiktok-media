#!/usr/bin/env python3
"""E2AL-005 16:9 thumbnail props (one frame: the first trap in the corner, Learn 'thumb' layer).
  python3 learn/episodes/E2AL-005/_thumb.py /tmp/e2al5/thumb.json && npx tsx learn/tools/stills.mts /tmp/e2al5/thumb.json OUT 0.5"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'learn', 'lib'))
from fcedit import Edit, CAMS, key, markers, ring, trap_area, cov, GOLD, cam_of  # noqa: E402
props = json.load(open(os.path.join(D, 'e2al005.props.json')))
ep = props['episode']
ed = Edit(ep['plays'])
cam = cam_of((1.2, 7.6, 18.6, 29.2), 'L')
ed.clip('thumb', 0, 2.0, 'trap1', [(0, 2.75), (2.0, 2.7501)], [key(0, cam), key(2.0, cam)],
        markers(0, 2) + [ring('X1', 0, 2, GOLD, 1.1), ring('X2', 0, 2, GOLD, 1.1), cov('X1', 'X2', 0, 2, GOLD), trap_area('corner_r', 0, 2)])
ep.update({'shots': ed.shots, 'music': None, 'words': [{'text': 'x', 'start': 0.1, 'end': 1.9}], 'tail': 0.1})
ep.pop('music')
json.dump({'episode': ep, 'learn': [{'type': 'thumb', 'from': 0, 'to': 2.0, 'kicker': 'PRESS DEFENSE', 'badge': 'E2A LEARN 005',
                                     'title': ['THE 1-2-1-1', 'DIAMOND PRESS'], 'sub': 'Trap it. Rotate. Recover.'}]}, open(sys.argv[1], 'w'))
