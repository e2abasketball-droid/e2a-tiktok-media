#!/usr/bin/env python3
"""EP09 gesture preview: player-height shots of the reaction (real speed) at several yaws, for stills QC.
  python3 _preview-m09.py OUT.json [yaw ...]"""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m09_lib import PL, M, fixed, key, episode, r3
LOOK2 = {'lights': 'sport2', 'athletes': 'premium', 'ao': True, 'ss': 1.5, 'tone': 'aces', 'exposure': 0.92}
yaws = [float(y) for y in sys.argv[2:]] or [-75]
shots, cur = [], 0.0
for pk in ('B', 'L'):
    for y in yaws:
        t0 = M[pk]['CAPTAIN_ARRIVES'] - 0.3; t1 = t0 + 4.3
        cam = fixed(pk, ['X1', 'X3'], [t0, t1], yaw=y, pitch=78, fov=30, dmin=3.0)
        d = r3(t1 - t0)
        shots.append({'id': f'p{pk}{int(y)}', 'name': pk, 'at': r3(cur), 'play': pk, 'remap': [[0, r3(t0)], [d, r3(t1)]], 'camera': [key(0, cam), key(d, cam)], 'ov3': [], 'screen': [], 'sfx': []})
        cur += d
json.dump({'episode': episode(shots, r3(cur), 'm09-preview', 'EP09 preview', look=LOOK2)}, open(sys.argv[1], 'w'))
print([(s['id'], s['at']) for s in shots], cur)
