"""E2A Graphics Engine V2 - what the bodies DO (tools/gev2/motion: plan, behave, handpose): shots are contested without contact, the handler probes
in a low stance, screeners are set, still and wide before the contact, the hand channel is in range and smooth, eyes turn at human speed.

    python3 -m pytest -q tools/tests/test_gev2_bodies.py

The play tests read finished files (GEV2_ANIM, default /tmp/gev2/anim, made by tools/gev2/bodies.py --all); they are skipped without them."""
import copy
import json
import os
import sys
import tempfile
import unittest

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(REPO, 'tools', 'gev2', 'motion'), os.path.join(REPO, 'tools', 'gev2')]
from anim import HAND_KINDS, HAND_NAMES, Anim, Rig, qconj, qmul, qrot  # noqa: E402
from behaviour import judge  # noqa: E402
from plan import FPS, LA, TO, contacts, plan_paths, roles  # noqa: E402
from track import sample_track  # noqa: E402

ANIM = os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')
PLAYS = ['gev2-spain', 'gev2-hammer', 'gev2-zone23', 'gev2-iso', 'gev2-rotation', 'spain-a-roll-ss', 'hammer-a-skip-ss', 'zo-main', 'e2al9-iso', 'lab-lm-right-v4']
FILES = [p for p in PLAYS if os.path.exists(os.path.join(ANIM, p + '.anim.json'))]
_cache = {}


def load(p):
    if p not in _cache:
        A = Anim.load(os.path.join(ANIM, p + '.anim.json'))
        with open(os.path.join(REPO, 'template', 'tactical', 'plays', p + '.json')) as f:
            play = json.load(f)
        _cache[p] = (A, play, judge(A, play))
    return _cache[p]


def line(n, a, b, f0=0, f1=None):
    """stands at a, runs to b between f0 and f1 with soft ends, stands at b"""
    f1 = n if f1 is None else f1
    x = np.clip((np.arange(n) - f0) / max(f1 - f0, 1), 0, 1)
    x = x * x * (3 - 2 * x)
    return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * x[:, None]


def shot_play(kind='shot', t0=3.0, defenders=(), n=300):
    """one shooter at the free throw line and defenders given as (path) -> (play, tracks)"""
    tr = {'O1': line(n, (0, 5.8), (0, 5.8))}
    tr.update({f'X{i + 1}': p for i, p in enumerate(defenders)})
    play = dict(players=[dict(id=k, team=k[0]) for k in tr], duration=n / FPS,
                ball=[dict(type='hold', player='O1', **{'from': 0.0, 'to': t0}), dict(type=kind, player='O1', t0=t0, t1=t0 + 1.0)])
    return play, tr


