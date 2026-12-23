#!/usr/bin/env python3
"""Tests of the cinematic piece (tools/gev2/pieces/cinematic.py): clock, cameras, light, words, sounds. Run: OMP_NUM_THREADS=1 python3 tools/tests/test_gev2_cine.py"""
import json, math, os, sys, unittest
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / 'tools/gev2/pieces'))
import cinematic as c  # noqa: E402

ANIM = os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')
PLAYS = [p for p in ('gev2-iso', 'gev2-hammer') if os.path.exists(f'{ANIM}/{p}.anim.json')]


def screen(key, P):
    """x, y (0..1) and depth of points for a camera key (position, look, fov)"""
    pos, look, fov = np.asarray(key[0], float), np.asarray(key[1], float), key[2]
    f = c.unit(look - pos)
    r = c.unit(np.cross(f, [0, 0, 1]))
    q, ty = np.asarray(P) - pos, math.tan(math.radians(fov) / 2)
    z = q @ f
    return 0.5 + q @ r / z / (ty * 9 / 16) / 2, 0.5 - q @ np.cross(r, f) / z / ty / 2, z


class Clock(unittest.TestCase):
    def test_time_never_runs_backwards(self):
        K = [[0, 1.0], [0.5, 1.2], [1.4, 1.3], [2, 2.0]]
        t = [c.time_at(K, i / 100) for i in range(-10, 220)]
        self.assertTrue(all(b >= a - 1e-12 for a, b in zip(t, t[1:])))
        self.assertEqual((t[0], t[-1]), (1.0, 2.0))

    def test_beats_are_frames(self):
        self.assertEqual([c.frame(b) for b in (0, 8, 16, 24, 32, 40)], [0, 103, 206, 309, 411, 514])

    def test_house_between_keys(self):
        H = [{'at': 0, 'key': 0, 'rim': [0, 2.0]}, {'at': 1, 'key': 1, 'rim': [1.0, 2.0], 'ev': 0.8}]
        a = c.house_at(H, 0.5)
        self.assertAlmostEqual(a['key'], 0.5)
        self.assertEqual(a['rim'], [0.5, 2.0])
        self.assertAlmostEqual(a['ev'], 0.4)       # a missing exposure is 0, not 1
        self.assertEqual(c.house_at(H, 5)['key'], 1)

    def test_lamps_stand_where_the_shot_wants_them(self):
        cam = (np.array([0, -5, 1.0]), np.array([0, 0, 1.0]), 35)              # looks up the court: right is +x
        self.assertGreater(c.lamp(cam, 90, 20)[0], 5)
        self.assertGreater(c.lamp(cam, 180, 20)[1], 5)                          # behind the subject
        self.assertLess(c.film(cam, gold=-1)['rimFrom'][0][0], 0)               # gold rim on the left


