#!/usr/bin/env python3
"""Tests of the generator of the tactical piece (tools/gev2/pieces/tactical.py). Need the baked animations (GEV2_ANIM, default /tmp/gev2/anim); without them
they are skipped.   python3 tools/tests/test_gev2_tactical.py"""
import json
import math
import os
import re
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'gev2', 'pieces'))
import tactical as T  # noqa: E402

ANIM = os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')
PLAYS = [p for p in T.LESSON if os.path.exists(f'{ANIM}/{p}.anim.json')]


def clip_of(take, play):
    """second of the shot in which the play reaches this moment"""
    K = take['time']
    for (a, p), (b, q) in zip(K, K[1:]):
        if p <= play <= q:
            return a + (b - a) * (play - p) / max(1e-9, q - p)
    raise AssertionError(play)


@unittest.skipUnless(PLAYS, 'no baked animation')
class Tactical(unittest.TestCase):
    def setUp(self):
        self.S = {p: T.Story(p, ANIM) for p in PLAYS}
        self.E = {p: T.Piece(s).edit() for p, s in self.S.items()}

    def test_length_beats_and_music(self):
        for p, e in self.E.items():
            self.assertTrue(17 <= sum(x['duration'] for x in e['shots']) <= 20, p)
            s, take, t0 = self.S[p], e['shots'][1], e['shots'][0]['duration']
            for name, play in (('first pass', s.first['t0']), ('last pass', s.last['t0']), ('basket', s.make)):
                beat = (t0 + clip_of(take, play)) / T.MUSIC['beat']
                self.assertLess(abs(beat - round(beat)), 0.02, f'{p}: {name} on beat {beat:.2f}')

    def test_words_are_measured(self):
        s = self.S.get('gev2-rotation')
        if not s:
            self.skipTest('no rotation play')
        intel = s.help['geometry'].get('left_m')
        left = math.dist(s.at(s.helper, s.t_freeze), s.at(s.open_man, s.t_freeze))
        self.assertLess(abs(left - intel), 0.15, 'distance to his man: drawn bodies against the intelligence')
        self.assertEqual([(c['d'], c['o']) for c in s.chasers], [('X3', 'O4'), ('X4', 'O3')])
        # the metres on the floor are measured live by the painter between the drawn bodies: helper to his man, first and second rotation
        run = [(f['args']['d'], f['args']['o']) for f in self.E['gev2-rotation']['shots'][1]['floor'] if f['painter'] == 'chase']
        self.assertEqual(run, [('X4', 'O4'), ('X3', 'O4'), ('X4', 'O3')])
        for c in s.chasers:
            self.assertLess(abs(math.dist(s.at(c['d'], c['t0']), s.at(c['o'], c['t0'])) - c['m']), 0.3, c['d'])   # feet of a running man against his hips

    def test_numbers_stand_beside_bodies_and_inside_the_picture(self):
        for p, e in self.E.items():
            s, x = self.S[p], e['shots'][1]
            for f in x['floor']:
                if f['painter'] != 'chase':
                    continue
                clip = f['clip'][0] + 0.4                                        # the moment the eye arrives
                r, t = x['camera'][int(round(clip * 30))]['rig'], T.play_at(x['time'], clip)
                x0, y0, x1, y1 = T.figure(s, r, t, f['args']['d'], f['args']['o'], f['args']['size'], f['args']['side'], f['args']['u'])
                self.assertTrue(x0 > 0 and x1 < 1 and y1 < 0.8, f'{p}: {f["args"]["d"]} figure at {x0:.2f}..{x1:.2f}, {y1:.2f}')

    def test_the_rim_never_leaves_the_picture(self):
        """one take from behind the attacker round to the weak side: the direction of the attack is always there; feet stay above the subtitle"""
        for p, e in self.E.items():
            s, x = self.S[p], e['shots'][1]
            for k in range(0, len(x['camera']), 3):
                r, c = x['camera'][k]['rig'], x['camera'][k]['at']
                x0, y0, x1, y1 = T.bounds(r, T.RIM)
                self.assertTrue(x0 > 0.05 and x1 < 0.95 and y0 > 0.05 and y1 < 0.5, f'{p}: rim at {x0:.2f}..{x1:.2f}, {y0:.2f} at {c:.2f} s')
                t = T.play_at(x['time'], c)
                for q in x['cam']['essential']:
                    if q['t0'] <= t <= q['t1']:
                        self.assertLess(max(T.bounds(r, s.body(i, t))[3] for i in q['ids']), 0.765, f'{p}: feet in the subtitle at {c:.2f} s')

    def test_the_seconds_stand_alone(self):
        """clear of the app buttons and of the subtitle, and no line of text is on while they run"""
        src = open(f'{ROOT}/template/src/gev2/vfx/painters.ts').read()
        self.assertIn('(0.92 + h / 2) * Math.cos(z) + 0.12 * Math.abs(Math.sin(z))', src, 'generator and painter use one formula')
        self.assertIn('(0.8 + 1.25 * h) * Math.sin(z)', src)
        for p, e in self.E.items():
            s, x, t0 = self.S[p], e['shots'][1], e['shots'][0]['duration']
            f = next(f for f in x['floor'] if f['painter'] == 'contestClock')
            for k in range(5):
                c = f['clip'][0] + 0.2 + (f['clip'][1] - f['clip'][0] - 0.3) * k / 4
                x0, _, x1, y1 = T.seconds(s, x['camera'][int(round(c * 30))]['rig'], T.play_at(x['time'], c), f['args']['id'], f['args']['size'], f['args']['side'])
                self.assertTrue(x0 > 0.03 and x1 < 0.9 and y1 < 0.86, f'{p}: seconds at {x0:.2f}..{x1:.2f}, {y1:.2f}')
            cues = next(q for q in e['layers'] if q['type'] == 'subtitles')['args']['cues']
            on = [q['text'] for q in cues if q['t0'] < t0 + f['clip'][1] - 0.1 and q['t1'] > t0 + f['clip'][0] + 0.1]
            self.assertEqual(on, [], p)

    def test_titles_fit(self):
        for p, e in self.E.items():
            for q in e['layers']:
                if q['type'] == 'hook':
                    size = q['args']['size']
                    self.assertTrue(110 < size <= 176, f'{p}: {q["args"]["lines"]} at {size}')
                    self.assertGreaterEqual(T.title(q['args']['lines']), size)

    def test_at_most_two_ideas(self):
        for p, e in self.E.items():
            for x in e['shots']:
                I = [f for f in x.get('floor', []) if f['painter'] != 'playerRing']
                for k in range(int(x['duration'] * 30)):
                    on = [f['painter'] for f in I if f['clip'][0] + 0.1 <= k / 30 <= f['clip'][1] - 0.1]
                    self.assertLessEqual(len(on), 2, f'{p}: {on}')

    def test_nobody_is_covered_by_time(self):
        for p, e in self.E.items():
            for x in e['shots']:
                K = x['time']
                self.assertTrue(all(b[0] > a[0] and b[1] >= a[1] for a, b in zip(K, K[1:])), f'{p}: time runs backwards')

    def test_the_exporter_decides_the_quality(self):
        """a tier the engine does not know stops the browser, a tier in a shot beats the preset"""
        names = re.search(r"TIERS: Record<([^,]+), Tier>", open(f'{ROOT}/template/src/gev2/post.ts').read())[1]
        for p, e in self.E.items():
            self.assertNotIn('tier', e)
            self.assertFalse([x for x in e['shots'] if 'tier' in x], p)
            self.assertIn(f"'{T.Piece(self.S[p], tier='PRODUCTION').edit()['tier']}'", names)

    def test_deterministic(self):
        for p, s in self.S.items():
            self.assertEqual(json.dumps(T.Piece(T.Story(p, ANIM)).edit()), json.dumps(self.E[p]))


if __name__ == '__main__':
    unittest.main()
