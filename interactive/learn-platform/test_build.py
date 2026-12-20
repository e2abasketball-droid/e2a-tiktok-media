"""Validator + build tests for the platform: python3 -I interactive/learn-platform/test_build.py"""
import copy, io, json, re, sys, tempfile, unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as B  # noqa: E402

REG = json.loads((B.LEARN / 'E2A_LEARN_REGISTRY.json').read_text())
LES = json.loads((B.OUT / 'lessons.json').read_text())['lessons']
CH = json.loads((B.LEARN / 'pilot-resources' / 'chapters.json').read_text())
IQ = json.loads(B.IQ_FILE.read_text())
FIX = B.HERE / 'tests' / 'fixtures' / 'content'
CONTENT = {k: json.loads((FIX / f'{k}.json').read_text()) for k in B.SCHEMAS}
FX_CONCEPTS = {c['id'] for c in CONTENT['concepts']['concepts']}


def _fx_strip(les, iq):
    """The real lessons/IQ reference the real concepts.json; fixture content only has a few fictional concepts,
    so concept refs not in the fixture are dropped when a test runs against fixture content."""
    les, iq = copy.deepcopy(les), copy.deepcopy(iq)
    for l in les:
        if 'concepts' in l:
            l['concepts'] = [c for c in l['concepts'] if c in FX_CONCEPTS]
    for q in iq.get('questions', []):
        if 'concepts' in q:
            q['concepts'] = [c for c in q['concepts'] if c in FX_CONCEPTS]
    return les, iq


LES_FX, IQ_FX = _fx_strip(LES, IQ)


def run(reg=REG, les=None, ch=CH, iq=None, content=None):
    if les is None:
        les = LES if content is None else LES_FX
    if iq is None:
        iq = IQ if content is None else IQ_FX
    return B.build(copy.deepcopy(reg), copy.deepcopy(les), copy.deepcopy(ch), copy.deepcopy(iq), B.OUT,
                   copy.deepcopy(content) if content is not None else None)


def fx(**changes):
    """Fixture content with modifications: fx(glossary=lambda d: ...)."""
    c = copy.deepcopy(CONTENT)
    for k, f in changes.items():
        f(c[k])
    return c


def has(errors, text):
    return any(text in e for e in errors)


class Registry(unittest.TestCase):
    def test_current_data_is_clean(self):
        doc, err, _ = run()
        self.assertEqual(err, [])
        self.assertEqual(len(doc['episodes']), 60)
        self.assertEqual(sum('lesson' in e for e in doc['episodes']), len(LES))

    def test_duplicate_episode(self):
        self.assertIn('duplicate episode ids in registry', run(reg=REG + [REG[0]])[1])

    def test_missing_registry_field(self):
        reg = copy.deepcopy(REG); del reg[3]['duration_s']
        self.assertTrue(has(run(reg=reg)[1], 'missing field "duration_s"'))

    def test_chapter_outside_master(self):
        ch = copy.deepcopy(CH); ch['E2AL-001'].append({'t': 9999, 'title': 'X'})
        self.assertTrue(has(run(ch=ch)[1], 'outside'))

    def test_chapters_out_of_order(self):
        ch = copy.deepcopy(CH); ch['E2AL-001'] = list(reversed(ch['E2AL-001']))
        self.assertTrue(has(run(ch=ch)[1], 'not in time order'))


