#!/usr/bin/env python3
"""Tests of the generator of the tactical piece (tools/gev2/pieces/tactical.py): what must stay true when the bodies or the marks of a play change.
Need the baked animations (GEV2_ANIM, default /tmp/gev2/anim); without them they are skipped.   python3 tools/tests/test_gev2_tactical.py"""
import json
import math
import os
import re
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'gev2', 'pieces'))
import tactical as T  # noqa: E402

ANIM = os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')
PLAYS = [p for p in T.LESSON if os.path.exists(f'{ANIM}/{p}.anim.json')]
MAIN, ZONE = 'gev2-rotation', 'gev2-zone23'


def text(f):
    with open(f'{ROOT}/template/src/gev2/{f}') as h:
        return h.read()


def clip_of(take, play, after=0.0):
    """second of the shot in which the play reaches this moment (after the way back of the opening)"""
    K = take['time']
    for (a, p), (b, q) in zip(K, K[1:]):
        if a >= after and p <= play <= q:
            return a + (b - a) * (play - p) / max(1e-9, q - p)
    raise AssertionError(play)


class Units(unittest.TestCase):
    def test_units_are_lower_case(self):
        for f in ('vfx/painters.ts', 'edit/graphics.tsx'):
            self.assertIsNone(re.search(r'toFixed\(\d\)\} [MS]`|unit="(M|KM/H|S)"', text(f)), f)

    def test_generator_and_painter_know_the_same_figure(self):
        c = {k: float(v) for k, v in re.findall(r'(\w+): ([\d.]+)', re.search(r'FIGURE = \{([^}]+)\}', text('vfx/light.ts'))[1])}
        for unit, w in (('m', 0.76), ('s', 0.44)):
            self.assertAlmostEqual(T.FIGURE[unit], (2 * c['cell'] + c['dot'] + c['gap'] + c['unit'] * w) / 0.86, places=3)


