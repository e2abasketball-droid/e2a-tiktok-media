"""Bank validator: the real bank passes; each kind of corruption is caught."""
import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from learn_assess import lib, validate_bank as V  # noqa: E402

BANK = lib.jload(lib.BANK)


def errs(b, media=False):
    return V.validate(b, media_root=lib.OUT_DIR if media else None, check_dups=True)[0]


def first(b, pred):
    return next(q for q in b['questions'] if pred(q))


class Bank(unittest.TestCase):
    def test_real_bank_passes(self):
        e, w = V.validate(BANK, media_root=lib.OUT_DIR)
        self.assertEqual(e, [])

    def test_targets_and_counts(self):
        c = BANK['counts']['by_level']
        self.assertEqual((c['L1'], c['L2'], c['L3']), (60, 80, 100))
        self.assertGreaterEqual(len({q['type'] for q in BANK['questions']}), 8)

    def test_every_review_status_is_labelled(self):
        self.assertTrue(all(q['review'] in ('AUTO_VALIDATED', 'COACH_REVIEW') for q in BANK['questions']))

    def _corrupt(self, fn, expect):
        b = copy.deepcopy(BANK)
        fn(b)
        e = errs(b, media=True)
        self.assertTrue(any(expect in x for x in e), (expect, e[:5]))

    def test_two_correct_in_single(self):
        self._corrupt(lambda b: [o.update(correct=True) for o in first(b, lambda q: q['type'] == 'decision')['options']], 'exactly one correct')

    def test_reason_disagrees_with_key(self):
        def f(b):
            q = first(b, lambda q: q['type'] == 'decision' and any(o['why'].startswith('Yes') for o in q['options']))
            for o in q['options']:
                o['correct'] = not o['correct'] if o['why'].startswith('Yes') else o['correct']
            q['options'][-1]['correct'] = True if not any(o['correct'] for o in q['options']) else q['options'][-1]['correct']
        self._corrupt(f, 'reason says')

    def test_missing_reason(self):
        self._corrupt(lambda b: first(b, lambda q: True)['options'][0].update(why=''), 'without a reason')

    def test_bad_lesson_link(self):
        self._corrupt(lambda b: first(b, lambda q: q['lessons']).update(lessons=['E2AL-999']), 'does not resolve')

    def test_rule_without_article(self):
        self._corrupt(lambda b: first(b, lambda q: q['competency'] == 'CMP-RULES')['rule'].update(fiba='FIBA rules'), 'FIBA article')

    def test_duplicate_item(self):
        def f(b):
            q = copy.deepcopy(first(b, lambda q: q['type'] == 'mcq'))
            q['id'] += '-copy'
            q['stem'] = q['stem'].replace('.', '. ', 1)
            b['questions'].append(q)
        self._corrupt(f, 'near-duplicate')

    def test_order_wrong_positions(self):
        def f(b):
            q = first(b, lambda q: q['type'] == 'order')
            q['options'][0]['position'], q['options'][1]['position'] = q['options'][1]['position'], q['options'][0]['position']
        self._corrupt(f, 'not separated')

    def test_geometry_answer(self):
        self._corrupt(lambda b: [o.update(correct=not o['correct']) for o in first(b, lambda q: q.get('geom'))['options'][:2]], 'geometry says')

    def test_unknown_concept(self):
        self._corrupt(lambda b: first(b, lambda q: True).update(concepts=['made-up']), 'unknown concept')

    def test_multi_needs_select_every(self):
        self._corrupt(lambda b: first(b, lambda q: q['type'] == 'multi').update(stem='Which ones?'), 'Select EVERY')

    def test_bad_level(self):
        self._corrupt(lambda b: first(b, lambda q: True).update(level='L4'), 'bad level')

    def test_below_academy_knowledge_floor(self):
        b = copy.deepcopy(BANK)
        acad = V.academy_lessons()
        if not acad:
            self.skipTest('academy.json not available')
        q = first(b, lambda q: q['level'] == 'L3' and any(acad.get(l, {}).get('level') == 'L3' for l in q['lessons']))
        q['level'] = 'L1'
        self.assertTrue(any('academy level' in e for e in errs(b)))

    def test_unknown_academy_competency(self):
        b = copy.deepcopy(BANK)
        first(b, lambda q: q['level'] == 'L2')['academy_competencies'] = ['L2-C99']
        self.assertTrue(any('academy competency' in e for e in errs(b)))

    def test_media_leak(self):
        q = first(BANK, lambda q: q['media'].get('svg'))
        p = os.path.join(lib.OUT_DIR, q['media']['svg'])
        s = open(p).read()
        try:
            open(p, 'w').write(s.replace('Freeze frame.', 'Freeze frame. The correct read'))
            e = errs(BANK, media=True)
            self.assertTrue(any('leak' in x for x in e))
        finally:
            open(p, 'w').write(s)


if __name__ == '__main__':
    unittest.main()
