#!/usr/bin/env python3
"""The film Signature Realism (tools/gev2/pieces/signature21.py): clock, speeds, words, marks and the place of the hall word. The rules on time run without bodies; what needs the baked bodies is skipped when they are not there.
  GEV2_ANIM=<baked bodies> python3 -m unittest tools/tests/test_gev2_signature21.py"""
import json
import os
import pathlib
import re
import sys
import unittest

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'gev2'))
from gev2.pieces import signature21 as M  # noqa: E402
from gev2.pieces.common import PLAYS, Play  # noqa: E402

PLAY = 'gev2-spain-dunk-b'
ANIM = pathlib.Path(os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))


def usable(pid):
    """plays with a read, a finish, the pass before it and two causes: the ones this reel can show"""
    p = Play(pid)
    d, ps = p.read(), p.last_pass
    return p if d and ps and p.finish and len(p.causes(min(d['t1'], ps['t0']) - 0.06)) > 1 else None


PIDS = [i for i in sorted(q.name.split('.')[0] for q in PLAYS.glob('gev2-*.intel.json')) if usable(i)]


def clock(p):
    """time maps of a play, as `build` makes them"""
    d, ps, end = p.read(), p.last_pass, p.finish
    freeze = round(min(d['t1'], ps['t0']) - 0.06, 3)
    two = p.causes(freeze)[1]
    jump = p.marks.get('finish.takeoff', end['t0'] - 0.35)
    take = M.last_cut(ps, jump, two['t0'], freeze)
    return *M.times(p, two['t0'], freeze, ps['t0'], take, jump), two, freeze, take


class Clock(unittest.TestCase):
    def test_every_cut_and_both_makes_are_on_the_beat(self):
        cuts = np.cumsum([M.HOOK, M.LIVE, M.AGAIN, M.FINISH, M.CARD])
        self.assertTrue(16 <= cuts[-1] <= 18)
        self.assertTrue(all(abs(c / M.BEAT - round(c / M.BEAT)) < 1e-6 for c in [*cuts, M.MAKE, M.MAKE2]))
        self.assertEqual((M.CLIMAX - M.MAKE2 + M.MAKE, M.CLIMAX), (8.0, 16.0), 'first make on the drop of the track, second one on its climax')
        self.assertLessEqual(M.CARD, 1.5)
        for pid in PIDS:
            p = Play(pid)
            T, *_ = clock(p)
            at = lambda beat, c: M.pchip(*np.array(T[beat], float).T, c)
            if p.made >= M.MAKE:                                    # a play that is longer than the shot shows its last seconds
                self.assertAlmostEqual(at('live', M.MAKE - M.HOOK), p.made, 2, pid)
            self.assertAlmostEqual(at('finish', M.MAKE2 - M.HOOK - M.LIVE - M.AGAIN), p.made, 2, pid)

    def test_time_never_runs_back_inside_a_shot(self):
        for pid in PIDS:
            for beat, t in clock(Play(pid))[0].items():
                self.assertTrue(all(a[0] < b[0] and a[1] <= b[1] + 1e-9 for a, b in zip(t, t[1:])), (pid, beat, t))

    def test_the_first_look_is_real_speed_without_a_stop(self):
        for pid in PIDS:
            T = clock(Play(pid))[0]
            self.assertAlmostEqual(T['hook'][-1][1], T['live'][0][1], 3, 'the cut from the hook to the play loses no time')
            for beat in ('hook', 'live'):
                for c in np.arange(0.1, T[beat][-1][0] - 0.1, 0.2):
                    self.assertAlmostEqual(M.slope(T[beat], c), 1.0, 2, (pid, beat, c))

    def test_the_hit_is_slow_and_the_stand_is_short(self):
        for pid in PIDS:
            T, C, two, freeze, _ = clock(Play(pid))
            self.assertTrue(0.25 <= M.slope(T['again'], C['hit']) <= 0.4, (pid, M.slope(T['again'], C['hit'])))
            still = [c for c in np.arange(0, M.AGAIN, 1 / 30) if M.slope(T['again'], c + 1 / 60) < 0.03]
            self.assertLessEqual(len(still) / 30, 1.2)
            self.assertTrue(all(abs(b - a - 1 / 30) < 1e-6 for a, b in zip(still, still[1:])), 'one stand, not two')
            self.assertLess(freeze, Play(pid).last_pass['t0'], 'the ball is still in his hands')

    def test_the_last_cut_never_falls_into_a_pass(self):
        for pid in PIDS:
            p = Play(pid)
            take = clock(p)[-1]
            self.assertFalse(any(e['t0'] < take < e['t1'] for e in p.flights if e['type'] == 'pass'), (pid, take))


