"""DEMO certificate: issue/verify, tamper detection, refusals (fail, real-looking names), DEMO stamp + disclaimer."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from learn_assess import certificate as C, exam as X  # noqa: E402

os.environ.setdefault('E2A_CERT_DEV_KEY', 'unit-test-dev-key')   # never the real dev key file in tests
BANK = X.load_bank()


def passed(exam_id='EXAM-L1'):
    f = X.make_form(exam_id, 'cert', BANK)
    return X.grade(f, X.simulate(f, BANK, 1.0, 'c'), seconds=900, bank=BANK)


class Cert(unittest.TestCase):
    def test_issue_and_verify(self):
        rec = C.issue(passed(), 'Alex Example', 'dev', '2026-12-21')
        self.assertTrue(C.verify(rec))
        self.assertTrue(rec['demo'])
        self.assertRegex(rec['code'], r'^[A-Z2-7]{4}(-[A-Z2-7]{4}){3}$')

    def test_tamper(self):
        rec = C.issue(passed(), 'Alex Example', 'dev', '2026-12-21')
        for k, v in (('name', 'Sam Sample'), ('pct', 99.0), ('level', 'L3'), ('date', '2027-01-01'), ('demo', False)):
            bad = dict(rec, **{k: v})
            self.assertFalse(C.verify(bad), k)

    def test_wrong_key(self):
        rec = C.issue(passed(), 'Alex Example', 'dev', '2026-12-21')
        self.assertFalse(C.verify(rec, key_source='demo'))

    def test_fail_gives_no_certificate(self):
        f = X.make_form('EXAM-L1', 'x', BANK)
        res = X.grade(f, X.simulate(f, BANK, 0.2, 'x'), seconds=900, bank=BANK)
        with self.assertRaises(ValueError):
            C.issue(res, 'Alex Example')

    def test_flagged_attempt_gives_no_certificate(self):
        f = X.make_form('EXAM-L1', 'x', BANK)
        res = X.grade(f, X.simulate(f, BANK, 1.0, 'x'), seconds=10, bank=BANK)
        with self.assertRaises(ValueError):
            C.issue(res, 'Alex Example')

    def test_only_fictional_names(self):
        with self.assertRaises(ValueError):
            C.issue(passed(), 'John Smith')
        self.assertTrue(C.issue(passed(), 'Mx Madeup Person', fictional_ok=True)['demo'])

    def test_svg_content(self):
        rec = C.issue(passed('EXAM-L3') if False else passed(), 'Jordan Demo', 'demo', '2026-12-21')
        svg = C.render_svg(rec)
        for s in ('DEMO – NOT VALID', 'Not an official title', 'federation licence', rec['code'], rec['cert_id'], 'data:image/png;base64'):
            self.assertIn(s, svg)
        self.assertNotIn('<path d="M', svg.split('<image')[0])   # the logo is the embedded PNG, never redrawn

    def test_render_files(self):
        rec = C.issue(passed(), 'Casey Placeholder', 'demo', '2026-12-21')
        with tempfile.TemporaryDirectory() as d:
            files = C.render_files(rec, d)
            self.assertTrue(os.path.getsize(files['svg']) > 1000)
            if 'png' in files:
                self.assertTrue(os.path.getsize(files['png']) > 10000)
                self.assertTrue(open(files['pdf'], 'rb').read(4) == b'%PDF')


if __name__ == '__main__':
    unittest.main()
