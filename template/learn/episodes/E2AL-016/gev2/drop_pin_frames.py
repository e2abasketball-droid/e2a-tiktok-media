#!/usr/bin/env python3
"""After a change of the pin layer (bundle changed): delete the rendered frames where a learnPins item is on screen, so that
`run.sh --keep` redraws only those. Usage: drop_pin_frames.py <edit.json> <frames dir> [--dry]"""
import json, os, sys
e = json.load(open(sys.argv[1])); d = sys.argv[2]; fps = e.get('fps', 30)
# shot slots: start frame of shot i = round(at*fps) is what the bridge wrote as layer t0/t1 in piece seconds
drop = set()
for l in e['layers']:
    if l.get('type') != 'learnPins':
        continue
    for it in l['args']['items']:
        drop.update(range(int(it['t0'] * fps) - 2, int(it['t1'] * fps) + 3))
n = 0
for f in sorted(drop):
    p = os.path.join(d, 'f%05d.jpg' % f)
    if os.path.exists(p):
        n += 1
        if '--dry' not in sys.argv:
            os.remove(p)
print('pin frames', len(drop), 'deleted' if '--dry' not in sys.argv else 'would delete', n)