@unittest.skipUnless(PLAYS, 'no baked animations on this machine')
class Pieces(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.S = {p: c.Stage(p, ANIM) for p in PLAYS}
        cls.P = {p: c.piece(S) for p, S in cls.S.items()}

    def test_length_and_beats(self):
        for p, (E, shots) in self.P.items():
            n = sum(round(s['duration'] * 30) for s in E['shots']) - sum(k['frames'] for k in E['cuts'])
            self.assertEqual(n, 510, p)
            self.assertEqual([s.a for s in shots[1:]], [s.b for s in shots[:-1]], p)       # no gap, no overlap on the clock of the music

    def test_same_output_twice(self):
        for p, S in self.S.items():
            self.assertEqual(json.dumps(c.piece(S)[0]), json.dumps(self.P[p][0]))

    def test_moving_mean_is_the_mean(self):
        S = next(iter(self.S.values()))
        a = S.avg('ball', '', 2.0, 0.5)
        b = np.mean([S.at('ball', '', 1.75 + (i + 0.5) / 2000) for i in range(1000)], 0)
        self.assertLess(np.abs(a - b).max(), 1e-3)

    def test_camera_stays_above_the_floor(self):
        for p, (E, shots) in self.P.items():
            for s in shots:
                self.assertGreater(min(k[0][2] for k in s.keys), 0.22, (p, s.name))

    def test_camera_never_jumps_inside_a_shot(self):
        for p, (E, shots) in self.P.items():
            for s in shots:
                q = np.array([[*k[0], *k[1]] for k in s.keys])
                self.assertLess(np.abs(np.diff(q, axis=0)).max(), 0.25, (p, s.name))    # metres per frame = 7.5 m/s

    def test_net_answers_where_the_ball_left(self):
        if 'gev2-iso' in self.P:                     # match cut: the ball stands at the same place of the picture in the last frame of the shot and the first of the net
            S, shots = self.S['gev2-iso'], self.P['gev2-iso'][1]
            a, b = [s for s in shots if s.name in ('jump shot', 'net')]
            x0, y0, _ = screen(a.keys[a.n - 1], [S.at('ball', '', c.time_at(a.K, (a.n - 1) / 30))])
            x1, y1, _ = screen(b.keys[0], [S.at('ball', '', c.time_at(b.K, 0))])
            self.assertLess(math.hypot(x1[0] - x0[0], y1[0] - y0[0]), 0.06)

    def test_both_feet_are_free_when_the_words_say_read_his_feet(self):
        for p, (E, shots) in self.P.items():
            S, s = self.S[p], next(x for x in shots if x.name == 'ball and feet')
            for i in (s.n - 8, s.n - 1):
                t, cam = c.time_at(s.K, i / 30), np.asarray(s.keys[i][0])[:2]
                P = {j: S.at(s.who[0], j, t) for j in ('toeL', 'toeR', 'anL', 'anR')}
                x, y, z = screen(s.keys[i], list(P.values()))
                self.assertTrue(x.min() > 0.02 and x.max() < 0.98 and y.max() < 0.72, (p, x, y))        # in the picture and above the words
                for j in ('anL', 'anR'):                                                              # no leg of somebody else in front of an ankle
                    v = P[j][:2] - cam
                    for w in S.A.players:
                        for q in ('anL', 'anR', 'knL', 'knR') if w != s.who[0] else ():
                            u = S.at(w, q, t)[:2] - cam
                            if 0 < u @ v < v @ v:
                                self.assertGreater(abs(u[0] * v[1] - u[1] * v[0]) / np.linalg.norm(v), 0.10, (p, j, w, q))

    def test_whole_bodies_where_the_shot_promises_them(self):
        E, shots = self.P[PLAYS[0]]
        for s in (s for s in shots if s.fit):
            out = 0
            for i, k in enumerate(s.keys[:-1]):
                t = c.time_at(s.K, i / 30)
                x, y, z = screen(k, [self.S[PLAYS[0]].at(w, j, t) for w in s.who for j in ('head', 'toeL', 'toeR', 'palmL', 'palmR')])
                out += not (x.min() > -0.005 and x.max() < 1.005 and y.min() > 0 and y.max() < 1 and z.min() > 0)
            self.assertLess(out / len(s.keys), 0.08, s.name)

    def test_the_defender_is_in_sight_while_he_leans(self):
        """the only explanation of the piece: from straight behind the ball handler his back covered the defender down to 0.28 of his body (three jurors saw it)"""
        limbs = [('neck', 'head', 0.10), ('shL', 'shR', 0.11), ('chest', 'pelvis', 0.17), ('hipL', 'hipR', 0.14)]
        limbs += [(a + s, b + s, r) for s in 'LR' for a, b, r in (('sh', 'el', 0.06), ('el', 'wr', 0.05), ('hip', 'kn', 0.10), ('kn', 'an', 0.07), ('an', 'toe', 0.05))]
        parts = {'head': 2, 'chest': 3, 'pelvis': 2, 'knL': 1.5, 'knR': 1.5, **{k: 1 for k in ('shL', 'shR', 'elL', 'elR', 'wrL', 'wrR', 'anL', 'anR')}}
        S, s = self.S[PLAYS[0]], next(x for x in self.P[PLAYS[0]][1] if x.name == 'the read')
        me, man, seen = s.who[0], s.who[1], []
        for i in range(0, s.n, 6):
            t, key = c.time_at(s.K, i / 30), s.keys[i]
            pos, look = np.asarray(key[0], float), np.asarray(key[1], float)
            f = c.unit(look - pos)
            r = c.unit(np.cross(f, [0, 0, 1]))

            def flat(q):
                z = (q - pos) @ f
                return np.array([(q - pos) @ r, (q - pos) @ np.cross(r, f)]) / z, z
            body = [(flat(S.at(me, a, t)), flat(S.at(me, b, t)), w) for a, b, w in limbs]
            hid = 0
            for j, w in parts.items():
                p, z = flat(S.at(man, j, t))
                for (a, za), (b, zb), rad in body:
                    k = float(np.clip((p - a) @ (b - a) / max(1e-9, (b - a) @ (b - a)), 0, 1))
                    near = za + (zb - za) * k
                    if near < z - 0.05 and np.linalg.norm(p - a - (b - a) * k) < rad / near:
                        hid += w
                        break
            seen.append(1 - hid / sum(parts.values()))
        self.assertGreater(np.mean(seen), 0.9, seen)
        self.assertGreater(min(seen), 0.7, seen)

    def test_words_can_be_read(self):
        for p, (E, _) in self.P.items():
            cues = sorted((q for x in E['layers'] if x['type'] == 'subtitles' for q in x['args']['cues']), key=lambda q: q['t0'])
            for q in cues:
                self.assertGreater(q['t1'] - q['t0'], max(0.85, 0.24 * len(q['text'].split())), q)
            for a, b in zip(cues, cues[1:]):
                self.assertGreaterEqual(b['t0'], a['t1'], (p, a, b))

    def test_no_shoe_of_a_leading_player_under_the_words(self):
        for p, (E, shots) in self.P.items():
            S, (sub, *high) = self.S[p], sorted((x['args'] for x in E['layers'] if x['type'] == 'subtitles'), key=lambda x: -x['y'])
            self.assertEqual(sub['y'], c.TEXT)                                                         # one height during the whole film
            for x in high:                                                                             # but for the opening of the duel: whole bodies down to the shoes, the words stand over the heads
                self.assertTrue(x['y'] < 0.26 and max(q['t1'] for q in x['cues']) <= shots[0].b * c.BEAT, (p, x))
                for q in x['cues']:
                    for i in range(round(q['t0'] * 30), round(q['t1'] * 30)):
                        k, t = shots[0].keys[i], c.time_at(shots[0].K, i / 30)
                        self.assertGreater(screen(k, [S.at(w, 'head', t) + [0, 0, 0.3] for w in shots[0].who])[1].min(), x['y'] + 0.02, (p, i))
            for s in (s for s in shots if s.who and s.name != 'ball and feet'):
                hit = 0
                for i in range(s.n):
                    if any(q['t0'] <= (s.f0 + i) / 30 < q['t1'] for q in sub['cues']):
                        x, y, _ = screen(s.keys[i], [S.at(w, j, c.time_at(s.K, i / 30)) for w in s.who for j in ('toeL', 'toeR', 'heelL', 'heelR')])
                        hit += bool(np.any((np.abs(y - c.TEXT) < 0.016) & (x > 0.2) & (x < 0.74)))
                self.assertLessEqual(hit, 6, (p, s.name))                                              # a step may touch the line for a fifth of a second

    def test_words_of_the_ribbon_are_whole_when_it_matters(self):
        """first frame, step past the hip, release: no word of the LED ribbon is cut by the edge, one phrase with the name is whole (Arena.tsx: path of the ribbon, 5 loops, 4 phrases, 0.022 per second)"""
        d, pts = 13 * 0.84 + 0.15, []
        hx, hy, r = 11.2 + d, 19.4 + d, 6 + d
        for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            pts += [(sx * (hx - r) + r * math.cos(math.radians(90 * i + 90 / 14 * j)), 14 + sy * (hy - r) + r * math.sin(math.radians(90 * i + 90 / 14 * j)), 0.55 + 13 * 0.42 + 1.22) for j in range(15)]
        P = np.array(pts + pts[:1])
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        at = lambda q: np.array([np.interp(q, s, P[:, j]) for j in range(3)])   # noqa: E731
        for p, (E, shots) in self.P.items():
            for x, spec in zip(shots, E['shots']):
                if not x.words:
                    continue
                pre, whole = x.pre / 30, 0
                f = round((x.words[0] + pre) * 30)
                for i, (phrase, m) in enumerate(c.LED):
                    for k in range(-1, 7):
                        mid = s[-1] / 5 * ((x.words[0] + pre + spec['boards']) * 0.022 - (i + 0.5) / 4 + k)
                        if not m < mid < s[-1] - m:
                            continue
                        for w in phrase.split(' '):
                            a = phrase.index(w) / len(phrase)
                            u, v, z = screen(x.keys[f], [at(mid + m * (0.5 - a)), at(mid + m * (0.5 - a - len(w) / len(phrase)))])
                            if z.min() < 1 or abs(u[1] - u[0]) > 1 or v.max() < 0 or v.min() > 1:
                                continue
                            inside = max(0.0, min(u.max(), 1) - max(u.min(), 0)) / (u.max() - u.min())
                            self.assertFalse(0.15 < inside < 0.85, (p, x.name, w, u))
                            whole += len(w) > 5 and inside > 0.99
                if p == 'gev2-iso' and x.name in ('dark hall', 'drive', 'jump shot'):
                    self.assertGreater(whole, 0, (p, x.name))

    def test_first_frame_is_a_picture(self):
        for p, (E, shots) in self.P.items():
            s, h = shots[0], c.house_at(E['shots'][0]['house'], 0)
            self.assertGreater(min(h['rim']), 2.5, p)                                                  # both outlines burn, stands and floor answer
            self.assertGreater(h['hall'], 0.1, p)
            x, y, _ = screen(s.keys[0], [self.S[p].at(w, j, s.K[0][1]) for w in s.who for j in ('head', 'toeL', 'toeR', 'heelL', 'heelR')])
            self.assertTrue(x.min() > 0 and x.max() < 1 and y.max() - y.min() > 0.45, (p, x, y))

    def test_true_shutter_costs_no_picture_and_no_jump(self):
        for p, (E, shots) in self.P.items():
            F, i = json.loads(json.dumps(E)), [s.name for s in shots].index('jump shot')
            k = c.frame(30.5) - shots[i].f0
            c.split(F, i, k)
            k -= k % 2
            q, a, b = E['shots'][i], F['shots'][i], F['shots'][i + 1]
            self.assertEqual(round(a['duration'] * 30) + round(b['duration'] * 30), round(q['duration'] * 30))
            for f in range(round(q['duration'] * 30)):
                s, g = (a, f) if f < k else (b, f - k)
                self.assertAlmostEqual(c.time_at(s['time'], g / 30), c.time_at(q['time'], f / 30), places=3)
                self.assertEqual(s['camera'][g]['rig'], q['camera'][f]['rig'])
                self.assertAlmostEqual(c.house_at(s['house'], g / 30).get('ev', 0), c.house_at(q['house'], f / 30).get('ev', 0), places=2)

    def test_restraint(self):
        for p, (E, _) in self.P.items():
            self.assertLessEqual(len(E['cuts']), 2)
            snd = E['audio'][1:]
            self.assertLessEqual(len(snd), 5)
            for q in snd:
                self.assertTrue((R / 'template/public' / q['src']).exists() and q['src'].startswith('sfx/e2a/'), q)
                self.assertGreaterEqual(q['at'], 0)


if __name__ == '__main__':
    unittest.main()
