#!/usr/bin/env python3
"""E2AL-028 QC review props (from template/): every play one after the other at real speed, post-area camera, markers.
  python3 learn/episodes/E2AL-028/_review.py /tmp/e2al28/review.json  -> prints each play's start time"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit  # noqa: E402
IDX = json.load(open(os.path.join(D, 'plays-index.json')))
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'{k}.json'))) for k in IDX}
box = lambda x0, x1, y0, y1, h=2.0: [(-x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.0, h)]
CAM = {'type': 'orbit', **fit_orbit(box(-1.0, 6.6, 0.2, 7.0), -12, 40, 38, 16 / 9, safe=(0.03, 0.03, 0.1, 0.08), dmax=40)}
FULL = {'type': 'orbit', **fit_orbit(box(-7.3, 7.3, -0.1, 9.6), 0, 36, 38, 16 / 9, safe=(0.03, 0.03, 0.1, 0.08), dmax=40)}
shots, t, starts = [], 0.0, {}
for k, p in PL.items():
    d = p['duration']
    starts[k] = round(t, 2)
    c = FULL if k.split('-', 1)[1] in ('dbl-base', 'dbl-perim', 'm-rot', 'dig', 'm-open3', 'threeq', 'm-contact') else CAM
    shots.append({'id': k, 'name': k, 'at': round(t, 3), 'play': k, 'remap': [[0, 0], [d, d]],
                  'camera': [{'at': 0, 'rig': c, 'ease': 'inOut'}, {'at': d, 'rig': c, 'ease': 'inOut'}],
                  'ov3': [{'type': 'marker', 'player': q, 'from': 0, 'to': d} for q in ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']],
                  'screen': [], 'sfx': []})
    t += d
ep = {'id': 'e2al28-review', 'title': 'review', 'fps': 30, 'voice': 'e2al028/voice.wav', 'tail': 0.5, 'autoSfx': False, 'pinV2': True, 'env': 'cinema',
      'athleteRenderer': 'v33', 'words': [{'text': 'x', 'start': 0.1, 'end': round(t - 0.6, 2)}], 'noSubtitles': True, 'shots': shots, 'plays': PL}
json.dump({'episode': ep, 'learn': []}, open(sys.argv[1], 'w'))
print(json.dumps(starts))
