#!/usr/bin/env python3
"""E2A Graphics Engine V2.1: rules of the film "Motion and Ball Test" (tools/gev2/pieces/motion21.py): length, beats, real speed, labels, figures out of the bodies.
  GEV2_ANIM=<folder of the bodies> python3 -m pytest -q tools/tests/test_gev2_motion21.py     no browser, about 5 s
The rules of the labels are tested without files; the cases of the film read the baked bodies of four plays (GEV2_ANIM, default /tmp/gev2/anim) and are skipped without them."""
import copy
import os
import pathlib
import re
import sys
import types
import unittest

import numpy as np

R = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / 'tools/gev2'), str(R / 'tools')]
from gev2.pieces import motion21 as M  # noqa: E402

ANIM = os.environ.get('GEV2_ANIM', '/tmp/gev2/anim').split(':')
HAVE = all(any((pathlib.Path(d) / f'{p}.anim.json').exists() for d in ANIM) for p in (M.LAB, M.ISO, M.ROT, M.DUNK))


def scene(ball, seconds=3.0):
    """one shot with a camera that stands still 10 m in front of a man whose head is in the middle of the picture; `ball(t)` = place of the ball"""
    n = int(seconds * 30) + 1
    t = np.arange(n) / 30
    body = types.SimpleNamespace(i=lambda x: min(n - 1, int(round(x * 30))), X=np.array([ball(x) for x in t]), J={'O1': {'head': np.tile([0.0, 8.0, 1.8], (n, 1))}}, hands={}, touch_man=lambda f: None)
    rig = {'type': 'orbit', 'target': [0, 8, 1.8], 'dist': 10, 'pitch': 88, 'yaw': 0, 'fov': 36}
    E = {'shots': [{'duration': seconds, 'time': [[0, 0], [seconds, seconds]], 'camera': [{'at': round(k / 30, 4), 'rig': rig} for k in range(n)]}],
         'layers': [{'type': 'hook', 't0': 0.03, 't1': seconds - 0.06, 'args': {'lines': ['Drive, shot', 'jump 50 cm']}}]}
    return E, [{'name': 'x', 'play': 'p'}], {'p': body}


class Labels(unittest.TestCase):
    def test_label_stays_while_its_corner_is_free(self):
        E, S, P = scene(lambda t: (0, 8, 1))
        self.assertEqual(M.quiet(E, S, P), [])
        self.assertEqual(E['layers'][0]['t1'], 2.94)

    def test_label_leaves_before_the_ball_comes(self):
        def ball(t):                                                      # after 2 s it flies through the upper left corner of the picture
            return (0, 8, 1) if t < 2 else (1.0 + 0.4 * (t - 2), 8, 3.9)
        E, S, P = scene(ball)
        corner = M.seen(E['shots'][0]['camera'][0]['rig'], ball(2.2))
        self.assertTrue(corner[0] < 0.4 and 0.12 < corner[1] < 0.24, corner)      # the test itself: this IS the place of the label
        said = M.quiet(E, S, P)
        self.assertEqual(len(said), 1)
        self.assertIn('ball', said[0])
        self.assertLess(E['layers'][0]['t1'], 2.0)

    def test_a_label_that_gets_too_short_is_said(self):
        E, S, P = scene(lambda t: (0, 8, 1) if t < 0.8 else (1.0, 8, 3.9))
        self.assertIn('SHORT', M.quiet(E, S, P)[0])

    def test_a_label_whose_corner_is_never_free_is_left_out(self):
        E, S, P = scene(lambda t: (1.0, 8, 3.9))
        self.assertIn('LEFT OUT', M.quiet(E, S, P)[0])
        self.assertEqual(E['layers'], [])


