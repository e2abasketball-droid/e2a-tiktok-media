#!/usr/bin/env python3
"""Tests for lesson_lint.py: the real specs pass, and each rule catches a broken copy."""
import glob
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lesson_lint as LL  # noqa: E402

SPECS = sorted(glob.glob(os.path.join(HERE, '..', 'academy', 'lessons', 'N*.md')))
N01 = os.path.join(HERE, '..', 'academy', 'lessons', 'N01.md')
CL = LL.load_checklist()


def text():
    with open(N01) as f:
        return f.read()


def errs(t, extra=()):
    return LL.lint(LL.parse(t), CL, extra)[0]


def has(E, frag):
    return any(frag in e for e in E)


KNOWN = LL.known_from_prereqs(LL.parse(text()), os.path.dirname(N01), CL)


class RealSpecs(unittest.TestCase):
    def test_specs_exist(self):
        self.assertGreaterEqual(len(SPECS), 2)

    def test_all_specs_pass(self):
        for f in SPECS:
            spec, E, _W = LL.lint_file(f, CL)
            self.assertEqual(E, [], '%s: %s' % (os.path.basename(f), E))

    def test_parse_n01(self):
        s = LL.parse(text())
        self.assertEqual(s['id'], 'E2AL-N01')
        self.assertEqual(sorted(s['script'], key=int), [str(i) for i in range(1, 11)])
        self.assertGreaterEqual(len(s['storyboard']), 9)
        self.assertIn('backdoor cut', s['terms'])
        self.assertIn('refill', s['terms'])  # "fill / refill" splits


class Rules(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(errs(text(), KNOWN), [])

    def test_missing_section(self):
        t = re.sub(r'### 6\. Reactions and alternative reads\n.*?(?=### 7)', '', text(), flags=re.S)
        self.assertTrue(has(errs(t, KNOWN), 'missing section 6'))

    def test_wrong_section_name(self):
        t = text().replace('### 2. The problem', '### 2. Something else')
        self.assertTrue(has(errs(t, KNOWN), 'section 2 must be'))

    def test_no_check_question(self):
        t = re.sub(r'### 10\. Check question\n.*?(?=## Storyboard)', '', text(), flags=re.S)
        self.assertTrue(has(errs(t, KNOWN), 'Check question'))

    def test_check_question_opt_out(self):
        t = re.sub(r'### 10\. Check question\n.*?(?=## Storyboard)',
                   'Check question: not useful (rule recap lesson).\n\n', text(), flags=re.S)
        self.assertFalse(has(errs(t, KNOWN), 'Check question'))

    def test_too_few_objectives(self):
        t = re.sub(r'(## Learning objectives\n)(- .*\n)+', r'\1- Explain one thing.\n', text())
        self.assertTrue(has(errs(t, KNOWN), 'objectives: 1'))

    def test_words_and_pace(self):
        t = text().replace('Target duration: 4:00', 'Target duration: 2:30')
        E = errs(t, KNOWN)
        self.assertTrue(has(E, 'duration 150s'))
        self.assertTrue(has(E, 'wpm'))

    def test_long_sentence(self):
        long_s = ' '.join(['word'] * 30) + '.'
        t = text().replace('Two players, one simple idea.', long_s)
        self.assertTrue(has(errs(t, KNOWN), 'sentence over'))

    def test_overlays_max_two(self):
        t = text().replace('Red highlight ring on X1 stepping into the gap', 'ring; arrow; label')
        self.assertTrue(has(errs(t, KNOWN), '3 overlays'))

    def test_split_screen_banned(self):
        t = text().replace('High broadcast, then hold on the gap', 'split screen of two angles')
        self.assertTrue(has(errs(t, KNOWN), 'split'))

    def test_section_not_in_storyboard(self):
        t = text().replace('| 9 | 8 |', '| 9 | 9 |')
        self.assertTrue(has(errs(t, KNOWN), 'without a scene: 8'))

    def test_undefined_jargon(self):
        t = text().replace('Layup again.', 'Layup again. It works against a hedge too.')
        self.assertTrue(has(errs(t, KNOWN), '"hedge"'))

    def test_defined_jargon_ok(self):
        t = text().replace('Layup again.', 'Layup again. It works against a hedge too.')
        t = t.replace('## Terms introduced\n', '## Terms introduced\n- hedge: the big jumps out on the screen.\n')
        self.assertFalse(has(errs(t, KNOWN), '"hedge"'))

    def test_jargon_known_from_prereq_master(self):
        # without the prerequisite masters' terms, "gap" and "help" are undefined at L1
        t = text()
        self.assertTrue(has(errs(t, ()), '"gap"'))
        self.assertFalse(has(errs(t, KNOWN), '"gap"'))

    def test_review_marker(self):
        t = text().replace('REVIEW_REQUIRED (coach)', 'approved')
        self.assertTrue(has(errs(t, KNOWN), 'Review must carry'))

    def test_banned_phrase(self):
        t = text().replace('Layup again.', 'Layup again. Obviously.')
        self.assertTrue(has(errs(t, KNOWN), 'banned phrase'))

    def test_quiz_and_mistakes_min(self):
        t = re.sub(r'(## Quiz\n)(.*?)(## Common mistakes\n)(.*?)(## Terms)', r'\1\n1. one\n\n\3- one\n\n\5', text(),
                   flags=re.S)
        E = errs(t, KNOWN)
        self.assertTrue(has(E, 'quiz: 1'))
        self.assertTrue(has(E, 'common mistakes: 1'))

    def test_term_rx_plurals_and_hyphens(self):
        self.assertTrue(LL.term_rx('pick and roll').search('a pick-and-roll here'))
        self.assertTrue(LL.term_rx('screen').search('two screens'))
        self.assertFalse(LL.term_rx('trap').search('trapezoid'))


if __name__ == '__main__':
    unittest.main()
