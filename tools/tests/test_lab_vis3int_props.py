"""vis3int demo props: splitting a cut-planner shot keeps the picture continuous (camera + remap) at the split."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lab', 'integ'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lab', 'camera'))
from gen_vis3int_props import cam_at, split_shot  # noqa: E402

SHOT = {'id': 's0', 'at': 0.0, 'remap': [[0.0, 2.0], [6.0, 8.0]], 'camera': [
    {'at': 0.0, 'rig': {'type': 'orbit', 'target': [0.0, 7.0, 0.6], 'dist': 18.0, 'pitch': 56, 'yaw': 8, 'fov': 44}},
    {'at': 3.0, 'rig': {'type': 'orbit', 'target': [1.0, 6.0, 0.6], 'dist': 21.0, 'pitch': 56, 'yaw': 8, 'fov': 44}, 'ease': 'linear'},
    {'at': 6.0, 'rig': {'type': 'orbit', 'target': [1.0, 6.0, 0.6], 'dist': 22.0, 'pitch': 56, 'yaw': 8, 'fov': 44}, 'ease': 'linear'}]}


def test_split_is_continuous():
    a, b = split_shot(SHOT, 3.8)
    assert a['remap'] == [[0.0, 2.0], [3.8, 5.8]] and b['remap'] == [[0.0, 5.8], [2.2, 8.0]]
    assert b['at'] == 3.8 and a['camera'][-1]['rig'] == b['camera'][0]['rig']
    for lt in (0.0, 1.0, 2.9, 3.5):
        assert cam_at(a['camera'], lt) == cam_at(SHOT['camera'], lt)
    for lt in (0.5, 1.7, 2.2):
        x, y = cam_at(b['camera'], lt), cam_at(SHOT['camera'], 3.8 + lt)
        assert abs(x['dist'] - y['dist']) < 1e-3 and all(abs(p - q) < 1e-3 for p, q in zip(x['target'], y['target']))
