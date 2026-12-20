#!/usr/bin/env python3
"""Unit tests of the QA dashboard build: python3 -m unittest interactive/learn-qa-dashboard/test_build.py"""
import json, os, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B  # noqa: E402

ROW = dict(episode='E2AL-001', t0=1.0, t1=2.0, cat='BALL', code='B-GAP', severity='error', confidence='high', judge='auto',
           verdict='confirmado', **{'class': 'critical error'}, who='O1', shot='s1', play='p', evidence='x </script> y')


def data(rows):
    return dict(scanner='t', videos={'E2AL-001': dict(duration=10, shots=1, plays=1, info_counts={})}, findings=rows)


class Build(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(B.validate(data([ROW])), [])

    def test_unknown_video(self):
        self.assertTrue(B.validate(data([dict(ROW, episode='E2AL-099')])))

    def test_warn_without_class(self):
        self.assertTrue(B.validate(data([dict(ROW, **{'class': None})])))

    def test_info_without_class_ok(self):
        self.assertEqual(B.validate(data([dict(ROW, severity='info', **{'class': None})])), [])

    def test_embed_escapes_script(self):
        html = B.build(data([ROW]), open(os.path.join(HERE, 'index.html')).read())
        self.assertNotIn('/*__DATA__*/null', html)
        self.assertNotIn('x </script> y', html)
        self.assertIn('x <\\/script> y', html)

    def test_slim_trims_evidence(self):
        r = B.slim([dict(ROW, evidence='a' * 500)])[0]
        self.assertLessEqual(len(r[B.KEYS.index('evidence')]), 220)

    def test_repo_data_builds(self):
        out = os.path.join(tempfile.mkdtemp(), 'd.html')
        r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'build.py'), '--out', out], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(os.path.getsize(out) > 10000)


if __name__ == '__main__':
    unittest.main()