@unittest.skipUnless((ANIM / f'{PLAY}.anim.json').exists(), 'no baked bodies here (GEV2_ANIM)')
class Film(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.E, cls.p = M.build(PLAY)
        cls.start = np.cumsum([0, *(s['duration'] for s in cls.E['shots'])])

    def layer(self, kind):
        return [x for x in self.E['layers'] if x['type'] == kind]

    def test_five_shots_and_most_of_it_at_real_speed(self):
        self.assertEqual([s.get('cam', {}).get('beat', 'card') for s in self.E['shots']], ['hook', 'live', 'again', 'finish', 'card'])
        v = M.speeds(self.E)
        self.assertGreaterEqual(v['real'] / v['game'], 0.6, v)
        self.assertLessEqual(v['longest still'], 1.2, v)
        self.assertLessEqual(v['still'] / v['film'], 0.12, v)
        self.assertTrue(all(s['style'] == 'socialV21' and s['cam']['why'] for s in self.E['shots'][:-1]))

    def test_words_can_be_read(self):
        cues = self.layer('subtitles')[0]['args']['cues']
        self.assertLessEqual(len(cues) + 1, 6)                                       # and the line of the card
        for c in cues:
            self.assertGreaterEqual(c['t1'] - c['t0'] + 0.02, 0.45 + 0.055 * len(re.sub(r'[^A-Za-z0-9]', '', c['text'])), c)
            self.assertFalse(re.search(r'insane|unstoppable|crazy|!', c['text'], re.I))
        self.assertTrue(all(a['t1'] <= b['t0'] for a, b in zip(cues, cues[1:])), cues)
        self.assertLessEqual(cues[-1]['t1'], self.layer('closing')[0]['t0'])

    def test_what_is_shown_again_says_so_until_time_stands_still(self):
        a, b = self.layer('replay')
        r0, f0 = self.start[2], self.start[3]
        self.assertTrue(r0 <= a['t0'] <= r0 + 0.1 and f0 <= b['t0'] <= f0 + 0.1)
        self.assertGreater(M.slope(self.E['shots'][2]['time'], a['t1'] - r0 - 0.02), 0.005, 'the mark never prints a speed of zero')

    def test_a_pass_is_one_gold_line_and_only_the_real_one(self):
        lines = [x for s in self.E['shots'] for x in s.get('fx', []) if x['fx'] == 'passArc']
        self.assertEqual([(x['args']['from'], x['args']['taken']) for x in lines], [(self.p.last_pass['from'], True)])

    def test_the_hall_word_is_behind_everybody(self):
        s = self.E['shots'][0]
        w = next(x['args'] for x in s['fx'] if x['fx'] == 'worldType')
        for c in np.linspace(0, M.HOOK, 7):
            t = M.pchip(*np.array(s['time'], float).T, c)
            for q in self.p.raw['tracks']:
                self.assertGreater(np.hypot(*(np.array(self.p.at(q, t)[:2]) - w['at'])), 0.55, (q, c))
        self.assertTrue(1.2 <= w['z'] <= 2.4, w)

    def test_the_camera_is_one_move_per_shot(self):
        """no jump between two frames of a shot: the picture never turns faster than 35 degrees per second"""
        for s in self.E['shots'][:-1]:
            yaw = np.array([k['rig']['yaw'] for k in s['camera']])
            self.assertLessEqual(np.abs(np.diff(yaw)).max() * M.FPS, 35.0, s['cam']['beat'])

    def test_sounds_exist_and_stay_quiet(self):
        music, *fx = self.E['audio']
        self.assertTrue(music['src'].startswith('music/cinematic/'))
        self.assertLessEqual(len(fx), 3)
        self.assertTrue(all('/sfx/e2a/' in x['src'] and x['gainDb'] <= -10 for x in fx), json.dumps(fx))


if __name__ == '__main__':
    unittest.main()
