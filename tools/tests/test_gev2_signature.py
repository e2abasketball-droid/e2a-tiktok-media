#!/usr/bin/env python3
"""The signature recipe (tools/gev2/pieces/signature.py) on every GEV2 play that has an intelligence file: structure, beats, words. No render, no camera solver.
  python3 -m unittest tools/tests/test_gev2_signature.py"""
import json
import math
import pathlib
import re
import subprocess
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'gev2/pieces'))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))      # tools/: `common` and `states` by their full names, the Lab has them too
from gev2.pieces.common import CLOCK, PLAYS, Play, R, clock_whole, seen  # noqa: E402
from signature import BEAT, FPS, PIECE, SWEEP, build, row_of, word_behind  # noqa: E402

IDS = [i for i in sorted(p.name.split('.')[0] for p in PLAYS.glob('gev2-*.intel.json')) if Play(i).read()]      # the recipe needs a read


def play_at(time, clip):
    """straight reading of a time map: enough to say which moment a key shows"""
    for (c0, t0), (c1, t1) in zip(time, time[1:]):
        if clip <= c1:
            return t0 + (t1 - t0) * (clip - c0) / (c1 - c0)
    return time[-1][1]


def layer(E, kind):
    """the first layer of a kind: the REPLAY marks came before the words in V2.1"""
    return next(x for x in E['layers'] if x['type'] == kind)


