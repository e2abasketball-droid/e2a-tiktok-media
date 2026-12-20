"""Validator tests for the platform builder: python3 -I interactive/learn-platform/test_build.py"""
import copy, json, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as B

REG = json.loads((B.LEARN / 'E2A_LEARN_REGISTRY.json').read_text())
LES = json.loads((B.OUT / 'lessons.json').read_text())['lessons']
CH = json.loads((B.LEARN / 'pilot-resources' / 'chapters.json').read_text())
IQ = json.loads((B.ROOT / 'interactive' / 'learn-iq' / 'scenarios.json').read_text())


def run(reg=REG, les=LES, ch=CH, iq=IQ):
    return B.build(copy.deepcopy(reg), copy.deepcopy(les), copy.deepcopy(ch), copy.deepcopy(iq), B.OUT)


class T(unittest.TestCase):
    def test_current_data_is_clean(self):
        doc, err = run()
        self.assertEqual(err, [])
        self.assertEqual(len(doc['episodes']), 60)
        self.assertEqual(sum('lesson' in e for e in doc['episodes']), len(LES))

    def test_duplicate_episode(self):
        self.assertIn('duplicate episode ids in registry', run(reg=REG + [REG[0]])[1])

    def test_stale_lesson_version(self):
        les = copy.deepcopy(LES); les[0]['version'] = 'V1'
        self.assertTrue(any('current master is' in e for e in run(les=les)[1]))

    def test_unknown_level_and_path(self):
        les = copy.deepcopy(LES); les[0]['level'] = 'Pro'; les[0]['paths'] = ['parents']
        err = run(les=les)[1]
        self.assertTrue(any('unknown level' in e for e in err) and any('unknown path' in e for e in err))

    def test_chapter_outside_master(self):
        ch = copy.deepcopy(CH); ch['E2AL-001'].append({'t': 9999, 'title': 'X'})
        self.assertTrue(any('outside' in e for e in run(ch=ch)[1]))

    def test_iq_episode_must_exist(self):
        iq = copy.deepcopy(IQ); iq['questions'][0]['episode'] = '999'
        self.assertTrue(any('not in registry' in e for e in run(iq=iq)[1]))

    def test_no_master_media_embedded(self):
        s = json.dumps(run()[0])
        self.assertNotIn('.mp4', s)
        self.assertNotIn('lfs_sha256', s)


if __name__ == '__main__':
    unittest.main()
