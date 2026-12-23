"""python3 -m unittest tools.tests.test_gev2_beatfilm      films cut on music (tools/gev2/pieces/beatfilm.py): cuts on the beat, cameras that hold what they promise"""
import json
import pathlib
import sys
import tempfile
import unittest

import numpy as np

R = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / 'tools/gev2/pieces'))
from beatfilm import ANIM, Film, Look, Stage, blend, look_from, project, ride  # noqa: E402

HAVE = (ANIM / 'gev2-iso.anim.json').exists() and (ANIM / 'gev2-rotation.anim.json').exists()


@unittest.skipUnless(HAVE, 'baked motion of gev2-iso and gev2-rotation needed (/tmp/gev2/anim)')
class BeatFilm(unittest.TestCase):
    def sec(self, n=30):
        return np.arange(n) / 30

    def inside(self, S, look, times, what, tall=1.0, wide=1.0):
        t_of = lambda s: times[0] + (times[1] - times[0]) * np.asarray(s, float)
        o = look.solve(S, self.sec(), t_of) if isinstance(look, Look) else look(S, self.sec(), t_of)
        P = S.points(what, t_of(self.sec()))
        xy = np.array([[project(k, p)[:2] for p in row] for k, row in zip(o, P)])
        return o, xy

    def test_marks_and_events(self):
        S = Stage.get('gev2-iso')
        m = S.play['marks']
        k = next(iter(m))
        self.assertAlmostEqual(S.t(f'{k}+0.25'), m[k] + 0.25)
        self.assertAlmostEqual(S.t(f'{k}-0.1'), m[k] - 0.1)
        e = S.intel['events'][0]
        self.assertAlmostEqual(S.t(f"{e['id']}.t1-0.05"), e['t1'] - 0.05)
        with self.assertRaises(KeyError):
            S.t('no-such-mark')

    def test_look_holds_what_it_promises(self):
        S = Stage.get('gev2-iso')
        for yaw, tall, wide in ((30, 0.6, 0.8), (-120, 0.5, 0.7), (180, 0.7, 0.9)):
            _, xy = self.inside(S, Look(['O2:core', 'ball'], yaw=yaw, pitch=84, fov=36, tall=tall, wide=wide, at=(0.5, 0.52), calm=0), (1.0, 2.0), ['O2:core', 'ball'])
            h, w = np.ptp(xy[..., 1], axis=1), np.ptp(xy[..., 0], axis=1)
            self.assertTrue((h < tall + 0.02).all() and (w < wide + 0.02).all(), (h.max(), w.max()))
            self.assertTrue((np.maximum(h / tall, w / wide) > 0.95).all())             # as large as allowed
            self.assertTrue((np.abs(xy.min(1) + xy.max(1) - np.array([1.0, 1.04])) < 0.03).all())       # its middle stands at `at`

    def test_look_from_is_the_inverse_of_the_orbit(self):
        for pos, tgt in (((3, 8, 2), (0, 2, 1.5)), ((-6, 1, 0.5), (1, 4, 2))):
            o = look_from(pos, tgt, 40)
            x, y, z = project(o, tgt)
            self.assertAlmostEqual(x, 0.5, 4), self.assertAlmostEqual(y, 0.5, 4)
            self.assertAlmostEqual(z, float(np.linalg.norm(np.subtract(pos, tgt))), 3)

    def test_ride_keeps_the_ball(self):
        S = Stage.get('gev2-rotation')
        a, b = S.t('kick.release+0.07'), S.t('kick.catch-0.13')
        o, xy = self.inside(S, ride('O4', back=2.2, side=0.62), (a, b), ['ball'])
        self.assertTrue(((xy > 0.03) & (xy < 0.97)).all(), (xy.min(), xy.max()))
        size = np.ptp(xy[..., 1], axis=1)
        self.assertLess(size.max() / size.min(), 1.25)                                  # the ball stays the same size: the camera flies with it

    def test_cuts_on_the_beat_and_the_same_file_twice(self):
        def film(path):
            F = Film(bpm=126, tail=0.5)
            a, b = Look(['O2:core'], yaw=20, calm=0.1), Look(['O2:core', 'X2:core'], yaw=30, calm=0.1)
            F.shot('a', 0, 4, play='gev2-iso', time=[(0, 0.6), (4, 1.6)], cam=blend(a, b, 1, 3), style='signatureV2')
            F.shot('b', 4, 8, play='gev2-iso', cut='goldSweep', time=[(4, 1.6), (8, 2.6)], cam=b, worlds=[('darkElite', 0), ('whiteLab', 2)])
            F.write(str(path))
            return json.loads(path.read_text())
        with tempfile.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            e, f = film(d / 'a.json'), film(d / 'b.json')
        self.assertEqual(e, f)
        n = [round(s['duration'] * 30) for s in e['shots']]
        k = e['cuts'][0]['frames']
        beat = 60 / 126 * 30
        self.assertEqual(len(n), 3)
        self.assertAlmostEqual(n[0] - k / 2, 4 * beat, delta=1)                          # the middle of the transition lies on beat 4
        self.assertAlmostEqual(n[0] - k + n[1], 6 * beat, delta=1)                       # the next world on beat 6
        self.assertAlmostEqual(sum(n) - k, 8 * beat + 15, delta=1)
        u, v = e['shots'][1]['camera'][-1]['rig'], e['shots'][2]['camera'][0]['rig']
        self.assertLess(np.linalg.norm(np.subtract(u['target'], v['target'])), 0.05)     # one move through both worlds

    def test_a_word_of_an_effect_can_be_placed_by_hand(self):
        e = next(q for q in Stage.get('gev2-iso').intel['events'] if q['id'].startswith('decision'))

        def words(**more):
            F = Film(bpm=126, tail=0.5)
            F.shot('a', 0, 8, play='gev2-iso', time=[(0, e['t0']), (8, e['t0'] + 0.1)], cam=Look(['O2:core'], yaw=20, calm=0.1), style='signatureV2',
                   effects=[{'effect': 'decisionTree', 'event': e['id'], 'beats': [0.5, 7.5], 'frozen': True, **more}])
            with tempfile.TemporaryDirectory() as d:
                F.write(str(pathlib.Path(d) / 'a.json'))
                return json.loads((pathlib.Path(d) / 'a.json').read_text())['shots'][0]['labels']
        free = words()
        name = free[0]['text']
        put = words(place={name: {'dx': 10, 'dy': 90, 'at': 'feet'}})
        for a, b in zip(free, put):                                                      # every word with this text; the others keep their own place
            self.assertEqual(b, {**a, 'dx': 10, 'dy': 90, 'at': 'feet'} if a['text'] == name else a)
        self.assertLess(sum(a == b for a, b in zip(free, put)), len(free))


if __name__ == '__main__':
    unittest.main()
