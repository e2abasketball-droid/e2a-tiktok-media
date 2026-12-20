"""Lab Project 05 smart camera: projection maths, verifier, solver (python3 -m pytest tools/tests/test_lab_smart_camera.py)."""
import json, math, os, shutil, subprocess, sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'lab', 'camera'))
import smart_camera as sc  # noqa: E402

A916 = sc.ASPECTS['9:16']
CAM = {'target': [0.0, 6.0, 0.6], 'dist': 20.0, 'pitch': 56, 'yaw': 0, 'fov': 44}


def test_target_projects_to_centre():
    x, y, d = sc.project(CAM, tuple(CAM['target']), A916)
    assert abs(x) < 1e-9 and abs(y) < 1e-9 and abs(d - 20.0) < 1e-9


def test_basket_is_up_and_court_plus_x_is_screen_left_at_yaw0():
    rim = sc.project(CAM, sc.RIM, A916)
    half = sc.project(CAM, (0.0, 9.0, 0.0), A916)
    right = sc.project(CAM, (3.0, 6.0, 0.6), A916)
    assert rim[1] > half[1]          # basket at the top of the screen
    # camera on the half-court side facing the basket: court +x is on the viewer's LEFT (06-cameras: 'screen x mirrored')
    assert right[0] < 0


def test_vertical_fov_and_aspect():
    # a point on the top edge of the vertical fov projects to ndc y = 1; horizontal extent shrinks with aspect
    o = {'target': [0, 0, 0], 'dist': 10.0, 'pitch': 1e-6, 'yaw': 0, 'fov': 40}
    h = 10.0 * math.tan(math.radians(20))
    # pitch ~0 = looking straight down, screen up = toward the basket (court -y)
    assert abs(sc.project(o, (0, -h, 0), 1.0)[1] - 1.0) < 1e-6
    assert abs(abs(sc.project(o, (h, 0, 0), A916)[0]) - 1.0 / A916) < 1e-6


def test_point_behind_camera_is_out():
    pos, _, _ = sc.cam_of(CAM)
    behind = (pos[0], pos[1] + 5, pos[2] + 5)
    assert sc.project(CAM, behind, A916)[2] <= 0


def test_fit_orbit_keeps_points_in_safe_box():
    pts = [p for xy in [(-3, 8), (5, 7), (-0.7, 4.8)] for p in sc.body_pts(xy)] + list(sc.RIM_PTS)
    safe = sc.SAFE['9:16']
    o = sc.fit_orbit(pts, 0, 56, 44, A916, safe=safe, z=0.6, dmin=5, dmax=40)
    x0, x1, y0, y1 = sc._ndc_box(safe)
    for p in pts:
        x, y, _ = sc.project(o, p, A916)
        assert x0 - 1e-3 <= x <= x1 + 1e-3 and y0 - 1e-3 <= y <= y1 + 1e-3


def test_lip_envelope_bounds_rate_and_covers_values():
    vals = [10, 10, 20, 10, 10]
    dts = [0.5] * 4
    env = sc._lip_envelope(vals, dts, 0.1)
    assert all(e >= v - 1e-9 for e, v in zip(env, vals))
    assert all(abs(math.log(env[i + 1] / env[i])) <= 0.1 * 0.5 + 1e-9 for i in range(4))


def test_safe_fn_title_band():
    f = sc.safe_fn('9:16', title_until=3.9, title_top=0.25)
    assert f(1.0)[2] == 0.25 and f(5.0)[2] == sc.SAFE['9:16'][2]


# ---------------------------------------------------------------- verifier on synthetic data (no engine needed)
class FakeTrack:
    """one player standing at (x, y); ball in his hands"""
    def __init__(self, xy):
        self.xy = xy; self.heights = {}

    def pos(self, pid, t):
        return self.xy

    def ball(self, t):
        return (self.xy[0], self.xy[1], 1.0)

    def holder(self, t):
        return 'O1'


PLAY = {'id': 'fake', 'tracks': {}, 'ball': []}


def _keys(target, dist=20.0):
    return [{'at': 0, 'rig': {'type': 'orbit', 'target': target, 'dist': dist, 'pitch': 56, 'yaw': 0, 'fov': 44}}]


def test_verifier_zero_when_subject_centred():
    rep = sc.verify(_keys([0, 6, 0.6]), [[0, 0], [2, 2]], 2.0, FakeTrack((0, 6)), PLAY, ['ball', 'handler'], '9:16')
    assert rep['frames'] == 60 and rep['pct_out_safe'] == 0 and rep['pct_out_frame'] == 0
    assert rep['digital_zoom'] is False and rep['cam_speed_max_mps'] == 0


def test_verifier_counts_subject_outside():
    # camera looks 12 m to the left of the player: he is out of frame on every frame
    rep = sc.verify(_keys([-12, 6, 0.6]), [[0, 0], [1, 1]], 1.0, FakeTrack((0, 6)), PLAY, ['handler'], '9:16')
    assert rep['pct_out_safe'] == 100 and rep['pct_out_frame'] == 100
    assert rep['per_subject_out_safe_frames']['handler:O1'] == 30


