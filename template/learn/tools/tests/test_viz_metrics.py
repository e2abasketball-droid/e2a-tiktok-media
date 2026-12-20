#!/usr/bin/env python3
"""Tests of learn/lib/viz_metrics.py (V004 viz-lab): one positive + one negative synthetic fixture per metric, the ov3
mappers through teach_overlays.validate, and (when the shared cache /tmp/learnreg/props_cur exists) accuracy floors on
the real masters' plays.
  python3 template/learn/tools/tests/test_viz_metrics.py
"""
import json, os, sys, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'lib')
sys.path.insert(0, LIB)
import teach_overlays as T  # noqa: E402
import viz_metrics as V  # noqa: E402

CACHE = '/tmp/learnreg/props_cur'


def still(x, y, d=6.0):
    return [[0, x, y], [d, x, y]]


def mk(tr, ball, d=6.0, **kw):
    return {'id': 'fx', 'duration': d, 'tracks': tr, 'ball': ball, **kw}


def base(**over):
    """5 v 5 half court: O1 top with the ball, wings, corners; each X 1 m inside his man."""
    tr = {'O1': still(0, 9), 'O2': still(5.5, 6.5), 'O3': still(-5.5, 6.5), 'O4': still(6.6, 1.0), 'O5': still(-6.6, 1.0),
          'X1': still(0, 8), 'X2': still(4.8, 5.8), 'X3': still(-4.8, 5.8), 'X4': still(5.8, 1.3), 'X5': still(-5.8, 1.3)}
    tr.update(over)
    return tr


HOLD1 = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 6}]
SHOT = {'id': 's', 'at': 0, 'remap': [[0, 0], [6, 6]], 'camera': [{'at': 0, 'rig': {'type': 'orbit', 'yaw': -10}}]}


