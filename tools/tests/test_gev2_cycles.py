"""E2A Graphics Engine V2 / CYCLES: the maths between the three.js world and Blender (no Blender needed).
  python3 -m pytest -q tools/tests/test_gev2_cycles.py
fixtures/gev2_cycles_cameras.json = three cameras (still, blend with roll, point of view) with the pixels that World.projector() gives; written by
tools/gev2/cycles/export.mjs."""
import json
import math
import os
import struct
import sys

import numpy as np
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'gev2', 'cycles'))
import a4pose as AP  # noqa: E402
import cspace as C  # noqa: E402
import court_maps as CM  # noqa: E402
import grading as G  # noqa: E402
from exr import read_exr  # noqa: E402

AN = AP.AN
CAMS = json.load(open(os.path.join(ROOT, 'tools', 'tests', 'fixtures', 'gev2_cycles_cameras.json')))
rng = np.random.RandomState(4)


# ------------------------------------------------------------------------------------------------ the character has the same face as in the engine
def test_character_morphs_follow_the_cast():
    assert AP.character_morphs(None) == {}
    assert AP.character_morphs({'face': 'f3'}) == {'face.f3': 1.0} == AP.character_morphs({'face': 'face.f3'})
    m = AP.character_morphs({'face': {'f4': 0.6, 'f2': 0.4}, 'wear': ['Headband', 'Wristband_L']})
    assert m == {'face.f4': 0.6, 'face.f2': 0.4, 'band': 1.0}


# ------------------------------------------------------------------------------------------------ play space and Blender are the same space
def test_axes_keep_handedness_lengths_and_the_way_back():
    P = rng.randn(50, 3)
    assert np.allclose(C.from3(C.to3(P)), P)
    assert np.allclose(np.linalg.norm(C.to3(P), axis=1), np.linalg.norm(P, axis=1))
    A, B = rng.randn(2, 20, 3)
    assert np.allclose(C.to3(np.cross(A, B)), np.cross(C.to3(A), C.to3(B)))        # a mirror would flip the sign
    assert C.to3([0, 1.575, 3.05]).tolist() == [0, 3.05, -1.575]                    # the ring


def test_quaternion_of_the_contract_is_the_same_rotation():
    q, v = AN.qnorm(rng.randn(20, 4)), rng.randn(20, 3)
    q3 = np.stack([q[:, 0], q[:, 2], -q[:, 1], q[:, 3]], 1)
    assert np.allclose(C.to3(AN.qrot(q, v)), AN.qrot(q3, C.to3(v)))


def test_three_matrix_to_play_matrix():
    q, t, p = AN.qnorm(rng.randn(4)), rng.randn(3), rng.randn(7, 3)
    M = np.eye(4)
    M[:3, :3], M[:3, 3] = np.stack([AN.qrot(q, e) for e in np.eye(3)], 1), t
    want = C.from3(C.to3(p) @ M[:3, :3].T + t)
    X = C.mat_from3(M.T.ravel())                                                     # Matrix4.elements is column-major
    assert np.allclose(p @ X[:3, :3].T + X[:3, 3], want)


# ------------------------------------------------------------------------------------------------ camera
@pytest.mark.parametrize('k', range(len(CAMS)))
def test_camera_gives_the_pixels_of_three_js(k):
    f = CAMS[k]
    px = C.project(f['cam'], [p[1] for p in f['pts']], 1080, 1920)
    want = np.array([p[2] for p in f['pts']])
    ok = px[:, 2] > 0
    assert ok.sum() >= 4 and np.abs(px[ok, :2] - want[ok]).max() < 1e-3


def test_camera_matrix_is_a_blender_camera():
    for f in CAMS:
        M = C.camera_matrix(f['cam'])
        assert np.allclose(M[:3, :3].T @ M[:3, :3], np.eye(3)) and np.linalg.det(M[:3, :3]) > 0.999
        d = np.array(f['cam']['target']) - f['cam']['pos']
        assert np.allclose(-M[:3, 2], d / np.linalg.norm(d))                         # looks along its -z