def test_verifier_flags_ui_zone_but_not_frame():
    # player in the IG right rail: inside the frame, outside the safe area
    o = dict(CAM)
    for x in [-i * 0.05 for i in range(200)]:
        q = [sc.project(o, p, A916)[0] for p in sc.body_pts((x, 6.0))]
        if 0.82 < max(q) < 0.97:
            break
    rep = sc.verify(_keys([0, 6, 0.6]), [[0, 0], [1, 1]], 1.0, FakeTrack((x, 6.0)), PLAY, ['handler'], '9:16')
    assert rep['pct_out_safe'] == 100 and rep['pct_out_frame'] == 0


def test_verifier_measures_digital_zoom_and_speed():
    keys = [{'at': 0, 'rig': {'type': 'orbit', 'target': [0, 6, 0.6], 'dist': 20, 'pitch': 56, 'yaw': 0, 'fov': 44}},
            {'at': 1, 'rig': {'type': 'orbit', 'target': [1, 6, 0.6], 'dist': 20, 'pitch': 56, 'yaw': 0, 'fov': 40}, 'ease': 'linear'}]
    rep = sc.verify(keys, [[0, 0], [1, 1]], 1.0, FakeTrack((0, 6)), PLAY, ['handler'], '9:16')
    assert rep['digital_zoom'] is True
    assert 0.9 < rep['cam_speed_max_mps'] < 1.1


def test_roles_from_play_actions():
    play = {'ball': [{'type': 'pass', 'from': 'O1', 'to': 'O4', 't0': 7.55, 't1': 8.2}, {'type': 'shot', 'player': 'O4', 't0': 8.65, 't1': 9.7}],
            'screens': [{'screeners': ['O5', None]}]}
    r = sc.roles(play, 2.2, 10.3)
    assert r['receiver'] == ['O4'] and r['shooter'] == ['O4'] and r['passer'] == ['O1'] and r['screener'] == ['O5']
    assert sc.roles(play, 0, 5)['receiver'] == []


# ---------------------------------------------------------------- engine parity + real solve (need node + template deps)
NODE = shutil.which('node') and os.path.isdir(os.path.join(ROOT, 'template', 'node_modules', 'three'))


@pytest.mark.skipif(not NODE, reason='node / template deps not available')
def test_projection_matches_engine_three_camera():
    keys = [{'at': 0, 'rig': {'type': 'orbit', 'target': [0.4, 5.1, 0.6], 'dist': 18.0, 'pitch': 50, 'yaw': 12, 'fov': 42}},
            {'at': 2, 'rig': {'type': 'orbit', 'target': [2.0, 4.0, 0.6], 'dist': 22.0, 'pitch': 50, 'yaw': 12, 'fov': 42}, 'ease': 'inOut'}]
    pts = [[0, 1.575, 3.05], [4, 7, 0], [-3, 8, 1.9], [6.5, 1.5, 0]]
    inp = {'keys': keys, 'lt': 1.3, 'pt': 3.0, 'play': 'horns-rp-a-help', 'aspect': A916, 'points': pts}
    out = subprocess.run(['node', '--experimental-strip-types', 'scripts/lab-camera-parity.mts'], input=json.dumps(inp), text=True,
                         capture_output=True, cwd=os.path.join(ROOT, 'template'), check=True).stdout
    ndc = json.loads(out)['ndc']
    o = sc.cam_at({'tracks': {}}, keys, 1.3, 3.0)
    for p, q in zip(pts, ndc):
        x, y, _ = sc.project(o, tuple(p), A916)
        assert abs(x - q[0]) < 1e-6 and abs(y - q[1]) < 1e-6


@pytest.mark.skipif(not NODE, reason='node / template deps not available')
def test_smart_camera_holds_kickout_subjects_and_push_in_does_not():
    subj = 'ball,handler,receiver,rim,O5'
    r = sc.solve('horns-rp-a-help', 2.2, 10.3, 8.6, '9:16', 'kickout', subj, families=['elevated'], title_until=3.9)
    assert r['report']['pct_out_safe'] == 0 and r['report']['digital_zoom'] is False
    assert r['chosen']['family'] == 'elevated' and r['roles']['receiver'] == ['O4']
    play, path = sc.load_play('horns-rp-a-help')
    trk = sc.Track(sc.dump_frames(path))
    push = [{'at': 0, 'rig': {'type': 'orbit', 'target': [0, 7.2, 0.9], 'dist': 16, 'pitch': 50, 'yaw': -8, 'fov': 44}},
            {'at': 8.6, 'rig': {'type': 'orbit', 'target': [0.6, 6.6, 0.9], 'dist': 13.5, 'pitch': 46, 'yaw': 8, 'fov': 44}, 'ease': 'inOut'}]
    rp = sc.verify(push, r['remap'], 8.6, trk, play, subj.split(','), '9:16', sc.safe_fn('9:16', 3.9))
    assert rp['per_subject_out_frame_frames'].get('receiver:O4', 0) > 0   # the push-in loses the kick-out shooter
