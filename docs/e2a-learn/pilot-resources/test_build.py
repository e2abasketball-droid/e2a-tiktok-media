#!/usr/bin/env python3
"""python3 -m unittest docs/e2a-learn/pilot-resources/test_build.py : the validator must catch deliberate defects."""
import copy, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B


def run(mut):
    L = B.merge(); mut(L); B.errs.clear(); B.validate(L); return list(B.errs)


class Validator(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(run(lambda L: None), [])

    def test_bad_answer(self):
        self.assertTrue(any('answer' in e for e in run(lambda L: L[0]['quiz'][0].update(answer=5))))

    def test_duplicate_situation(self):
        self.assertTrue(any('duplicated' in e for e in run(lambda L: L[1]['quiz'][0].update(situation=L[0]['quiz'][0]['situation']))))

    def test_same_options(self):
        self.assertTrue(any('distinct' in e for e in run(lambda L: L[2]['quiz'][1].update(options=['a', 'a', 'b']))))

    def test_wrong_version(self):
        self.assertTrue(any('version' in e for e in run(lambda L: L[3].update(version='V1'))))

    def test_stage_order(self):
        self.assertTrue(any('progress' in e for e in run(lambda L: L[4]['drills'].reverse())))

    def test_outside_court(self):
        self.assertTrue(any('outside' in e for e in run(lambda L: L[5]['drills'][0]['diagram']['players'][0].update(at=[9.0, 3.0]))))

    def test_missing_success(self):
        self.assertTrue(any('success' in e for e in run(lambda L: L[6]['drills'][1].pop('success'))))


if __name__ == '__main__':
    unittest.main()
