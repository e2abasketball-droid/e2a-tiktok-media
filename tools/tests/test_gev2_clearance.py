"""E2A Graphics Engine V2 - clearance (tools/gev2/motion/clearance.py): a hand that hangs inside the shorts must come out, smoothly and by turning the
whole arm; frames and arms without a conflict stay bit for bit; a hand on the ball is never moved. Needs only files of the repository.

    python3 -m unittest tools.tests.test_gev2_clearance"""
import os
import sys
import unittest

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path[:0] = [os.path.join(REPO, 'tools', 'gev2', 'motion'), os.path.join(REPO, 'tools', 'gev2'), os.path.join(REPO, 'tools')]
import clearance as C  # noqa: E402
from anim import Anim, BallAnim, PlayerAnim, Rig  # noqa: E402
from mx import smooth01  # noqa: E402

RIG = 'template/public/gev2/athletes/a4-alero.rig.json'


def hanging(n=48):
    """one player in the rest pose; his arms come down from the side, the right one until the hand is deep in the shorts, the left one stays outside"""
    rig = Rig.get(os.path.join(REPO, RIG))
    q, hips = np.repeat(rig.R[None], n, 0).astype(float), np.repeat(rig.fk(rig.R[None], np.zeros((1, 3)), 1.0)[:, 0], n, 0) + [0, 0, 1.18]
    names, k = list(rig.names), smooth01(np.clip((np.arange(n) - 6) / 18.0, 0, 1))
    side = {s: np.sign(rig.fk(rig.R[None], np.zeros((1, 3)), 1.0)[0, names.index(f'hand.{s}'), 0]) for s in 'LR'}

    def anim(a):
        w = np.zeros((n, 3)); w[:, 1] = side['R'] * np.radians(a) * k
        v = np.zeros((n, 3)); v[:, 1] = side['L'] * np.radians(20) * k
        return Anim('test', 60, n / 60, {'O3': PlayerAnim('O', RIG, 1.0, C.turned(C.turned(q, w, 'R', names), v, 'L', names), hips)}, BallAnim(np.tile([9.0, 9.0, 0.12], (n, 1)), [[0, None]], [[0, None]]))
    for a in range(30, 90, 3):
        A = anim(a)
        if C.measure(A)['O3'][-1, 1] > 0.03:
            return A
    raise AssertionError('the arm never reached the shorts')


class Clearance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.A = hanging(); cls.q0 = cls.A.players['O3'].q.copy(); cls.names = list(cls.A.bones)

    def test_comes_out_smoothly(self):
        A, rep = hanging(), {}
        before = C.measure(A)['O3']; C.apply(A, report=rep); after, q = C.measure(A)['O3'], A.players['O3'].q
        self.assertGreater(before[-1, 1], 0.03)
        self.assertLess(after.max(), 0.005, rep)
        self.assertLess(rep['largest_turn_deg'], np.degrees(C.MAXTURN) + 0.1)
        i = self.names.index('upperarm.R'); d = 2 * np.degrees(np.arccos(np.clip(np.abs((q[:, i] * self.q0[:, i]).sum(-1)), 0, 1)))
        self.assertLess(np.abs(np.diff(d, 2)).max(), 1.5)                                                    # degrees per frame squared: no pop
        self.assertTrue(np.array_equal(q[0], self.q0[0]))                                                     # no conflict there: untouched
        k = [j for j, b in enumerate(self.names) if not b.endswith('.R') or not b.startswith(tuple(C.ARMBONES))]
        self.assertTrue(np.array_equal(q[:, k], self.q0[:, k]))                                               # only the bones of the right arm

    def test_ball_hand_stays(self):
        A, keep = hanging(), C.ball_weight
        try:
            C.ball_weight = lambda A, pid, n: np.ones((n, 2))
            C.apply(A)
        finally:
            C.ball_weight = keep
        self.assertTrue(np.array_equal(A.players['O3'].q, self.q0))


if __name__ == '__main__':
    unittest.main()