class Metrics(unittest.TestCase):
    def test_passing_lanes(self):
        p = mk(base(), HOLD1)
        r = V.passing_lanes(p, 1.0)
        self.assertTrue(all(l['open'] for l in r['lanes']))                          # nobody in any lane
        p2 = mk(base(X2=still(2.75, 7.75)), HOLD1)                                    # X2 sits in the O1->O2 lane
        l = next(l for l in V.passing_lanes(p2, 1.0)['lanes'] if l['dst'] == 'O2')
        self.assertFalse(l['open']); self.assertEqual(l['by'], 'X2')

    def test_spacing_heatmap(self):
        r = V.spacing_heatmap(mk(base(), HOLD1), 1.0)
        self.assertGreater(r['min_pair'], 3.0)
        packed = V.spacing_heatmap(mk(base(O2=still(1, 9), O3=still(-1, 9)), HOLD1), 1.0)
        self.assertLess(packed['min_pair'], 1.1)
        self.assertLess(packed['hull_area'], r['hull_area'])
        g = r['grid']; j, i = int(8 / 0.75), int(7.5 / 0.75)                         # the cell on X1 is ~0 m open
        self.assertLess(g[j][i], 0.6)

    def test_defensive_gaps(self):
        wide = V.defensive_gaps(mk(base(X2=still(6.8, 5.8), X3=still(-6.8, 5.8)), HOLD1), 1.0)
        self.assertTrue(any(g['drivable'] for g in wide['gaps']))
        tight = {k: still(x, 4.0) for k, x in zip(['X1', 'X2', 'X3', 'X4', 'X5'], [-2.4, -1.2, 0, 1.2, 2.4])}
        r = V.defensive_gaps(mk({**base(), **tight}, HOLD1), 1.0)
        self.assertFalse(any(g['drivable'] for g in r['gaps']))
        self.assertTrue(all(abs(g['width'] - 1.2) < 1e-6 for g in r['gaps']))      # neighbours only (Gabriel)

    def test_screen_angle(self):
        tight = mk(base(O1=[[0, -3, 8], [1, 0, 8.5], [2, 1.5, 6]], O5=still(0, 7.7, 2)), HOLD1, d=2)
        r = V.screen_angle(tight, 'O5', 'O1', 0, 2)
        self.assertTrue(r['tight']); self.assertGreater(r['turn_deg'], 30)
        loose = mk(base(O1=[[0, -3, 10.5], [1, 0, 10.5], [2, 3, 10.5]], O5=still(0, 7.7, 2)), HOLD1, d=2)
        r2 = V.screen_angle(loose, 'O5', 'O1', 0, 2)
        self.assertFalse(r2['tight']); self.assertLess(r2['turn_deg'], 5)

    def test_player_separation(self):
        p = mk(base(O1=[[0, 0, 9], [3, 0, 3], [6, 0, 3]], X1=still(2, 8)), HOLD1)
        r = V.player_separation(p, 'O1', 'X1')
        self.assertAlmostEqual(r['max']['d'], 5.39, places=1); self.assertGreaterEqual(r['max']['t'], 3.0)
        self.assertAlmostEqual(r['min']['d'], 2.0, places=1); self.assertAlmostEqual(r['min']['t'], 0.5, places=1)

    def test_driving_lanes(self):
        clear = {k: still(x, 9.5) for k, x in zip(['X1', 'X2', 'X3', 'X4', 'X5'], [-6, -4, 4, 6, 7])}
        r = V.driving_lanes(mk({**base(), **clear}, HOLD1), 1.0)
        self.assertTrue(next(l for l in r['lanes'] if l['name'] == 'rim')['open'])
        wall = V.driving_lanes(mk(base(X1=still(2.5, 9), X5=still(0, 4.0)), HOLD1), 1.0)
        rim = next(l for l in wall['lanes'] if l['name'] == 'rim')
        self.assertFalse(rim['open']); self.assertEqual(rim['by'], 'X5')

    def test_help_defense(self):
        drive = [[0, 5.5, 6.5], [1, 5.5, 6.5], [3, 2.5, 3.0], [6, 2.5, 3.0]]
        ball = [{'type': 'hold', 'player': 'O2', 'from': 0, 'to': 6}]
        helped = mk(base(O2=drive, X4=[[0, 5.8, 1.3], [2, 5.8, 1.3], [3, 2.2, 2.0], [6, 2.2, 2.0]]), ball)
        r = V.help_defense(helped, 2.9, 'O2')
        self.assertEqual(r['first_helper'], 'X4'); self.assertEqual(next(h for h in r['helpers'] if h['id'] == 'X4')['left'], 'O4')
        alone = mk(base(O2=drive, X1=still(0, 11), X3=still(-6, 9), X4=still(7, 3), X5=still(-7, 3)), ball)
        self.assertIsNone(V.help_defense(alone, 2.9, 'O2')['first_helper'])

    def test_closeout_distance(self):
        ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 1}, {'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': 1, 't1': 1.6},
                {'type': 'hold', 'player': 'O3', 'from': 1.6, 'to': 2.6}, {'type': 'shot', 'player': 'O3', 't0': 2.6, 't1': 3.5}]
        fast = mk(base(X3=[[0, -2, 6], [1, -2, 6], [2.0, -4.6, 6.4], [6, -4.6, 6.4]]), ball)
        r = V.closeout_distance(fast, 'X3', 'O3')
        self.assertFalse(r['late']); self.assertTrue(r['arrived'])
        self.assertTrue(2.0 < r['route_m'] < 2.7)                                    # route until he is within 1.3 m
        slow = mk(base(X3=[[0, -1, 6], [1, -1, 6], [3.2, -4.6, 6.4], [6, -4.6, 6.4]]), ball)
        self.assertTrue(V.closeout_distance(slow, 'X3', 'O3')['late'])

    def test_weak_side_rotation(self):
        ball = [{'type': 'hold', 'player': 'O2', 'from': 0, 'to': 6}]
        rot = mk(base(X5=[[0, -5.8, 1.3], [1, -5.8, 1.3], [2.5, -1.0, 2.0], [6, -1.0, 2.0]]), ball)
        r = V.weak_side_rotation(rot, 1.0, 2.5)
        self.assertIn('X5', r['rotated'])
        self.assertEqual(V.weak_side_rotation(mk(base(), ball), 1.0, 2.5)['rotated'], [])

    def test_defensive_recovery(self):
        p = mk(base(X1=[[0, 0, 8], [1, 0, 8], [2, 0, 4], [4, 0, 8.2], [6, 0, 8.2]]), HOLD1)
        r = V.defensive_recovery(p, 'X1', 'O1', 0)
        self.assertTrue(r['recovered']); self.assertAlmostEqual(r['worst']['t'], 2.0, places=1)
        lost = mk(base(X1=[[0, 0, 8], [1, 0, 8], [2, 0, 4], [6, 0, 4]]), HOLD1)
        self.assertFalse(V.defensive_recovery(lost, 'X1', 'O1', 0)['recovered'])

    def test_transition_advantage(self):
        tr = {'O1': still(0, 14), 'O2': still(4, 10), 'O3': still(-4, 10), 'X1': still(0, 6), 'X2': still(1, 3),
              'O4': still(3, 18), 'O5': still(-3, 18), 'X3': still(2, 19), 'X4': still(-2, 19), 'X5': still(0, 20)}
        r = V.transition_advantage(mk(tr, HOLD1), 1.0)
        self.assertEqual(r['label'], '3v2'); self.assertEqual(r['advantage'], 1)
        tr.update({'X3': still(2, 8), 'X4': still(-2, 8)})
        self.assertEqual(V.transition_advantage(mk(tr, HOLD1), 1.0)['label'], '3v4')

    def test_numerical_advantage(self):
        r = V.numerical_advantage(mk(base(), HOLD1), 1.0, r=None, exclude=['O1', 'X1', 'X2'])
        self.assertEqual(r['label'], '4v3')
        self.assertEqual(V.numerical_advantage(mk(base(), HOLD1), 1.0, r=2.0)['label'], '1v1')

    def test_open_shot_window(self):
        ball = [{'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': 0.5, 't1': 1.0}, {'type': 'hold', 'player': 'O3', 'from': 1.0, 'to': 1.6},
                {'type': 'shot', 'player': 'O3', 't0': 1.6, 't1': 2.5}]
        r = V.open_shot_window(mk(base(X3=still(-2, 5)), ball), 'O3')
        self.assertAlmostEqual(r['window_s'], 0.6); self.assertFalse(r['contested'])
        self.assertTrue(V.open_shot_window(mk(base(X3=still(-5.2, 6.0)), ball), 'O3')['contested'])

    def test_defensive_attention(self):
        r = V.defensive_attention(mk(base(), HOLD1), 1.0)
        self.assertEqual(r['lost'], [])
        # X3 turned to the ball side past his man: ball and man on opposite sides (> 150 deg)
        lost = V.defensive_attention(mk(base(X3=[[0, -4.8, 5.8], [0.5, -4.8, 5.8], [1, -3.5, 7.0], [6, -3.5, 7.0]]), HOLD1, ), 1.0, assign_t=0.0)
        r2 = next(d for d in lost['defenders'] if d['id'] == 'X3')
        self.assertEqual(r2['man'], 'O3')
        far = mk(base(X3=[[0, -4.8, 5.8], [0.5, -4.8, 5.8], [1, -2.0, 7.6], [6, -2.0, 7.6]], O3=still(-5.5, 6.5)), HOLD1)
        r3 = next(d for d in V.defensive_attention(far, 1.0)['defenders'] if d['id'] == 'X3')
        self.assertGreater(r3['angle'], 150); self.assertFalse(r3['sees_both'])

    def test_off_ball_trails(self):
        p = mk(base(O4=[[0, 6.6, 1.0], [2, 2.0, 5.0], [6, 2.0, 5.0]]), HOLD1)
        r = V.off_ball_trails(p, 0, 3)
        self.assertEqual([x['id'] for x in r['trails']], ['O4'])
        self.assertEqual(V.off_ball_trails(mk(base(), HOLD1), 0, 3)['trails'], [])      # the ball handler / static: none

    def test_potential_passing_options(self):
        p = mk(base(X2=still(2.75, 7.75), X3=still(-5.6, 6.0)), HOLD1)
        r = V.potential_passing_options(p, 1.0)
        self.assertNotIn(r['options'][0]['dst'], ('O2', 'O3'))
        self.assertEqual(r['all'][-1]['dst'] in ('O2', 'O3'), True)

    def test_court_occupancy(self):
        r = V.court_occupancy(mk(base(), HOLD1), 0, 2)
        self.assertGreater(r['zones']['corner'], 0.35)                                 # 2 of 5 in the corners
        self.assertEqual(r['zones']['paint'], 0.0)
        r2 = V.court_occupancy(mk(base(O4=still(1, 2), O5=still(-1, 2)), HOLD1), 0, 2)
        self.assertGreater(r2['zones']['paint'], 0.35)


