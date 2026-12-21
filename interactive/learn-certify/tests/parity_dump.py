"""Dump Python reference forms / grades / certificate codes for tests/test_parity.js."""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
os.environ['E2A_CERT_DEV_KEY'] = 'parity-test-dev-key'
from learn_assess import exam as X, certificate as C  # noqa: E402

bank = X.load_bank()
X.add_families(bank['questions'])
cases = []
for ex in ('EXAM-L1', 'EXAM-L2', 'EXAM-L3'):
    prev = None
    for k, acc in enumerate((1.0, 0.85, 0.7, 0.5, 0.0, 0.9)):
        seed = 'parity-%d' % k
        f = X.make_form(ex, seed, bank, previous=prev)
        ans = X.simulate(f, bank, acc, seed)
        secs = 15 if k == 5 else 20 * len(f['items'])
        g = X.grade(f, ans, seconds=secs, bank=bank)
        g.pop('rows')
        cases.append({'exam': ex, 'seed': seed, 'previous': prev, 'form': f, 'answers': ans, 'seconds': secs, 'grade': g})
        prev = [i['id'] for i in f['items']]
records = []
for c in cases:
    if c['grade']['passed']:
        for ks in ('demo', 'dev'):
            records.append(C.issue(c['grade'], 'Alex Example', ks, '2026-12-21'))
rng = {s: [X.Rng(s).next() for _ in range(1)] for s in ['a', 'EXAM-L1|x', 'ñandú|42']}
for s in rng:
    r = X.Rng(s)
    rng[s] = [r.next() for _ in range(50)]
print(json.dumps({'bp': X.BLUEPRINTS, 'bank': bank, 'cases': cases, 'records': records, 'rng': rng,
                  'test_dev_key': 'parity-test-dev-key'}))
