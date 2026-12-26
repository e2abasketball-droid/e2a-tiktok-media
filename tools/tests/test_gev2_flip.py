"""The same play to the other side (tools/gev2/motion/flip.py) and the story variants that use it (tools/gev2/pieces/reads.py)."""
import json
import os
import sys
import unittest

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools', 'gev2', 'motion'), os.path.join(ROOT, 'tools')]
import flip as F  # noqa: E402
from anim import BONES, Anim, BallAnim, PlayerAnim, Rig, qmul, qnorm  # noqa: E402
from gev2.pieces import reads as R  # noqa: E402

STORIES = os.path.join(ROOT, 'tools', 'gev2', 'pieces', 'stories')
MIRROR = np.array([-1.0, 1.0, 1.0])


def bodies(n=12, seed=3):
    """two men in invented poses: every bone turned at random from its rest"""
    g, P = np.random.default_rng(seed), {}
    for pid, team, rig in (('O1', 'O', 'e2a-off-v32'), ('X1', 'X', 'e2a-def-v32')):
        r = Rig.get(rig)
        q = qnorm(np.concatenate([0.4 * g.normal(size=(n, len(BONES), 3)), np.ones((n, len(BONES), 1))], -1))
        P[pid] = PlayerAnim(team, rig, 0.9, qmul(q, np.broadcast_to(r.R, (n, *r.R.shape))), g.normal(size=(n, 3)), g.normal(size=(n, 2, 4)), None, g.random((2, n)), ['knee.L', 'knee.R'], 't', [[0, 'slide:R'], [4, 'idle']],
                            {'grip.L': g.random(n), 'grip.R': g.random(n)})
    ball = BallAnim(g.normal(size=(n, 3)), [[0, 'O1']], [[0, None]], None, qnorm(g.normal(size=(n, 4))))
    return Anim('p', 60, n / 60, P, ball, extra={'ball': {'touch': [[0, 'R'], [3, ''], [5, 'LR']], 'events': [{'k': 'bounce', 't': 0.1, 'who': 'O1', 'p': [1.5, 2.0, 0.12]}], 'net': {'t': 1.0, 'v': [0.9, -1.0, -3.0]}}})


class Mirror(unittest.TestCase):
    def test_every_joint_is_the_mirror_of_the_joint_of_the_other_side(self):
        A, B = bodies(), F.flip(bodies())
        for pid in A.players:
            J, K = A.joints(pid), B.joints(pid)
            for k in J:
                o = k[:-1] + {'L': 'R', 'R': 'L'}[k[-1]] if k[-1] in 'LR' else k
                self.assertLess(np.abs(J[k] * MIRROR - K[o]).max(), 1e-3, f'{pid} {k}')      # the rig files are rounded to a tenth of a millimetre
        self.assertLess(np.abs(A.ball.pos * MIRROR - B.ball.pos).max(), 1e-9)

    def test_twice_is_the_same_play_again(self):
        A, B = bodies(), F.flip(F.flip(bodies()))
        for pid in A.players:
            a, b = A.players[pid], B.players[pid]
            for x, y in ((a.q, b.q), (a.hips, b.hips), (a.feet, b.feet), (a.morph, b.morph), (a.hands['grip.L'], b.hands['grip.L'])):
                self.assertLess(np.abs(x - y).max(), 1e-12)
            self.assertEqual(a.tags, b.tags)
        self.assertEqual(A.extra, B.extra)

    def test_hands_and_words_change_side(self):
        B = F.flip(bodies())
        self.assertEqual(B.extra['ball']['touch'], [[0, 'L'], [3, ''], [5, 'LR']])
        self.assertEqual(B.extra['ball']['events'][0]['p'][0], -1.5)
        self.assertEqual(B.players['O1'].tags[0][1], 'slide:L')

    def test_a_play_of_the_repository(self):
        with open(os.path.join(ROOT, 'template', 'tactical', 'plays', 'gev2-z212-cut.json')) as f:
            p = json.load(f)
        q = F.flip_play(p)
        self.assertEqual(q['id'], 'gev2-z212-cut-flip')
        for i, T in p['tracks'].items():
            self.assertEqual([[t, -x, y] for t, x, y in T], [[t, x, y] for t, x, y in q['tracks'][i]])
        self.assertEqual([b.get('hand') for b in q['ball']], [-b['hand'] if 'hand' in b else None for b in p['ball']])
        self.assertEqual(q['marks'], p['marks'])
        self.assertEqual(q['zone']['areas']['X1'], 'top right')
        self.assertEqual([b.get('from') for b in q['ball']], [b.get('from') for b in p['ball']])                 # names and seconds stay


class Variants(unittest.TestCase):
    def test_the_trial_is_the_same_story_to_the_other_side(self):
        base, words = R.load(os.path.join(STORIES, 'zone-212-two-screens.json'))
        trial, other = R.load(os.path.join(STORIES, 'zone-212-two-screens-trial.json'))
        self.assertEqual([r['play'] + '-flip' for r in base['reads']], [r['play'] for r in trial['reads']])
        self.assertEqual(trial['side'], -base['side'])
        self.assertEqual([r['title'] for r in base['reads']], [r['title'] for r in trial['reads']])
        self.assertEqual(list(trial['cut']), R.order(3, 'answers'))
        body = [w['word'] for w in words][13:]
        self.assertEqual([w['word'] for w in other][-len(body):], body)                                          # one take: only the first sentence is another one

    def test_a_variant_without_these_keys_is_what_it_was(self):
        base, _ = R.load(os.path.join(STORIES, 'zone-212-two-screens.json'))
        v2, _ = R.load(os.path.join(STORIES, 'zone-212-two-screens-v2.json'))
        self.assertEqual(base['reads'], v2['reads'])
        self.assertEqual(base['cut'], v2['cut'])
        self.assertEqual(list(base['cut']), R.order(3))


if __name__ == '__main__':
    unittest.main()
