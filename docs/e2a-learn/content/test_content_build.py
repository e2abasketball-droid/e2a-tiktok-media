#!/usr/bin/env python3
"""python3 -m unittest docs/e2a-learn/content/test_content_build.py : the cross-file validator must refuse defects."""
import copy
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import content_build as CB

REG = CB.load_registry()
LESSONS = CB.load_lessons()
with open(CB.SCAN) as _f:
    SCAN = json.load(_f)
DOCS, ASM_ERR = CB.assemble(LESSONS, SCAN)


def errors(mut=None, lessons_mut=None):
    d = copy.deepcopy(DOCS)
    L = copy.deepcopy(LESSONS)
    if mut:
        mut(d)
    if lessons_mut:
        lessons_mut(L)
    return CB.validate(d, L, REG)[0]


def has(errs, text):
    return any(text in e for e in errs)


def path(d, pid):
    return next(p for p in d['paths']['paths'] if p['id'] == pid)


def assessment(d, aid):
    return next(a for a in d['assessments']['assessments'] if a['id'] == aid)


class Clean(unittest.TestCase):
    def test_assemble_and_validate_clean(self):
        self.assertEqual(ASM_ERR, [])
        self.assertEqual(errors(), [])

    def test_counts(self):
        a = DOCS['assessments']['assessments']
        self.assertEqual(len(a), 20)
        self.assertEqual(len(DOCS['paths']['paths']), 10)
        self.assertEqual(len(DOCS['concepts']['concepts']), 35)
        self.assertGreaterEqual(len(DOCS['glossary']['terms']), 60)
        self.assertEqual(sum(len(x['items']) for x in a), 160)

    def test_committed_files_match_build(self):
        for k, p in CB.OUT.items():
            with open(p) as f:
                self.assertEqual(json.load(f), DOCS[k], '%s.json is stale: run content_build.py build' % k)

    def test_balanced_answers(self):
        for a in DOCS['assessments']['assessments']:
            counts = [sum(1 for q in a['items'] if q['answer'] == i) for i in range(3)]
            self.assertLessEqual(max(counts) - min(counts), 1, a['id'])

    def test_balance_keeps_the_right_text(self):
        q = {'situation': 's' * 20, 'options': ['a', 'b', 'c'], 'answer': 1, 'why': 'w' * 30}
        for t in range(3):
            b = CB.balance(q, t)
            self.assertEqual(b['options'][b['answer']], 'b')
            self.assertEqual(sorted(b['options']), ['a', 'b', 'c'])

    def test_required_terms_present(self):
        ids = {t['id'] for t in DOCS['glossary']['terms']}
        for t in ('drop-coverage', 'hedge', 'ice', 'blitz', 'short-roll', 'tag', 'x-out', 'closeout', 'gap',
                  'high-post', 'short-corner', 'skip-pass', 'stagger-screen', 'flare-screen', 'iverson-cut',
                  'elevator-screen'):
            self.assertIn(t, ids)