def test_lens_and_floor_region():
    for fov in (24, 38, 60):
        assert math.isclose(2 * math.degrees(math.atan(12 / C.lens_mm(fov))), fov)
    cam = CAMS[0]['cam']
    x0, x1, y0, y1 = C.floor_region(cam, 1080, 1920)
    assert x0 <= 0.4 <= x1 and y0 <= 4.6 <= y1 and y1 - y0 < 34


def test_light_power():
    assert math.isclose(C.spot_power(3, 10) / (4 * math.pi * 100), 3)                 # irradiance k at the distance of the lamp


# ------------------------------------------------------------------------------------------------ bodies
def test_slerp_takes_the_short_way_and_stays_a_rotation():
    a, b = AN.qnorm(rng.randn(30, 4)), AN.qnorm(rng.randn(30, 4))
    m = AP.slerp(a, b, 0.5)
    assert np.allclose(np.linalg.norm(m, axis=1), 1)
    assert np.allclose(np.abs((m * a).sum(1)), np.abs((m * b).sum(1)))
    assert np.allclose(AP.slerp(a, -a, 0.3), a) and np.allclose(AP.slerp(a, b, 0), a)


def test_cloth_motion_is_bounded_and_zero_at_rest():
    P, N = rng.randn(40, 3) * 0.2 + [0, 5, 1], AN.qnorm(rng.randn(40, 3))
    hem, ease = np.linspace(0, 1, 40), np.full(40, 0.03)
    assert np.allclose(AP.cloth(P, N, hem, ease, np.zeros(6), np.array([0, 5, 1.0]), 0.9, 0.15), P)
    Q = AP.cloth(P, N, hem, np.full(40, 9.0), np.array([0.4, -0.3, 0.1, 0.5, 0.05, 0.3]), np.array([0, 5, 1.0]), 0.9, 0.15)
    d = np.linalg.norm(Q - P, axis=1)
    assert d[0] < 1e-9 and d.max() <= 0.06 + 1e-6 and (d <= 0.06 * hem + 1e-6).all()


# ------------------------------------------------------------------------------------------------ court, finish, files
COURT = {'uLight': [.72, .42, .17], 'uDark': [.5, .23, .06], 'uLineC': [.93, .9, .84], 'uKeyC': [.002, .036, .114], 'uApronC': [.0015, .023, .072], 'uCircleC': [.002, .036, .114], 'uThreeC': [0, 0, 0], 'uSurround': [.003, .006, .019],
         'uWordC': [.58, .36, .07], 'uPaint': [.94, .94, .94, 0], 'uWoodK': [.62, .42, .42, .34], 'uLogoK': [2.9, 0, .95, 1.15], 'uProjK': [1.7, .7, 0], 'uApronW': 2.1, 'uLineAuto': 0, 'uWordOn': 0, 'uRules': [6.6, 6.75]}


def test_fiba_lines_lie_where_the_rules_put_them():
    reg, ppm = [-9.0, 9.0, -1.0, 15.0], 50
    A, rough, height, light = CM.court_maps(COURT, reg, ppm)
    at = lambda x, y: A[min(A.shape[0] - 1, int((reg[3] - y) * ppm)), int((x - reg[0]) * ppm)]
    white, wood = lambda c: c.min() > 0.6, lambda c: c[0] > 0.3 and c[2] < 0.35
    assert light is None and A.shape == (800, 900, 3) and rough.min() > 0.05
    for x, y in ((0, 5.775), (2.425, 3.0), (-2.425, 1.0), (0, 1.575 + 6.725), (6.575, 2.0), (-6.575, 2.5), (0, 1.575 + 1.275), (7.525, 9.0), (-7.0, 14.0), (3.0, -0.025)):
        assert white(at(x, y)), (x, y, at(x, y))
    assert wood(at(4.5, 6.0)) and wood(at(0.5, 11.0)) and at(0.4, 4.5)[2] > at(0.4, 4.5)[0] and at(8.5, 9.0).max() < 0.12


