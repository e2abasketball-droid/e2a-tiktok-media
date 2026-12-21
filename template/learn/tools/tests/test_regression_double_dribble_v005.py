#!/usr/bin/env python3
"""Regression: P0 double dribble (V005 p0fix, 21 Dec 2026; FIBA Official Basketball Rules 2024 Art. 24.1.3).

The wave-1 inventory found  dribble -> hold (ball in the hands, player still) -> dribble  in 11 plays of 9 lessons
(007, 025, 031, 038/059, 040, 050, 056, 060). p0_live_dribble.py merges A + held B + C into one live dribble.
These tests fail on the original pattern and pass on the fixed data:
  - synthetic: the pattern is detected by learn_qa V3 and by p0_live_dribble.find; after fix_play both find nothing,
    the dribble spans the same time, the hand continuity is kept (crossover added only when the hands differ), a
    pocket/present offer inside the held part is dropped, a zero-length hand marker is not a dribble;
  - real data: every original play file in template/tactical/plays/ shows the pattern, its committed -v005 twin
    shows none (learn_qa V3 check_rules and find), and the -v005 file equals fix_play(original) (reproducible).

  python3 -m unittest template/learn/tools/tests/test_regression_double_dribble_v005.py -v
"""
import copy
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import learn_qa as Q  # noqa: E402
import learn_qa_v3 as V3  # noqa: E402
import p0_live_dribble as P0  # noqa: E402
from test_learn_qa import base_play, episode  # noqa: E402

PLAYS = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'tactical', 'plays'))
FIXED = ['e2al56-deny', 'e2al56-g4', 'e2al60-prerev', 'e2al50-keep', 'e2al38-c9-drag', 'e2al31-screenmm',
         'e2al40-bscreen', 'e2al25-reverse', 'e2al7-mid-bad', 'e2al7-mid-static', 'e2al7-bl-empty']


def dd_codes(play):
    return [f for f in Q.scan(episode(play), 'FX')[1] if f['code'] == 'B-DOUBLE-DRIBBLE']


def rules_dd(play):
    return [f for f in V3.check_rules(Q.Play('p', play)) if f['code'] == 'B-DOUBLE-DRIBBLE']


def pattern(a_hand=None, a_cross=None, c_hand=None, held=0.6, pocket=False):
    p = base_play()
    a = {'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 1.5, 'dribble': True}
    if a_hand is not None:
        a['hand'] = a_hand
    if a_cross:
        a['cross'] = a_cross
    b = {'type': 'hold', 'player': 'O1', 'from': 1.5, 'to': 1.5 + held}
    if pocket:
        b.update(pocket=True, present={'toward': 'O3', 'from': 1.55, 'peak': 1.7, 'to': 1.9, 'amt': 0.14})
    c = {'type': 'hold', 'player': 'O1', 'from': 1.5 + held, 'to': 3.0, 'dribble': True}
    if c_hand is not None:
        c['hand'] = c_hand
    p['ball'] = [a, b, c, {'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': 3.0, 't1': 3.6},
                 {'type': 'hold', 'player': 'O3', 'from': 3.6, 'to': 6.0}]
    return p


class Synthetic(unittest.TestCase):
    def test_original_pattern_is_flagged(self):
        p = pattern()
        self.assertTrue(dd_codes(p))
        self.assertEqual(len(P0.find(p['ball'])), 1)

    def test_fixed_play_is_clean_and_keeps_timing(self):
        p, ch = P0.fix_play(pattern())
        self.assertEqual(len(ch), 1)
        self.assertFalse(dd_codes(p))
        self.assertFalse(P0.find(p['ball']))
        m = p['ball'][0]
        self.assertEqual((m['from'], m['to'], m['dribble']), (0.0, 3.0, True))
        self.assertEqual([e['type'] for e in p['ball']], ['hold', 'pass', 'hold'])     # pass / catch untouched
        self.assertEqual(p['tracks'], pattern()['tracks'])

    def test_same_hand_no_crossover(self):
        p, ch = P0.fix_play(pattern(a_hand=-1, c_hand=-1))
        self.assertIsNone(ch[0]['cross_added'])
        self.assertEqual(p['ball'][0].get('hand'), -1)
        self.assertNotIn('cross', p['ball'][0])

    def test_hand_change_adds_one_crossover_inside_the_hold(self):
        p, ch = P0.fix_play(pattern(a_cross=[0.5], c_hand=1))     # A ends on the left (+1 crossed once), C starts right
        m = p['ball'][0]
        self.assertEqual(ch[0]['cross_added'], 1.8)
        self.assertEqual(m['cross'], [0.5, 1.8])
        self.assertEqual(P0.side_at(m, 2.9), 1)

    def test_pocket_present_dropped(self):
        p, ch = P0.fix_play(pattern(pocket=True))
        self.assertEqual(ch[0]['dropped_keys'], ['pocket', 'present'])
        self.assertNotIn('pocket', p['ball'][0])
        self.assertFalse(dd_codes(p))

    def test_short_pocket_below_threshold_untouched(self):
        p = pattern(held=0.1)                    # 0.1 s < 0.15 s: a pocket between bounces, not a pick-up
        self.assertFalse(P0.find(p['ball']))
        self.assertEqual(P0.fix_play(p)[0]['ball'], p['ball'])

    def test_zero_length_hand_marker_is_not_a_dribble(self):
        # E2AL-031 'rescreen': {dribble, 0.0-0.0} marker, held 0-2.23, first real dribble: legal
        p = base_play()
        p['ball'] = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 0.0, 'dribble': True, 'hand': -1},
                     {'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 2.2},
                     {'type': 'hold', 'player': 'O1', 'from': 2.2, 'to': 3.0, 'dribble': True},
                     {'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': 3.0, 't1': 3.6},
                     {'type': 'hold', 'player': 'O3', 'from': 3.6, 'to': 6.0}]
        self.assertFalse(P0.find(p['ball']))
        self.assertFalse(dd_codes(p))

    def test_other_player_dribble_is_not_merged(self):
        p = pattern()
        p['ball'][2]['player'] = 'O2'
        self.assertFalse(P0.find(p['ball']))


class RealPlays(unittest.TestCase):
    """original = the ball events rendered in the current masters (fixture), fixed = the committed -v005 play file"""
    ORIG = json.load(open(os.path.join(HERE, 'fixtures', 'double_dribble_v005_orig_balls.json')))['balls']

    def _fixed(self, pid):
        f = os.path.join(PLAYS, pid + '-v005.json')
        if not os.path.exists(f):
            self.skipTest(f'{f} not in this checkout')
        return json.load(open(f))

    def test_originals_fail_fixed_pass(self):
        self.assertEqual(sorted(self.ORIG), sorted(FIXED))
        for pid in FIXED:
            with self.subTest(play=pid):
                fixed = self._fixed(pid)
                orig = dict(fixed, ball=self.ORIG[pid])
                self.assertTrue(P0.find(orig['ball']), 'original pattern not detected')
                self.assertTrue(rules_dd(orig))
                self.assertFalse(P0.find(fixed['ball']))
                self.assertFalse(rules_dd(fixed))
                # passes / shots untouched
                self.assertEqual([e for e in orig['ball'] if e['type'] != 'hold'], [e for e in fixed['ball'] if e['type'] != 'hold'])

    def test_fixed_files_are_reproducible(self):
        for pid in FIXED:
            with self.subTest(play=pid):
                self.assertEqual(P0.fix_ball(self.ORIG[pid])[0], self._fixed(pid)['ball'])


if __name__ == '__main__':
    unittest.main()
