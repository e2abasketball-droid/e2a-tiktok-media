# Tactical validation: How to beat a 1-3-1 zone (Basketball IQ)

Verdict: **PASS** (72 pass, 2 warn, 0 fail).

| Section | Check | Status | Value |
|---|---|---|---|
| common | both branches draw the SAME common state (players and ball) until the decision 2.6 s | PASS | max diff 0.0000 m (-) |
| common | ball events identical up to the decision | PASS | identical |
| CORNER | 10 players (5 O, 5 X) all tracked for the whole play | PASS | 721 frames |
| CORNER | 1-3-1 shape at K0: one top, three across the middle (left-middle-right), one on the baseline | PASS | X1 y8.8 X2 y6.0 X3 y5.3 X4 y6.0 X5 y1.9 |
| CORNER | two-guard front vs the one-man top (O1 and O3 on opposite slots) | PASS | O1 (-2.600000000000002, 8.499999999999998), O3 (2.8000000000000003, 8.4) |
| CORNER | everyone in bounds (centre >= 0.2 m inside the lines) | PASS | ok |
| CORNER | top speed <= 7.5 m/s (all ten) | PASS | max 6.54 m/s (O2 at +2.32 s) |
| CORNER | acceleration <= 14.0 m/s^2 (all ten) | WARN | max 13.4 m/s^2 (X2 at +1.23 s) |
| CORNER | no bodies overlap (>= 0.5 m centre to centre) | PASS | min 0.65 m (O5-X5 at +3.32 s) |
| CORNER | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 14.8 m/s |
| CORNER | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| CORNER | pass O1->O3 clears every reach envelope (OPEN) | PASS | OPEN: closest X2 0.36 m at +0.92 s, ball 2.18 m |
| CORNER | pass O1->O3 never passes through a body | PASS | ok |
| CORNER | pass O1->O3 speed 6-14 m/s | PASS | 10.8 m/s over 6.50 m |
| CORNER | pass O3->O2 clears every reach envelope (OPEN) | PASS | OPEN: closest X1 0.53 m at +2.77 s, ball 2.22 m |
| CORNER | pass O3->O2 never passes through a body | PASS | ok |
| CORNER | pass O3->O2 speed 6-14 m/s | PASS | 11.0 m/s over 7.67 m |
| CORNER | X3 never leaves O4 at the high post (<= 1.8 m after the reversal catch) | PASS | max 1.10 m |
| CORNER | the wings stay high until the read pass (no corner drop: y >= 4.4 m) | PASS | min y 5.00 m |
| CORNER | O2's baseline run is continuous (left corner to right corner, never below 0.6 m/s on the way) | PASS | +0.84 s x -6.89 -> +3.52 s x 6.87 |
| CORNER | O2 runs BEHIND the zone (under every defender, y < X5's y while passing the lane) | PASS | ok |
| CORNER | the run starts with the reversal (within 0.2 s of the reversal pass) | PASS | run +0.84 s, pass +0.90 s |
| CORNER | DECISION state: X5 between the two threats (O5 and O2 each within 2.2 m of him) | PASS | X5-O5 1.46 m, X5-O2 1.68 m |
| CORNER | O5 never stands in O2's running lane (>= 1.2 m) | PASS | min 1.65 m |
| CORNER | X5 STAYS INSIDE: within 1.5 m of O5 (help stance) when the skip pass is thrown | PASS | 1.31 m |
| CORNER | X5 closes out only AFTER the pass is thrown (cause >= 0.15 s) | PASS | sprint onset +3.14 s |
| CORNER | O2 is open at the catch (nearest defender >= 3.0 m) | PASS | X5 3.89 m |
| CORNER | closeout late at the release (nearest defender > 1.2 m, still closing) | PASS | X5 2.12 m at 4.2 m/s |
| CORNER | O2's FEET outside the three-point line at the release (centre >= 0.20 m beyond the corner line) | PASS | centre x 6.88 (corner line 6.6), y 1.32 |
| CORNER | O2 in bounds with his feet (centre <= 7.15 m from the middle) | PASS | 6.88 m |
| CORNER | catch to release 0.25-0.6 s (catch-and-shoot) | PASS | 0.35 s |
| CORNER | O2 under control at the catch (<= 1.6 m/s) | PASS | 1.40 m/s |
| CORNER | no defender is motionless after the reversal catch (each moves >= 0.3 m) | PASS | all move |
| CORNER | X1: every movement onset follows a declared cause by >= 0.15 s | PASS | +1.09s <- reversal pass released: sprints from the (+0.192s); +2.96s <- skip pass released: turns, sinks one ste (+0.208s) |
| CORNER | X2: every movement onset follows a declared cause by >= 0.15 s | PASS | +1.14s <- reversal pass released: ball away -> sin (+0.242s); +3.29s <- ball skipped to the far corner: sinks on (+0.542s) |
| CORNER | X3: every movement onset follows a declared cause by >= 0.15 s | PASS | -0.06s <- pre-roll: middle, behind O4 at the high  (+0.542s); +1.12s <- reversal pass released: shades right, st (+0.225s); +3.22s <- ball in the corner: drops one step, O4 s (+0.467s) |
| CORNER | X4: every movement onset follows a declared cause by >= 0.15 s | PASS | -0.12s <- pre-roll: right wing (+0.483s); +1.01s <- ball on the far side: sinks to the weak- (+1.008s); +3.04s <- skip pass released over his head: drops  (+0.292s) |
| CORNER | X5: every movement onset follows a declared cause by >= 0.15 s | PASS | no onsets |
| INSIDE | 10 players (5 O, 5 X) all tracked for the whole play | PASS | 709 frames |
| INSIDE | 1-3-1 shape at K0: one top, three across the middle (left-middle-right), one on the baseline | PASS | X1 y8.8 X2 y6.0 X3 y5.3 X4 y6.0 X5 y1.9 |
| INSIDE | two-guard front vs the one-man top (O1 and O3 on opposite slots) | PASS | O1 (-2.600000000000002, 8.499999999999998), O3 (2.8000000000000003, 8.4) |
| INSIDE | everyone in bounds (centre >= 0.2 m inside the lines) | PASS | ok |
| INSIDE | top speed <= 7.5 m/s (all ten) | PASS | max 6.54 m/s (O2 at +2.32 s) |
| INSIDE | acceleration <= 14.0 m/s^2 (all ten) | WARN | max 13.6 m/s^2 (X2 at +4.46 s) |
| INSIDE | no bodies overlap (>= 0.5 m centre to centre) | PASS | min 0.65 m (O4-X3 at +3.30 s) |
| INSIDE | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 13.7 m/s |
| INSIDE | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| INSIDE | pass O1->O3 clears every reach envelope (OPEN) | PASS | OPEN: closest X2 0.36 m at +0.92 s, ball 2.18 m |
| INSIDE | pass O1->O3 never passes through a body | PASS | ok |
| INSIDE | pass O1->O3 speed 6-14 m/s | PASS | 10.8 m/s over 6.50 m |
| INSIDE | pass O3->O5 clears every reach envelope (OPEN) | PASS | OPEN: closest X1 0.40 m at +3.38 s, ball 2.22 m |
| INSIDE | pass O3->O5 never passes through a body | PASS | ok |
| INSIDE | pass O3->O5 speed 6-14 m/s | PASS | 9.8 m/s over 6.35 m |
| INSIDE | X3 never leaves O4 at the high post (<= 1.8 m after the reversal catch) | PASS | max 0.99 m |
| INSIDE | the wings stay high until the read pass (no corner drop: y >= 4.4 m) | PASS | min y 5.00 m |
| INSIDE | O2's baseline run is continuous (left corner to right corner, never below 0.6 m/s on the way) | PASS | +0.84 s x -6.89 -> +3.52 s x 6.87 |
| INSIDE | O2 runs BEHIND the zone (under every defender, y < X5's y while passing the lane) | PASS | ok |
| INSIDE | the run starts with the reversal (within 0.2 s of the reversal pass) | PASS | run +0.84 s, pass +0.90 s |
| INSIDE | DECISION state: X5 between the two threats (O5 and O2 each within 2.2 m of him) | PASS | X5-O5 1.46 m, X5-O2 1.68 m |
| INSIDE | O5 never stands in O2's running lane (>= 1.2 m) | PASS | min 1.65 m |
| INSIDE | X5 FLIES OUT before the pass (corner closeout started before the release) | PASS | onset +2.78 s, pass +3.35 s |
| INSIDE | the corner three is taken away (X5 would be <= 1.3 m from O2 at a corner catch 0.7 s after the release) | PASS | 1.11 m |
| INSIDE | O5 moves into the space only AFTER X5 leaves (onset >= 0.15 s after X5) | PASS | X5 +2.78 s, O5 +2.96 s |
| INSIDE | X5 has left the interior when the pass is thrown (>= 2.0 m from O5) | PASS | 2.07 m |
| INSIDE | O5 is open at the catch (nearest defender >= 2.0 m) | PASS | X3 3.29 m |
| INSIDE | help is late at the release (nearest defender >= 1.2 m) | PASS | X2 1.86 m |
| INSIDE | finish released within 1.5 m of the hoop | PASS | 0.77 m |
| INSIDE | X3 honours O4 at the catch (<= 1.5 m): the next pass is O4 if he helps | PASS | 0.93 m |
| INSIDE | no defender is motionless after the reversal catch (each moves >= 0.3 m) | PASS | all move |
| INSIDE | X1: every movement onset follows a declared cause by >= 0.15 s | PASS | +1.09s <- reversal pass released: sprints from the (+0.192s) |
| INSIDE | X2: every movement onset follows a declared cause by >= 0.15 s | PASS | +1.14s <- reversal pass released: ball away -> sin (+0.242s); +3.64s <- pass released to O5: rotates across from (+0.292s) |
| INSIDE | X3: every movement onset follows a declared cause by >= 0.15 s | PASS | -0.06s <- pre-roll: middle, behind O4 at the high  (+0.542s); +1.12s <- reversal pass released: shades right, st (+0.225s); +3.42s <- reversal pass released: shades right, st (+2.517s); +4.02s <- pass released inside: one step toward O5 (+0.667s) |
| INSIDE | X4: every movement onset follows a declared cause by >= 0.15 s | PASS | -0.12s <- pre-roll: right wing (+0.483s); +1.01s <- ball on the far side: sinks to the weak- (+1.008s); +3.54s <- pass released inside: sinks one step fro (+0.192s) |
| INSIDE | X5: every movement onset follows a declared cause by >= 0.15 s | PASS | +4.27s <- pass released to O5 behind him: turns, t (+0.917s) |

## Advantage timeline (computed from the dump, owner seconds)

```json
{
 "corner": {
  "defense_shift_s": 0.75,
  "o2_run_start_s": 0.842,
  "decision_s": 2.6,
  "x5_at_decision": [
   1.25,
   1.78
  ],
  "pass_release_s": 2.75,
  "x5_recovery_onset_s": 3.142,
  "catch_s": 3.45,
  "nearest_at_catch": {
   "id": "X5",
   "m": 3.89,
   "time_to_contest_s": 0.45
  },
  "shot_release_s": 3.8,
  "nearest_at_release": {
   "id": "X5",
   "m": 2.12,
   "closing_mps": 4.2
  },
  "x4_at_release_m": 2.7,
  "advantage": "O2 releases 0.35 s after the catch; the nearest defender would need 0.45 s at 6.0 m/s to reach contest range"
 },
 "inside": {
  "decision_s": 2.6,
  "x5_at_decision": [
   1.25,
   1.78
  ],
  "x5_closeout_onset_s": 2.783,
  "o5_move_onset_s": 2.958,
  "pass_release_s": 3.35,
  "x5_to_o5_at_release_m": 2.07,
  "catch_s": 4.0,
  "nearest_at_catch": {
   "id": "X3",
   "m": 3.29
  },
  "x3_to_o4_at_catch_m": 0.93,
  "x4_to_o5_at_catch_m": 5.31,
  "x2_to_o5_at_catch_m": 3.84,
  "finish_release_s": 4.35,
  "nearest_at_release": {
   "id": "X2",
   "m": 1.86
  }
 }
}
```
