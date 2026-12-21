#!/usr/bin/env python3
"""Tests for tools/srt_to_vtt.py. Run: python3 -I interactive/learn-site/tests/test_srt_to_vtt.py [--real-dir DIR]
With E2A_SRT_DIR set (or the project folder mounted), also converts every real E2A Learn SRT in memory (nothing written)."""
import os, sys, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'tools'))
import srt_to_vtt as C  # noqa: E402

SAMPLE = '1\r\n00:00:01,000 --> 00:00:03,500\r\nHello <i>court</i>.\r\n\r\n2\r\n00:00:04,000 --> 00:00:06,000\r\nLine one\r\nLine two\r\n'


class TestSrtToVtt(unittest.TestCase):
    def test_basic(self):
        vtt, cues, w = C.convert(SAMPLE)
        self.assertTrue(vtt.startswith('WEBVTT\n\n'))
        self.assertIn('00:00:01.000 --> 00:00:03.500\nHello <i>court</i>.', vtt)
        self.assertIn('Line one\nLine two', vtt)
        self.assertEqual(len(cues), 2)
        self.assertEqual(w, [])
        self.assertNotIn('\r', vtt)

    def test_bom_and_no_numbers(self):
        vtt, cues, _ = C.convert('\ufeff00:00:00,5 --> 00:00:01,25\nA\n\n00:00:02,000 --> 00:00:03,000\nB')
        self.assertEqual([c['start'] for c in cues], [500, 2000])
        self.assertIn('00:00:00.500 --> 00:00:01.250', vtt)

    def test_hours_and_dot_separator(self):
        _, cues, _ = C.convert('1\n1:02:03.004 --> 01:02:04,000\nX')
        self.assertEqual(cues[0]['start'], 3723004)
        self.assertEqual(C.fmt(3723004), '01:02:03.004')

    def test_escaping_and_tags(self):
        vtt, _, _ = C.convert('1\n00:00:01,000 --> 00:00:02,000\n{\\an8}<font color="#fff">A & B --> C</font> <b>bold</b>')
        self.assertIn('A &amp; B -&gt; C <b>bold</b>', vtt)
        self.assertNotIn('font', vtt)
        self.assertNotIn('{\\an8}', vtt)
        body = vtt.split('\n', 3)[3]
        self.assertNotIn('-->', body.split('\n', 1)[1] if '\n' in body else body)

    def test_bad_timing(self):
        with self.assertRaises(C.SrtError):
            C.convert('1\n00:00:05,000 --> 00:00:04,000\nX')
        with self.assertRaises(C.SrtError):
            C.convert('1\nnot a timing line\nX')

    def test_overlap_and_empty_warnings(self):
        _, cues, w = C.convert('1\n00:00:01,000 --> 00:00:03,000\nA\n\n2\n00:00:02,000 --> 00:00:04,000\nB\n\n3\n00:00:05,000 --> 00:00:06,000\n \n')
        self.assertEqual(len(cues), 2)
        self.assertTrue(any('overlaps' in x for x in w))
        self.assertTrue(any('empty cue' in x for x in w))

    def test_extra_blank_lines(self):
        _, cues, _ = C.convert('\n\n1\n00:00:01,000 --> 00:00:02,000\nA\n\n\n\n2\n00:00:03,000 --> 00:00:04,000\nB\n\n')
        self.assertEqual(len(cues), 2)

    def test_real_project_srts(self):
        root = Path(os.environ.get('E2A_SRT_DIR', '/mnt/project-files/E2A_LEARN'))
        if not root.exists():
            self.skipTest('project folder not mounted')
        files = sorted(root.glob('E2AL-0*/*.srt')) + sorted(root.glob('E2AL-0*/V*/*.srt'))
        if not files:
            self.skipTest('no SRT found')
        n = 0
        for f in files:
            vtt, cues, _ = C.convert(f.read_text(encoding='utf-8-sig'))
            self.assertTrue(vtt.startswith('WEBVTT'), f.name)
            self.assertGreater(len(cues), 5, f.name)
            n += 1
        print(f'\n  converted {n} real SRT files in memory', file=sys.stderr)


if __name__ == '__main__':
    unittest.main(verbosity=1)