class Lessons(unittest.TestCase):
    def test_stale_lesson_version(self):
        les = copy.deepcopy(LES); les[0]['version'] = 'V1'
        self.assertTrue(has(run(les=les)[1], 'current master is'))

    def test_unknown_level_and_path(self):
        les = copy.deepcopy(LES); les[0]['level'] = 'Pro'; les[0]['paths'] = ['parents']
        err = run(les=les)[1]
        self.assertTrue(has(err, 'unknown level') and has(err, 'unknown path'))

    def test_duplicate_lesson(self):
        self.assertTrue(has(run(les=LES + [LES[0]])[1], 'duplicate lesson'))

    def test_quiz_answer_out_of_range(self):
        les = copy.deepcopy(LES); les[1]['quiz'][2]['answer'] = 7
        self.assertTrue(has(run(les=les)[1], 'answer index out of range'))

    def test_prerequisite_reference_must_exist(self):
        les = copy.deepcopy(LES); les[0]['prerequisites'].append('Something (E2AL-777)')
        self.assertTrue(has(run(les=les)[1], 'unknown episode E2AL-777'))

    def test_prereq_ids_extracted(self):
        doc = run()[0]
        e1 = next(e for e in doc['episodes'] if e['id'] == 'E2AL-001')
        self.assertIn('E2AL-002', e1['lesson']['prereq_ids'])

    def test_positions_and_age_types(self):
        les = copy.deepcopy(LES); les[0]['positions'] = ['centers']; les[1]['age'] = 14
        err = run(les=les)[1]
        self.assertTrue(has(err, '"positions"') and has(err, '"age"'))

    def test_lesson_concepts_warn_without_concepts_file(self):
        les = copy.deepcopy(LES); les[0]['concepts'] = ['whatever']
        _, err, warn = run(les=les)
        self.assertEqual(err, []); self.assertTrue(has(warn, 'not checked'))

    def test_lesson_unknown_concept_with_concepts_file(self):
        les = copy.deepcopy(LES); les[0]['concepts'] = ['nope']
        self.assertTrue(has(run(les=les, content=CONTENT)[1], "unknown concept 'nope'"))


class Content(unittest.TestCase):
    def test_fixture_content_is_clean(self):
        doc, err, _ = run(content=CONTENT)
        self.assertEqual(err, [])
        self.assertEqual((len(doc['glossary']), len(doc['concepts']), len(doc['assessments']), len(doc['paths'])), (6, 5, 3, 3))
        self.assertFalse(doc['sources']['paths_fallback'])

    def test_fixtures_are_labelled_fictional(self):
        for k, d in CONTENT.items():
            for it in d[B.SCHEMAS[k][1]]:
                self.assertIn('FIXTURE', it.get('status', ''), it['id'])

    def test_wrong_schema(self):
        self.assertTrue(has(run(content=fx(glossary=lambda d: d.update(schema='x')))[1], 'expected {"schema":"e2a.learn.glossary/v1"'))

    def test_duplicate_glossary_id_and_term(self):
        def dup(d): d['terms'].append(copy.deepcopy(d['terms'][0]))
        self.assertTrue(has(run(content=fx(glossary=dup))[1], 'duplicate id'))
        def dupterm(d): t = copy.deepcopy(d['terms'][0]); t['id'] = 'fx-other'; d['terms'].append(t)
        self.assertTrue(has(run(content=fx(glossary=dupterm))[1], 'duplicate term'))

    def test_glossary_bad_refs(self):
        def bad(d): d['terms'][0]['related'] = ['ghost']; d['terms'][1]['episodes'] = ['E2AL-404']
        err = run(content=fx(glossary=bad))[1]
        self.assertTrue(has(err, "related 'ghost'") and has(err, "'E2AL-404' not in registry"))

    def test_invalid_id(self):
        def bad(d): d['terms'][0]['id'] = 'has space'
        self.assertTrue(has(run(content=fx(glossary=bad))[1], 'invalid id'))

    def test_concept_level_and_glossary_ref(self):
        def bad(d): d['concepts'][0]['level'] = 'Expert'; d['concepts'][1]['glossary'] = ['ghost']
        err = run(content=fx(concepts=bad))[1]
        self.assertTrue(has(err, 'level must be one of') and has(err, "unknown glossary term 'ghost'"))

    def test_assessment_checks(self):
        def bad(d):
            a = d['assessments'][0]; a['pass_mark'] = 70; a['items'][0]['answer'] = 3; a['concepts'] = ['ghost']
            a['items'][1]['source'] = 'E2AL-999'; d['assessments'][1]['items'] = []
        err = run(content=fx(assessments=bad))[1]
        for t in ('pass_mark', 'answer index out of range', "unknown concept 'ghost'", "source 'E2AL-999'", 'no items'):
            self.assertTrue(has(err, t), t)

    def test_path_checks(self):
        def bad(d):
            p = d['paths'][0]; p['audience'] = 'parents'; p['position'] = 'center'
            p['steps'] += [{'lesson': 'E2AL-999'}, {'assessment': 'A-NONE'}, {'lesson': 'E2AL-001', 'assessment': 'A-FX-PNR-1'}, {}]
        err = run(content=fx(paths=bad))[1]
        for t in ('audience must be', 'position must be', "lesson 'E2AL-999'", "unknown assessment 'A-NONE'", 'exactly one of'):
            self.assertTrue(has(err, t), t)

    def test_path_assessment_step_needs_assessments_file(self):
        c = copy.deepcopy(CONTENT); c['assessments'] = None
        self.assertTrue(has(run(content=c)[1], 'assessments.json is missing'))

    def test_paths_fallback_from_audiences(self):
        doc, err, _ = run()
        self.assertEqual(err, [])
        self.assertTrue(doc['sources']['paths_fallback'])
        used = {t for l in LES for t in l.get('paths', []) if t in B.AUDIENCES}
        self.assertEqual(len(doc['paths']), len(used))
        p = doc['paths'][0]['steps']
        lv = {l['id']: B.LEVELS.index(l['level']) for l in LES}
        self.assertEqual([lv[s['lesson']] for s in p], sorted(lv[s['lesson']] for s in p))


