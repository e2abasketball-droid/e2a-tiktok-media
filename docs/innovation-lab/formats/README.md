# Lab S2 formatsA: three new content formats (2D overhead prototypes, silent)

Builder: `tools/lab/formats/build_format.py --format iq|wrongright|three` -> FormatReel props (`template/src/lab/formats/`).
The three prototype episodes: `bash tools/lab/formats/episodes.sh` (props + ball suite), render with
`python3 -I tools/lab/formats/build_format.py ... --render out.mp4` (flock /tmp/lab/render.lock, concurrency 2, muted).
Tests: `python3 -m pytest -q tools/tests/test_lab_formats.py` (11, no renders).

| Format | Source | What the builder computes |
|---|---|---|
| iq "What would you do?" | play + decision time; `decision_sim` v3 ranking + explain-why | refuses if `--expect` disagrees with the model; 3 options (best + 2), countdown 3-2-1, the wrong options' consequences (lane closed / contested, from the model's `why`), best read revealed last and played out with the play's own continuation |
| wrongright | two validated plays (wrong/right) | sync point (all players within 5 cm) so the rewind lands on the same picture; the defender at fault = FIRST defender to leave his path (0.8 m), not the largest mean deviation (that blames later rotations); open man = first catch after the error; MG2 `CorrectWrong` (white ✕, red only on the fault's ring) |
| three | 3 bbintel branch plays | shared prefix proof (max diff 0 m up to the decision), setup shown once, rewind back to the decision between branches, coverage + outcome parsed from the branch titles, `SportsLowerThird` labels |

Rules checked on every build (`check_rules`): 12-25 s, hook inside 0-4 s, closing question at the end, <= 2 tactical overlays at
once, red only on the defender at fault, no split screen, captions <= 84 chars. One overhead framing per episode (view window
over every play shown). Board scale 0.9 (0.84 with IQ cards) so nothing is edge-to-edge.

Known limits: 2D board (no 3D plate: CPU budget); decision_sim values are a coaching heuristic (REVIEW_REQUIRED); qc2
FLOOR_BAD_FRAMES is a 3D wood-floor detector and fires on the navy 2D board (not applicable); RT_AUDIO = silent by design.
