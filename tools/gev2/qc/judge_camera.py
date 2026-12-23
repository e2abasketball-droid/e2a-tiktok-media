"""E2A Graphics Engine V2 / QC: camera, through the validator of src/gev2/cam (scripts/gev2-cam.mts check). With GEV2_CONTINUITY=1 also the rules between two shots
(scripts/gev2-cam.mts continuity, V2.1); off by default, so that the verdicts of the V2 pieces stay what they are."""
import json
import os
import tempfile

from piece import find, node


def continuity(piece):
    """what the cuts and the pictures can lie about; the seconds are those of the piece already"""
    f = tempfile.NamedTemporaryFile(suffix='.json', delete=False).name
    try:
        node('continuity', piece.path, '--json', f, ok=(0, 1))
        r = json.load(open(f))
    finally:
        os.unlink(f)
    return [find('camera', x['level'], x['code'], x['text'], t=x['clip'], shot=x['shot'], play_t=x['play'], value=x['value']) for x in r]


def judge(piece):
    f = tempfile.NamedTemporaryFile(suffix='.json', delete=False).name
    try:
        node('check', piece.path, '--json', f, ok=(0, 1))
        r = json.load(open(f))
    finally:
        os.unlink(f)
    out, before = [], [sum(s.seconds for s in piece.shots[:i]) for i in range(len(piece.shots))]
    for x in r['findings']:
        i = (x.get('shot') or 1) - 1
        c = x.get('clip')
        # the validator counts the shots one after the other; in the piece a transition lets two of them overlap
        out.append(find('camera', x['level'], x['code'], x['text'], t=None if c is None else piece.shots[i].start + c - before[i], shot=i + 1, play_t=x.get('play'), value=x.get('value')))
    if os.environ.get('GEV2_CONTINUITY') == '1':
        out += continuity(piece)
    info = [{k: s.get(k) for k in ('shot', 'role', 'preset', 'seconds', 'refs', 'speed', 'accel')} | {'smallest_player': min([p['height'] for p in s['players']], default=None), 'ball_inside': (s.get('ball') or {}).get('inside')} for s in r['shots']]
    return out, info
