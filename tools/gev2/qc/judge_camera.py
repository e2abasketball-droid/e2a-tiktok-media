"""E2A Graphics Engine V2 / QC: camera, through the validator of src/gev2/cam (scripts/gev2-cam.mts check)."""
import json
import os
import tempfile

from piece import find, node


def judge(piece):
    f = tempfile.NamedTemporaryFile(suffix='.json', delete=False).name
    try:
        node('check', piece.path, '--json', f, ok=(0, 1))
        r = json.load(open(f))
    finally:
        os.unlink(f)
    out = []
    for x in r['findings']:
        i = (x.get('shot') or 1) - 1
        c = x.get('clip')
        out.append(find('camera', x['level'], x['code'], x['text'], t=None if c is None else piece.at(i, c), shot=i + 1, play_t=x.get('play'), value=x.get('value')))
    info = [{k: s.get(k) for k in ('shot', 'role', 'preset', 'seconds', 'refs', 'speed', 'accel')} | {'smallest_player': min([p['height'] for p in s['players']], default=None), 'ball_inside': (s.get('ball') or {}).get('inside')} for s in r['shots']]
    return out, info
