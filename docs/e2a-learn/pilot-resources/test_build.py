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

    # ---- V004 additions: metadata, geometry, prerequisites ----
    def _idx(self, L, lid):
        return next(k for k, P in enumerate(L) if P['id'] == lid)

    def test_bad_level(self):
        self.assertTrue(any('level' in e for e in run(lambda L: L[7].update(level='Expert'))))

    def test_bad_age(self):
        self.assertTrue(any('age' in e for e in run(lambda L: L[8].update(age='14'))))

    def test_bad_positions(self):
        self.assertTrue(any('positions' in e for e in run(lambda L: L[9].update(positions=['centers']))))

    def test_bad_concept_id(self):
        self.assertTrue(any('concepts' in e for e in run(lambda L: L[10].update(concepts=['Not An Id']))))

    def test_overlapping_players_new_batch(self):
        def mut(L):
            sp = L[self._idx(L, 'E2AL-005')]['drills'][0]['diagram']
            sp['players'][1]['at'] = [sp['players'][0]['at'][0] + 0.2, sp['players'][0]['at'][1]]
        self.assertTrue(any('overlap' in e for e in run(mut)))

    def test_arrow_through_player_new_batch(self):
        def mut(L):
            sp = L[self._idx(L, 'E2AL-050')]['drills'][0]['diagram']
            p = sp['players'][0]['at']
            sp['arrows'].append({'type': 'cut', 'pts': [[p[0] - 2, p[1]], [p[0] + 2, p[1]]]})
        self.assertTrue(any('passes through' in e for e in run(mut)))

    def test_long_diagram_title(self):
        self.assertTrue(any('64' in e for e in run(lambda L: L[11]['drills'][0]['diagram'].update(title='x' * 70))))

    def test_prereq_ids_skip_pairs_well(self):
        L = B.merge()
        P = L[self._idx(L, 'E2AL-014')]
        self.assertIn('E2AL-001', P['prereq_ids'])
        self.assertNotIn('E2AL-013', P['prereq_ids'])
        self.assertEqual(B.prereq_ids({'id': 'E2AL-999', 'prerequisites': ['None: start here (E2AL-001 later)']}), [])

    def test_counts(self):
        L = B.merge()
        self.assertEqual((len(L), sum(len(P['drills']) for P in L), sum(len(P['quiz']) for P in L)), (34, 102, 170))
        import json
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'lessons.json')) as f:
            out = json.load(f)['lessons']
        self.assertEqual(len(out), 34)
        self.assertTrue(all(P['status'] == B.STATUS for P in out))


if __name__ == '__main__':
    unittest.main()
