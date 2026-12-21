#!/usr/bin/env python3
"""Tests of learn_rules_v005.py (FIBA 5 s closely guarded, 8 s, 24 s, throw-in 5 s, backcourt) — V005, 21 Dec 2026.

Each rule: a clean case, the same case with one defect, and a visibility edge case (cut / not shown).

  python3 -m unittest discover -s template/learn/tools/tests -p 'test_learn_rules_v005.py' -v
"""
import copy, os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import learn_qa as Q  # noqa: E402
import learn_rules_v005 as R  # noqa: E402
from test_learn_qa import base_play, episode, still  # noqa: E402


def codes(props, sev=('warn',)):
    return [r['code'] for r in R.scan(props, 'FX') if r['severity'] in sev]


def guarded(T=7.0, hold_to=6.5, gap=0.9):
    pl = base_play(T)
    x, y = 0.0, 8.6
    pl['tracks']['X1'] = still(x, y - gap, T)
    pl['ball'] = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 0.5, 'dribble': True},
                  {'type': 'hold', 'player': 'O1', 'from': 0.5, 'to': hold_to},
                  {'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': hold_to, 't1': hold_to + 0.4},
                  {'type': 'hold', 'player': 'O3', 'from': hold_to + 0.4, 'to': T}]
    return pl


def fullcourt(T=12.0, back_until=10.0):
    """O1 dribbles up from y = 26 and crosses half court at back_until."""
    pl = base_play(T)
    pl['tracks']['O1'] = [[0.0, 0.0, 26.0], [back_until, 0.0, 14.5], [T, 0.0, 9.0]]
    pl['tracks']['X1'] = [[0.0, 0.0, 24.0], [back_until, 0.0, 12.5], [T, 0.0, 7.5]]
    pl['ball'] = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': T, 'dribble': True}]
    return pl


class FiveSeconds(unittest.TestCase):
    def test_clean_far_defender(self):
        self.assertNotIn('R-5S-GUARDED', codes(episode(guarded(gap=1.6))))

    def test_defect_closely_guarded(self):
        self.assertIn('R-5S-GUARDED', codes(episode(guarded())))

    def test_dribbling_does_not_count_fiba(self):
        pl = guarded()
        pl['ball'][1]['dribble'] = True
        self.assertNotIn('R-5S-GUARDED', codes(episode(pl), ('warn', 'info')))

    def test_cut_shows_less_than_5s_is_info(self):
        pl = guarded()
        shots = [{'id': 'a', 'at': 0.0, 'play': 'p', 'remap': [[0, 0], [3, 3]]},
                 {'id': 'b', 'at': 3.0, 'play': 'p', 'remap': [[0, 5.5], [1.5, 7.0]]}]
        rows = R.scan(episode(pl, shots=shots, T=4.5), 'FX')
        five = [r for r in rows if r['code'] == 'R-5S-GUARDED']
        self.assertTrue(five)
        self.assertTrue(all(r['severity'] == 'info' for r in five))


class EightSeconds(unittest.TestCase):
    def test_clean_crosses_in_time(self):
        self.assertNotIn('R-8S', codes(episode(fullcourt(back_until=6.0))))

    def test_defect_too_long_in_backcourt(self):
        self.assertIn('R-8S', codes(episode(fullcourt(back_until=9.5))))

    def test_not_shown(self):
        pl = fullcourt(back_until=9.5)
        shots = [{'id': 'a', 'at': 0.0, 'play': 'p', 'remap': [[0, 10.5], [1.5, 12.0]]}]
        self.assertNotIn('R-8S', codes(episode(pl, shots=shots, T=1.5), ('warn', 'info')))


class ThrowIn(unittest.TestCase):
    def inbound(self, hold):
        pl = base_play(8.0)
        pl['tracks']['O4'] = still(-2.0, 28.8, 8.0)
        pl['tracks']['O1'] = still(-2.0, 24.0, 8.0)
        pl['ball'] = [{'type': 'hold', 'player': 'O4', 'from': 0.0, 'to': hold},
                      {'type': 'pass', 'from': 'O4', 'to': 'O1', 't0': hold, 't1': hold + 0.5},
                      {'type': 'hold', 'player': 'O1', 'from': hold + 0.5, 'to': 8.0, 'dribble': True}]
        return pl

    def test_clean(self):
        self.assertNotIn('R-INBOUND-5S', codes(episode(self.inbound(2.0)), ('warn', 'info')))

    def test_defect(self):
        self.assertIn('R-INBOUND-5S', codes(episode(self.inbound(5.5))))


class Backcourt(unittest.TestCase):
    def play(self, y_recv):
        pl = base_play(5.0)
        pl['tracks']['O1'] = still(0.0, 12.0, 5.0)
        pl['tracks']['O2'] = still(-3.0, y_recv, 5.0)
        pl['ball'] = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 2.0},
                      {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 2.0, 't1': 2.6},
                      {'type': 'hold', 'player': 'O2', 'from': 2.6, 'to': 5.0}]
        return pl

    def test_clean_pass_stays_in_frontcourt(self):
        self.assertNotIn('R-BACKCOURT', codes(episode(self.play(10.0)), ('warn', 'info')))

    def test_defect_pass_back(self):
        self.assertIn('R-BACKCOURT', codes(episode(self.play(16.0))))

    def test_shot_in_between_is_not_backcourt(self):
        pl = self.play(16.0)
        pl['ball'][1] = {'type': 'shot', 'player': 'O1', 't0': 2.0, 't1': 2.6, 'make': False}
        self.assertNotIn('R-BACKCOURT', codes(episode(pl), ('warn', 'info')))


class Possession24(unittest.TestCase):
    def test_long_possession(self):
        pl = base_play(25.0)
        rows = R.check_play(Q.Play('p', pl))
        self.assertIn('R-24S', [r['code'] for r in rows])

    def test_short_possession(self):
        rows = R.check_play(Q.Play('p', base_play(6.0)))
        self.assertNotIn('R-24S', [r['code'] for r in rows])


if __name__ == '__main__':
    unittest.main()
