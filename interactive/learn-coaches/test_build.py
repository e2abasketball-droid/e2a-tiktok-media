"""Validator tests for the coaches builder: python3 -I interactive/learn-coaches/test_build.py"""
import copy, json, shutil, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as B

REG = json.loads((B.LEARN / 'E2A_LEARN_REGISTRY.json').read_text())
LES = json.loads((B.OUT / 'lessons.json').read_text())['lessons']
IQ = json.loads((B.ROOT / 'interactive' / 'learn-iq' / 'scenarios.json').read_text())
NO_CONTENT = Path(tempfile.mkdtemp())


def run(reg=REG, les=LES, content=NO_CONTENT, clubs=B.CLUBS):
    return B.build(copy.deepcopy(reg), copy.deepcopy(les), B.OUT, copy.deepcopy(IQ), content, clubs)


def club_dir(mutate=None, drop=None):
    d = Path(tempfile.mkdtemp())
    for f in B.CLUBS.iterdir():
        shutil.copy(f, d / f.name)
    if drop:
        (d / drop).unlink()
    if mutate:
        name, fn = mutate
        j = json.loads((d / name).read_text()); fn(j); (d / name).write_text(json.dumps(j))
    return d


class T(unittest.TestCase):
    def test_current_data_is_clean(self):
        doc, err = run()
        self.assertEqual(err, [])
        self.assertEqual(len(doc['content']['lessons']), len(LES))
        self.assertEqual(sum(c['is_demo'] for c in doc['clubs']), 3)
        self.assertEqual(doc['clubs'][0]['client_id'], 'E2A')

    def test_demo_is_deterministic_and_fictional(self):
        a, _ = run(); b, _ = run()
        self.assertEqual(a['demo'], b['demo'])
        for d in a['demo'].values():
            self.assertTrue(all(p['fictional'] for p in d['players']))
            self.assertEqual(d['status'], B.DEMO_STATUS)

    def test_empty_lessons_still_builds(self):
        doc, err = run(les=[])
        self.assertEqual(err, [])
        self.assertEqual(doc['content']['concepts'], [])

    def test_drill_minutes(self):
        self.assertEqual(B.parse_minutes('8-10 min'), 10)
        self.assertEqual(B.parse_minutes('6 min'), 6)
        self.assertIsNone(B.parse_minutes('as needed'))

    def test_low_contrast_club_rejected(self):
        d = club_dir(('DEMO_CLUB_QK.json', lambda j: j.update(ink='#1A3D30')))
        self.assertTrue(any('contrast ink on background' in e for e in run(clubs=d)[1]))

    def test_real_logo_rejected(self):
        d = club_dir(('DEMO_CLUB_BF.json', lambda j: j.update(logo='some/club.png')))
        self.assertTrue(any('third-party logos' in e for e in run(clubs=d)[1]))

    def test_non_demo_club_rejected(self):
        d = club_dir(('DEMO_CLUB_BF.json', lambda j: j.update(is_demo=False)))
        self.assertTrue(any('only demo clubs' in e for e in run(clubs=d)[1]))

    def test_needs_three_demo_clubs(self):
        d = club_dir(drop='DEMO_CLUB_BF.json')
        self.assertIn('need at least 3 demo clubs', run(clubs=d)[1])

    def test_crest_with_script_rejected(self):
        d = club_dir()
        (d / 'DEMO_CLUB_QK_crest.svg').write_text('<svg aria-label="x"><script>alert(1)</script></svg>')
        self.assertTrue(any('self-contained' in e for e in run(clubs=d)[1]))

    def test_content_files_are_used_and_validated(self):
        d = Path(tempfile.mkdtemp())
        (d / 'concepts.json').write_text(json.dumps({'schema': 'e2a.learn.concepts/v1', 'concepts': [
            {'id': 'pnr-drop', 'name': 'Drop coverage', 'level': 'Advanced', 'lessons': ['E2AL-004'], 'episodes': ['E2AL-004']}]}))
        (d / 'assessments.json').write_text(json.dumps({'schema': 'e2a.learn.assessments/v1', 'assessments': [
            {'id': 'A-PNR-1', 'title': 'Drop', 'concepts': ['pnr-drop'], 'pass_mark': 0.7,
             'items': [{'situation': 's', 'options': ['a', 'b', 'c'], 'answer': 1, 'why': 'w', 'source': 'E2AL-004'}]}]}))
        doc, err = run(content=d)
        self.assertEqual(err, [])
        ids = {c['id'] for c in doc['content']['concepts']}
        self.assertIn('pnr-drop', ids)
        self.assertNotIn('lc-e2al-004', ids)           # covered by the content concept
        self.assertIn('A-PNR-1', {a['id'] for a in doc['content']['assessments']})
        (d / 'assessments.json').write_text(json.dumps({'schema': 'e2a.learn.assessments/v1', 'assessments': [
            {'id': 'A-X', 'concepts': ['nope'], 'items': []}]}))
        self.assertTrue(any('unknown concept nope' in e for e in run(content=d)[1]))

    def test_wrong_schema_rejected(self):
        d = Path(tempfile.mkdtemp())
        (d / 'concepts.json').write_text(json.dumps({'schema': 'other', 'concepts': []}))
        self.assertTrue(any('schema' in e for e in run(content=d)[1]))

    def test_no_pii_in_demo(self):
        doc, _ = run()
        errs = []
        demo = copy.deepcopy(doc['demo'])
        next(iter(demo.values()))['players'][0]['name'] = 'someone@example.org'
        B.validate_demo(demo, doc['content'], errs)
        self.assertTrue(any('forbidden pattern' in e for e in errs))


if __name__ == '__main__':
    unittest.main(verbosity=1)