def test_grade_keeps_black_black_and_order():
    g = {'exposure': 1.0, 'tone': 'filmic', 'contrast': 1.06, 'sat': 1.06, 'lift': [0, 0.002, 0.008], 'gamma': [1, 1, 1.01], 'gain': [1.02, 1.0, 0.98], 'shadowTint': '#16294F', 'highTint': '#FFE3AE', 'split': 0.16, 'vignette': 0.34, 'grain': 0, 'bloom': 0.55, 'bloomThr': 1.05}
    v = [G.finish(np.full((96, 54, 3), x, np.float32), g)[48, 27] for x in (0, 0.05, 0.18, 0.5, 1.0, 4.0)]
    l = [float(x @ [0.2126, 0.7152, 0.0722]) for x in v]
    assert l[0] < 0.03 and all(b > a for a, b in zip(l, l[1:])) and l[-1] <= 1
    im = G.finish(np.full((96, 54, 3), 0.5, np.float32), g)
    assert im[0, 0].mean() < im[48, 27].mean()                                       # vignette
    assert np.allclose(G.finish(np.zeros((32, 32, 3)), {**g, 'grain': 0.02}, seed=3), G.finish(np.zeros((32, 32, 3)), {**g, 'grain': 0.02}, seed=3))


def test_exr_reader(tmp_path):
    a = rng.rand(5, 4, 2).astype('<f4')
    attr = lambda n, t, d: n.encode() + b'\0' + t.encode() + b'\0' + struct.pack('<i', len(d)) + d
    ch = b''.join(c + b'\0' + struct.pack('<iB3xii', 2, 0, 1, 1) for c in (b'A.R', b'A.Z')) + b'\0'
    box = struct.pack('<4i', 0, 0, 3, 4)
    head = b'\x76\x2f\x31\x01' + struct.pack('<I', 2) + attr('channels', 'chlist', ch) + attr('compression', 'compression', b'\0') + attr('dataWindow', 'box2i', box) + b'\0'
    row = 4 * 2 * 4
    t = len(head) + 5 * 8
    body = b''.join(struct.pack('<ii', y, row) + a[y, :, 0].tobytes() + a[y, :, 1].tobytes() for y in range(5))
    f = tmp_path / 'x.exr'
    f.write_bytes(head + b''.join(struct.pack('<Q', t + y * (row + 8)) for y in range(5)) + body)
    E = read_exr(str(f))
    assert np.array_equal(E['A.R'], a[..., 0]) and np.array_equal(E['A.Z'], a[..., 1])


def test_hold_moves_every_body_with_its_own_parallax():
    """a square 4 m away in front of a wall at 10 m, camera 0.1 m to the right: shifts of f s / z, nothing of the square is left on the wall"""
    from hold import Plate, move
    h, w, fov = 200, 160, 40
    x = np.mgrid[0:h, 0:w][1].astype('f4')
    C, Z, K = np.stack([x / w, np.full_like(x, 0.5), 1 - x / w], -1), np.full((h, w), 10, 'f4'), np.zeros((h, w), 'u1')
    C[80:120, 60:100], Z[80:120, 60:100], K[80:120, 60:100] = (3, 0, 0), 4, 1
    P = Plate(C, Z, K, fov)
    f = h / 2 / np.tan(np.radians(fov) / 2)
    I, D = P(0.0, 0.1)
    red = I[100, :, 0] > 1.5
    assert abs(P.matte[100].sum() - 40) < 1.5 and P.matte[100][red].min() > 0.4 and P.matte[20].max() == 0      # the cut-out follows the square
    assert abs((np.flatnonzero(red).mean() - 79.5) + f * 0.1 / 4) < 0.6                   # to the left by 6.9 px
    clean = I[100][~(np.convolve(red, np.ones(5), 'same') > 0)]
    assert clean[:, 0].max() < 1.05                                                      # no red contour
    wall = I[20, 40:120, 0] * w                                                          # x of the still that is seen there
    assert abs((wall - np.arange(40, 120)).mean() - f * 0.1 / 10) < 0.3
    assert np.array_equal(P(0.0, 0.0)[0], C)                                             # at rest the picture is the still
    assert np.abs(P(0.0, 1e-5)[0] - C).max() < 0.02                                      # and the first step of the camera does not jump, contours included
    assert move(0, 1, 1) == (0, 0) and move(1, 0.3, 0.1) == (0.3, 0.1)


