"""Unit tests for E2A Basketball IQ V03 (stdlib unittest).
Run: python3 -I -m unittest discover -s interactive/learn-iq/tests -v
Tests that need the master props (default /tmp/learnreg/props_cur, or $IQ_PROPS_DIR) are skipped when absent."""
import copy, json, os, subprocess, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import iq_lib as L  # noqa: E402
import modes_v03 as M  # noqa: E402

PROPS = os.environ.get('IQ_PROPS_DIR', '/tmp/learnreg/props_cur')
HAVE_PROPS = os.path.isfile(os.path.join(PROPS, '004.json'))


def synth():
    """O1 has the ball at the top, O2 wing (open), O3 corner (defender in the lane), O4 guarded tight. Pass O1->O2 at 2 s."""
    st = lambda x, y: [[0.0, x, y], [5.0, x, y]]
    tracks = {'O1': st(0, 9), 'O2': st(-5, 7), 'O3': st(6.5, 1.5), 'O4': st(-6.5, 1.5),
              'X1': st(0, 8), 'X2': st(-1.5, 5.5), 'X3': st(3.2, 5.2), 'X4': st(-6.0, 2.0)}
    players = [{'id': k, 'team': k[0]} for k in tracks]
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0.0, 'to': 2.0},
            {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 2.0, 't1': 2.6},
            {'type': 'hold', 'player': 'O2', 'from': 2.6, 'to': 5.0}]
    return {'duration': 5.0, 'players': players, 'tracks': tracks, 'ball': ball, 'marks': {'go': 1.0},
            'learnMeta': {}}


class Geometry(unittest.TestCase):
    def test_seg_dist(self):
        self.assertAlmostEqual(L.seg_dist((0, 1), (-1, 0), (1, 0)), 1.0)
        self.assertAlmostEqual(L.seg_dist((3, 0), (-1, 0), (1, 0)), 2.0)

    def test_holder_and_outcome(self):
        p = synth()
        self.assertEqual(L.holder(p, 1.0), 'O1')
        self.assertIsNone(L.holder(p, 2.3))
        self.assertEqual(L.outcome_after(p, 1.0)[:3], ('pass', 'O1', 'O2'))

    def test_lane_viability(self):
        p = synth()
        self.assertTrue(L.lane(p, 'O1', 'O2', 1.0)[3])          # clear lane, open receiver
        c, who, op, v = L.lane(p, 'O1', 'O3', 1.0)
        self.assertFalse(v); self.assertEqual(who, 'X3')         # X3 sits in the lane to the corner
        self.assertFalse(L.lane(p, 'O1', 'O4', 1.0)[3])          # receiver guarded (X4 0.7 m)

    def test_openness_and_spacing(self):
        p = synth()
        op = L.openness(p, 1.0, exclude=('O1',))
        self.assertEqual(op[0][1], 'O3')
        self.assertGreater(L.spacing_metric([(0, 0), (5, 0), (0, 5)]), L.spacing_metric([(0, 0), (1, 0), (0, 1)]))

    def test_predicates(self):
        p = synth()
        self.assertTrue(L.pred(p, ['next_pass', 'O1', 'O2'], 1.0)[0])
        self.assertFalse(L.pred(p, ['next_pass', 'O1', 'O3'], 1.0)[0])
        self.assertTrue(L.pred(p, ['dist_lt', 'X4', 'O4', 'q', 1.0], 1.0)[0])
        self.assertTrue(L.pred(p, ['static', 'O2', 'q', 'q+1', 0.2], 1.0)[0])
        self.assertTrue(L.pred(p, ['not', ['open', 'O4', 'q', 2.0]], 1.0)[0])
        self.assertEqual(L.pred(p, ['dist_gt', 'O1', 'rim', 'go', 5.0], 0.0)[0], True)   # mark names resolve to times


