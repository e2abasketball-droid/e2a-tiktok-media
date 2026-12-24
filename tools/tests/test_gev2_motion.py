"""E2A Graphics Engine V2 - body engine M2 (tools/gev2/motion): the sliding detector must catch planted defects and must not flag legal
footwork (pivot, jump stop, toe roll); the foot lock must repair a dirty stance; the library must keep left / right and knee direction;
the compiler must be deterministic, stay on the authored track and be exact at the ball events.

    python3 -m pytest -q tools/tests/test_gev2_motion.py

The compiler tests need the V3.3 bake of a play (GEV2_ANIM, default /tmp/gev2/anim); they are skipped without it."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
MOTION = os.path.join(REPO, 'tools', 'gev2', 'motion')
sys.path[:0] = [MOTION, os.path.join(REPO, 'tools', 'gev2')]
from anim import BONES, Anim, BallAnim, PlayerAnim, Rig, rle  # noqa: E402
from engine import IX, Foot, foot_angles, foot_quat, footlock  # noqa: E402
from layers import arm_ik  # noqa: E402
from library import PATH, Lib  # noqa: E402
from mx import axang, qmul, qrot, qz, smooth01  # noqa: E402
from retarget import RIG, joints  # noqa: E402
import slide  # noqa: E402

FPS = 60
ANIM = os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')
PLAY = 'hammer-a-skip-ss'
BASE = os.path.join(ANIM, PLAY + '.v33.anim.json')


def standing(n=90):
    """rest pose with slightly bent legs, soles on the floor: rotation changes (n, 27, 4), pelvis (n, 3)"""
    q = np.zeros((n, len(BONES), 4)); q[..., 3] = 1
    x = np.array([1.0, 0, 0])
    for s in 'LR':
        q[:, IX[f'thigh.{s}']] = axang(np.broadcast_to(x, (n, 3)), np.full(n, -np.radians(18)))     # thigh forward (the body faces -y)
        q[:, IX[f'shin.{s}']] = axang(np.broadcast_to(x, (n, 3)), np.full(n, np.radians(18)))
    h = np.tile(RIG.head[IX['hips']], (n, 1)).astype(float)
    J = joints(q, h)
    h[:, 2] -= min(J['heelL'][:, 2].min(), J['toeL'][:, 2].min())
    return q, h


def clip(q, h):
    n = len(q)
    A = Anim('synthetic', FPS, n / FPS, {'P': PlayerAnim('O', 'e2a-off-v32', 1.0, qmul(q, np.broadcast_to(RIG.R, q.shape)), h)},
             BallAnim(np.tile([0, 5, 1.0], (n, 1)).astype(float), [[0, None]], [[0, None]]), 'test')
    return slide.play_metrics(A)


def turn(q, h, angle, pivot):
    """rigid rotation of the whole body about a vertical axis through `pivot`"""
    d = h - pivot
    c, s = np.cos(angle), np.sin(angle)
    return qmul(qz(angle)[:, None], q), np.stack([pivot[:, 0] + c * d[:, 0] - s * d[:, 1], pivot[:, 1] + s * d[:, 0] + c * d[:, 1], h[:, 2]], -1)


class Detector(unittest.TestCase):
    """positive cases: planted defects are caught. negative cases: legal footwork is not flagged"""

    def test_standing_body_is_clean(self):
        t = clip(*standing())['total']
        for k in ('slides2', 'slides4', 'pen_frames', 'pops', 'limit_frames', 'bone_pops', 'arm_trunk'):
            self.assertEqual(t[k], 0, k)
        self.assertLess(t['drift_max'], 1e-3)

    def test_positive_sliding_body_is_caught(self):
        q, h = standing(90)
        h[:, 1] -= 0.5 * np.arange(90) / FPS                         # carried at 0.5 m/s with both feet planted
        t = clip(q, h)['total']
        self.assertEqual(t['slides4'], 2)
        self.assertGreater(t['drift_max'], 0.6)
        self.assertGreater(t['plant_speed'], 0.45)

    def test_positive_small_drift_is_caught(self):
        q, h = standing(90)
        h[:, 0] += 0.03 * smooth01(np.arange(90) / 60)                # 3 cm in one second
        t = clip(q, h)['total']
        self.assertEqual((t['slides2'], t['slides4']), (2, 0))

    def test_positive_moonwalk_step_is_caught(self):
        q, h = standing(60)
        h[:, 1] += 1.2 * np.arange(60) / FPS                          # travels backwards on flat feet
        self.assertGreaterEqual(clip(q, h)['total']['slides4'], 2)

    def test_negative_pivot_on_the_ball_of_the_foot(self):
        q, h = standing(90)
        x = np.broadcast_to([1.0, 0, 0], (90, 3))
        q[:, IX['thigh.R']] = axang(x, np.full(90, -np.radians(45)))  # free foot in the air
        q[:, IX['shin.R']] = axang(x, np.full(90, np.radians(35)))
        p = joints(q, h)['toeL'] * [1, 1, 0]
        q, h = turn(q, h, np.radians(100) * smooth01((np.arange(90) - 15) / 45), p)
        t = clip(q, h)
        self.assertEqual(t['total']['slides2'], 0, t['players']['P']['worst'])

    def test_negative_pivot_on_the_heel(self):
        q, h = standing(90)
        x = np.broadcast_to([1.0, 0, 0], (90, 3))
        q[:, IX['thigh.R']] = axang(x, np.full(90, -np.radians(45)))
        q[:, IX['shin.R']] = axang(x, np.full(90, np.radians(35)))
        p = joints(q, h)['heelL'] * [1, 1, 0]
        q, h = turn(q, h, -np.radians(80) * smooth01((np.arange(90) - 15) / 45), p)
        self.assertEqual(clip(q, h)['total']['slides2'], 0)

    def test_negative_legal_jump_stop(self):
        q, h = standing(90)
        t = np.arange(90) / FPS
        land = 0.7                                                    # flies at 2.5 m/s, lands on both feet at once and stops
        h[:, 1] -= 2.5 * np.minimum(t, land)
        z = 4.9 * np.maximum(land - t, 0) * np.maximum(t + 0.02, 0) * 1.0
        h[:, 2] += np.where(t < land, np.maximum(z, 0.0) + 0.05 * smooth01((land - t) / 0.03), 0)
        r = clip(q, h)
        self.assertEqual(r['total']['slides2'], 0, r['players']['P']['worst'])

    def test_negative_toe_roll(self):
        n = 90
        q, h = standing(n)
        a = np.radians(48) * smooth01((np.arange(n) - 20) / 30)       # heels rise about the balls of the feet
        up = []
        for s in 'LR':
            F = Foot(RIG, s, 1.0)
            y, p, r = foot_angles(F, q[:, IX[f'foot.{s}']])
            Q, _ = foot_quat(F, y, p + a, r)
            up.append(-qrot(Q, np.broadcast_to(F.ball, (n, 3))) + qrot(q[:, IX[f'foot.{s}']], np.broadcast_to(F.ball, (n, 3))))
            q[:, IX[f'foot.{s}']] = Q
        h += 0.5 * (up[0] + up[1])
        t = clip(q, h)['total']
        self.assertEqual(t['slides2'], 0)
        J = joints(q, h)
        self.assertGreater(J['heelL'][-1, 2], 0.10)                   # the heel really came up

    def test_positive_penetration(self):
        q, h = standing(60)
        h[:, 2] -= 0.03
        t = clip(q, h)['total']
        self.assertAlmostEqual(t['pen_max'], 0.03, delta=0.004)
        self.assertEqual(t['pen_frames'], 60)

    def test_positive_pelvis_pop(self):
        q, h = standing(60)
        h[30:, 2] += 0.08
        self.assertGreaterEqual(clip(q, h)['total']['pops'], 1)

    def test_positive_inverted_knee(self):
        q, h = standing(60)
        x = np.broadcast_to([1.0, 0, 0], (60, 3))
        q[:, IX['shin.L']] = axang(x, np.full(60, -np.radians(60)))
        m = clip(q, h)['players']['P']['limits']
        self.assertEqual(m.get('knee_invL'), 60)

    def test_positive_arm_through_the_trunk(self):
        q, h = standing(40)
        J = joints(q, h)
        q, _ = arm_ik(RIG, q, h, 1.0, 'R', 0.6 * J['chest'] + 0.4 * J['pelvis'], q[:, IX['hand.R']], np.ones(40))
        self.assertGreater(clip(q, h)['total']['arm_trunk'], 30)


class FootLock(unittest.TestCase):
    def test_dirty_stance_is_repaired_without_sinking(self):
        n = 90
        q, h = standing(n)
        h[:, 1] -= 0.09 * smooth01(np.arange(n) / 89)                 # both feet carried 9 cm while in contact
        h[:, 0] += 0.02 * np.sin(np.arange(n) / 9)
        before = clip(q, h)['total']
        self.assertGreaterEqual(before['slides4'], 2)
        q2, h2, feet = footlock(RIG, q, h, np.ones((n, 2, 2), bool), 1.0)
        after = clip(q2, h2)['total']
        self.assertEqual(after['slides2'], 0)
        self.assertLess(after['pen_max'], 0.004)
        self.assertLess((h - h2)[:, 2].max(), 0.07)
        self.assertEqual(after['limit_frames'], 0)
        self.assertTrue((feet[:, :, 3] >= 0).all() and (feet[:, :, 3] <= 1).all())

    def test_stances_the_body_runs_away_from(self):
        # contacts marked far too long under a moving body: they are shortened step by step (this once failed after the fifth pass)
        n = 120
        for seed in range(40):
            rng = np.random.default_rng(seed)
            q, h = standing(n)
            h[:, 1] -= np.cumsum(np.repeat(rng.uniform(0, 0.10, n // 12), 12))
            h[:, 0] += np.cumsum(np.repeat(rng.uniform(-0.03, 0.03, n // 12), 12))
            q2, h2, feet = footlock(RIG, q, h, np.ones((n, 2, 2), bool), 1.0)
            self.assertTrue(np.isfinite(q2).all() and np.isfinite(h2).all())
            self.assertLess((h - h2)[:, 2].max(), 0.10, seed)


@unittest.skipUnless(os.path.exists(PATH), 'motion library not built')
class Library(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.L = Lib()

    def test_size_below_the_repository_limit(self):
        self.assertLess(os.path.getsize(PATH), 6e6)

    def test_mirror_swaps_the_sides(self):
        L = self.L
        half = L.n // 2
        f = np.random.default_rng(3).integers(0, half, 60)
        a, b = joints(L.q[f], L.hips[f]), joints(L.q[f + half], L.hips[f + half])
        for x, y in (('wrL', 'wrR'), ('kn' + 'R', 'knL'), ('heelL', 'heelR'), ('elR', 'elL')):
            pa, pb = a[x] - a['pelvis'], b[y] - b['pelvis']
            # the mirror image keeps heights and distances between the two sides
            self.assertLess(np.abs(pa[:, 2] - pb[:, 2]).max(), 0.02, (x, y))
            self.assertLess(np.abs(np.linalg.norm(pa, axis=1) - np.linalg.norm(pb, axis=1)).max(), 0.02, (x, y))

    def test_left_is_left_and_knees_bend_forward(self):
        L = self.L
        J = joints(L.q, L.hips)
        lat = J['hipL'] - J['hipR']
        up = np.array([0, 0, 1.0])
        fwd = np.cross(lat, up)
        fwd /= np.linalg.norm(fwd, axis=1, keepdims=True)
        # facing: the ball of the foot is in front of the heel for almost every frame, the nose in front of the head
        self.assertGreater((((J['nose'] - J['head']) * fwd).sum(-1) > 0).mean(), 0.97)
        self.assertGreater((((J['toeL'] - J['heelL']) * fwd).sum(-1) > 0).mean(), 0.95)
        for s in 'LR':
            x = qrot(L.q[:, IX[f'thigh.{s}']], np.broadcast_to([1.0, 0, 0], (L.n, 3)))
            ln = J['an' + s] - J['hip' + s]
            ln /= np.linalg.norm(ln, axis=1, keepdims=True)
            inv = ((J['kn' + s] - J['hip' + s]) * np.cross(ln, x)).sum(-1)
            self.assertLess((inv < -0.02).mean(), 0.001, 'knee ' + s)

    def test_no_capture_flips_left(self):
        L = self.L
        half = L.n // 2
        q = L.q[:half, :21]
        d = np.abs((q[1:] * q[:-1]).sum(-1)).clip(0, 1)
        w = np.degrees(2 * np.arccos(d))
        same = L.clip[1:half] == L.clip[:half - 1]
        self.assertLess((w[same].max(1) > 60).mean(), 0.0006)


@unittest.skipUnless(os.path.exists(BASE) and os.path.exists(PATH), 'V3.3 bake of the benchmark play not present')
class Compile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.td = tempfile.TemporaryDirectory()
        cls.out = []
        for k in (0, 1):
            o = os.path.join(cls.td.name, f'{k}.anim.json')
            subprocess.run([sys.executable, os.path.join(MOTION, 'compile.py'), '--play', os.path.join(REPO, 'template/tactical/plays', PLAY + '.json'), '--base', BASE,
                            '--out', o, '--report', o + '.r.json'], check=True, stdout=subprocess.DEVNULL)
            cls.out.append(o)
        cls.A, cls.V = Anim.load(cls.out[0]), Anim.load(BASE)
        cls.rep = json.load(open(cls.out[0] + '.r.json'))
        cls.M, cls.M33 = slide.play_metrics(cls.A), slide.play_metrics(cls.V)

    @classmethod
    def tearDownClass(cls):
        cls.td.cleanup()

    def test_deterministic(self):
        a, b = (json.load(open(o)) for o in self.out)
        self.assertEqual(a, b)

    def test_contract(self):
        A, V = self.A, self.V
        self.assertEqual((A.n, A.fps, list(A.players)), (V.n, V.fps, list(V.players)))
        for k, p in A.players.items():
            self.assertEqual(p.q.shape, (A.n, len(BONES), 4))
            self.assertTrue(np.isfinite(p.q).all() and np.isfinite(p.hips).all() and np.isfinite(p.cloth).all() and np.isfinite(p.morph).all())
            self.assertEqual((p.rig, p.sc, p.morph_names), (V.players[k].rig, V.players[k].sc, V.players[k].morph_names))
            self.assertTrue(p.tags)
            self.assertTrue((p.feet[:, :, 3] >= 0).all())
        self.assertEqual(A.ball.holder_rle, V.ball.holder_rle)

    def test_on_the_authored_track(self):
        for k, r in self.rep['players'].items():
            self.assertLessEqual(r['path_err_med'], 0.10, k)
            self.assertLessEqual(r['path_err_max'], 0.25, k)

    def test_exact_at_the_pass_and_the_catch(self):
        for i, (f, x) in enumerate(self.V.ball.flight_rle):
            if x is None or not i:
                continue
            h = self.V.ball.holder(f - 1)
            self.assertLess(np.linalg.norm(self.A.players[h].hips[f, :2] - self.V.players[h].hips[f, :2]), 0.02, (f, x, h))

    def test_better_or_equal_than_v33(self):
        a, b = self.M['total'], self.M33['total']
        self.assertEqual((a['slides2'], a['slides4'], a['pops'], a['knee_locked'], a['arm_trunk']), (0, 0, 0, 0, 0))
        self.assertLess(a['pen_max'], 0.012)
        self.assertLessEqual(a['palm_ball_p90'], b['palm_ball_p90'] + 0.001)


if __name__ == '__main__':
    unittest.main()
