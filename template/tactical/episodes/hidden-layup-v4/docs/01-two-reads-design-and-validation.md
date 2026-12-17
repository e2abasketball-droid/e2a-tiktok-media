# The Hidden Layup V4: two reads from one action (design and validation)

Owner brief 2026-11-29 11:37 UTC. V3 is kept unchanged. Question of the video: **what are the two correct reads after
5 screens for 4?**

## The branches

| | Read 1: X5 STAYS | Read 2: X5 HELPS |
|---|---|---|
| Play file | `tactical/plays/hidden-layup-v3.json` (the V3 play, unchanged) | `tactical/plays/hidden-layup-v4-b.json` (new, `tactical/specs/_gen-hidden-layup-v4.py`) |
| Shared action | box, O4 screens for O1, O1 to the corner, O5 screens for O4 | identical (checked frame by frame: max difference 0.0002 m before 3.07 s) |
| Decision (owner 3.05 s) | X5 stays under O5 | X5 leaves O5 and steps across O4's path, between O4 and the rim |
| O5 | holds the screen, pops to the elbow | holds the screen through X4's contact (3.40) and O4's brush, releases at 3.50 and rolls, opens to the thrower, shows hands |
| O4 | escapes over the top, catches at the rim, left-hand layup | covered by X5 (0.60 m at the release) with X4 trailing, bends to the left block |
| Pass | O3 to O4 at 4.00 s (5 s count: released at 4.00) | O3 to O5 at 4.00 s |
| Finish | O4, left side | O5, right side, right hand |

The video never shows both finishes as one possession: READ 2 starts with a visible rewind to the same decision frame.

## Validation (run)

`tools/hidden_layup_validate.py` gained a `coverage.branch` mode ("stay" default, "help" for read 2) and a generic finisher.

* Read 1: **PASS** 74 pass / 10 warn / 0 fail (same as V3). Screen advantage (V3 report): Q1 to Q8 PASS.
* Read 2: **PASS** 80 pass / 10 warn / 0 fail. Key measurements:

| Check (read 2) | Value |
|---|---|
| X5 attached to O5 until the decision | max 1.01 m |
| X5 has left O5 at the throw-in release | 2.06 m |
| X5 takes O4 away at the release | 0.60 m from O4 |
| X5 between O4 and the hoop at the release | X5 2.25 m / O4 2.65 m from the hoop |
| O4 covered while the ball is in the air | X4 or X5 within 0.56 m |
| O5 rolls as X5 commits (never before X4's contact) | roll onset 3.57 s, X5 1.5 m away at 3.72 s, X4 contact 3.40 s |
| O5 open at the catch | nearest defender X5 at 1.52 m |
| Pass O3 to O5 | OPEN (closest reach envelope X5, 0.45 m clearance), 9.6 m/s |
| Finish | released 0.81 m from the hoop, nearest defender 1.24 m |
| O5 stationary while screening, legal set | PASS (same as read 1) |

Truth windows used to gate the graphics (owner s): X5 HELPS 3.72 to 4.46, 5 ROLLS 3.56 to 4.85, O5 OPEN 3.93 to 4.47;
read 1: 4 IS OPEN 3.59 to 4.96.

Margins are thin on two checks (O5 open by 1.52 m against a 1.5 m line; catch to release 0.40 s against 0.40 s).

## Diagnostics (rendered, no graphics)

* A: read 1 from the second screen to O4's finish (fixed passing-window camera, real speed then 0.6x).
* B: read 2, same camera and window, to O5's finish.
* C: A and B side by side (same decision frame on the left and right; labels READ 1 X5 STAYS / READ 2 X5 HELPS).
  Visible difference: in B, X5 is between O4 and the rim at the pass and O5 is alone rolling to the right of the rim.