class Modes(unittest.TestCase):
    def setUp(self):
        self.p = synth()

    def choice_item(self):
        opts = [{'id': 'a', 'label': 'Pass to O2', 'grade': 'best', 'check': [['next_pass', 'O1', 'O2']], 'feedback': 'x'},
                {'id': 'b', 'label': 'Pass to O3', 'grade': 'wrong', 'check': [['next_pass', 'O1', 'O3']], 'feedback': 'x'},
                {'id': 'c', 'label': 'Pass to O4', 'grade': 'acceptable', 'condition': 'c', 'check': [['open', 'O2', 'q', 2.0]], 'feedback': 'x'}]
        return {'scenario_id': 'T', 'mode': 'wwyd', 'situation': 's', 'episode': '000', 'difficulty': 1, 'concepts': ['x'],
                'prompt': 'p', 'explanation': 'e', 't_question': 1.0, 'options': opts}

    def test_choice_verify_and_corruptions(self):
        it = self.choice_item()
        self.assertEqual(M.verify(it, self.p), [])
        for name, bad in M.corruptions(it, self.p):
            self.assertTrue(M.verify(copy.deepcopy(bad), self.p), name)

    def test_acceptable_needs_condition(self):
        it = self.choice_item(); del it['options'][2]['condition']
        self.assertTrue(any('condition' in e for e in M.verify(it, self.p)))

    def test_find(self):
        spec = {'mode': 'find', 'expect': 'O3'}
        it = dict(self.choice_item(), mode='find'); del it['options']
        it.update(M.build_find(spec, self.p, 1.0)); it['confirm_next'] = False
        self.assertEqual(M.verify(it, self.p), [])
        for name, bad in M.corruptions(it, self.p):
            self.assertTrue(M.verify(copy.deepcopy(bad), self.p), name)

    def test_pass(self):
        it = dict(self.choice_item(), mode='pass'); del it['options']
        it.update(M.build_pass({'expect': 'O2'}, self.p, 1.0))
        self.assertEqual(M.verify(it, self.p), [])
        grades = {r['id']: r['grade'] for r in it['receivers']}
        self.assertEqual(grades, {'O2': 'best', 'O3': 'wrong', 'O4': 'wrong'})
        for name, bad in M.corruptions(it, self.p):
            self.assertTrue(M.verify(copy.deepcopy(bad), self.p), name)

    def test_spacing(self):
        it = dict(self.choice_item(), mode='spacing'); del it['options']
        it.update(M.build_spacing({'movers': ['O3'], 'start': {'O3': [-1.0, 8.0]}}, self.p, 1.0))
        self.assertEqual(M.verify(it, self.p), [])
        for name, bad in M.corruptions(it, self.p):
            self.assertTrue(M.verify(copy.deepcopy(bad), self.p), name)


class BuiltBank(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ROOT, 'scenarios.json')) as fh:
            cls.doc = json.load(fh)

    def test_platform_fields(self):
        for q in self.doc['questions']:
            for k in ('scenario_id', 'situation', 'episode', 'difficulty', 'mode', 'concepts'):
                self.assertIn(k, q, f'{q.get("scenario_id")} misses {k}')
            self.assertIn(q['difficulty'], (1, 2, 3))
            self.assertIn(q['stem_play'], self.doc['plays'])
            self.assertTrue(q['source']['episode'].startswith('E2AL-'))

    def test_counts(self):
        qs = self.doc['questions']
        self.assertGreaterEqual(len(qs), 60)
        modes = {q['mode'] for q in qs}
        self.assertEqual(modes, set(M.MODES))
        for m in M.MODES:
            self.assertGreaterEqual(sum(q['mode'] == m for q in qs), 7, m)
        self.assertEqual(len({q['scenario_id'] for q in qs}), len(qs))
        self.assertGreaterEqual(len({q['episode'] for q in qs}), 25)

    def test_single_file_size(self):
        dist = os.path.join(ROOT, 'dist', 'e2a-learn-iq.html')
        if os.path.exists(dist):
            self.assertLess(os.path.getsize(dist), 5 * 1024 * 1024)


@unittest.skipUnless(HAVE_PROPS, 'master props not available')
class AgainstMasters(unittest.TestCase):
    def test_coverage_classifier(self):
        e = L.load_episode(PROPS, '004')
        for pid, cov in [('drop-good', 'drop'), ('hedge-good', 'hedge'), ('level-good', 'level'), ('switch-good', 'switch'),
                         ('blitz-good', 'blitz'), ('ice-good', 'ice')]:
            p = e['plays'][pid]
            self.assertEqual(M.classify(p, 'O1', 'O5', 'X1', 'X5', 2.05)[0], cov, pid)

    def test_build_and_selftest(self):
        out = os.path.join('/tmp', 'iq_test_scenarios.json')
        r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'build_scenarios.py'), '--props-dir', PROPS,
                            '--selftest', '--out', out], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('undetected: none', r.stdout)


if __name__ == '__main__':
    unittest.main()
