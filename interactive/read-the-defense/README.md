# Read the Defense (E2A Innovation Lab, project F, prototype V01)

Interactive Basketball IQ quiz: a real E2A play runs on a 2D half court, pauses at the decision, the viewer picks one of
three reads, and the CORRECT branch play (an existing, validated play file) shows the outcome. Wrong options are explained
in text, never animated as if they were simulated. Status: CANDIDATE, coach review pending. No accounts, no analytics.

- `scenarios.json` (schema `e2a.interactive.scenario/v1`): questions + engine frames sampled at 30 Hz from
  `template/tactical/plays/*.json` via `scripts/dump-play-frames.mts`. Coordinates are never copied by hand.
- Build: `python3 -I tools/lab/build_read_the_defense.py --out interactive/read-the-defense/scenarios.json`
- Validate (tactics): `python3 -I tools/lab/validate_read_the_defense.py interactive/read-the-defense/scenarios.json`
  (one correct option with a simulated branch, branch = stem up to the question, the tell is visible, the branch delivers).
- Single file: `python3 -I interactive/read-the-defense/build_single.py` -> `dist/read-the-defense.html` (opens offline).
- Dev: `cd interactive/read-the-defense && python3 -m http.server` and open http://localhost:8000/.
- Tests: `tools/tests/test_lab_ball_suite.py::ReadTheDefense` (valid scenarios + a flipped answer must be caught).

Questions V01: RTD-001 Horns, X4 tags the roll -> pop; RTD-002 Horns, X4 stays -> roll; RTD-003 Spain PnR vs drop -> pull-up.
Next (F2): show/contain, weak-side tag, 3v2 transition, spacing; then the coach board (F3) only after QA of the MVP.
