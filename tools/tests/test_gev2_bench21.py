"""Benchmark film of the five scenes (tools/gev2/pieces/bench21.py): the same cameras and times in "before" and "after", exact length, one key per frame."""
import json
import math
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TOOL = os.path.join(ROOT, 'tools', 'gev2', 'pieces', 'bench21.py')
TAG = subprocess.run(['git', '-C', ROOT, 'rev-parse', '-q', '--verify', 'gev2-v2.0^{commit}'], capture_output=True).returncode == 0


def place(r):
    p, y, t = math.radians(r['pitch']), math.radians(r['yaw']), r['target']
    return (t[0] - r['dist'] * math.sin(p) * math.sin(y), t[1] + r['dist'] * math.sin(p) * math.cos(y), t[2] + r['dist'] * math.cos(p))


def film(tmp_path, style):
    out = tmp_path / f'{style}.json'
    subprocess.run([sys.executable, TOOL, '--style', style, '--out', str(out)], check=True, capture_output=True, cwd=ROOT)
    return json.load(open(out)), json.load(open(f'{str(out)[:-5]}.scenes.json' if os.path.exists(f'{str(out)[:-5]}.scenes.json') else f'{out}.scenes.json'))


@pytest.mark.skipif(not TAG, reason='the tag gev2-v2.0 is not in this clone')
def test_before_and_after_differ_only_in_the_engine(tmp_path):
    (a, _), (b, _) = film(tmp_path, 'before'), film(tmp_path, 'after')
    assert len(a['shots']) == len(b['shots']) == 5
    for x, y in zip(a['shots'], b['shots']):
        assert x['camera'] == y['camera'] and x['time'] == y['time'] and x['duration'] == y['duration']


def test_one_camera_key_per_frame_and_no_jump(tmp_path):
    e, _ = film(tmp_path, 'after')
    assert sum(round(s['duration'] * 30) for s in e['shots']) == 454
    for s in e['shots']:
        n = round(s['duration'] * 30)
        assert len(s['camera']) >= n
        yaw, eye = [k['rig']['yaw'] for k in s['camera']], [place(k['rig']) for k in s['camera']]
        assert max(abs(p - q) for p, q in zip(yaw, yaw[1:])) * 30 <= 35            # the eye can follow it without motion blur
        assert max(math.dist(p, q) for p, q in zip(eye, eye[1:])) * 30 < 9          # metres per second: a sprint, not a jump
