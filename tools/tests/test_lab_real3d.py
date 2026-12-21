"""E2A Lab S2 real3d: calibration / homography / camera solve on synthetic data with known ground truth.
    python3 -m pytest -q tools/tests/test_lab_real3d.py
"""
import math
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lab', 'real3d'))
import calibrate as cal  # noqa: E402

W, H = 1080.0, 1920.0
NAMES = ['lane_baseline_left', 'lane_baseline_right', 'lane_ft_left', 'lane_ft_right', 'baseline_corner_left',
         'baseline_corner_right', 'three_break_left', 'three_break_right', 'three_top', 'ft_circle_top']

CAMS = {
    # elevated sideline/endline views, handheld tilt (roll), different lenses
    'stand_left': {'pos': [-9.5, 9.0, 4.5], 'target': [0.0, 4.0, 0.0], 'up': [0, 0, 1], 'fov': 52.0, 'roll': 2.5},
    'behind_top': {'pos': [2.0, 17.0, 5.5], 'target': [0.0, 3.5, 0.0], 'up': [0, 0, 1], 'fov': 58.0, 'roll': -1.5},
    'eye_level': {'pos': [4.0, 14.0, 1.6], 'target': [0.0, 3.0, 0.0], 'up': [0, 0, 1], 'fov': 70.0},
}


def clicks(cam, names=NAMES, noise=0.0, seed=0):
    rng = np.random.default_rng(seed)
    P = np.array([[*cal.LANDMARKS[n], 0.0] for n in names])
    uv, depth = cal.project_cam3(cam, P, W, H)
    assert (depth > 0).all()
    uv = uv + rng.normal(0, noise, uv.shape) if noise else uv
    return {'image': {'w': W, 'h': H}, 'points': [{'name': n, 'px': [float(a), float(b)]} for n, (a, b) in zip(names, uv)]}


def visible(cam):
    P = np.array([[*cal.LANDMARKS[n], 0.0] for n in NAMES])
    uv, d = cal.project_cam3(cam, P, W, H)
    return [n for n, (u, v), z in zip(NAMES, uv, d) if z > 0 and 0 <= u <= W and 0 <= v <= H]


def test_homography_exact_roundtrip():
    rng = np.random.default_rng(1)
    Ht = np.array([[80.0, 12.0, 500.0], [-5.0, -60.0, 1500.0], [0.002, -0.03, 1.0]])
    w = rng.uniform([-7, 0], [7, 9], (8, 2))
    m = cal.apply_h(Ht, w)
    Hs = cal.homography(w, m)
    assert np.allclose(Hs, Ht / Ht[2, 2], atol=1e-6)


def test_cam3_projection_matches_opencv_pose():
    cam = CAMS['stand_left']
    f, R, t = cal.cam3_to_pose(cam, W, H)
    P = np.array([[1.0, 2.0, 0.0], [-3.0, 6.0, 1.5], [0.0, 1.575, 3.05]])
    a, _ = cal.cam3_basis(cam), None
    uv1, _ = cal.project_cam3(cam, P, W, H)
    uv2, _ = cal.project_cv(f, R, t, W, H, P)
    assert np.abs(uv1 - uv2).max() < 1e-6


@pytest.mark.parametrize('name', list(CAMS))
def test_camera_solve_recovers_ground_truth_noise_free(name):
    cam = CAMS[name]
    names = visible(cam)
    assert len(names) >= 5, names
    res = cal.solve(clicks(cam, names))
    c = res['cam']
    assert abs(c['fov'] - cam['fov']) < 0.05
    assert np.linalg.norm(np.array(c['pos']) - cam['pos']) < 0.01
    # same projection for arbitrary 3D points (incl. the rim, off the floor) = same camera incl. roll
    P = np.array([[0.0, 1.575, 3.05], [5.0, 8.0, 1.0], [-4.0, 2.0, 2.0]])
    assert np.abs(cal.project_cam3(c, P, W, H)[0] - cal.project_cam3(cam, P, W, H)[0]).max() < 0.05
    assert res['reprojection']['camera_rms_px'] < 0.01
    assert abs(c['orbit']['roll'] - cam.get('roll', 0.0)) < 0.05


def test_orbit_roll_reproduces_up_vector():
    cam = CAMS['stand_left']
    res = cal.solve(clicks(cam, visible(cam)))
    c = res['cam']
    o = c['orbit']
    # rebuild like camera3d.ts toCam + roll and compare the projection with the solved up-vector camera
    p, y = math.radians(o['pitch']), math.radians(o['yaw'])
    bx, by = -math.sin(y), math.cos(y)
    pos = [o['target'][0] + o['dist'] * math.sin(p) * bx, o['target'][1] + o['dist'] * math.sin(p) * by, o['target'][2] + o['dist'] * math.cos(p)]
    up = [-math.cos(p) * bx, -math.cos(p) * by, math.sin(p)]
    cam_o = {'pos': pos, 'target': o['target'], 'up': up, 'fov': o['fov'], 'roll': o['roll']}
    P = np.array([[0.0, 1.575, 3.05], [5.0, 8.0, 0.0], [-6.0, 1.0, 0.0]])
    assert np.abs(cal.project_cam3(cam_o, P, W, H)[0] - cal.project_cam3(c, P, W, H)[0]).max() < 0.05


