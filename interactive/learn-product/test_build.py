"""Validator tests for the product prototype builder: python3 -I interactive/learn-product/test_build.py"""
import copy, json, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as B

PROD = json.loads((B.HERE / 'products.json').read_text())
LES = json.loads((B.OUT / 'lessons.json').read_text())['lessons']
IQ = json.loads((B.ROOT / 'interactive' / 'learn-iq' / 'scenarios.json').read_text())


def run(prod=PROD, les=LES):
    return B.build(copy.deepcopy(prod), copy.deepcopy(les), IQ, [])


class T(unittest.TestCase):
    def test_current_data_is_clean(self):
        doc, err = run()
        self.assertEqual(err, [])
        self.assertEqual(len(doc['products']), 4)
        self.assertEqual(len(doc['lessons']), len(LES))

    def test_every_evidence_path_exists(self):
        for p in PROD['products']:
            for f in p['essentials']:
                for ev in f['evidence']:
                    self.assertTrue((B.ROOT / ev).exists(), ev)

    def test_missing_evidence_rejected(self):
        p = copy.deepcopy(PROD); p['products'][0]['essentials'][0]['evidence'] = ['nope/does-not-exist.html']
        self.assertTrue(any('does not exist' in e for e in run(prod=p)[1]))

    def test_amounts_rejected(self):
        for price in ['AUD 9.99', '$10', '12 / month', '9 TBD']:
            p = copy.deepcopy(PROD); p['tiers'][1]['price'] = price
            self.assertTrue(any('amounts' in e or 'TBD' in e for e in run(prod=p)[1]), price)

    def test_price_must_say_tbd(self):
        p = copy.deepcopy(PROD); p['tiers'][1]['price'] = 'Coming soon'
        self.assertTrue(any('must say TBD' in e for e in run(prod=p)[1]))

    def test_invented_metrics_rejected(self):
        p = copy.deepcopy(PROD); p['products'][0]['testimonials'] = ['Great!']
        self.assertTrue(any('forbidden fields' in e for e in run(prod=p)[1]))

    def test_four_products_required(self):
        p = copy.deepcopy(PROD); p['products'] = p['products'][:3]
        self.assertTrue(any('expected the 4 products' in e for e in run(prod=p)[1]))

    def test_prerequisites_parsed(self):
        doc, _ = run()
        l = next(x for x in doc['lessons'] if x['id'] == 'E2AL-020')
        self.assertEqual(l['prerequisites'], ['E2AL-016'])

    def test_html_has_no_payment_code(self):
        self.assertIsNone(B.FORBIDDEN_HTML.search((B.HERE / 'index.html').read_text()))


if __name__ == '__main__':
    unittest.main(verbosity=1)
