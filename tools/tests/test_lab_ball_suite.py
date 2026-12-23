"""E2A Innovation Lab A2 (2026-12-19): the ball/pass/body validators must catch every planted violation in the
deterministic fixtures (tools/lab/ball_fixtures.py) and raise no false alarm on the clean ones."""
import os
import subprocess
import sys
import tempfile
import unittest

LAB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lab")


class LabBallFixtures(unittest.TestCase):
    def test_all_fixtures_behave_as_expected(self):
        with tempfile.TemporaryDirectory() as td:
            subprocess.run([sys.executable, "-I", os.path.join(LAB, "ball_fixtures.py"), "--out", td], check=True,
                           capture_output=True)
            r = subprocess.run([sys.executable, "-I", os.path.join(LAB, "run_ball_suite.py"), "--fixtures", td, "--out",
                                os.path.join(td, "s.md")], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("12/12 behave as expected", r.stdout)


if __name__ == "__main__":
    unittest.main()


class ReadTheDefense(unittest.TestCase):
    """F1: the committed scenarios pass the tactical validator, and a flipped answer is caught."""
    def test_scenarios_valid_and_flip_caught(self):
        import json
        root = os.path.join(LAB, "..", "..", "interactive", "read-the-defense", "scenarios.json")
        sys.path.insert(0, LAB)
        import validate_read_the_defense as v
        doc = json.load(open(root))
        self.assertTrue(all(r[2] for r in v.validate(doc)))
        for o in doc["questions"][0]["options"]:
            o["correct"] = o["id"] == "roll"
        doc["questions"][0]["options"][1]["branch_play"] = "horns-rp-a-help"
        bad = [r for r in v.validate(doc) if not r[2]]
        self.assertTrue(any(r[1] == "TELL_VISIBLE" for r in bad), bad)