class Refuses(unittest.TestCase):
    def test_unknown_lesson_in_path(self):
        self.assertTrue(has(errors(lambda d: path(d, 'P-ZONE-ATTACK')['steps'].append({'lesson': 'E2AL-099'})),
                            'does not exist'))

    def test_unknown_assessment_in_path(self):
        self.assertTrue(has(errors(lambda d: path(d, 'P-ZONE-ATTACK')['steps'].append({'assessment': 'A-NOPE-1'})),
                            'does not exist'))

    def test_prerequisite_order(self):
        def mut(d):
            st = path(d, 'P-PICK-AND-ROLL')['steps']
            i3 = st.index({'lesson': 'E2AL-003'})
            i4 = st.index({'lesson': 'E2AL-004'})
            st[i3], st[i4] = st[i4], st[i3]
        self.assertTrue(has(errors(mut), 'before its prerequisite'))

    def test_assessment_before_its_lessons(self):
        def mut(d):
            st = path(d, 'P-PRESS-BREAK')['steps']
            st.insert(0, st.pop(st.index({'assessment': 'A-PRESS-BREAK-1'})))
        self.assertTrue(has(errors(mut), 'before any lesson of the path teaches it'))

    def test_prerequisite_cycle(self):
        self.assertTrue(has(errors(lessons_mut=lambda L: next(l for l in L if l['id'] == 'E2AL-016')
                                   ['prereq_ids'].append('E2AL-020')), 'cycle'))

    def test_duplicate_ids(self):
        self.assertTrue(has(errors(lambda d: d['concepts']['concepts'].append(copy.deepcopy(
            d['concepts']['concepts'][0]))), 'duplicate id'))

    def test_bad_concept_level(self):
        self.assertTrue(has(errors(lambda d: d['concepts']['concepts'][0].update(level='Expert')), 'level'))

    def test_bad_assessment_level(self):
        self.assertTrue(has(errors(lambda d: d['assessments']['assessments'][0].update(level='Pro')), 'level'))

    def test_lesson_concept_without_card(self):
        self.assertTrue(has(errors(lessons_mut=lambda L: L[0]['concepts'].append('made-up-concept')),
                            'has no concept card'))

    def test_unknown_glossary_in_concept(self):
        self.assertTrue(has(errors(lambda d: d['concepts']['concepts'][0]['glossary'].append('no-such-term')),
                            'does not exist'))

    def test_unknown_related_term(self):
        self.assertTrue(has(errors(lambda d: d['glossary']['terms'][0]['related'].append('no-such-term')),
                            'not a glossary id'))

    def test_unknown_episode(self):
        self.assertTrue(has(errors(lambda d: d['glossary']['terms'][0]['episodes'].append('E2AL-999')),
                            'not in registry'))

    def test_term_without_episodes(self):
        self.assertTrue(has(errors(lambda d: d['glossary']['terms'][0].update(episodes=[])), 'no episode'))

    def test_duplicate_situation_across_assessments(self):
        def mut(d):
            a = d['assessments']['assessments']
            a[1]['items'].append(copy.deepcopy(a[0]['items'][0]))
        self.assertTrue(has(errors(mut), 'duplicate situation'))

    def test_two_equal_options(self):
        self.assertTrue(has(errors(lambda d: assessment(d, 'A-HELP-1')['items'][0].update(options=['x', 'x', 'y'])),
                            'distinct'))

    def test_answer_out_of_range(self):
        self.assertTrue(has(errors(lambda d: assessment(d, 'A-HELP-1')['items'][0].update(answer=3)), 'answer'))

    def test_short_why(self):
        self.assertTrue(has(errors(lambda d: assessment(d, 'A-HELP-1')['items'][0].update(why='Because.')), 'why'))

    def test_bad_pass_mark(self):
        self.assertTrue(has(errors(lambda d: assessment(d, 'A-HELP-1').update(pass_mark=70)), 'pass_mark'))

    def test_bad_status(self):
        self.assertTrue(has(errors(lambda d: d['paths']['paths'][0].update(status='APPROVED')), 'status'))

    def test_bad_path_audience_and_position(self):
        e = errors(lambda d: d['paths']['paths'][0].update(audience='parents', position='centers'))
        self.assertTrue(has(e, 'audience') and has(e, 'position'))

    def test_concept_lesson_mismatch(self):
        self.assertTrue(has(errors(lambda d: d['concepts']['concepts'][0]['lessons'].append('E2AL-004')),
                            'does not list this concept'))

    def test_bad_schema(self):
        self.assertTrue(has(errors(lambda d: d['glossary'].update(schema='e2a.learn.glossary/v0')), 'schema'))

    def test_stale_scan_is_refused(self):
        s = copy.deepcopy(SCAN)
        s['terms']['hedge']['match'] = r' hedge only'
        self.assertTrue(has(CB.assemble(LESSONS, s)[1], 'stale'))

    def test_scan_finds_terms_in_props(self):
        with tempfile.TemporaryDirectory() as td:
            for n, words in (('004', 'Ice is for side pick and rolls. The low man tags.'), ('009', 'The X-out.')):
                with open(os.path.join(td, n + '.json'), 'w') as f:
                    json.dump({'episode': {'words': [{'text': w} for w in words.split()]}}, f)
            terms = [{'id': 'ice', 'match': r' ice '}, {'id': 'x-out', 'match': r' x out'},
                     {'id': 'tag', 'match': r' tag(s|ged|ging)? '}]
            res = CB.scan(td, terms=terms, registry=REG)['terms']
            self.assertEqual(res['ice']['episodes'], ['E2AL-004'])
            self.assertEqual(res['x-out']['episodes'], ['E2AL-009'])
            self.assertEqual(res['tag']['episodes'], ['E2AL-004'])

    def test_phrase_does_not_cross_sentences(self):
        self.assertNotIn(' screen the screener', CB.norm_text("Set the screen. The screener's defender drops."))


if __name__ == '__main__':
    unittest.main()