@unittest.skipUnless(PLAYS, 'no baked animation')
class Tactical(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.S = {p: T.Story(p, ANIM) for p in PLAYS}
        cls.P = {p: T.Piece(s) for p, s in cls.S.items()}
        cls.E = {p: x.edit() for p, x in cls.P.items()}

    def each(self):
        for p, e in self.E.items():
            yield p, self.S[p], self.P[p], e, e['shots'][0]

    def rig(self, take, c):
        return take['camera'][min(len(take['camera']) - 1, int(round(c * T.FPS)))]['rig']

    # ---- time and music
    def test_length_beats_and_music(self):
        for p, s, x, e, take in self.each():
            self.assertTrue(17 <= sum(q['duration'] for q in e['shots']) <= 20.5, p)
            for name, play in (('first pass', s.first['t0']), ('last pass', s.last['t0']), ('basket', s.make)):
                beat = clip_of(take, play, x.T['freeze'][0]) / T.MUSIC['beat']
                self.assertLess(abs(beat - round(beat)), 0.02, f'{p}: {name} on beat {beat:.2f}')

    def test_question_and_frozen_picture_are_the_same_moment(self):
        for p, s, x, e, take in self.each():
            self.assertLess(abs(T.play_at(take['time'], 0.5) - T.play_at(take['time'], x.T['freeze'][0] + 1)), 0.08, p)
            K = [k for k in take['time'] if k[0] > x.T['act'][0] - 0.05]
            self.assertTrue(all(b[0] > a[0] and b[1] >= a[1] for a, b in zip(K, K[1:])), f'{p}: after the way back the play only runs forward')

    def test_last_card_closes_on_the_last_hit(self):
        for p, s, x, e, take in self.each():
            q = next(q for q in e['layers'] if q['type'] == 'closing')
            self.assertLess(abs(q['t0'] + q['args']['cover'] / q['args']['pace'] - x.T['closing'][0]), 0.04, p)

    # ---- the cover
    def test_question_is_complete_in_the_first_frame(self):
        for p, s, x, e, take in self.each():
            self.assertLessEqual(next(q for q in e['layers'] if q['type'] == 'hook')['t0'], -0.7, p)
            r, t = self.rig(take, 0), T.play_at(take['time'], 0)
            for i in (s.handler, s.open_man):
                b = T.bounds(r, s.body(i, t))
                self.assertTrue(b[0] > 0.03 and b[2] < 0.97 and b[1] > 0.34 and b[3] < 0.9, f'{p}: {i} on the cover {b}')

    # ---- what is written and measured
    def test_words_are_measured(self):
        s = self.S.get(MAIN)
        if not s:
            self.skipTest('no rotation play')
        left = math.dist(s.at(s.helper, s.t_freeze), s.at(s.open_man, s.t_freeze))
        self.assertLess(abs(left - s.help['geometry'].get('left_m')), 0.15, 'distance to his man: drawn bodies against the intelligence')
        self.assertEqual([(c['d'], c['o']) for c in s.chasers], [('X3', 'O4'), ('X4', 'O3')])
        # the metres on the floor are measured live by the painter between the drawn bodies: helper to his man, first and second rotation
        run = [(f['args']['d'], f['args']['o']) for f in self.E[MAIN]['shots'][0]['floor'] if f['painter'] == 'chase']
        self.assertEqual(run, [('X4', 'O4'), ('X3', 'O4'), ('X4', 'O3')])
        for c in s.chasers:
            self.assertLess(abs(math.dist(s.at(c['d'], c['t0']), s.at(c['o'], c['t0'])) - c['m']), 0.4, c['d'])   # feet of a running man against his hips

    def test_figures_stand_free(self):
        """for its whole life no body stands before a figure, no app button over it, and it is inside the picture and above the subtitle"""
        for p, s, x, e, take in self.each():
            n = 0
            for it in take['floor']:
                if it['painter'] != 'chase':
                    continue
                a, n = it['args'], n + 1
                for k in range(12):
                    c = it['clip'][0] + 0.12 + (it['clip'][1] - it['clip'][0] - 0.2) * k / 11
                    r, t = self.rig(take, c), T.play_at(take['time'], c)
                    # the painter puts the figure on its rule since V2.1 (vfx/lines.ts figureAt), the generator no longer names a place
                    x0, y0, x1, y1 = T.word(r, a.get('at') or T.figure_at(r, s.at(a['d'], t), s.at(a['o'], t), a.get('size', 0.5)), a.get('size', 0.5))
                    self.assertTrue(x0 > 0.03 and x1 < 0.92 and y1 < 0.76, (p, a, c, x0, x1, y1))
                    for i in s.J:
                        p0, q0, p1, q1 = T.bounds(r, s.body(i, t))
                        part = max(0, min(x1, p1) - max(x0, p0)) * max(0, min(y1, q1) - max(y0, q0)) / ((x1 - x0) * (y1 - y0))
                        self.assertLess(part, 0.2, (p, i, a, round(c, 2)))
            self.assertEqual(n, 3, p)

    def test_titles_fit(self):
        for p, s, x, e, take in self.each():
            for q in e['layers']:
                if q['type'] == 'hook':
                    size = q['args']['size']
                    self.assertTrue(110 < size <= 176, f'{p}: {q["args"]["lines"]} at {size}')
                    self.assertGreaterEqual(T.title(q['args']['lines']), size)

    def test_at_most_two_ideas(self):
        for p, s, x, e, take in self.each():
            for q in e['shots']:
                I = [f for f in q.get('floor', []) if f['painter'] != 'playerRing']
                for k in range(int(q['duration'] * 30)):
                    on = [f['painter'] for f in I if f['clip'][0] + 0.1 <= k / 30 <= f['clip'][1] - 0.1]
                    self.assertLessEqual(len(on), 2, f'{p}: {on}')

    # ---- the camera
    def test_floor_and_light_do_not_blink_between_two_figures(self):
        soft = lambda x: (lambda u: u * u * (3 - 2 * u))(min(1.0, max(0.0, x)))
        for p, s, P, e, take in self.each():
            def level(it, t):
                (a, b), i, o = it['clip'], it['in'], it['out']
                return min(soft((t - a) / i) if i else float(t >= a), soft((b - t) / o) if o else float(t <= b))
            room = [f for f in take['floor'] if f['painter'] == 'room' or f['args'].get('room')]
            if len(room) < 3 or room[1]['args']['room'] != 'still':
                continue
            a, z = room[0]['clip'][0] + 0.1, room[1]['clip'][1] - 0.1
            for f in range(math.ceil(a * T.FPS), math.floor(z * T.FPS)):
                self.assertAlmostEqual(sum(level(x, f / T.FPS) for x in room[:2]), 1.0, places=2, msg=f'{p} floor {f}')
            calm = take['calm'][-3:]
            for f in range(math.ceil((calm[0]['clip'][0] + 0.3) * T.FPS), math.floor((calm[-1]['clip'][1] - 0.3) * T.FPS)):
                self.assertAlmostEqual(sum(level(x, f / T.FPS) for x in calm), 1.0, places=2, msg=f'{p} light {f}')

    def test_ball_and_rim_stay_while_the_camera_goes_round(self):
        """time stands still, only the camera moves: ball and rim are the two things that keep the direction of the attack"""
        for p, s, x, e, take in self.each():
            fz = x.T['freeze'][0]
            for k in range(21):
                c = fz + k * 0.1
                b, r = T.bounds(self.rig(take, c), [list(s.ball(T.play_at(take['time'], c)))]), T.bounds(self.rig(take, c), T.RIM)
                self.assertTrue(0.06 < b[0] < 0.94 and 0.06 < b[1] < 0.8, f'{p}: ball at {b[0]:.2f} {b[1]:.2f}, {c:.2f} s')
                self.assertTrue(0.03 < r[0] and r[2] < 0.97 and 0.03 < r[1] < 0.6, f'{p}: rim at {r[0]:.2f} {r[1]:.2f}, {c:.2f} s')

    def test_feet_stay_above_the_subtitle(self):
        for p, s, x, e, take in self.each():
            for k in range(int((x.T['act'][0] + 0.4) * 30), len(take['camera']), 3):
                c = take['camera'][k]['at']
                t = T.play_at(take['time'], c)
                for q in take['cam']['essential']:
                    if q['t0'] <= t <= q['t1']:
                        self.assertLess(max(T.bounds(self.rig(take, c), s.body(i, t))[3] for i in q['ids']), 0.775, f'{p}: feet in the subtitle at {c:.2f} s')

    def test_no_line_of_the_floor_runs_through_the_words(self):
        """the two gold lines round the floor (9.47 and 9.92-10.02 m), sidelines, arc and free-throw circle against the box of every subtitle, seen with the real camera"""
        import numpy as np
        way = lambda p, q: np.array([[p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, 0] for u in np.linspace(0, 1, 240)])
        turn = lambda r, y, a: np.array([[r * math.cos(x), y + r * math.sin(x), 0] for x in np.linspace(a, math.pi - a, 240)])
        lines = [way((x, -2), (x, 28)) for x in (-10.02, -9.92, -9.47, -7.5, 7.5, 9.47, 9.92, 10.02)] + [turn(6.75, 1.575, 0.212), turn(1.8, 5.8, 0)]
        films = [self.E[MAIN]] if MAIN in self.E else []
        films += [T.Chain(T.Story(ZONE, ANIM, True)).edit()] if ZONE in PLAYS else []
        for e in films:
            take = e['shots'][0]
            for c in next(x for x in e['layers'] if x['type'] == 'subtitles')['args']['cues']:
                F, hit = range(int(c['t0'] * T.FPS) + 3, min(int(c['t1'] * T.FPS) - 2, len(take['camera']) - 1)), 0
                for f in F:
                    r = take['camera'][f]['rig']
                    d, u, rt = T.axes(r['yaw'], r['pitch'])
                    V, eye = math.tan(math.radians(r['fov']) / 2), np.array(r['target']) - d * r['dist']
                    for q in lines:
                        z = (q - eye) @ d
                        x, y = 0.5 + 0.5 * ((q - eye) @ rt) / (z * V * 9 / 16), 0.5 - 0.5 * ((q - eye) @ u) / (z * V)
                        if ((z > 0.1) & (abs(x - 0.5) < 0.0117 * len(c['text'])) & (abs(y - 0.78) < 0.012)).any():
                            hit += 1
                            break
                self.assertLessEqual(hit / len(F), 0.4 if e is not films[0] and len(F) < 40 else 0.12, f"{e['id']}: {c['text']}")      # the chain goes to the rim under its last short line

    def test_release_arc_and_rim_in_one_picture(self):
        for p, s, x, e, take in self.each():
            for k in range(12):
                t = s.shot['t0'] + (s.make - s.shot['t0']) * k / 11
                c = x.release + t - s.shot['t0']
                for q in (list(s.ball(t)), [0, 1.575, 3.05]):
                    b = T.bounds(self.rig(take, c), [q])
                    self.assertTrue(0.03 < b[0] < 0.97 and 0.02 < b[1] < 0.8, (p, c, b))
        s, x, take = self.S.get(MAIN), self.P.get(MAIN), self.E.get(MAIN, {'shots': [0]})['shots'][0]
        if s:
            h = T.bounds(self.rig(take, x.release), s.body(s.shooter, s.shot['t0']))
            self.assertGreater(h[3] - h[1], 0.25, 'the shooter is large')

    # ---- the file
    def test_the_exporter_decides_the_quality(self):
        """a tier the engine does not know stops the browser, a tier in a shot beats the preset"""
        names = re.search(r"TIERS: Record<([^,]+), Tier>", text('post.ts'))[1]
        for p, s, x, e, take in self.each():
            self.assertNotIn('tier', e)
            self.assertFalse([q for q in e['shots'] if 'tier' in q], p)
            self.assertIn(f"'{T.Piece(s, tier='PRODUCTION').edit()['tier']}'", names)

    def test_deterministic(self):
        for p, s, x, e, take in self.each():
            self.assertEqual(json.dumps(T.Piece(T.Story(p, ANIM)).edit()), json.dumps(e))

    def test_chain(self):
        """the short cut of any play: one shot, 6-8 s, the play only runs forward"""
        if ZONE not in PLAYS:
            self.skipTest('no zone play')
        s = T.Story(ZONE, ANIM, True)
        e = T.Chain(s).edit()
        self.assertEqual(len(e['shots']), 1)
        self.assertTrue(6 <= e['shots'][0]['duration'] <= 8)
        self.assertEqual((s.handler, s.helper, s.open_man), ('O1', 'X3', 'O4'))
        self.assertTrue(all(b[1] >= a[1] for a, b in zip(e['shots'][0]['time'], e['shots'][0]['time'][1:])))


if __name__ == '__main__':
    unittest.main()