class Decisions(unittest.TestCase):
    """who reacts and how the tracks change: from distance, speed and time only"""

    def test_reaction_follows_distance_and_speed(self):
        n = 300
        play, tr = shot_play(defenders=[line(n, (0, 4.4), (0, 4.4)), line(n, (5.2, 4.2), (1.4, 4.9), 120, 190), line(n, (-3, 3), (-3, 3)), line(n, (-6, 1), (-6, 1))])
        r = {k: [x['kind'] for x in v] for k, v in roles(play, tr, n).items()}
        self.assertEqual(r['X1'], ['jump'])                            # in front of him and standing
        self.assertEqual(r['X2'], ['closeout'])                        # arrives at speed: he does not fly into the shooter
        self.assertEqual(r['X3'], ['active'])                          # a helper shows his hands
        self.assertEqual(r['X4'], [])                                  # too far to matter
        self.assertEqual(r['O1'], [])

    def test_names_do_not_matter(self):
        n = 300
        a, b = line(n, (0.3, 4.5), (0.3, 4.5)), line(n, (3.5, 3.0), (3.5, 3.0))
        p1, t1 = shot_play(defenders=[a, b])
        p2, t2 = shot_play(defenders=[b, a])
        r1, r2 = roles(p1, t1, n), roles(p2, t2, n)
        self.assertEqual([x['kind'] for x in r1['X1']], [x['kind'] for x in r2['X2']])
        self.assertEqual([x['kind'] for x in r1['X2']], [x['kind'] for x in r2['X1']])

    def test_rim_protector_goes_up_with_both_arms(self):
        n = 300
        play, tr = shot_play('layup', defenders=[line(n, (0, 2.4), (0, 2.4)), line(n, (1.2, 3.9), (1.2, 3.9))])
        tr['O1'] = line(n, (0, 7.5), (0, 3.4), 110, 185)
        r = roles(play, tr, n)
        self.assertTrue(r['X1'][0]['both'])
        self.assertEqual(r['X1'][0]['kind'], 'jump')

    def test_landing_space_and_straight_jump(self):
        n = 300
        play, tr = shot_play(defenders=[line(n, (0, 5.2), (0, 5.2))])                   # authored 0.6 m in front of the shooter
        out, react, _, _ = plan_paths(play, tr, n)
        f0 = 180
        d = np.linalg.norm(out['X1'] - out['O1'], axis=1)
        self.assertGreater(d[f0 + TO:f0 + 40].min(), 0.93)
        self.assertLess(np.linalg.norm(out['X1'][f0 + LA] - out['X1'][f0 + TO]), 0.20)       # goes up, does not fly forward
        np.testing.assert_allclose(out['O1'], tr['O1'], atol=1e-9)                              # the shooter is never moved
        self.assertLess(np.linalg.norm(np.diff(out['X1'], axis=0), axis=1).max() * FPS, 2.5)     # no jump in the path

    def test_nothing_changes_without_a_reason(self):
        n = 240
        tr = {'O1': line(n, (0, 9), (0, 9)), 'X1': line(n, (0, 7.6), (0, 7.6)), 'O2': line(n, (5, 5), (6, 8), 60, 160), 'X2': line(n, (4, 4), (4.6, 6.4), 60, 160)}
        play = dict(players=[dict(id=k, team=k[0]) for k in tr], duration=n / FPS, ball=[dict(type='hold', player='O1', **{'from': 0.0, 'to': 4.0})])
        out, react, hits, sets = plan_paths(play, tr, n)
        for k in tr:
            np.testing.assert_allclose(out[k], tr[k], atol=1e-9)
        self.assertEqual(hits, [])
        self.assertFalse(any(react.values()) or any(sets.values()))

    def test_screener_is_set_earlier(self):
        n = 300
        tr = {'O1': line(n, (0, 9), (0, 9)), 'O5': line(n, (1.2, 4.0), (1.0, 8.2), 60, 150), 'X1': line(n, (0.4, 7.9), (0.4, 7.9))}
        play = dict(players=[dict(id=k, team=k[0]) for k in tr], duration=n / FPS, ball=[dict(type='hold', player='O1', **{'from': 0.0, 'to': 5.0})],
                    actions={'O5': [{'type': 'screen', 'from': 2.5, 'to': 4.0, 'face': 'X1'}]})
        out, _, hits, sets = plan_paths(play, tr, n)

        def arrival(x):
            v = np.linalg.norm(np.gradient(x, axis=0), axis=1) * FPS
            return 60 + int(np.where(v[60:] > 0.3)[0][-1])
        self.assertGreaterEqual(arrival(tr['O5']) - arrival(out['O5']), 9)                    # about 0.2 s
        self.assertTrue(sets['O5'] and sets['O5'][0][0] < 150)
        self.assertEqual([h[:2] for h in hits], [('O5', 'X1')])
        self.assertEqual([h[:2] for h in contacts(play, tr, n)], [('O5', 'X1')])
        d = np.linalg.norm(out['X1'] - out['O5'], axis=1)[155:235]
        self.assertTrue(0.43 < d.min() < 0.56)                       # into the screener (the skins decide the last centimetres), then round him, not through him
        self.assertGreater(d[60:].min(), 0.60)

    def test_same_input_same_output(self):
        n = 300
        play, tr = shot_play(defenders=[line(n, (0.4, 4.9), (0.4, 4.9)), line(n, (5, 4), (1.2, 5.0), 100, 175)])
        a = plan_paths(copy.deepcopy(play), {k: v.copy() for k, v in tr.items()}, n)[0]
        b = plan_paths(copy.deepcopy(play), {k: v.copy() for k, v in tr.items()}, n)[0]
        for k in a:
            np.testing.assert_array_equal(a[k], b[k])


def turning(q):
    """turning speed of a bone, degrees a second, mean of three frames"""
    d = np.degrees(2 * np.arccos(np.abs((q[1:] * q[:-1]).sum(-1)).clip(0, 1))) * FPS
    return np.convolve(d, np.ones(3) / 3, 'same')


