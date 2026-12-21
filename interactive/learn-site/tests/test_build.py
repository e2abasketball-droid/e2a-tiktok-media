#!/usr/bin/env python3
"""Validator / build tests for interactive/learn-site/build.py (fixtures in tests/fixtures/, all [FIXTURE] data).
Run: python3 -I interactive/learn-site/tests/test_build.py
"""
import copy, io, json, sys, tempfile, unittest
from contextlib import redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import build as B  # noqa: E402

FX = HERE / 'fixtures'
LEARN = B.ROOT / 'docs' / 'e2a-learn'
SVG = LEARN / 'pilot-resources' / 'out'


def j(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))


BASE = {
    'registry': j(LEARN / 'E2A_LEARN_REGISTRY.json'),
    'lessons': j(SVG / 'lessons.json'),
    'chapters': j(LEARN / 'pilot-resources' / 'chapters.json'),
    'content': {k: j(LEARN / 'content' / f'{k}.json') for k in ('glossary', 'concepts', 'assessments')},
    'media_probe': j(LEARN / 'platform' / 'media_probe.json'),
}
FULL = dict(BASE, **{k: j(FX / f'{k}.json') for k in ('academy', 'catalog', 'bank', 'exams', 'situations', 'inventory')})


def run(src):
    return B.build(copy.deepcopy(src), SVG)


