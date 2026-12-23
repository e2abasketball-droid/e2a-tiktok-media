"""tools/gev2/redraw.py: which pictures have to be drawn again after a play was baked again.  python3 -m pytest -q tools/tests/test_gev2_redraw.py"""
import copy
import json
import os
import pathlib
import sys

import numpy as np
import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / 'tools/gev2'), str(REPO / 'tools/gev2/pieces')]
from anim import Anim  # noqa: E402
import redraw as RD  # noqa: E402

FILE = pathlib.Path(os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')) / 'gev2-iso.anim.json'
pytestmark = pytest.mark.skipif(not FILE.exists(), reason=f'{FILE} (made by tools/gev2/bodies.py)')
RIG = {'type': 'orbit', 'target': [0, 5, 1], 'dist': 14, 'pitch': 70, 'yaw': 0, 'fov': 40}


def edit(tmp, look=RIG):
    shot = lambda a, b: {'anim': 'gev2/anim/gev2-iso.anim.json', 'duration': 1, 'time': [[0, a], [1, b]], 'camera': [{'at': 0, 'rig': look}]}   # noqa: E731
    f = tmp / 'edit.json'
    f.write_text(json.dumps({'fps': 30, 'shots': [shot(0, 1), shot(2, 3), {**shot(0, 1), 'still': 'navy'}], 'cuts': []}))
    return str(f)


def test_only_the_pictures_that_show_the_change(tmp_path):
    A = Anim.load(str(FILE))
    same = tmp_path / 'a' / FILE.name
    same.parent.mkdir()
    A.save(str(same))
    assert RD.moved(edit(tmp_path), str(FILE), str(same)) == {}
    B = copy.deepcopy(A)
    B.players['O2'].hips[132:151, 0] += 0.3                                  # one man stands somewhere else between play second 2.2 and 2.5
    other = tmp_path / 'b' / FILE.name
    other.parent.mkdir()
    B.save(str(other))
    got = RD.moved(edit(tmp_path), str(FILE), str(other))
    assert RD.runs(got) == [[36, 45]] and min(got.values()) > 20             # second shot (frames 30-59 show 2.0-3.0 s); the still never counts
    assert RD.moved(edit(tmp_path, {**RIG, 'target': [0, -30, 1]}), str(FILE), str(other)) == {}      # nobody in the picture


def test_a_camera_that_follows_a_player():
    play = {'duration': 2, 'tracks': {'O1': [[0, 0, 4], [2, 2, 4]], 'X1': [[0, 0, 6], [2, 2, 6]]}}
    assert RD.aim([1, 2, 3], play, 1) == [1, 2, 3]
    assert np.allclose(RD.aim({'follow': ['O1', 'X1'], 'z': 1.4, 'window': 0.6}, play, 1.0), [1, 5, 1.4])
    assert np.allclose(RD.aim({'follow': 'O1', 'lead': 0.5, 'offset': [0, -1]}, play, 1.0), [1.5, 3, 1.0])
    key = [{'at': 0, 'rig': {**RIG, 'target': {'follow': 'O1'}}}]
    assert np.allclose(RD.lens(key, 0, play, 1.0)[0] - RD.lens(key, 0, play, 0.5)[0], [0.5, 0, 0])       # the camera goes along with him


def test_runs():
    assert RD.runs([3, 1, 2, 9]) == [[1, 3], [9, 9]]