@unittest.skipUnless(FILES, 'no finished plays (tools/gev2/bodies.py --all)')
class Plays(unittest.TestCase):

    def every(self, kind, check, least):
        """check(play name, animation, play, entry) for every entry of the basketball judge; with all ten files at least `least` of them"""
        seen = 0
        for p in FILES:
            A, play, r = load(p)
            for x in r[kind]:
                with self.subTest(play=p, x=x):
                    seen += bool(check(p, A, play, x))
        if len(FILES) == len(PLAYS):
            self.assertGreaterEqual(seen, least)

    def test_every_shot_within_two_metres_is_contested(self):
        def check(p, A, play, c):
            self.assertGreater(c['hand'], 0.25)                            # the wrist is above the shoulder at the release
            return True
        self.every('contests', check, 7)

    def test_a_contest_does_not_touch_the_shooter(self):
        def check(p, A, play, c):
            self.assertGreater(c['gap'], 0.10)
            self.assertGreater(c['arm_gap'], 0.0)
            self.assertIsNot(c['both'], False)                             # who jumps lands on both feet
            return True
        self.every('contests', check, 7)

    def test_the_shooter_finishes_his_shot(self):
        def check(p, A, play, r):
            self.assertGreater(r['follow'], 0.35)                          # half a second later the hand is still up
            if r['shot'] == 'layup':
                self.assertGreater(r['knee'], -0.22)                       # one knee drives up
            if 'land' in r:
                self.assertLess(r['hip'], 0.86)                            # the landing is soft
                self.assertTrue(45 < r['flex'] < 100)
            return True
        self.every('finish', check, 9)

    def test_the_handler_probes_low(self):
        def check(p, A, play, s):
            if s['seconds'] < 0.5:
                return False
            self.assertTrue(0.76 <= s['hip'] <= 0.86)                      # share of the standing hip height
            self.assertGreater(s['ankles'], 0.36)
            self.assertLess(s['ball'], 0.56)
            return True
        self.every('stance', check, 8)

    def test_screeners_are_set_still_and_wide(self):
        def check(p, A, play, s):
            if s['contact'] is None:
                return False
            self.assertLess(s['set'], s['contact'] - 0.2)
            self.assertGreater(s['ankles'], 0.40)
            self.assertTrue(0.82 <= s['hip'] <= 0.90)                      # he sits in the screen
            f = np.arange(int((s['t'] + s['set']) * FPS), int((s['t'] + s['contact']) * FPS))
            own = sample_track(play['tracks'][s['who']], f / FPS)
            if np.linalg.norm(np.ptp(own, axis=0)) < 0.15:                 # a screener whom the play itself moves has to move his feet
                self.assertLess(s['feet_moved'], 0.15)
            return True
        self.every('screens', check, 6)

    def test_screeners_do_not_snap(self):
        """turning into the screen and out of it at human speed"""
        def check(p, A, play, s):
            pl = A.players[s['who']]
            w = slice(max(0, int((s['t'] - 0.9) * FPS)), int((s['t'] + 2.2) * FPS))
            self.assertLess(turning(pl.q[:, Rig.get(pl.rig).index['hips']])[w].max(), 560)
            return True
        self.every('screens', check, 8)

    def test_no_body_through_a_body(self):
        def check(p, A, play, o):
            self.assertLess(o['depth'], 0.06)
            self.assertLessEqual(o['frames'], 12)
            return True
        self.every('overlap', check, 0)

    def test_heads_turn_at_human_speed(self):
        """no owl necks: the face stays within 85 degrees of the chest and turns slower than 620 degrees a second"""
        ex = np.array([0.0, -1.0, 0.0])
        for p in FILES:
            A = load(p)[0]
            for k, pl in A.players.items():
                R, y = Rig.get(pl.rig), {}
                for b in ('head', 'chest'):
                    v = qrot(qmul(pl.q[:, R.index[b]], qconj(R.R[R.index[b]])), np.broadcast_to(ex, (A.n, 3)))
                    y[b] = np.arctan2(v[:, 1], v[:, 0])
                rel = np.degrees(np.abs((y['head'] - y['chest'] + np.pi) % (2 * np.pi) - np.pi))
                with self.subTest(play=p, player=k):
                    self.assertLess(np.percentile(rel, 99.5), 85)
                    self.assertLess(turning(pl.q[:, R.index['head']]).max(), 620)


