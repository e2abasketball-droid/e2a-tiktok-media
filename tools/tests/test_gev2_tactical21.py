#!/usr/bin/env python3
"""Tests of the tactical film of V2.1 (tools/gev2/pieces/tactical21.py): the rules of the round that a machine can count, measured on the drawn bodies.
Need the bodies of the play (GEV2_ANIM, default /tmp/gev2/w5/anim); without them they are skipped.   python3 tools/tests/test_gev2_tactical21.py"""
import json
import math
import os
import re
import sys
import unittest

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'gev2', 'pieces'))
import tactical as T  # noqa: E402
import tactical21 as M  # noqa: E402

ANIM, PLAY = os.environ.get('GEV2_ANIM', '/tmp/gev2/w5/anim'), 'gev2-rotation-b'


@unittest.skipUnless(os.path.exists(f'{ANIM}/{PLAY}.anim.json'), 'no baked bodies')
class Tactical21(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = M.Story(PLAY, ANIM)
        cls.f = M.Film(cls.s)
        cls.e = cls.f.edit()
        cls.a, cls.b, cls.card = cls.e['shots']
        cls.start = cls.f.T['why'][0] - cls.f.half                     # second of the film at which the second shot begins (under the wipe)

    def rig(self, shot, c):
        return shot['camera'][min(len(shot['camera']) - 1, int(round(c * M.FPS)))]['rig']

    def speeds(self, shot):
        K = shot['time']
        return [(M.play_at(K, (i + 1) / M.FPS) - M.play_at(K, i / M.FPS)) * M.FPS for i in range(int(shot['duration'] * M.FPS))]

    def clip(self, t):
        return M.clip_at(self.b['time'], t)

    # ---- time
    def test_length_and_card(self):
        self.assertTrue(18 <= self.f.end <= 21)
        self.assertLessEqual(self.card['duration'], 1.5)
        self.assertEqual([(c['after'], c['type']) for c in self.e['cuts']], [(0, 'courtLine')])

    def test_game_runs_at_real_speed(self):
        p = self.f.pace()
        self.assertGreaterEqual(p['real'], 0.60)
        self.assertLessEqual(p['still'], 0.12)
        self.assertTrue(all(abs(v - 1) < 1e-3 for v in self.speeds(self.a)), 'the possession is shown once as it is')
        self.assertLess(max(self.speeds(self.b)), 1.08, 'the curve of the time must not run ahead before it slows down')

    def test_stops_are_short_and_apart(self):
        run, stops = 0, []
        V = self.speeds(self.b)
        for i, v in enumerate([*V, 1]):
            if v < 0.02:
                run += 1
            elif run:
                stops.append((i - run, i))
                run = 0
        self.assertEqual(len(stops), 3)
        for a, z in stops:
            self.assertLessEqual((z - a) / M.FPS, 1.2)
        for (_, z), (a, _) in zip(stops, stops[1:]):
            self.assertTrue(any(v > 0.95 for v in V[z:a]), 'between two stops the game runs at real speed')

    def test_slow_only_at_a_stop_or_the_release(self):
        r = self.clip(self.s.release)
        for i, v in enumerate(self.speeds(self.b)):
            c = i / M.FPS
            near = min(abs(c - x) for x in self.f.stops) < M.HOLD / 2 + M.INTO + 0.12 or abs(c - r) < 1.1
            self.assertTrue(near or v > 0.9, (round(c, 2), round(v, 2)))
        self.assertTrue(0.25 <= round(self.f.slow, 2) <= 0.4, self.f.slow)

    def test_no_cut_hides_a_ball_in_the_air(self):
        s = self.s
        self.assertGreater(M.play_at(self.a['time'], self.a['duration'] - 2 * self.f.half), s.make + 0.2)      # the wipe comes after the net
        flights = [(x['t0'], x['t1']) for x in (s.first, s.last)] + [(s.release, s.make)]
        t0, t1 = self.b['time'][0][1], M.play_at(self.b['time'], 2 * self.f.half)
        self.assertFalse(any(a < t1 and z > t0 for a, z in flights), (t0, t1, flights))

    # ---- what is said
    def test_words_say_what_the_bodies_do(self):
        s, f = self.s, self.f
        say = [(q['args']['sub'], q['args']['title']) for q in self.e['layers'] if q['type'] == 'chapter']
        self.assertEqual([t for t, _ in say], ['Advantage', 'Help', 'Rotation'])
        n = lambda i: f'#{M.NUM[i]}'
        self.assertEqual(say[0][1].split()[0], n(s.guard))
        self.assertAlmostEqual(float(re.search(r'by ([\d.]+) metre', say[0][1])[1]), s.off(s.t1)[0], delta=0.06)
        self.assertGreater(s.off(s.t1)[1], 0, 'the beaten man is beside him, not behind the ball yet')
        self.assertEqual(re.findall(r'#\d+', say[1][1]), [n(s.helper), n(s.open_man)])
        self.assertGreater(s.gap(s.helper, s.open_man, s.t2), 5)
        self.assertEqual(re.findall(r'#\d+', say[2][1]), [n(s.late), n(s.shooter)])
        self.assertGreater(s.gap(s.late, s.shooter, s.release), 2.0, '`late` must still be true when the ball leaves')

    def test_numbers_are_the_shirts(self):
        with open(f'{ANIM}/{PLAY}.anim.json') as h:
            anim = json.load(h)
        shirts = {i: p.get('number') for i, p in anim['players'].items() if isinstance(p, dict) and p.get('number') is not None}
        for i, k in shirts.items():
            self.assertEqual(int(k), M.NUM[i], i)

    def test_replay_carries_its_sign(self):
        r = [q for q in self.e['layers'] if q['type'] == 'replay']
        self.assertEqual(len(r), 1)
        self.assertGreaterEqual(r[0]['t1'] - r[0]['t0'], 0.9)
        self.assertLess(r[0]['t0'] - self.start, 0.2)

    def test_one_block_of_words_at_a_time(self):
        L = sorted((max(0, q.get('t0', 0)), q.get('t1', self.f.end)) for q in self.e['layers'] if q['type'] in ('hook', 'replay', 'chapter'))
        for (_, z), (a, _) in zip(L, L[1:]):
            self.assertGreaterEqual(a, z)

    def test_two_graphics_at_most(self):
        L = [(q.get('t0', 0), q.get('t1', self.f.end), q['type']) for q in self.e['layers'] if q['type'] in ('hook', 'replay', 'chapter')]
        for at, shot in ((0, self.a), (self.start, self.b)):
            L += [(at + x['clip'][0], at + x['clip'][1], x.get('painter', x.get('fx'))) for x in [*shot['floor'], *shot['fx']]]
        for i in range(int(self.f.end * 10)):
            on = [n for a, z, n in L if a < i / 10 - 1e-6 and z > i / 10 + 1e-6]
            self.assertLessEqual(len(on), 2, (i / 10, on))

    # ---- what is seen
    def test_everybody_of_the_idea_is_in_the_picture(self):
        s, f = self.s, self.f
        # the duel and the men of the idea at least 16 % of the height, whoever explains it at least 14 % (the next defender of the second stop 13 %), the shooter 20 %
        for c, who, size in ((f.stops[0], [s.handler, s.guard], 0.16), (f.stops[0], [s.helper, s.open_man], 0.135), (f.stops[1], [s.handler, s.helper, s.guard], 0.16), (f.stops[1], [s.open_man], 0.14), (f.stops[1], [s.rotator], 0.13),
                             (f.stops[2], [s.shooter, s.late], 0.16), (f.stops[2], [s.open_man, s.rotator], 0.14), (self.clip(s.release), [s.shooter], 0.20), (self.clip(s.release), [s.late], 0.17)):
            r, t = self.rig(self.b, c), M.play_at(self.b['time'], c)
            for i in who:
                x0, y0, x1, y1 = T.bounds(r, s.body(i, t))
                self.assertTrue(x0 > 0.01 and x1 < 0.99 and y0 > 0.12 and y1 < 0.88, (i, round(c, 2), x0, y0, x1, y1))
                self.assertGreater(y1 - y0, size, (i, round(c, 2)))

    def test_the_ball_is_seen_at_every_stop(self):
        for t, c in zip((self.s.t1, self.s.t2, self.s.t3, self.s.release), (*self.f.stops, self.clip(self.s.release))):
            r = self.rig(self.b, c)
            self.assertGreater(self.s.seen(t, r['yaw'], r['pitch']), 0.6, t)

    def test_words_leave_heads_ball_and_basket_free(self):
        s = self.s
        for q in self.e['layers']:
            if q['type'] != 'chapter':
                continue
            for c in [q['t0'] + 0.15 + 0.1 * k for k in range(int((q['t1'] - q['t0'] - 0.15) * 10))]:
                r, t = self.rig(self.b, c - self.start), M.play_at(self.b['time'], c - self.start)
                things = {i: [s.J[i]['head'][s.frame(t)] + (0, 0, z) for z in (-0.12, 0.17)] for i in s.J}
                things.update(ball=[s.ball(t)], basket=M.RIM)
                for n, P in things.items():
                    x0, y0, x1, y1 = T.bounds(r, P)
                    self.assertFalse(x1 > 0.055 and x0 < 0.8 and y1 > 0.118 and y0 < 0.193, (q['args']['title'], n, round(c, 2)))

    def test_net_and_shooter_at_the_end(self):
        for shot, c in ((self.a, M.clip_at(self.a['time'], self.s.make)), (self.b, self.clip(self.s.make))):
            x0, y0, x1, y1 = T.bounds(self.rig(shot, c), M.RIM)
            self.assertTrue(x0 > 0 and x1 < 1 and y0 > 0.08 and y1 < 0.8, (x0, y0, x1, y1))
            x0, y0, x1, y1 = T.bounds(self.rig(shot, c), self.s.body(self.s.shooter, self.s.make))
            self.assertTrue(x0 > -0.03 and x1 < 1.03 and y1 < 0.9, (x0, x1, y1))

    def test_nobody_stands_before_a_number(self):
        s = self.s
        for it in self.b['floor']:
            if it['painter'] not in ('chase', 'helpCommit'):
                continue
            q = it['args']
            d, o = q['d'], q.get('o', q.get('man'))
            for k in range(12):
                c = it['clip'][0] + 0.12 + (it['clip'][1] - it['clip'][0] - 0.2) * k / 11
                r, t = self.rig(self.b, c), M.play_at(self.b['time'], c)
                a, b = s.ground(d, t), s.ground(o, t)
                at = q.get('at')
                if at:                                                                                          # its own place: the painter takes it only while it is near its rule (painters.ts chase, LIMIT.figure)
                    v = (b - a) / math.dist(a, b)
                    self.assertLess(abs((at[0] - a[0]) * v[1] - (at[1] - a[1]) * v[0]) - 0.3, 0.6, round(c, 2))
                place = lambda size: at or T.figure_at(r, a, b, size)
                box = T.word(r, place(0.6), 1.0)
                size = max(0.6, 56 / ((box[3] - box[1]) / 1.1 * 1920))                                           # the painter makes it larger until 56 px are reached (lines.ts least)
                x0, y0, x1, y1 = T.word(r, place(size), size)
                self.assertTrue(x0 > 0.01 and x1 < 0.99 and y1 < 0.85, (it['painter'], c, x0, x1, y1))
                for i in s.J:
                    p0, q0, p1, q1 = T.bounds(r, s.body(i, t))
                    self.assertLess(max(0, min(x1, p1) - max(x0, p0)) * max(0, min(y1, q1) - max(y0, q0)) / ((x1 - x0) * (y1 - y0)), 0.25, (it['painter'], i, round(c, 2)))

    def test_nothing_of_the_near_side_in_the_picture(self):
        """the lowest line of sight passes over the boards beside the floor (x = -10.15, 1.05 m high): their dark back filled up to a fifth of the picture before"""
        for shot in (self.a, self.b):
            for k in shot['camera'][::5]:
                r = k['rig']
                (f, u, right), h = T.axes(r['yaw'], r['pitch']), math.tan(math.radians(r['fov']) / 2)
                eye = np.array(r['target']) - f * r['dist']
                for side in (-1, 0, 1):
                    ray = f - u * h + right * side * h * 9 / 16
                    self.assertGreater(eye[2] + ray[2] * (-10.15 - eye[0]) / ray[0], 1.05, f"boards in the picture at {k['at']} s")

    def test_camera_is_calm_and_on_one_side(self):
        for shot in (self.a, self.b):
            R = [k['rig'] for k in shot['camera']]
            self.assertTrue(all(44 <= r['yaw'] <= 112 for r in R), 'it stands on the strong side and goes with the ball')
            self.assertTrue(all(q['yaw'] >= p['yaw'] - 1e-3 for p, q in zip(R, R[1:])), 'it turns one way only')
            self.assertLess(max(abs(p['yaw'] - q['yaw']) * M.FPS for p, q in zip(R, R[1:])), 35)
            for r in R:
                x, y, z = [a - b * r['dist'] for a, b in zip(r['target'], T.axes(r['yaw'], r['pitch'])[0])]
                self.assertGreater(z, M.deck(x, y) + 1.35, 'in the stands')
                self.assertLess(M.bowl(x, y), 11.0, 'behind the LED ring: the picture is its back side')

    # ---- sound
    def test_music_only_and_on_the_beat(self):
        A = self.e['audio']
        self.assertTrue(all(q['src'].startswith('music/cinematic/') for q in A))
        for q in A:
            for v in (q['from'], q['at']):
                self.assertAlmostEqual(v / M.BEAT, round(v / M.BEAT), places=2)
        beat = lambda t: (self.start + self.clip(t)) / M.BEAT
        self.assertAlmostEqual(beat(self.s.last['t1'] + 0.06), 28, delta=0.08)                                  # the catch with the climax
        self.assertAlmostEqual(beat(self.s.make) * 2, 67, delta=0.12)                                           # the net on a half beat

    def test_same_play_same_film(self):
        self.assertEqual(json.dumps(M.Film(M.Story(PLAY, ANIM)).edit()), json.dumps(self.e))


if __name__ == '__main__':
    unittest.main()