def test_hold_camera_keys_are_the_same_move():
    """overlays: a point drawn with the camera keys (toCam of camera3d.ts) sits where hold.py moves its pixel"""
    from hold import keys, move

    def to_cam(o):
        p, y = np.radians(o['pitch']), np.radians(o['yaw'])
        b = np.array([-np.sin(p) * np.sin(y), np.sin(p) * np.cos(y), np.cos(p)])
        up = [np.cos(p) * np.sin(y), -np.cos(p) * np.cos(y), np.sin(p)]
        return {'pos': np.array(o['target']) + o['dist'] * b, 'target': o['target'], 'up': up, 'fov': o['fov'], 'roll': o['roll']}
    W, H = 1080, 1920
    cam = to_cam({'target': [-1.9, 7.2, 1.0], 'dist': 4.9, 'pitch': 80, 'yaw': 141, 'fov': 36, 'roll': 4})
    k = keys(cam, 0.25, 1.5, 0.28, 0.03)
    assert [e['at'] for e in k] == [0.25, 1.5]
    f = H / 2 / np.tan(np.radians(18))
    X = np.array([-1.9, 7.2, 1.0]) + rng.uniform(-1, 1, (20, 3))
    a = C.project(cam, X, W, H)
    assert np.abs(C.project(to_cam(k[0]['rig']), X, W, H) - a).max() < 1e-6
    d, s = move(1.0, 0.28, 0.03)
    z = a[:, 2]
    want = np.stack([W / 2 + ((a[:, 0] - W / 2) * z - f * s) / (z - d), H / 2 + (a[:, 1] - H / 2) * z / (z - d)], 1)   # inverse of hold.warp
    assert np.abs(C.project(to_cam(k[1]['rig']), X, W, H)[:, :2] - want).max() < 1e-6


def test_hold_keeps_the_board_straight():
    """depth seen through the glass is noise (board or crowd): with basket() the whole board moves as one plane, exact shift f s / z"""
    from hold import Plate, basket
    w, h = 270, 480
    cam = {'pos': [1.0, 7.5, 2.4], 'target': [0.0, 1.2, 3.2], 'up': [0, 0, 1], 'fov': 40, 'roll': 0}
    m, inv = basket(cam, w, h)
    p = C.project(cam, [[-0.9, 1.2, 3.9], [0.9, 1.2, 3.0]], w, h)
    for x, y, z in p:
        i, j = int(x), int(y)
        assert m[j, i] == 1 and abs(1 / inv[j, i] - z) < 0.02
    x = np.mgrid[0:h, 0:w][1].astype('f4')
    pic = np.stack([x] * 3, -1)
    Z = np.where((m > 0) & (rng.rand(h, w) < 0.5), 1 / inv, 16).astype('f4')
    I, _ = Plate(pic, Z, np.zeros((h, w), 'u1'), 40, (m, inv))(0.0, 0.05)
    f = h / 2 / np.tan(np.radians(20))
    q = np.argwhere(m > 0)[::97]
    q = q[(q[:, 1] > 8) & (q[:, 1] < w - 8)]
    assert max(abs(I[j, i, 0] - i - f * 0.05 * inv[j, i]) for j, i in q) < 0.15
    assert basket({**cam, 'target': [1.0, 14.0, 2.4]}, w, h) is None                     # basket behind the camera
