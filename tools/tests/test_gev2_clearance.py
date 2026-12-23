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
from mx import between, qconj, qmul, qrot, smooth01, unit  # noqa: E402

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


def screener(n=30):
    """one player who stands with crossed arms, the wrists 5 cm apart and too deep in the jersey (a set screen)"""
    A = hanging(n); p, S = A.players['O3'], C.Suit.of('O3')
    p.q = np.repeat(p.q[:1], n, 0)
    P, names, at = S.rig.fk(p.q[:1], p.hips[:1], 1.0)[0], list(A.bones), p.hips[0] - S.rig.head[0]
    v = S.cloth[0]['v'] + at
    front = v[np.abs(v[:, 2] - P[0, 2] - 0.06) < 0.03, 1].min()
    for s in 'LR':
        b = [names.index(f'{x}.{s}') for x in ('upperarm', 'forearm', 'hand')]
        (s0, e, w), out = P[b], np.sign(P[b[2], 0])
        T, a, c = np.array([-0.025 * out, front + 0.05, P[0, 2] + 0.06]), np.linalg.norm(e - s0), np.linalg.norm(w - e)
        u, l = unit(T - s0), np.linalg.norm(T - s0)
        k, pole = (a * a + l * l - c * c) / (2 * a * l), np.array([out, 0.4, 0.0])
        e2 = s0 + u * a * k + unit(pole - u * (pole @ u)) * a * np.sqrt(1 - k * k)
        for j, x, y in ((b[0], e - s0, e2 - s0), (b[1], w - e, T - e2)):
            p.q[:, j] = qmul(between(x[None], y[None]), p.q[:, j])
    return A


class Skinning(unittest.TestCase):
    def test_one_matrix_per_vertex_is_the_plain_sum_over_the_bones(self):
        S, p = C.Suit.of('O3'), hanging().players['O3']
        rig, q, hips, sc, n = S.rig, p.q[::8], p.hips[::8], p.sc, len(p.q[::8])
        for part in (S.cloth[1], S.arm['R'], S.few['L']):
            w = {k: np.linspace(0, 0.8, n) for k in part['mo']}
            x = np.broadcast_to(part['v'][None] + sum(w[k][:, None, None] * d[None] for k, d in part['mo'].items()), (n, len(part['v']), 3))
            P, D = rig.fk(q, hips, sc), qmul(q, np.broadcast_to(qconj(rig.R), q.shape))
            v, m = np.zeros_like(x), np.zeros_like(x)
            for j, k in zip(part['j'].T, part['w'].T):
                v = v + k[None, :, None] * (P[:, j] + qrot(D[:, j], (x - rig.head[j][None]) * sc))
                m = m + k[None, :, None] * qrot(D[:, j], np.broadcast_to(part['n'], x.shape))
            got, normal = C.skin(part, rig, q, hips, sc, w, True)
            self.assertLess(np.abs(got - v).max(), 1e-12)
            self.assertLess(np.abs(normal - unit(m)).max(), 1e-12)
            some = C.skin(part, rig, q[2:4], hips[2:4], sc, {k: x[2:4] for k, x in w.items()})
            self.assertLess(np.abs(some - v[2:4]).max(), 1e-12)                 # a part of the frames is posed like the whole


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
        p, I = A.players['O3'], [list(A.bones).index(b) for b in ('upperarm.L', 'forearm.L', 'upperarm.R', 'forearm.R')]
        rest = np.setdiff1d(np.arange(p.q.shape[1]), I)
        self.assertTrue(np.array_equal(p.q[:, rest], self.q0[:, rest]))                                      # palm, fingers and body: bit for bit
        rig = C.Rig.get(p.rig)
        a, b = (rig.fk(q, p.hips, p.sc)[:, [rig.index[f'hand.{s}'] for s in 'LR']] for q in (p.q, self.q0))
        self.assertLess(np.abs(a - b).max(), 1e-6)                                                           # and the wrist does not move: only the elbow goes round

    def test_crossed_arms_stay_crossed(self):
        A, rep, k = screener(), {}, [self.names.index(f'hand.{s}') for s in 'LR']
        gap = lambda: np.linalg.norm(np.diff(C.Suit.of('O3').rig.fk(A.players['O3'].q, A.players['O3'].hips, 1.0)[:, k], axis=1)[:, 0], axis=1)      # noqa: E731
        before, g = C.measure(A)['O3'].max(), gap(); C.apply(A, report=rep)
        self.assertGreater(before, 0.02)
        self.assertLess(C.measure(A)['O3'].max(), before)                                                    # further out
        self.assertLess(rep['largest_turn_deg'], np.degrees(C.FOLDTURN) + 0.1)                                # a little, not one arm straight ahead
        self.assertLess(gap().max(), g.max() + 0.05)


if __name__ == '__main__':
    unittest.main()