def pnr_fixture(kind):
    """O1 dribbles right off O5's screen at (0.5, 8.8) at t = 2.0; X5 reacts per `kind`."""
    O1 = [[0, -0.5, 10.0], [2.0, 0.0, 9.8], [3.0, 2.5, 8.6], [4.5, 3.5, 7.5], [6, 3.5, 7.5]]
    if kind == 'ice':
        O1 = [[0, -0.5, 10.0], [2.0, -0.8, 9.6], [3.0, -3.0, 8.5], [4.5, -4.0, 7.2], [6, -4.0, 7.2]]
    X1 = [[0, -0.5, 9.0], [2.0, 0.0, 8.9], [3.0, 2.3, 7.8], [4.5, 3.2, 6.7], [6, 3.2, 6.7]]
    X5 = {'drop': [[0, 0.3, 5.5], [2.0, 0.3, 5.5], [3.5, 1.5, 4.8], [6, 1.5, 4.8]],
          'hedge': [[0, 0.3, 7.6], [2.0, 0.7, 8.4], [2.6, 1.8, 9.6], [3.0, 2.4, 9.4], [3.8, 1.0, 6.5], [4.5, 0.5, 4.5], [6, 0.5, 4.5]],
          'switch': [[0, 0.3, 7.6], [2.0, 0.6, 8.6], [3.0, 2.6, 7.8], [4.5, 3.4, 6.6], [6, 3.4, 6.6]],
          'ice': [[0, 0.3, 5.5], [2.0, -0.6, 5.0], [3.5, -2.0, 4.6], [6, -2.0, 4.6]]}[kind]
    if kind == 'switch':
        X1 = [[0, -0.5, 9.0], [2.0, 0.0, 8.9], [3.0, 0.6, 7.5], [4.5, 0.6, 4.5], [6, 0.6, 4.5]]
    O5 = [[0, 0.5, 8.8], [2.4, 0.5, 8.8], [4.5, 0.6, 4.0], [6, 0.6, 4.0]]
    tr = base(O1=O1, O5=O5, X1=X1, X5=X5, X2=still(5, 5.5), X3=still(-5, 5.5), X4=still(6, 1.5), O4=still(6.6, 1.0))
    ball = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 5.0, 'dribble': True}, {'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 5.0, 't1': 5.6}]
    return mk(tr, ball)


class PnrCoverage(unittest.TestCase):
    def test_classifier_on_synthetic_coverages(self):
        for kind in ('drop', 'hedge', 'switch', 'ice'):
            r = V.pnr_coverage(pnr_fixture(kind), 'O1', 'O5', 2.0, handler_def='X1', screener_def='X5')
            self.assertEqual(r['coverage'], kind, (kind, r['why'], r['features']))

    def test_never_reads_names_or_metadata(self):
        p = pnr_fixture('drop'); p['id'] = 'hedge-blitz-switch'; p['learnMeta'] = {'pnr': {'coverage': 'blitz'}}
        self.assertEqual(V.pnr_coverage(p, 'O1', 'O5', 2.0)['coverage'], 'drop')


class Mappers(unittest.TestCase):
    def test_every_preset_validates(self):
        play = pnr_fixture('hedge')
        play['ball'] = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 3.0}, {'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': 3.0, 't1': 3.6},
                        {'type': 'hold', 'player': 'O3', 'from': 3.6, 'to': 4.2}, {'type': 'shot', 'player': 'O3', 't0': 4.2, 't1': 5.0}]
        roles = {'passing_lanes': {'t': 2.0}, 'spacing_heatmap': {'t': 2.0}, 'defensive_gaps': {'t': 2.0},
                 'screen_angle': {'screener': 'O5', 'user': 'O1', 't0': 1.0, 't1': 3.0}, 'player_separation': {'a': 'O1', 'b': 'X5', 't0': 1, 't1': 3},
                 'driving_lanes': {'t': 2.0}, 'help_defense': {'t': 2.5, 'driver': 'O1'}, 'closeout_distance': {'defender': 'X3', 'shooter': 'O3'},
                 'weak_side_rotation': {'t0': 2.0, 't1': 3.5}, 'defensive_recovery': {'defender': 'X5', 'attacker': 'O5', 't0': 2.0},
                 'transition_advantage': {'t': 2.0}, 'numerical_advantage': {'t': 2.0}, 'pnr_coverage': {'handler': 'O1', 'screener': 'O5', 't_screen': 2.0},
                 'open_shot_window': {'shooter': 'O3'}, 'defensive_attention': {'t': 2.0}, 'off_ball_trails': {'t0': 0.5, 't1': 4.0},
                 'potential_passing_options': {'t': 2.0}, 'court_occupancy': {'t0': 0.0, 't1': 4.0}}
        self.assertEqual(set(roles), set(V.OV_PRESETS))
        for name, kw in roles.items():
            ov = V.OV_PRESETS[name](play, SHOT, **kw)
            self.assertEqual(T.validate(ov, play, SHOT), [], name)
            json.dumps(ov)

    def test_labels_follow_the_shot_camera(self):
        play = pnr_fixture('drop')
        ov = V.OV_PRESETS['passing_lanes'](play, SHOT, t=2.0)
        self.assertTrue(all(o['labelYaw'] == -10.0 for o in ov))


@unittest.skipUnless(os.path.isdir(CACHE), 'shared props cache not available')
class RealPlays(unittest.TestCase):
    """accuracy floors on the masters' plays (numbers recorded in docs/e2a-learn/viz-lab/README.md)"""
    def test_accuracy_floors(self):
        import viz_audit
        a = viz_audit.run(CACHE)
        self.assertGreaterEqual(a['pnr']['family_ok'] / a['pnr']['n'], 0.85)
        self.assertGreaterEqual(a['pnr']['exact_ok'] / a['pnr']['n'], 0.65)
        self.assertGreaterEqual(a['transition']['ok'] / a['transition']['n'], 0.8)
        self.assertGreaterEqual(a['passing']['top2'] / a['passing']['n'], 0.6)


if __name__ == '__main__':
    unittest.main()
