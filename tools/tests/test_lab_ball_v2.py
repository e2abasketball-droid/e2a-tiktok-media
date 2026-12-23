"""E2A Innovation Lab - ball state machine + FIBA travel (2026-12-20): the fixtures V2 must behave exactly as declared
(planted violations caught, clean ones clean), the pocket-pass limit must be opt-in only, and a real engine dump must
classify into the expected states."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

BALL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lab", "ball")
REPO = os.path.abspath(os.path.join(BALL, "..", "..", ".."))
sys.path.insert(0, BALL)
sys.path.insert(0, os.path.dirname(BALL))
import ball_state as bs  # noqa: E402
import fiba_travel as ft  # noqa: E402
import fixtures_v2 as fx  # noqa: E402
import pocket_pass as pk  # noqa: E402
import run_ball_v2 as runner  # noqa: E402

FX = {fid: (play, dump, feet, e) for fid, play, dump, feet, e in fx.fixtures()}


class FixturesV2(unittest.TestCase):
    def test_all_fixture_checks_behave(self):
        with tempfile.TemporaryDirectory() as td:
            rows = runner.run_fixtures(td)
        bad = [r for r in rows if not r[2]]
        self.assertFalse(bad, bad)
        self.assertGreaterEqual(len(rows), 23)

    def test_layup_two_steps_legal_three_steps_travel_both_modes(self):
        for fid, want in (("FX07_layup_gather_two_steps", []), ("FX08_layup_three_steps", ["TRAVEL"])):
            play, dump, feet, _ = FX[fid]
            self.assertEqual(bs.run(play, dump)["fail"], want, fid)
            r = bs.run(play, dump, feet)
            self.assertEqual(r["fail"], want, fid)
            self.assertEqual(r["travel_segments"][0]["basis"], "feet")

    def test_double_dribble_and_teleport_codes(self):
        self.assertEqual(bs.run(*FX["FX10_double_dribble"][:2])["fail"], ["DOUBLE_DRIBBLE"])
        self.assertEqual(bs.run(*FX["FX17_teleport"][:2])["fail"], ["TELEPORT"])

    def test_states_cover_rebound_loose_scored(self):
        self.assertGreater(bs.run(*FX["FX13_rebound"][:2])["state_frames"]["REBOUND"], 0)
        self.assertGreater(bs.run(*FX["FX14_loose_ball"][:2])["state_frames"]["LOOSE"], 0)
        self.assertGreater(bs.run(*FX["FX16_scored"][:2])["state_frames"]["SCORED"], 0)

    def test_one_owner_per_frame(self):
        play, dump, _, _ = FX["FX03_pocket_pass_ball_screen"]
        for r in bs.classify(play, dump):
            self.assertIn(r["s"], bs.STATES)
            self.assertEqual(r["o"] is not None, r["s"] in bs.POSSESSED)


class PocketOptIn(unittest.TestCase):
    def test_pocket_only_with_flag(self):
        play, dump, _, _ = FX["FX03_pocket_pass_ball_screen"]
        self.assertFalse(pk.evaluate(play, dump)[0]["ok"])
        self.assertTrue(pk.evaluate(play, dump, pocket=True)[0]["ok"])

    def test_flag_does_not_touch_other_passes(self):
        play, dump, _, _ = FX["FX05_overhead_skip"]
        self.assertEqual(pk.evaluate(play, dump), pk.evaluate(play, dump, pocket=True))


class ThrowIn(unittest.TestCase):
    def test_out_of_bounds_holder_is_not_travel(self):
        frames = [{"t": i / 60, "P": {"O1": [-8.0, 5.0 + i * 0.03, 0, 1.8, 0, 0]}} for i in range(60)]
        self.assertEqual(ft.analyse(frames, "O1", 0.0, 0.98, "pass", "start")["verdict"], "N/A")


class RealEngineDump(unittest.TestCase):
    def test_spain_a_roll(self):
        play_path = os.path.join(REPO, "template", "tactical", "plays", "spain-a-roll.json")
        with tempfile.TemporaryDirectory() as td:
            dp = os.path.join(td, "d.json")
            r = subprocess.run(["node", "--experimental-strip-types", "scripts/dump-play-frames.mts", play_path, dp, "60"],
                               cwd=os.path.join(REPO, "template"), capture_output=True)
            if r.returncode or not os.path.exists(dp):
                self.skipTest("engine dump unavailable")
            res = bs.run(json.load(open(play_path)), json.load(open(dp)))
        self.assertEqual(res["fail"], [])
        for s in ("DRIBBLE", "PASS_FLIGHT", "CATCH", "SHOT_FLIGHT", "SCORED"):
            self.assertGreater(res["state_frames"][s], 0, s)


if __name__ == "__main__":
    unittest.main()