@unittest.skipUnless(HAVE, 'needs the baked bodies (GEV2_ANIM)')
class Film(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.P = {k: M.Bodies(k) for k in (M.LAB, M.ISO, M.ROT, M.DUNK)}
        cls.E, cls.S = M.build(cls.P)

    def test_length_beats_and_music(self):
        total = sum(s['duration'] for s in self.E['shots'])
        self.assertTrue(34 <= total <= 40, total)
        at = 0.0
        for s in self.E['shots']:
            self.assertLess(abs(at / M.BEAT * 2 - round(at / M.BEAT * 2)) * M.BEAT / 2, 0.6 / M.FPS)      # every cut on a beat or a half beat, within a frame
            at += s['duration']
        self.assertEqual([a['src'].split('/')[0] for a in self.E['audio']], ['music'])      # no ball, no shoe, no voice

    def test_real_speed(self):
        film = sum(s['duration'] for s in self.E['shots'] if not s.get('still'))
        real = sum(s['duration'] for s, q in zip(self.E['shots'], self.S) if q['speed'] == 1)
        self.assertGreaterEqual(real / film, 0.7)
        for s, q in zip(self.E['shots'], self.S):
            (c0, t0), (c1, t1) = s['time']
            self.assertAlmostEqual((t1 - t0) / (c1 - c0), q['speed'], delta=0.01)
            self.assertTrue(q['speed'] == 1 or 0.25 <= q['speed'] <= 0.4)

    def test_shown_again_only_with_a_mark(self):
        seen, at = [], 0.0
        for s, q in zip(self.E['shots'], self.S):
            a, b = s['time'][0][1], s['time'][1][1]
            twice = any(p == q['play'] and min(b, y) - max(a, x) > 0.12 for p, x, y in seen)
            mark = [y for y in self.E['layers'] if y['type'] == 'replay' and at <= y['t0'] < at + s['duration']]
            self.assertEqual(twice, bool(mark), q['name'])
            seen.append((q['play'], a, b))
            at += s['duration']

    def test_net_and_dunk_on_the_hits_of_the_music(self):
        for name, play, beat in (('drive', M.LAB, 32), ('dunk', M.DUNK, 64)):
            q = next(x for x in self.S if x['name'] == name)
            at = q['beats'][0] * M.BEAT + (self.P[play].when('make') - q['t0'])
            self.assertAlmostEqual(at, beat * M.BEAT, delta=0.04)

    def test_no_cut_while_the_ball_is_in_the_air(self):
        for q in self.S[:-1]:
            if q['play'] == M.ROT or q['name'] == 'screen':
                end, fly = q['t0'] + (q['beats'][1] - q['beats'][0]) * M.BEAT * q['speed'], 0.0
                e = [x for x in self.P[q['play']].events if x['t'] <= end]
                fly = e and e[-1]['k'] == 'release'
                self.assertFalse(fly, f"{q['name']} ends at {end:.2f} with the ball in the air")

    def test_labels_are_short_and_figures_have_units(self):
        for y in self.E['layers']:
            if y['type'] == 'hook':
                n = y['args']['lines']
                self.assertTrue(len(n) <= 2 and M.wide(max(n, key=M.wide)) * M.SIZE < 720, n)
                self.assertGreaterEqual(0.859 * y['args']['size'], 56)
                if len(n) == 2:
                    self.assertRegex(n[1], r'\d(\.\d+)?( ?(s|m|cm|m/s)\b|°)')

    def test_figures_come_from_the_bodies(self):
        P = dict(self.P)
        lab = P[M.LAB] = copy.copy(P[M.LAB])
        lab.J = {w: {k: v.copy() for k, v in J.items()} for w, J in lab.J.items()}
        a = lab.i(lab.marks['shot.release'])
        for k in lab.J['O1']:                                       # the whole man 20 cm higher: the jump is the rise of the body, not of the feet
            lab.J['O1'][k][a - 10:a + 14, 2] += 0.2
        fig = lambda S: int(re.search(r'\d+', next(q for q in S if q['name'] == 'drive')['figure'])[0])  # noqa: E731
        self.assertAlmostEqual(fig(M.plan(P)) - fig(self.S), 20, delta=1)
        lab.J['O1']['pelvis'][:, :2] *= 0.5
        self.assertNotEqual(next(q for q in M.plan(P) if q['name'] == 'run')['figure'], next(q for q in self.S if q['name'] == 'run')['figure'])

    def test_closing_card(self):
        self.assertLessEqual(self.E['shots'][-1]['duration'], 1.5)
        self.assertEqual([y['type'] for y in self.E['layers']].count('closing'), 1)


if __name__ == '__main__':
    unittest.main()