class IQ_(unittest.TestCase):
    def test_iq_episode_must_exist(self):
        iq = copy.deepcopy(IQ); iq['questions'][0]['episode'] = '999'
        self.assertTrue(has(run(iq=iq)[1], 'not in registry'))

    def test_iq_duplicate_and_difficulty(self):
        iq = copy.deepcopy(IQ); iq['questions'].append(copy.deepcopy(iq['questions'][0])); iq['questions'][1]['difficulty'] = 5
        err = run(iq=iq)[1]
        self.assertTrue(has(err, 'duplicate IQ') and has(err, 'difficulty must be'))

    def test_iq_mode_fallback_and_concepts(self):
        iq = copy.deepcopy(IQ_FX); iq['questions'][0]['mode'] = 'Decision'; iq['questions'][0]['concepts'] = ['fx-pnr-drop']
        iq['questions'][1].pop('mode', None)  # IQ V3 sets a mode on every question: remove one to test the fallback
        doc, err, _ = run(iq=iq, content=CONTENT)
        self.assertEqual(err, [])
        self.assertEqual((doc['iq'][0]['mode'], doc['iq'][0]['concepts']), ('Decision', ['fx-pnr-drop']))
        self.assertIn(doc['iq'][1]['mode'], ('Offense read', 'Defense read'))
        iq['questions'][0]['concepts'] = ['ghost']  # IQ tags are loose: unknown ones are kept as tags, with a warning
        doc, err, warn = run(iq=iq, content=CONTENT)
        self.assertEqual(err, [])
        self.assertEqual(doc['iq'][0]['concepts'], [])
        self.assertTrue(has(warn, "IQ tag 'ghost' has no concept"))


