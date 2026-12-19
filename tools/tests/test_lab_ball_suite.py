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
