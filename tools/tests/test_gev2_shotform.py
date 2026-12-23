"""The jump shot of tools/gev2/motion/shotform.py: one hand shoots, the other one guides.
    python3 -m pytest -q tools/tests/test_gev2_shotform.py
Reads the bodies of GEV2_ANIM (default /tmp/gev2/anim) and shapes a copy in memory; nothing is written. Without the bodies only the small tests run."""
import json
import os
import sys
import unittest

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path[:0] = [os.path.join(REPO, 'tools', 'gev2', 'motion'), os.path.join(REPO, 'tools', 'gev2')]
import shotform as S  # noqa: E402
from anim import Anim, Rig, qconj, qmul, qrot  # noqa: E402
from engine import IX, fk  # noqa: E402

ANIM = os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')
PLAYS = [p for p in ('gev2-hammer', 'gev2-iso', 'hammer-a-skip-ss') if os.path.exists(os.path.join(ANIM, p + '.anim.json'))]
_cache = {}


def load(p):
    if p not in _cache:
        with open(os.path.join(REPO, 'template', 'tactical', 'plays', p + '.json')) as f:
            play = json.load(f)
        A, B = (Anim.load(os.path.join(ANIM, p + '.anim.json')) for _ in 'ab')
        _cache[p] = (A, B, play, S.shotform(B, play))
    return _cache[p]


def body(A, who):
    p = A.players[who]
    rig = Rig.get(p.rig)
    qc = qmul(p.q, np.broadcast_to(qconj(rig.R), p.q.shape))
    return rig, qc, fk(rig, qc, p.hips, p.sc), p.sc


def flight(A, t0):
    return next(i for i, s in A.ball.state_rle if s == 'shot' and i >= t0 * S.FPS - 1.5)


class Curves(unittest.TestCase):
    def test_the_extension_ends_with_the_place_and_the_speed_of_the_flight(self):
        a, va, b, vb = (np.array(v, float) for v in ([0, 0, 2.0], [0, 0, 0.5], [0.3, 0, 2.5], [3, 0, 5]))
        T = 0.15
        x = S.hermite(a, va, b, vb, T, np.array([0.0, 1.0 - 1e-6, 1.0]))
        self.assertLess(np.abs(x[0] - a).max(), 1e-9)
        self.assertLess(np.abs(x[2] - b).max(), 1e-9)
        self.assertLess(np.abs((x[2] - x[1]) / (1e-6 * T) - vb).max(), 0.01)

    def test_three_styles_are_three_shots(self):
        k = [tuple(np.ravel([v for v in s.values() if not isinstance(v, str)][0])) + (s['push'], s['stop'], s['hold']) for s in S.STYLES.values()]
        self.assertEqual(len(set(k)), 3)
        self.assertGreater(S.STYLES['high']['set'][1], S.STYLES['pocket']['set'][1] + 0.08)       # a pull-up starts higher than a catch and shoot


@unittest.skipUnless(PLAYS, 'no baked bodies')
class Form(unittest.TestCase):
    def test_only_the_shooter_and_the_ball_in_his_hands_change(self):
        for p in PLAYS:
            A, B, play, rep = load(p)
            self.assertTrue(rep, p)
            who, fr = rep[0]['who'], flight(A, rep[0]['t'])
            self.assertEqual(float(np.abs(A.ball.pos[fr:] - B.ball.pos[fr:]).max()), 0.0, p + ': the flight is not ours')
            caught = max(i for i, x in A.ball.state_rle if i < fr and x not in ('reception', 'controlled'))      # start of the last pass or bounce before the shot
            caught = min(i for i, x in A.ball.state_rle if i > caught)
            own = max(fr - 34, caught)
            self.assertEqual(float(np.abs(A.ball.pos[:own] - B.ball.pos[:own]).max()), 0.0, p + ': a pass in the air is not ours')
            for k in A.players:
                self.assertEqual(float(np.abs(A.players[k].hips - B.players[k].hips).max()), 0.0, k)
                if k != who:
                    self.assertEqual(float(np.abs(A.players[k].q - B.players[k].q).max()), 0.0, k)
            legs = [IX[f'{b}.{s}'] for b in ('thigh', 'shin', 'foot') for s in 'LR']
            self.assertEqual(float(np.abs(A.players[who].q[:, legs] - B.players[who].q[:, legs]).max()), 0.0, p + ': feet')

    def test_one_hand_shoots_the_other_one_guides(self):
        for p in PLAYS:
            A, B, play, rep = load(p)
            who, side, fr = rep[0]['who'], rep[0]['hand'], flight(A, rep[0]['t'])
            off = 'L' if side == 'R' else 'R'
            rig, qc, P, sc = body(B, who)
            X = B.ball.pos
            d = S.unit((S.RIM - X[fr]) * [1, 1, 0])
            lat = np.array([d[1], -d[0], 0.0]) * (1 if side == 'R' else -1)
            palm = {s: S.palm_of(rig, qc, P, sc, s) for s in 'LR'}
            gap = {s: np.linalg.norm(palm[s] - X, axis=1) for s in 'LR'}
            self.assertLess(gap[side][fr - 12:fr].max(), 0.15, p + ': the shooting hand stays on the ball')
            self.assertGreater(gap[off][fr + 2], gap[side][fr + 2] + 0.05, p + ': the guide hand is off first')
            s6 = S.unit(palm[off][fr - 8] - X[fr - 8])
            self.assertGreater(-(s6 @ lat), 0.9, p + ': the guide hand is on the side of the ball')
            self.assertGreater((X[fr - 6] - palm[side][fr - 6]) @ (d + S.UP), 0.05, p + ': the shooting hand is behind and under it')
            elbow = (P[:, IX[f'forearm.{side}']] - X) @ lat
            self.assertLess(np.abs(elbow[fr - 10:fr]).max(), 0.17, p + ': the elbow is under the ball')
            n = qrot(qc[:, IX[f'hand.{side}']], np.broadcast_to(np.asarray(S.REST[f'hand.{side}'][1], float), (len(X), 3)))
            self.assertLess(n[fr + 8:fr + 16, 2].mean(), -0.9, p + ': the wrist drops')
            up, fo = (P[:, IX[f'{a}.{side}']] - P[:, IX[f'{b}.{side}']] for a, b in (('upperarm', 'forearm'), ('hand', 'forearm')))
            ang = np.degrees(np.arccos(np.clip((S.unit(up) * S.unit(fo)).sum(1), -1, 1)))
            self.assertGreater(ang[fr + 6:fr + 16].min(), 145, p + ': the arm stays long')
            self.assertLess(ang[fr - 8], 95, p + ': the set point is bent')

    def test_eyes_on_the_ring(self):
        for p in PLAYS:
            A, B, play, rep = load(p)
            who, fr = rep[0]['who'], flight(A, rep[0]['t'])
            rig, qc, P, sc = body(B, who)
            g = S.RIM - P[:, IX['head']]
            off = np.degrees(np.abs(S.wrap(S.yaw_of(qc[:, IX['head']]) - np.arctan2(g[:, 1], g[:, 0]))))
            self.assertLess(off[fr - 7:fr + 8].max(), 6, p)

    def test_same_result_twice(self):
        p = PLAYS[0]
        A, B, play, rep = load(p)
        C = Anim.load(os.path.join(ANIM, p + '.anim.json'))
        S.shotform(C, play)
        self.assertEqual(float(np.abs(C.players[rep[0]['who']].q - B.players[rep[0]['who']].q).max()), 0.0)


if __name__ == '__main__':
    unittest.main()
