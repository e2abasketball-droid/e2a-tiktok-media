"""Exam generator + grading: balance, determinism, retakes, partial credit, pass rules, anti-guessing."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from learn_assess import exam as X  # noqa: E402

BANK = X.load_bank()
X.add_families(BANK['questions'])
BY = {q['id']: q for q in BANK['questions']}
DIFF = X.DIFF_BUCKETS


class Forms(unittest.TestCase):
    def test_deterministic(self):
        for e in ('EXAM-L1', 'EXAM-L2', 'EXAM-L3'):
            self.assertEqual(X.make_form(e, 'abc', BANK), X.make_form(e, 'abc', BANK))
            self.assertNotEqual([i['id'] for i in X.make_form(e, 'abc', BANK)['items']],
                                [i['id'] for i in X.make_form(e, 'abd', BANK)['items']])

    def test_balance_and_constraints(self):
        for ex in X.BLUEPRINTS['exams']:
            for k in range(15):
                f = X.make_form(ex['id'], 'bal-%d' % k, BANK)
                ids = [i['id'] for i in f['items']]
                self.assertEqual(len(ids), ex['items'])
                self.assertEqual(len(set(ids)), len(ids), 'duplicate item in a form')
                qs = [BY[i] for i in ids]
                for c, m in ex['competency_min'].items():
                    self.assertGreaterEqual(sum(q['competency'] == c for q in qs), m, (ex['id'], c))
                for lv, share in ex['levels_from'].items():
                    n_lv = sum(q['level'] == lv for q in qs)
                    self.assertLessEqual(abs(n_lv - share * ex['items']), 1.01, (ex['id'], lv, n_lv))
                fam = {}
                for q in qs:
                    fam[q['family']] = fam.get(q['family'], 0) + 1
                self.assertLessEqual(max(fam.values()), ex['family_max'])
                # difficulty mix within 20 % of the form size of the target in every bucket
                for b, share in ex['difficulty_mix'].items():
                    n_b = sum(DIFF[q['difficulty']] == b for q in qs)
                    self.assertLessEqual(abs(n_b - share * ex['items']), 0.2 * ex['items'], (ex['id'], b, n_b))
                for it in f['items']:
                    self.assertEqual(sorted(it['options']), sorted(o['id'] for o in BY[it['id']]['options']))

    def test_retake_is_a_different_form(self):
        for ex in X.BLUEPRINTS['exams']:
            f1 = X.make_form(ex['id'], 's1', BANK)
            prev = [i['id'] for i in f1['items']]
            f2 = X.make_form(ex['id'], 's2', BANK, previous=prev)
            ov = len(set(prev) & {i['id'] for i in f2['items']}) / ex['items']
            self.assertLessEqual(ov, X.BLUEPRINTS['retake']['max_overlap_with_previous_form'] + 1e-9)

    def test_production_mode_excludes_unreviewed(self):
        try:
            f = X.make_form('EXAM-L3', 'p', BANK, mode='production')
            self.assertTrue(all(BY[i['id']]['review'] != 'COACH_REVIEW' for i in f['items']))
        except ValueError as e:
            self.assertIn('minimum', str(e))   # honest failure: pool not reviewed yet


class Grading(unittest.TestCase):
    def q(self, typ):
        return next(q for q in BANK['questions'] if q['type'] == typ)

    def test_single(self):
        q = self.q('decision')
        right = next(o['id'] for o in q['options'] if o['correct'])
        wrong = next(o['id'] for o in q['options'] if not o['correct'])
        self.assertEqual(X.score_item(q, right), 1.0)
        self.assertEqual(X.score_item(q, wrong), 0.0)
        self.assertEqual(X.score_item(q, None), 0.0)

    def test_multi_partial(self):
        q = next(q for q in BANK['questions'] if q['type'] == 'multi' and sum(o['correct'] for o in q['options']) == 2)
        r = [o['id'] for o in q['options'] if o['correct']]
        w = [o['id'] for o in q['options'] if not o['correct']]
        self.assertEqual(X.score_item(q, r), 1.0)
        self.assertEqual(X.score_item(q, r[:1]), 0.5)
        self.assertEqual(X.score_item(q, r[:1] + w[:1]), 0.0)
        self.assertEqual(X.score_item(q, [o['id'] for o in q['options']]), max(0.0, (2 - len(w)) / 2))

    def test_order_partial(self):
        q = self.q('order')
        seq = [o['id'] for o in sorted(q['options'], key=lambda o: o['position'])]
        self.assertEqual(X.score_item(q, seq), 1.0)
        self.assertEqual(X.score_item(q, list(reversed(seq))), 0.0)
        one_swap = seq[:]
        one_swap[0], one_swap[1] = one_swap[1], one_swap[0]
        n = len(seq)
        self.assertAlmostEqual(X.score_item(q, one_swap), 2 * (n * (n - 1) / 2 - 1) / (n * (n - 1) / 2) - 1)
        self.assertEqual(X.score_item(q, seq[:-1]), 0.0)

    def test_pass_fail_rules(self):
        for ex in X.BLUEPRINTS['exams']:
            f = X.make_form(ex['id'], 'g', BANK)
            perfect = X.simulate(f, BANK, 1.0, 'p')
            r = X.grade(f, perfect, seconds=20 * len(f['items']), bank=BANK)
            self.assertTrue(r['passed'], r['fail_reasons'])
            self.assertEqual(r['pct'], 100.0)
            bad = X.simulate(f, BANK, 0.0, 'b')
            r = X.grade(f, bad, seconds=20 * len(f['items']), bank=BANK)
            self.assertFalse(r['passed'])
            self.assertTrue(r['lessons_to_review'])
            self.assertTrue(r['improve'])

    def test_competency_floor_blocks_pass(self):
        f = X.make_form('EXAM-L1', 'floor', BANK)
        ans = X.simulate(f, BANK, 1.0, 'p')
        # miss every RULES item: overall can stay >= 75 % but the competency floor must fail the attempt
        for it in f['items']:
            q = BY[it['id']]
            if q['competency'] == 'CMP-RULES':
                ans[q['id']] = next(o['id'] for o in q['options'] if not o['correct']) if q['type'] not in ('multi', 'order') else []
        r = X.grade(f, ans, seconds=600, bank=BANK)
        self.assertGreaterEqual(r['pct'], 75)
        self.assertFalse(r['passed'])
        self.assertTrue(any('CMP-RULES' in x for x in r['fail_reasons']))

    def test_too_fast_not_certifiable(self):
        f = X.make_form('EXAM-L1', 'fast', BANK)
        r = X.grade(f, X.simulate(f, BANK, 1.0, 'p'), seconds=30, bank=BANK)
        self.assertIn('TOO_FAST', r['flags'])
        self.assertFalse(r['passed'])

    def test_same_key_pattern(self):
        f = X.make_form('EXAM-L1', 'keys', BANK)
        ans = {it['id']: it['options'][0] for it in f['items'] if BY[it['id']]['type'] not in ('multi', 'order')}
        r = X.grade(f, ans, seconds=900, bank=BANK)
        self.assertIn('SAME_KEY_PATTERN', r['flags'])


if __name__ == '__main__':
    unittest.main()