class Recipe(unittest.TestCase):
    def each(self):
        return [(pid, *build(pid)) for pid in IDS]

    def test_structure_and_beats(self):
        for pid, E, p in self.each():
            S = E['shots']
            dunk = ['second'] if p.finish.get('dunk') else []                      # a dunk is shown twice
            self.assertEqual([s.get('cam', {}).get('beat', 'closing') for s in S], ['hook', 'cause1', 'cause2', 'read', 'payoff', *dunk, 'replay', 'closing'])
            at, start = 0.0, []
            for i, s in enumerate(S):
                start.append(at)
                at += s['duration'] - (SWEEP / FPS if i == 3 else 0)
            self.assertTrue(15 <= at <= 18.5, f'{pid}: {at} s')
            for i in (1, 2, 3, *range(5, len(S))):                                            # hard cuts on a beat
                self.assertAlmostEqual(start[i] / BEAT, round(start[i] / BEAT), 5, f'cut {i} at {start[i]}')
            clip = next(c for c, t in S[4]['time'] if abs(t - p.made) < 0.002)
            self.assertAlmostEqual(start[4] + clip + E['audio'][0]['from'], 16.0, 2, 'the make falls on the climax of the music')
            for s in S[:-1]:                                                        # time never runs backwards inside a shot
                self.assertTrue(all(a[0] < b[0] and a[1] <= b[1] for a, b in zip(s['time'], s['time'][1:])), (pid, s['time']))

    def test_what_is_shown_again_says_so(self):
        """V2.1: the second angle and the replay carry the REPLAY mark from their first to their last frames"""
        for pid, E, _ in self.each():
            at, again = 0.0, []
            for s in E['shots']:
                if s.get('cam', {}).get('beat') in ('second', 'replay'):
                    again.append((at, at + s['duration']))
                at += s['duration']
            marks = [(x['t0'], x['t1']) for x in E['layers'] if x['type'] == 'replay']
            self.assertEqual(len(marks), len(again), pid)
            for (a, b), (c, d) in zip(marks, again):
                self.assertTrue(c <= a <= c + 0.1 and d - 0.2 <= b <= d, (pid, a, b, c, d))

    def test_the_clock_never_runs_back_at_a_cut(self):
        """three jurors saw the same jump twice across a cut. Only the finish from below and the replay show something again"""
        for pid, E, _ in self.each():
            S = E['shots']
            for a, b in zip(S, S[1:]):
                if b.get('cam', {}).get('beat', 'closing') in ('second', 'replay', 'closing'):
                    break
                back = a['time'][-1][1] - b['time'][0][1]
                self.assertLess(back, 0.02 if b['cam']['beat'] == 'read' else 0.15, (pid, b['cam']['beat']))      # a few frames of overlap carry a movement over a cut, a jump shown again does not

    def test_the_contact_is_seen_on_its_beat(self):
        E, p = build('gev2-spain')
        one, two = [e for e in p.events if e['type'] == 'screen_impact']
        self.assertAlmostEqual(play_at(E['shots'][1]['time'], 1.0), one['t0'] + 0.02, 3)
        self.assertAlmostEqual(play_at(E['shots'][2]['time'], 1.0), two['t0'] + 0.02, 3)
        self.assertLess(play_at(E['shots'][2]['time'], 1.4) - play_at(E['shots'][2]['time'], 1.0), 0.14, 'slow around the contact')
        self.assertEqual(E['shots'][2]['vfx'][0]['clip'][0], 1.0, 'the light on the floor starts with the hit, not before')
        self.assertGreaterEqual(E['shots'][2]['time'][0][1], one['t0'] + 0.45, 'the first contact is over')

    def test_options_are_real(self):
        for pid, E, p in self.each():
            d = p.read()
            v = E['shots'][3]['vfx'][0]
            out, tree = v['geometry']['options'], v['set']['decisionTree']['options']
            self.assertTrue(1 <= len(out) <= 3 and all(o in d['geometry']['options'] for o in out))
            self.assertIn(d['geometry']['taken'], [o['option'] for o in out])
            self.assertEqual([o['value'] for o in tree][-1], next(o['value'] for o in out if o['option'] == d['geometry']['taken']), 'the one he takes locks last')
            who = [o['option'][5:] for o in out if o['option'].startswith('pass ')]
            self.assertTrue(set(who) <= set(E['shots'][3]['params']['ids']), 'every receiver with a name is in the picture')

    def test_a_pass_without_a_decision_event_is_still_a_read(self):
        """a lob thrown before anybody has to choose leaves no decision in the intelligence file: the pass itself is the one option"""
        p = Play('gev2-spain')
        p.events = [e for e in p.events if e['type'] != 'decision']
        d = p.read()
        self.assertIsNone(d['id'])
        self.assertEqual((d['players'], d['geometry']['taken'], d['t1'], p.option_name(d)), (['O1'], 'pass O5', p.last_pass['t0'], 'LOB'))

    def test_the_lob_on_the_screen_is_the_lob_of_the_play(self):
        """ring where the ball is caught, arc = parabola through the release, the middle and the catch of the baked ball"""
        p = Play('gev2-spain')
        f, fps = p.last_pass, 60
        way = lambda t: (-3 + 6 * (t - 3), 5 - 2 * (t - 3), 1.9 + 5 * (t - f['t0']) - 4.9 * (t - f['t0']) ** 2)
        p.ball = fps, [v for i in range(600) for v in way(i / fps)]
        a = p.real_arc(f)
        q = lambda u: [a['from'][k] * (1 - u) ** 2 + 2 * u * (1 - u) * m[k] + a['to'][k] * u * u for k in range(3)]
        m = [(a['from'][0] + a['to'][0]) / 2, (a['from'][1] + a['to'][1]) / 2, max(a['from'][2], a['to'][2]) + a['peak']]      # control point of the curve of passArc
        for u in (0.1, 0.25, 0.5, 0.75, 0.9):
            t = f['t0'] + 0.02 + u * (f['t1'] - f['t0'] - 0.04)
            for got, real in zip(q(u), way(t)):
                self.assertAlmostEqual(got, real, 2)
        p.ball = None
        self.assertEqual(p.real_arc(f), {})

    def test_nobody_stands_inside_a_letter(self):
        """the word faces the cover camera: seen from the side its end reaches the corner, so it moves behind the man who waits there; seen from the front it stays behind the baseline"""
        p = Play('gev2-spain')
        cut = lambda yaw: {'shots': [{'time': [[0, 0.05], [2, 1.54]], 'fx': [{'fx': 'worldType', 'args': {'at': [0, -2.78], 'fitAt': 1.0}}],
                                      'camera': [{'at': t, 'rig': {'target': [0.17, 8.86, 0.52], 'dist': d, 'pitch': 80, 'yaw': yaw, 'fov': 38}} for t, d in ((0, 5.14), (2, 4.82))]}]}
        E = cut(31)
        self.assertAlmostEqual(word_behind(E, p), 1.0, delta=0.01)
        at = E['shots'][0]['fx'][0]['args']['at']
        self.assertGreater(-2.78 - at[1], 0.5)
        self.assertAlmostEqual(word_behind(E, p), 1.0, delta=0.02)                       # once more changes nothing
        self.assertLess(math.dist(at, E['shots'][0]['fx'][0]['args']['at']), 0.03)
        front = cut(0)
        self.assertGreater(word_behind(front, p), 1.0)
        self.assertEqual(front['shots'][0]['fx'][0]['args']['at'], [0, -2.78])

    def test_the_edge_never_cuts_the_shot_clock(self):
        """the camera of the first tactical shot before the correction: the clock was cut from beginning to end. A clock that is whole, outside or only passes through the edge is left alone"""
        rig = {'type': 'orbit', 'target': [-0.14, 7.99, 0.87], 'dist': 10.07, 'pitch': 72.4, 'yaw': 18, 'fov': 38}
        shot = lambda *rigs: {'camera': [{'at': i, 'rig': dict(r)} for i, r in enumerate(rigs)]}      # noqa: E731
        higher, farther = {**rig, 'target': [-0.14, 7.99, 0.2]}, {**rig, 'dist': 13}
        E = {'shots': [shot(rig, rig), shot(higher), shot(farther), shot(rig, farther)]}
        said = clock_whole(E)
        self.assertEqual(len(said), 1)
        self.assertLess(E['shots'][0]['camera'][0]['rig']['fov'], 37.5)
        self.assertLess(max(seen(E['shots'][0]['camera'][0]['rig'], q)[1] for q in CLOCK), 0)
        self.assertEqual([s['camera'][0]['rig']['fov'] for s in E['shots'][1:]], [38, 38, 38])
        self.assertEqual(clock_whole(E), [])

    def test_words(self):
        for pid, E, p in self.each():
            cues = layer(E, 'subtitles')['args']['cues']
            card = layer(E, 'closing')
            for c in cues:
                n = len(c['text'].replace('\n', ' '))
                self.assertLessEqual(c['text'].count('\n'), 1)
                self.assertGreaterEqual(c['t1'] - c['t0'] + 0.02, 0.45 + 0.055 * n, (pid, c))
                self.assertFalse(re.search(r'insane|unstoppable|crazy|!', c['text'], re.I))
            self.assertTrue(all(a['t1'] <= b['t0'] for a, b in zip(cues, cues[1:])))
            self.assertLessEqual(cues[-1]['t1'], card['t0'] + 1e-6, 'the navy card never covers a line')
            left = sum(s['duration'] for s in E['shots']) - SWEEP / FPS - card['t0'] - (1.2 + 0.42) / card['args']['pace']
            self.assertGreaterEqual(left, 0.45 + 0.055 * len(card['args']['line']), card)

    def test_replay_and_floor_words(self):
        """a play named after a screen shows that screen again; without one a shot from outside is seen from the front, a finish at the ring from behind the basket; a word written on the floor stays in the picture"""
        S = {pid: E['shots'] for pid, E, p in self.each()}
        self.assertEqual({k: S[k][-2]['preset'] for k in S}, {**{k: S[k][-2]['preset'] for k in S}, 'gev2-spain': 'screenDetail', 'gev2-hammer': 'screenDetail', 'gev2-rotation': 'sideline', 'gev2-iso': 'baseline'})
        self.assertIn('points', S['gev2-zone23'][2]['params'])
        self.assertNotIn('points', S['gev2-spain'][1]['params'])

    def test_the_read_says_what_the_floor_shows(self):
        """the line of the read and the word over the receiver come from one rule: `option_name` here, `optionName` in vfx/catalogue.ts"""
        spots = [(x / 2, y / 2) for x in range(-14, 15) for y in range(23)]
        js = "import {optionName as n} from './src/gev2/vfx/catalogue.ts'; console.log(JSON.stringify(JSON.parse(process.argv[1]).map((p) => ['', 'overhead pass'].map((w) => n('pass', p, w)))))"
        r = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '--input-type=module', '-e', js, json.dumps(spots)], cwd=R / 'template', capture_output=True, text=True, check=True)
        p = Play('gev2-hammer')
        for spot, names in zip(spots, json.loads(r.stdout)):
            p.at = lambda who, t: spot
            for why, name in zip(('', 'overhead pass'), names):
                d = {'players': ['O1'], 't0': 0, 'geometry': {'taken': 'pass O2', 'options': [{'option': 'pass O2', 'why': why}]}}
                self.assertEqual(p.option_name(d), name, spot)
        line = {pid: layer(E, 'subtitles')['args']['cues'] for pid, E, _ in self.each()}
        self.assertTrue(any(c['text'] == 'The help has come.\nThe corner is open.' for c in line['gev2-hammer']))

    def test_a_flat_pass_is_not_drawn_like_a_lob(self):
        p = Play('gev2-hammer')
        p.path = 60, [2.2 if p.last_pass['t0'] * 60 < i < p.last_pass['t1'] * 60 else 1.0 for i in range(600)]
        self.assertAlmostEqual(p.arc(p.last_pass)['peak'], 1.1, 2)
        self.assertEqual(p.arc({**p.last_pass, 'style': 'overhead'}), {})
        p.path = None
        self.assertEqual(p.arc(p.last_pass), {}, 'without an animation file the effect decides')

    def test_versions_of_a_play_share_its_row(self):
        self.assertIs(row_of('gev2-spain-dunk'), PIECE['gev2-spain'])
        self.assertEqual(row_of('gev2-spainish'), {})

    def test_sounds(self):
        for pid, E, p in self.each():
            fx = E['audio'][1:]
            self.assertLessEqual(len(fx), 5)
            self.assertTrue(all('/sfx/e2a/' in x['src'] and x['gainDb'] <= -10 for x in fx))


if __name__ == '__main__':
    unittest.main()
