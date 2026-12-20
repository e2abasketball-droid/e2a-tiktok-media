#!/usr/bin/env python3
"""Tests of learn/lib/viz_preview.py: every metric renders a well-formed, small SVG from play data (synthetic fixture;
plus the 18 catalogue examples when the shared props cache exists).
  python3 template/learn/tools/tests/test_viz_preview.py
"""
import os, sys, tempfile, unittest
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), 'lib'))
import viz_preview as P  # noqa: E402
from test_viz_metrics import pnr_fixture, CACHE  # noqa: E402

ROLES = {'passing_lanes': {'t': 2.0}, 'spacing_heatmap': {'t': 2.0}, 'defensive_gaps': {'t': 2.0},
         'screen_angle': {'screener': 'O5', 'user': 'O1', 't0': 1.0, 't1': 3.0}, 'player_separation': {'a': 'O1', 'b': 'X5', 't0': 1, 't1': 3},
         'driving_lanes': {'t': 2.0}, 'help_defense': {'t': 2.5, 'driver': 'O1'}, 'closeout_distance': {'defender': 'X3', 'shooter': 'O3'},
         'weak_side_rotation': {'t0': 2.0, 't1': 3.5}, 'defensive_recovery': {'defender': 'X5', 'attacker': 'O5', 't0': 2.0},
         'transition_advantage': {'t': 2.0}, 'numerical_advantage': {'t': 2.0, 'r': 4.5}, 'pnr_coverage': {'handler': 'O1', 'screener': 'O5', 't_screen': 2.0},
         'open_shot_window': {'shooter': 'O3'}, 'defensive_attention': {'t': 2.0}, 'off_ball_trails': {'t0': 0.5, 't1': 4.0},
         'potential_passing_options': {'t': 2.0}, 'court_occupancy': {'t0': 0.0, 't1': 4.0}}


class Preview(unittest.TestCase):
    def test_every_metric_renders(self):
        play = pnr_fixture('hedge')
        play['ball'] = [{'type': 'hold', 'player': 'O1', 'from': 0, 'to': 3.0}, {'type': 'pass', 'from': 'O1', 'to': 'O3', 't0': 3.0, 't1': 3.6},
                        {'type': 'hold', 'player': 'O3', 'from': 3.6, 'to': 4.2}, {'type': 'shot', 'player': 'O3', 't0': 4.2, 't1': 5.0}]
        self.assertEqual(set(ROLES), set(P.V.M))
        for m, kw in ROLES.items():
            svg, r = P.render(play, m, dict(kw), 'fixture')
            root = ET.fromstring(svg)
            self.assertTrue(root.tag.endswith('svg'), m)
            self.assertLess(len(svg), 40_000, m)
            self.assertIn('not a master frame', svg)

    @unittest.skipUnless(os.path.isdir(CACHE), 'shared props cache not available')
    def test_catalogue_examples(self):
        with tempfile.TemporaryDirectory() as d:
            s = P.run_examples(CACHE, d)
            self.assertEqual(len(s), 18)
            self.assertEqual(len([f for f in os.listdir(d) if f.endswith('.svg')]), 18)


if __name__ == '__main__':
    unittest.main()
