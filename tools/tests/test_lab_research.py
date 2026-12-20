"""E2A Research Lab (2026-12-20): unit + regression tests for tools/lab/research (decision simulator, motion matching).
The pose / court probes need the throwaway venv (mediapipe, opencv) and are not tested here."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lab", "research"))
import decision_sim as DS  # noqa: E402
import motion_match as MM  # noqa: E402


def frame(P, h, t=0.0):
    return {'t': t, 'h': h, 'P': {k: [v[0], v[1], v[2] if len(v) > 2 else 0, v[3] if len(v) > 3 else 0, 0, 0] for k, v in P.items()}}


PLAY = {'players': [{'id': 'O1', 'team': 'O'}, {'id': 'O2', 'team': 'O'}, {'id': 'X1', 'team': 'X'}, {'id': 'X2', 'team': 'X'}]}


class Decision(unittest.TestCase):
    def setUp(self):
        DS.MODEL = 1

    def test_reach_in_matches_kinematics(self):
        self.assertAlmostEqual(DS.reach_in(0.5, 0), 0.5 * 6.0 * 0.25)
        self.assertAlmostEqual(DS.reach_in(2.0, 6.5), 13.0)

    def test_zones(self):
        self.assertEqual(DS.shot_zone((0, 9.0))[0], 'three')
        self.assertEqual(DS.shot_zone((6.9, 1.0))[0], 'three')
        self.assertEqual(DS.shot_zone((0, 2.5))[0], 'rim')

    def test_closed_lane_and_open_teammate(self):
        # defender X1 sits in the middle of the O1 -> O2 lane: closed
        s = DS.State(PLAY, frame({'O1': (0, 9), 'O2': (6, 9), 'X1': (3, 9.2), 'X2': (-5, 2)}, 'O1'))
        self.assertEqual(DS.lane_status(s, 'O1', 'O2')[0], 'closed')
        # nobody near O2 at the three-point line, X1 glued to O1: pass (or shot) to O2 beats O1's contested shot
        f = frame({'O1': (0, 9), 'O2': (-6.9, 1.0), 'X1': (0, 8.4), 'X2': (5, 4)}, 'O1')
        opts = DS.options(PLAY, f)
        self.assertEqual(opts[0]['id'], 'pass:O2')

    def test_closeout_during_flight_reduces_space(self):
        s = DS.State(PLAY, frame({'O1': (0, 9), 'O2': (-6.9, 1.0), 'X1': (0, 8.4), 'X2': (-4.0, 1.5)}, 'O1'))
        before = DS.shot_window(s, 'O2')['dAfter']
        after = DS.shot_window(DS.closeout_during_flight(s.project(1.0), 'O2', 1.0), 'O2')['d']
        self.assertLess(after, before)

    def test_coached_cases_regression(self):
        ok, rows = DS.run_cases(verbose=False)
        self.assertGreaterEqual(ok, 7, [(r['play'], r['t'], r['expected'], r['top']) for r in rows if not r['hit']])


class MotionMatching(unittest.TestCase):
    def test_self_replay(self):
        r = MM.self_test()
        self.assertLess(r['traj_err_m'], 0.15)
        self.assertGreater(r['contiguous_share'], 0.9)
        self.assertEqual(r['facing_agrees_with_run'], 1.0)


if __name__ == '__main__':
    unittest.main()
