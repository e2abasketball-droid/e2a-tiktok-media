#!/usr/bin/env python3
"""Tests of the render passes (tools/gev2/passes.py): same frames as the film, nothing on top"""
import pathlib, re, sys, unittest

R = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / 'tools'))
from gev2 import passes as P  # noqa: E402

EDIT = {'format': 'reel', 'fps': 30, 'tier': 'PRODUCTION', 'audio': [{'src': 'a.mp3'}], 'layers': [{'type': 'subtitles', 'args': {}}], 'cuts': [{'after': 0, 'type': 'goldSweep', 'frames': 12}],
        'shots': [{'anim': 'x', 'duration': 2, 'time': [[0, 1], [2, 3]], 'camera': [1], 'floor': [{'cut': 'ring'}], 'labels': [1], 'calm': [1], 'fx': [1]}, {'still': 'navy', 'duration': 1}]}


class Passes(unittest.TestCase):
    def test_same_frames_and_nothing_on_top(self):
        for name in P.PASSES:
            e, n = P.passed(EDIT, name)
            a, b = e['shots']
            self.assertEqual((a['debug'], a['duration'], a['time'], a['camera']), (name, 2, [[0, 1], [2, 3]], [1]))
            self.assertFalse({'floor', 'labels', 'calm', 'fx'} & set(a))
            self.assertEqual((e['layers'], 'audio' in e, e['cuts'], b, n), ([], False, EDIT['cuts'], EDIT['shots'][1], 1))
        self.assertIn('floor', EDIT['shots'][0])                                   # the edit of the film is not touched

    def test_the_renderer_knows_every_pass(self):
        ts = (R / 'template/src/gev2/post.ts').read_text()
        self.assertEqual(set(re.findall(r"'(\w+)'", re.search(r'export type PassName = (.*);', ts)[1])) - {'mask'}, set(P.PASSES))
        colours = re.findall(r'[OX]\d: \[([^\]]+)\]', re.search(r'PLAYER_ID.*', ts)[0])
        self.assertEqual((len(colours), len(set(colours))), (10, 10))               # ten players, ten colours

    def test_nothing_to_draw_is_said(self):
        with self.assertRaises(SystemExit):
            P.passed({**EDIT, 'shots': [EDIT['shots'][1]]}, 'team')
        with self.assertRaises(SystemExit):
            P.passed(EDIT, 'shadow')


if __name__ == '__main__':
    unittest.main()