@unittest.skipUnless(FILES, 'no finished plays (tools/gev2/bodies.py --all)')
class Strip(unittest.TestCase):

    @unittest.skipUnless(FILES, 'needs finished files')
    def test_real_mesh_without_a_browser(self):
        from PIL import Image
        import meshstrip as MS
        A = load(FILES[0])[0]
        with tempfile.TemporaryDirectory() as d:
            src, out = os.path.join(d, 'a.anim.json'), [os.path.join(d, f'{i}.png') for i in (0, 1)]
            A.save(src)
            for o in out:
                MS.sheet([src], ['O1', 'X1'], [1.0], o, size=(120, 170))
            im = [np.asarray(Image.open(o)).astype(int) for o in out]
        self.assertEqual(im[0].shape, (170, 120, 3))
        self.assertTrue((im[0] == im[1]).all())                                                       # same file, same picture
        self.assertGreater((np.abs(im[0] - im[0][0, -1]).sum(-1) > 60).mean(), 0.3)                    # floor and two athletes are there


class Hands(unittest.TestCase):

    def test_range_sum_and_smoothness(self):
        for p in FILES:
            A = load(p)[0]
            for k, pl in A.players.items():
                self.assertIsNotNone(pl.hands, f'{p} {k}')
                self.assertEqual(sorted(pl.hands), sorted(HAND_NAMES))
                W = np.stack([pl.hands[h] for h in HAND_NAMES])
                self.assertEqual(W.shape, (8, A.n))
                self.assertGreaterEqual(W.min(), 0)
                self.assertLessEqual(W.max(), 1)
                self.assertLessEqual(max(W[:4].sum(0).max(), W[4:].sum(0).max()), 1.02)               # one hand, one shape (8 bit rounding)
                self.assertLess(np.abs(np.diff(W, axis=1)).max(), 0.20, f'{p} {k}')                      # a full change takes about 0.1 s

    def test_hands_follow_the_ball(self):
        for p in FILES:
            A, play, _ = load(p)
            for e in play['ball']:
                f0 = int(round(e.get('t0', 0) * FPS))
                if e['type'] == 'shot' and f0 + 12 < A.n:
                    h = A.players[e['player']].hands
                    self.assertGreater(max(h['flick.L'][f0 + 8], h['flick.R'][f0 + 8]), 0.6, f'{p} follow-through')
                    self.assertGreater(max(h['grip.L'][f0 - 14], h['grip.R'][f0 - 14]), 0.8, f'{p} ball in the hands')
                if e['type'] == 'pass' and int(e['t1'] * FPS) < A.n:
                    h, f1 = A.players[e['to']].hands, int(e['t1'] * FPS)
                    self.assertGreater(max(h['open.L'][f1 - 8], h['open.R'][f1 - 8]), 0.4, f'{p} hands ready')
                    if f1 + 8 < A.n:
                        self.assertGreater(max(h['grip.L'][f1 + 8], h['grip.R'][f1 + 8]), 0.6, f'{p} catch')

    def test_a_contest_is_an_open_hand(self):
        for p in FILES:
            A, play, r = load(p)
            for c in r['contests']:
                h, f = A.players[c['who']].hands, int(round(c['t'] * FPS))
                self.assertGreater(max(h['open.L'][f], h['open.R'][f]), 0.8, f'{p} {c}')

    @unittest.skipUnless(FILES, 'needs finished files')
    def test_round_trip_and_files_without_hands(self):
        A = Anim.load(os.path.join(ANIM, FILES[0] + '.anim.json'))
        a = next(iter(A.players.values()))
        b = list(A.players.values())[1]
        want = {k: v.copy() for k, v in a.hands.items()}
        b.hands = None
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'x.anim.json')
            A.save(f)
            B = Anim.load(f)
            raw = json.load(open(f))
        pa, pb = list(B.players.values())[:2]
        for k in want:
            np.testing.assert_allclose(pa.hands[k], want[k], atol=0.003)
        self.assertIsNone(pb.hands)
        self.assertNotIn('hands', raw['players'][list(B.players)[1]] if isinstance(raw['players'], dict) else raw['players'][1])
        self.assertEqual(len(HAND_KINDS) * 2, len(HAND_NAMES))


if __name__ == '__main__':
    unittest.main()
