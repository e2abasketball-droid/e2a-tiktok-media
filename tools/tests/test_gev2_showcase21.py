#!/usr/bin/env python3
"""The film "Realism Showcase" of V2.1 keeps the rules that every film of the engine keeps. Run: python3 tools/tests/test_gev2_showcase21.py
Needs the V2.1 bodies in $GEV2_ANIM (default /tmp/gev2/w5/anim) and the tables of the benchmark in $GEV2_BENCH; without them only the parts that need no body run."""
import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / 'tools/gev2/pieces'))
ANIM = Path(os.environ.get('GEV2_ANIM', '/tmp/gev2/w5/anim'))
BENCH = Path(os.environ.get('GEV2_BENCH', '/tmp/gev2/w5/bench'))
PLAYS = ('gev2-spain-dunk-b', 'gev2-rotation-b', 'gev2-iso-b', 'gev2-hammer', 'gev2-zone23', 'gev2-lineup-five', 'gev2-lab-ball')
READY = all((ANIM / f'{p}.anim.json').exists() for p in PLAYS) and all((BENCH / f'{q}.{e}').exists() for q in ('before', 'after') for e in ('json', 'scenes.json'))


class Tools(unittest.TestCase):
    def test_words_without_a_font_file(self):
        """V2 and V2.1 are as high as asked, and the inside of the letters is open"""
        from showcase21 import letters
        for text in ('V2', 'V2.1'):
            m = letters(text, 74)
            y, x = np.where(np.asarray(m) > 128)
            x0, y0, x1, y1 = x.min(), y.min(), x.max() + 1, y.max() + 1
            self.assertAlmostEqual(y1 - y0, 74, delta=3)
            ink = float((np.asarray(m)[y0:y1, x0:x1] > 128).mean())
            self.assertTrue(0.25 < ink < 0.8, f'{text}: {ink:.2f} of the box is ink')
        self.assertGreater(letters('V2.1', 74).size[0], letters('V2', 74).size[0])

    def test_one_stop(self):
        """real speed, one stop, real speed: no part runs faster than the play to make up for the stop"""
        from showcase21 import B, stop
        keys, (a, z) = stop(67, 75, 2.2, 3.26, 5.1)
        self.assertAlmostEqual(keys[0][1], 2.2, places=3)
        self.assertAlmostEqual(keys[-1][1], 5.1, places=3)
        v = [(t1 - t0) / ((b1 - b0) * B) for (b0, t0), (b1, t1) in zip(keys, keys[1:])]
        self.assertTrue(-1e-6 <= min(v) and max(v) <= 1.01)
        for b, t in keys:
            if a <= b <= z:
                self.assertAlmostEqual(t, 3.26, places=2)

    def test_real_speed(self):
        """the mark falls on the beat that was asked for, and a second of the film is a second of the play"""
        from showcase21 import BPM, real
        (b0, a), (b1, z) = real(10, 14, 'x-0.25', 12)
        off = [float(q[1:]) for q in (a, z)]
        self.assertAlmostEqual(off[1] - off[0], (b1 - b0) * 60 / BPM, places=3)
        self.assertAlmostEqual((off[0] + off[1]) / 2, -0.25, places=3)


@unittest.skipUnless(READY, 'needs the V2.1 bodies ($GEV2_ANIM) and the tables of the benchmark ($GEV2_BENCH)')
class Film(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        out = Path(cls.dir.name) / 'edit.json'
        r = subprocess.run([sys.executable, str(R / 'tools/gev2/pieces/showcase21.py'), str(out), '--seq', cls.dir.name + '/seq', '--bench', str(BENCH), '--no-pictures'],
                           capture_output=True, text=True, env={**os.environ, 'GEV2_ANIM': str(ANIM), 'OMP_NUM_THREADS': '1'})
        assert r.returncode in (0, 3), r.stderr[-2000:]
        cls.code, cls.said, cls.E = r.returncode, r.stdout, json.loads(out.read_text())
        cut = {c['after']: c['frames'] / 30 for c in cls.E['cuts']}
        cls.S, at = [], 0.0
        for i, s in enumerate(cls.E['shots']):
            cls.S.append((at, s))
            at += s['duration'] - cut.get(i, 0)
        cls.total = at

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def speeds(self):
        """(seconds, speed) of every piece of the time maps; not the pictures of the comparison and the card"""
        return [(b - a, (q - p) / (b - a)) for _, s in self.S if not s.get('still') for (a, p), (b, q) in zip(s['time'], s['time'][1:]) if b > a]

    def test_length_and_form(self):
        self.assertTrue(48 <= self.total <= 52, f'{self.total:.1f} s')
        self.assertTrue(22 <= len(self.S) <= 26, f'{len(self.S)} shots')
        self.assertLessEqual(self.S[-1][1]['duration'], 1.5)                                        # the card
        for _, s in self.S[:-1]:
            self.assertTrue(1.0 <= s['duration'] <= 4.4, f"{s['id']}: {s['duration']:.2f} s")

    def test_most_of_it_is_real_speed(self):
        L = self.speeds()
        self.assertGreaterEqual(sum(d for d, v in L if v > 0.97) / sum(d for d, _ in L), 0.60)
        self.assertLessEqual(max(v for _, v in L), 1.03)
        self.assertLessEqual(sum(d for d, v in L if v < 0.05) / self.total, 0.12)                    # frozen

    def test_one_short_stop(self):
        for _, s in self.S:
            still = [b - a for (a, p), (b, q) in zip(s.get('time') or [], (s.get('time') or [])[1:]) if b > a and (q - p) / (b - a) < 0.05]
            self.assertLessEqual(sum(still), 1.2, s['id'])

    def test_only_the_two_looks(self):
        self.assertEqual({s.get('style') for _, s in self.S if not s.get('still')}, {'socialV21', 'tacticalV21'})

    def test_no_moment_twice_without_a_word(self):
        """the same second of the same play a second time needs the REPLAY word or a reason in the edit"""
        replay, seen = [(q['t0'], q['t1']) for q in self.E['layers'] if q['type'] == 'replay'], {}
        for at, s in self.S:
            if s.get('still'):
                continue
            a, b, play = s['time'][0][1], s['time'][-1][1], s['play']['id']
            told = s.get('again') or any(t0 < at + s['duration'] and t1 > at for t0, t1 in replay)
            for p, q in seen.get(play, []):
                self.assertTrue(told or min(b, q) - max(a, p) < 0.5, f"{s['id']} shows {play} {max(a, p):.2f}-{min(b, q):.2f} s again")
            seen.setdefault(play, []).append((a, b))

    def test_comparison(self):
        """the two halves show the same second; frames of the benchmark that are not drawn yet are said, and the command ends with 3"""
        drawn = all(len(list((BENCH / f'{q}.mp4.frames').glob('*.jpg'))) >= 454 for q in ('before', 'after'))
        self.assertEqual(self.code, 0 if drawn else 3, self.said)
        self.assertNotIn('do not show the same second', self.said)
        self.assertEqual([s['still'] for _, s in self.S if str(s.get('still', '')).startswith('gev2/seq/')], [f'gev2/seq/show21-{n}/####.jpg' for n in ('iso', 'spain', 'shot', 'dunk')])


if __name__ == '__main__':
    unittest.main()