class TestBuild(unittest.TestCase):
    def assertErr(self, src, needle):
        _, errors, _ = run(src)
        self.assertTrue(any(needle in e for e in errors), f'expected error containing {needle!r}, got {errors[:5]}')

    def test_full_fixture_builds(self):
        site, errors, warnings = run(FULL)
        self.assertEqual(errors, [])
        self.assertEqual(len(site['exams']), 3)
        self.assertEqual({e['id']: e['pass_pct'] for e in site['exams']}, {'EX-L1': 80, 'EX-L2': 75.0, 'EX-L3': 70.0})
        self.assertEqual(len(site['exams'][0]['pool']), 12)   # pool_levels
        self.assertEqual(len(site['exams'][2]['pool']), 12)   # sections
        self.assertTrue(all(s['state'] == 'loaded' for s in site['sources'].values()))
        les = {l['id']: l for l in site['lessons']}
        self.assertEqual(les['E2AL-N01']['video']['state'], 'NOT_RENDERED')
        self.assertEqual(les['E2AL-001']['video']['state'], 'PRIVATE_MASTER_NOT_HOSTED')
        self.assertEqual(les['E2AL-001']['access'], 'FREE_DEMO')
        self.assertEqual(les['E2AL-001']['version'], 'V7')  # inventory wins over registry
        self.assertEqual(les['E2AL-001']['provenance']['title'], 'catalog')

    def test_partial_build_uses_labelled_fallbacks(self):
        site, errors, warnings = run(BASE)
        self.assertEqual(errors, [])
        st = site['sources']
        for k in ('academy', 'catalog', 'bank', 'exams', 'situations', 'inventory'):
            self.assertEqual(st[k]['state'], 'missing', k)
        self.assertTrue(all(e['id'].startswith('FALLBACK-') for e in site['exams']))
        self.assertTrue(all(L['source'] == 'fallback' for L in site['levels']))
        les = {l['id']: l for l in site['lessons']}
        self.assertEqual(len(les), 60)
        self.assertEqual(les['E2AL-001']['level'], 'L2')
        self.assertEqual(les['E2AL-001']['provenance']['level'], 'lesson pack (provisional)')
        self.assertEqual(les['E2AL-001']['provenance']['category'], 'registry theme (provisional)')
        self.assertEqual(les['E2AL-004']['duration_s'], 464.83)  # real ffprobe duration of the current master
        free = [l for l in site['lessons'] if l['access'] == 'FREE_DEMO']
        self.assertTrue(1 <= len(free) <= 3)

    def test_broken_module_lesson(self):
        s = copy.deepcopy(FULL); s['academy']['levels'][0]['modules'][0]['lessons'].append('E2AL-999')
        self.assertErr(s, "unknown lesson 'E2AL-999'")

    def test_bad_lesson_id(self):
        s = copy.deepcopy(FULL); s['catalog']['items'][0]['id'] = 'LESSON-1'
        self.assertErr(s, "must be E2AL-NNN")

    def test_unknown_concept(self):
        s = copy.deepcopy(FULL); s['academy']['lessons'][0]['concepts'] = ['no-such-concept']
        self.assertErr(s, "unknown concept 'no-such-concept'")

    def test_unknown_question_in_catalog(self):
        s = copy.deepcopy(FULL); s['catalog']['items'][0]['questions'] = ['Q-NOPE']
        self.assertErr(s, "unknown question 'Q-NOPE'")

    def test_unknown_question_in_exam(self):
        s = copy.deepcopy(FULL); s['exams']['exams'][1]['questions'].append('Q-NOPE')
        self.assertErr(s, "exam EX-L2: unknown question 'Q-NOPE'")

    def test_pool_too_small(self):
        s = copy.deepcopy(FULL); s['exams']['exams'][1]['n_items'] = 50
        self.assertErr(s, 'pool has 12 questions but the exam needs 50')

    def test_missing_pass_criteria(self):
        s = copy.deepcopy(FULL); del s['exams']['exams'][0]['pass_pct']
        self.assertErr(s, 'pass criteria missing')

    def test_unknown_situation(self):
        s = copy.deepcopy(FULL)
        q = next(q for q in s['bank']['questions'] if q['media']['kind'] == 'situation'); q['media']['ref'] = 'S-NOPE'
        self.assertErr(s, "unknown situation 'S-NOPE'")

    def test_question_unknown_lesson_and_no_correct(self):
        s = copy.deepcopy(FULL)
        s['bank']['questions'][0]['lessons'] = ['E2AL-777']
        for o in s['bank']['questions'][1]['options']:
            o['correct'] = False
        _, errors, _ = run(s)
        self.assertTrue(any("unknown lesson 'E2AL-777'" in e for e in errors))
        self.assertTrue(any('at least one correct' in e for e in errors))

    def test_svg_media_missing(self):
        s = copy.deepcopy(FULL)
        q = next(q for q in s['bank']['questions'] if q['media']['kind'] == 'svg'); q['media']['ref'] = 'nope.svg'
        self.assertErr(s, "svg media 'nope.svg' not found")

    def test_bad_level_and_category(self):
        s = copy.deepcopy(FULL); s['catalog']['items'][0]['level'] = 'L9'; s['catalog']['items'][1]['category'] = 'Z'
        _, errors, _ = run(s)
        self.assertTrue(any("level 'L9'" in e for e in errors))
        self.assertTrue(any("category 'Z'" in e for e in errors))

    def test_final_assessment_must_be_exam(self):
        s = copy.deepcopy(FULL); s['academy']['levels'][0]['final_assessment'] = 'EX-NOPE'
        self.assertErr(s, "final_assessment 'EX-NOPE'")

    def test_situation_needs_best(self):
        s = copy.deepcopy(FULL)
        for c in s['situations']['situations'][0]['choices']:
            c['quality'] = 'good'
        self.assertErr(s, 'needs choices with one "best"')

    def test_wrong_schema(self):
        s = copy.deepcopy(FULL); s['bank']['schema'] = 'other/v9'
        self.assertErr(s, "bank: schema must be 'e2a.learn.qbank/v1'")

    def test_self_prerequisite(self):
        s = copy.deepcopy(FULL); s['academy']['lessons'][0]['prerequisites'] = [s['academy']['lessons'][0]['id']]
        self.assertErr(s, 'lists itself as a prerequisite')

    def test_access_value(self):
        s = copy.deepcopy(FULL); s['catalog']['items'][0]['access'] = 'PAID'
        self.assertErr(s, "access 'PAID'")

    def test_main_writes_html_without_master_refs(self):
        with tempfile.TemporaryDirectory() as d:
            out, sj = Path(d) / 'site.html', Path(d) / 'site.json'
            args = ['--out', str(out), '--site-json', str(sj)]
            for k in ('academy', 'catalog', 'bank', 'exams', 'situations', 'inventory'):
                args += [f'--{k}', str(FX / f'{k}.json')]
            with redirect_stdout(io.StringIO()) as buf:
                rc = B.main(args)
            self.assertEqual(rc, 0, buf.getvalue())
            html = out.read_text(encoding='utf-8')
            self.assertLess(len(html.encode()), B.MAX_BYTES)
            self.assertNotIn('.mp4', html.lower())
            self.assertNotIn('lfs_sha256', html)
            self.assertIn('Private master: not hosted yet', html)
            self.assertIn('DEMO – NOT VALID', html)
            self.assertFalse('<svg' in sj.read_text(encoding='utf-8'), 'svg markup in site.json')   # site.json keeps data, not markup

    def test_main_fails_on_broken_link(self):
        with tempfile.TemporaryDirectory() as d:
            bad = copy.deepcopy(FULL['exams']); bad['exams'][1]['questions'].append('Q-NOPE')
            p = Path(d) / 'exams.json'; p.write_text(json.dumps(bad))
            args = ['--check', '--exams', str(p), '--bank', str(FX / 'bank.json')]
            with redirect_stdout(io.StringIO()) as buf:
                rc = B.main(args)
            self.assertEqual(rc, 1)
            self.assertIn('VALIDATION ERRORS', buf.getvalue())

    def test_missing_file_is_warning(self):
        with redirect_stdout(io.StringIO()) as buf:
            rc = B.main(['--check', '--academy', '/nonexistent/academy.json'])
        self.assertEqual(rc, 0)
        self.assertIn('academy', buf.getvalue())
        self.assertIn('not found', buf.getvalue())

    def test_plans_never_have_prices(self):
        for p in B.PLANS:
            self.assertIn('TBD', p['price'])

    def test_strip_svg(self):
        self.assertEqual(B.strip_svg({'a': [{'svg': '<svg/>', 'b': 1}]}), {'a': [{'svg': '(svg omitted)', 'b': 1}]})


if __name__ == '__main__':
    unittest.main(verbosity=1)
