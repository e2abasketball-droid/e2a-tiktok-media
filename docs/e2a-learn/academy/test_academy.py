#!/usr/bin/env python3
"""Tests for build_academy.py / export_lessons_new.py: committed outputs are current, the structure is valid, and the
validator catches broken structures (level inversion, cycles, order, unknown concept, duplicates, catalog rules)."""
import copy
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_academy as B  # noqa: E402
import export_lessons_new as X  # noqa: E402
import academy_src as S  # noqa: E402

ACADEMY, CATALOG, REGISTRY, CHAPTERS = B.assemble()
CIDS = B.all_concept_ids()


def errs(academy=None, catalog=None):
    return B.validate(academy or ACADEMY, catalog or CATALOG, REGISTRY, CHAPTERS, CIDS)


def lesson(a, lid):
    return next(l for l in a['lessons'] if l['id'] == lid)


def has(E, frag):
    return any(frag in e for e in E)


class Committed(unittest.TestCase):
    def test_outputs_current(self):
        for path, built in ((B.OUT_ACADEMY, ACADEMY), (B.OUT_CATALOG, CATALOG)):
            with open(path) as f:
                self.assertEqual(json.load(f), json.loads(json.dumps(built)), path)

    def test_lessons_new_current(self):
        doc, E = X.export()
        self.assertEqual(E, [])
        with open(X.OUT) as f:
            self.assertEqual(json.load(f), json.loads(json.dumps(doc)))

    def test_concepts_block_current(self):
        with open(B.CONCEPTS) as f:
            c = json.load(f)
        self.assertEqual(c['academy_concepts'], json.loads(json.dumps(B.academy_concepts_block(ACADEMY))))
        self.assertEqual(len(c['concepts']), 35)  # existing ids kept


class Structure(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(errs(), [])

    def test_counts(self):
        masters = [l for l in ACADEMY['lessons'] if l['status'] == 'MASTER']
        new = [l for l in ACADEMY['lessons'] if l['status'] != 'MASTER']
        self.assertEqual(len(masters), 60)
        self.assertTrue(15 <= len(new) <= 25)
        self.assertEqual([L['id'] for L in ACADEMY['levels']], ['L1', 'L2', 'L3'])
        self.assertEqual([L['final_assessment'] for L in ACADEMY['levels']], ['EXAM-L1', 'EXAM-L2', 'EXAM-L3'])

    def test_contract_fields(self):
        for L in ACADEMY['levels']:
            for k in ('id', 'name', 'objective', 'prerequisites', 'competencies', 'modules', 'est_hours',
                      'final_assessment'):
                self.assertIn(k, L)
        for l in ACADEMY['lessons']:
            for k in ('id', 'title', 'level', 'category', 'module', 'prerequisites', 'concepts', 'competencies',
                      'objectives', 'status'):
                self.assertIn(k, l)
            self.assertIn(l['status'], ('MASTER', 'CANDIDATE', 'PLANNED'))
        for i in CATALOG['items']:
            for k in ('id', 'title', 'description', 'category', 'level', 'duration_s', 'language', 'thumbnail',
                      'objectives', 'order', 'related', 'resources', 'questions', 'video_location',
                      'publication_status', 'access'):
                self.assertIn(k, i)

    def test_all_categories_present(self):
        self.assertEqual({l['category'] for l in ACADEMY['lessons']}, set('ABCDEFG'))

    def test_pilots_are_candidates(self):
        self.assertEqual(lesson(ACADEMY, 'E2AL-N01')['status'], 'CANDIDATE')
        self.assertEqual(lesson(ACADEMY, 'E2AL-N02')['status'], 'CANDIDATE')


class Validator(unittest.TestCase):
    def test_level_inversion(self):
        a = copy.deepcopy(ACADEMY)
        lesson(a, 'E2AL-007')['prerequisites'].append('E2AL-050')
        self.assertTrue(has(errs(a), 'prerequisite E2AL-050 is L3'))

    def test_cycle(self):
        a = copy.deepcopy(ACADEMY)
        lesson(a, 'E2AL-016')['prerequisites'].append('E2AL-009')
        self.assertTrue(has(errs(a), 'cycle'))

    def test_order(self):
        a = copy.deepcopy(ACADEMY)
        lesson(a, 'E2AL-007')['prerequisites'].append('E2AL-015')
        self.assertTrue(has(errs(a), 'comes later in the recommended order'))

    def test_unknown_concept(self):
        a = copy.deepcopy(ACADEMY)
        lesson(a, 'E2AL-001')['concepts'].append('no-such-concept')
        self.assertTrue(has(errs(a), 'unknown concept no-such-concept'))

    def test_missing_master(self):
        a = copy.deepcopy(ACADEMY)
        a['lessons'] = [l for l in a['lessons'] if l['id'] != 'E2AL-033']
        self.assertTrue(has(errs(a), 'masters mapped 59'))

    def test_duplicate_in_modules(self):
        a = copy.deepcopy(ACADEMY)
        a['levels'][0]['modules'][0]['lessons'].append('E2AL-007')
        self.assertTrue(has(errs(a), 'listed twice'))

    def test_catalog_publication_and_access(self):
        c = copy.deepcopy(CATALOG)
        c['items'][0]['publication_status'] = 'PUBLISHED'
        c['items'][1]['access'] = 'FREE'
        E = errs(catalog=c)
        self.assertTrue(has(E, 'must stay UNPUBLISHED'))
        self.assertTrue(has(E, "access 'FREE'"))

    def test_catalog_free_demo_range(self):
        c = copy.deepcopy(CATALOG)
        for i in c['items']:
            i['access'] = 'FREE_DEMO'
        self.assertTrue(has(errs(catalog=c), 'FREE_DEMO proposal must hold 5-10'))

    def test_new_lesson_rendered_location(self):
        c = copy.deepcopy(CATALOG)
        next(i for i in c['items'] if i['id'] == 'E2AL-N05')['video_location'] = '/somewhere.mp4'
        self.assertTrue(has(errs(catalog=c), 'new lesson must be NOT_RENDERED'))

    def test_new_lessons_not_master_titles(self):
        titles = {REGISTRY[m]['title'].lower() for m in REGISTRY}
        for lid, n in S.NEW.items():
            self.assertNotIn(n['title'].lower(), titles)

    def test_overlap_chapters_exist(self):
        for lid, n in S.NEW.items():
            for ep, ch in n['overlap']:
                self.assertIn(ch, [c['title'] for c in CHAPTERS[ep]], lid)


class Plays(unittest.TestCase):
    def test_play_refs_resolve(self):
        doc, _E = X.export()
        bad = [(l['id'], p['id']) for l in doc['lessons'] for p in l['plays'] if p['status'] == 'NOT_FOUND']
        self.assertEqual(bad, [])

    def test_play_status(self):
        self.assertEqual(X.play_status('learn-n01-front'), 'LESSONS_AGENT')
        self.assertEqual(X.play_status('definitely-not-a-play'), 'NOT_FOUND')


if __name__ == '__main__':
    unittest.main()
