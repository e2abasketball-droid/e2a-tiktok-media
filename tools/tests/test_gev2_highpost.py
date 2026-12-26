"""High-post reads against a 2-3 zone (scenarios z23hp, coverage keys highpost / stay / collapse / late of defense.py): the three reads are one play until the catch,
and each read does what the coach says."""
import math
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'gev2', 'tactics'))
import scenario as S  # noqa: E402
from geo import F  # noqa: E402

SC = os.path.join(HERE, '..', 'gev2', 'tactics', 'scenarios', 'z23hp')


def build(name):
    spec = S.load(os.path.join(SC, f'gev2-z23hp-{name}.json'))
    play, _ = S.build(spec)
    return play, S.validate(play, spec)


def at(play, i, t):
    return F.EngineTrack(play['tracks'][i]).pos(t)


class HighPost(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.P = {n: build(n) for n in ('shoot', 'dump', 'kick')}

    def test_every_check_of_the_coach_holds(self):
        for n, (_, rep) in self.P.items():
            bad = [e for e in rep['expected'] if not e.get('ok')]
            self.assertFalse(bad, f'{n}: {bad}')

    def test_one_play_until_the_catch(self):
        s = self.P['shoot'][0]
        c = s['marks']['entry.catch']
        for n in ('dump', 'kick'):
            p = self.P[n][0]
            for k in range(int(c * 10)):
                for i in s['tracks']:
                    self.assertLess(math.dist(at(s, i, k / 10), at(p, i, k / 10)), 0.02, f'{n} {i} {k / 10}')

    def test_the_middle_man_decides(self):
        s, d = self.P['shoot'][0], self.P['dump'][0]
        rel = s['marks']['shot.release']
        self.assertLess(at(s, 'X5', rel)[1], 3.6, 'shoot: the middle man stays low')
        self.assertGreater(at(d, 'X5', d['marks']['dump.release'])[1], 4.0, 'dump: the middle man steps up')

    def test_old_zone_play_unchanged_by_the_new_keys(self):
        spec = S.load(os.path.join(SC, '..', 'gev2-zone23.json'))
        self.assertNotIn('highpost', spec['coverage'])


if __name__ == '__main__':
    unittest.main()