def test_noisy_clicks_error_budget():
    cam = CAMS['stand_left']
    names = visible(cam)
    errs, fov = [], []
    for s in range(20):
        res = cal.solve(clicks(cam, names, noise=2.0, seed=s))
        fov.append(res['cam']['fov'])
        # floor error of 10 random court points through the solved camera
        rng = np.random.default_rng(100 + s)
        pts = rng.uniform([-6.5, 0.5], [6.5, 8.5], (10, 2))
        uv, _ = cal.project_cam3(cam, np.c_[pts, np.zeros(10)], W, H)
        back = np.array(cal.unproject_cam3(res['cam'], uv, W, H))
        errs.append(np.linalg.norm(back - pts, axis=1).max())
        assert res['reprojection']['camera_rms_px'] < 4.0
    assert np.median(errs) < 0.25, errs        # metres, elevated camera, 2 px clicks
    assert abs(np.median(fov) - cam['fov']) < 1.5


def test_fov_hint_fixes_focal():
    cam = CAMS['behind_top']
    res = cal.solve({**clicks(cam, visible(cam)[:5], noise=1.0), 'fov_hint': 58.0})
    assert res['cam']['fov'] == pytest.approx(58.0, abs=1e-3)
    assert np.linalg.norm(np.array(res['cam']['pos']) - cam['pos']) < 0.3


def test_unproject_inverts_project():
    cam = CAMS['eye_level']
    pts = np.array([[0.0, 2.0], [3.0, 5.0], [-2.0, 7.0]])
    uv, _ = cal.project_cam3(cam, np.c_[pts, np.zeros(3)], W, H)
    assert np.allclose(np.array(cal.unproject_cam3(cam, uv, W, H)), pts, atol=1e-6)


def test_collinear_and_too_few_points_rejected():
    with pytest.raises(cal.CalibError):
        cal.homography([[0, 0], [1, 0], [2, 0], [3, 0]], [[0, 0], [1, 1], [2, 2], [3, 3]])
    with pytest.raises(cal.CalibError):
        cal.homography([[0, 0], [1, 0], [2, 1]], [[0, 0], [1, 1], [2, 2]])
    with pytest.raises(cal.CalibError):
        cal.solve({'image': {'w': W, 'h': H}, 'points': [{'name': 'nope', 'px': [0, 0]}] * 4})


def test_four_points_warns_exact_fit():
    cam = CAMS['behind_top']
    res = cal.solve(clicks(cam, ['lane_baseline_left', 'lane_baseline_right', 'lane_ft_left', 'lane_ft_right']))
    assert any('only 4 landmarks' in w for w in res['warnings'])


def test_snapshot_positions_and_spots():
    cam = CAMS['behind_top']
    res = cal.solve(clicks(cam, visible(cam)))
    truth = {'O1': [0.0, 8.6], 'O2': [-5.4, 6.4], 'X1': [0.0, 7.5]}     # engine frame (board x mirrored)
    uv, _ = cal.project_cam3(cam, np.array([[*v, 0.0] for v in truth.values()]), W, H)
    players = {'image': {'w': W / 1.5, 'h': H / 1.5}, 'holder': 'O1',
               'players': [{'id': k, 'foot': [float(a) / 1.5, float(b) / 1.5]} for k, (a, b) in zip(truth, uv)]}
    snap = cal.snapshot(res, players)
    for p in snap['players']:
        assert np.linalg.norm(np.array(p['court']) - truth[p['id']]) < 0.02
    by = {p['id']: p for p in snap['players']}
    assert by['O1']['spot'].startswith('the top') and by['O2']['spot'] == 'the right wing'   # engine -x = coach's right (board)
    assert cal.setup_text(snap).startswith('1 has the ball at the top')


def test_reconstruct_keeps_measured_start(tmp_path):
    """snapshot -> text2play board with the exact measured start (engine validators skipped here; build_demo.py runs them)."""
    cam = CAMS['behind_top']
    res = cal.solve(clicks(cam, visible(cam)))
    truth = {'O1': [2.7, 8.1], 'O2': [-6.6, 1.2], 'O3': [5.4, 6.4], 'O4': [6.6, 1.2], 'O5': [1.9, 7.2],
             'X1': [2.2, 7.3], 'X2': [-5.0, 1.6], 'X3': [4.0, 5.2], 'X4': [3.2, 1.9], 'X5': [0.6, 5.8]}
    uv, _ = cal.project_cam3(cam, np.array([[*v, 0.0] for v in truth.values()]), W, H)
    players = {'image': {'w': W, 'h': H}, 'holder': 'O1', 'players': [{'id': k, 'foot': [float(a), float(b)]} for k, (a, b) in zip(truth, uv)]}
    snap = cal.snapshot(res, players)
    out = cal.reconstruct(snap, '5 sets a ball screen for 1. 1 uses the screen and passes to 2.', str(tmp_path), run_engine=False)
    assert out['report']['ok'], out['report']
    import json
    pb = json.load(open(out['board']))
    st = pb['branches'][0]['start']
    for k, v in truth.items():
        assert abs(-st[k][0] - v[0]) < 0.02 and abs(st[k][1] - v[1]) < 0.02     # board x = -engine x