class Helpers(unittest.TestCase):
    def test_svg_ids_scoped_and_unique(self):
        doc = run()[0]
        ids = [i for e in doc['episodes'] if 'lesson' in e for d in e['lesson']['drills'] for i in re.findall(r'\bid="([^"]+)"', d['svg'])]
        self.assertTrue(ids)
        self.assertEqual(len(ids), len(set(ids)))
        for e in doc['episodes']:
            for d in e.get('lesson', {}).get('drills', []):
                for ref in re.findall(r'url\(#([^)]+)\)', d['svg']):
                    self.assertIn(f'id="{ref}"', d['svg'])

    def test_buckets(self):
        self.assertEqual(B.players_bucket('2v2 (ball handler + screener)'), '4-6 players')
        self.assertEqual(B.players_bucket('Pairs, any number'), '1-3 players')
        self.assertEqual(B.players_bucket('5 defenders + 4 passers'), '7+ players')
        self.assertEqual(B.space_bucket('Full court'), 'Full court')
        self.assertEqual(B.space_bucket('Top of the key, both wings'), 'Part of the half court')
        self.assertEqual(B.space_bucket('Half court'), 'Half court')

    def test_brand_contrast_aa(self):
        css = (B.HERE / 'src' / 'app.css').read_text()
        var = dict(re.findall(r'--([a-z0-9-]+):\s*(#[0-9A-Fa-f]{6})', css))

        def lum(h):
            c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
            return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

        def ratio(a, b):
            la, lb = sorted((lum(var[a]), lum(var[b])), reverse=True)
            return (la + 0.05) / (lb + 0.05)
        for fg, bg in [('text', 'navy'), ('mute', 'navy'), ('mute', 'navy-1'), ('mute', 'navy-2'), ('gold', 'navy'),
                       ('gold', 'navy-1'), ('navy', 'gold'), ('ok', 'navy-1')]:
            self.assertGreaterEqual(ratio(fg, bg), 4.5, f'{fg} on {bg}')


class Build(unittest.TestCase):
    def _main(self, *args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = B.main(list(args))
        return code, buf.getvalue()

    def test_build_with_fixtures_writes_offline_html(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'x.html'
            lp, iqp = Path(td) / 'lessons.json', Path(td) / 'iq.json'
            lp.write_text(json.dumps({**json.loads((B.OUT / 'lessons.json').read_text()), 'lessons': LES_FX}))
            iqp.write_text(json.dumps(IQ_FX))
            code, log = self._main('--content', str(FIX), '--lessons', str(lp), '--svg-dir', str(B.OUT),
                                   '--iq', str(iqp), '--out', str(out), '--catalog', '-')
            self.assertEqual(code, 0, log)
            html = out.read_text()
            self.assertLess(len(html.encode()), B.MAX_BYTES)
            self.assertNotIn('.mp4', html.lower()); self.assertNotIn('lfs_sha256', html)
            self.assertNotRegex(html, r'<(iframe|video)\b')
            self.assertNotRegex(html, r'<(script|link|img)[^>]+(src|href)="https?:')  # nothing loaded from the network
            urls = set(re.findall(r'https?://[^\s"\'<>)\\]+', html))
            self.assertTrue(urls <= {B.IQ_URL, 'http://www.w3.org/2000/svg'}, urls)
            data = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', html, re.S).group(1)
                              .replace('<\\/', '</'))
            self.assertEqual(data['schema'], 'e2a.learn.platform/v2')
            self.assertNotIn('__CATALOG__', html); self.assertNotIn('/*__JS__*/', html)

    def test_build_refuses_on_errors(self):
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / 'content'; bad.mkdir()
            g = copy.deepcopy(CONTENT['glossary']); g['terms'][0]['related'] = ['ghost']
            (bad / 'glossary.json').write_text(json.dumps(g))
            out = Path(td) / 'x.html'
            code, log = self._main('--content', str(bad), '--out', str(out), '--catalog', '-')
            self.assertEqual(code, 1); self.assertIn('VALIDATION ERRORS', log); self.assertFalse(out.exists())
            (bad / 'glossary.json').write_text('{not json')
            self.assertEqual(self._main('--content', str(bad), '--out', str(out), '--catalog', '-')[0], 1)

    def test_no_master_media_embedded(self):
        s = json.dumps(run()[0])
        self.assertNotIn('.mp4', s)
        self.assertNotIn('lfs_sha256', s)


if __name__ == '__main__':
    unittest.main()
