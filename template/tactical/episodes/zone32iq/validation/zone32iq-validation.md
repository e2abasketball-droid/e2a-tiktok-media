# Tactical validation: How to beat a 3-2 zone (Basketball IQ V5.0)

Verdict: **PASS** (43 pass, 1 warn, 0 fail).

| Section | Check | Status | Value |
|---|---|---|---|
| PLAY | 10 players (5 O, 5 X) tracked for the whole play | PASS | 745 frames |
| PLAY | 3-2 shape at START_ALIGNMENT: X1 top, X2 upper left, X3 upper right, X4 lower left, X5 lower right | PASS | X1(-0.3,8.0) X2(-3.4,5.3) X3(3.5,5.7) X4(-2.8,2.6) X5(2.2,2.2) |
| PLAY | everyone in bounds (centre >= 0.2 m inside the lines) | PASS | ok |
| PLAY | top speed <= 7.5 m/s (all ten) | PASS | max 5.80 m/s (O1 at +1.98 s) |
| PLAY | acceleration <= 14.0 m/s^2 (all ten) | WARN | max 13.0 m/s^2 (X5 at +3.97 s) |
| PLAY | no bodies overlap (>= 0.5 m centre to centre) | PASS | min 0.61 m (O1-X4 at +2.68 s) |
| PLAY | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 12.4 m/s |
| PLAY | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| PLAY | pass O1->O2 clears every reach envelope (OPEN) | PASS | OPEN: closest X1 0.38 m at +0.92 s, ball 1.20 m |
| PLAY | pass O1->O2 never passes through a body | PASS | ok |
| PLAY | pass O1->O2 speed 6-14 m/s | PASS | 7.6 m/s over 4.16 m |
| PLAY | pass O2->O5 clears every reach envelope (OPEN) | PASS | OPEN: closest X2 0.39 m at +2.12 s, ball 1.40 m |
| PLAY | pass O2->O5 never passes through a body | PASS | ok |
| PLAY | pass O2->O5 speed 6-14 m/s | PASS | 9.7 m/s over 4.85 m |
| PLAY | pass O5->O4 clears every reach envelope (OPEN) | PASS | OPEN: closest X5 0.32 m at +3.42 s, ball 0.75 m |
| PLAY | pass O5->O4 never passes through a body | PASS | ok |
| PLAY | pass O5->O4 speed 6-14 m/s | PASS | 9.6 m/s over 5.30 m |
| PLAY | X1 sags onto the high post (y drops >= 0.5 m between the first pass and the high-low pass) | PASS | y 7.52 -> 6.75 |
| PLAY | the catch BEATS X1: X1 still above O5 (y + 0.5 m) and >= 0.8 m away at the high-post catch | PASS | X1 y 7.80 vs O5 y 5.85, 2.03 m |
| PLAY | X5 (weak-side low) slides to the middle of the lane before the high-post catch (|x| <= 1.0 m) | PASS | min |x| 0.65 m |
| PLAY | X3 stays with the weak-side shooter O3 (<= 2.4 m all play): O3 occupies a real defender | PASS | max 2.24 m |
| PLAY | X4 goes with O1 to the ball-side corner (<= 2.0 m once O1 arrives): the overload occupies him | PASS | max 1.69 m |
| PLAY | O5 catches at the high post (free-throw line area: |x| <= 1.6, 5.2 <= y <= 6.6) | PASS | (-0.45, 5.85) |
| PLAY | O5 FLASHES (moves >= 3 m from the block to the catch, not a stationary passer) | PASS | 3.94 m, onset +1.26 s |
| PLAY | HIGH_POST_THREAT: O5 squared to the rim (facing within 35 deg) within 4.7 m of the hoop | PASS | 28 deg, 4.30 m |
| PLAY | DEFENDER_HELP_COMMIT: the simulation's helper is a LOW defender (first to attack O5 after the catch, X1 excluded: he trails) | PASS | X5 at +2.77 s |
| PLAY | X5 commits only AFTER the catch (cause >= 0.15 s) | PASS | onset +2.77 s, catch +2.50 s |
| PLAY | X5 REALLY commits (closes >= 1.5 m toward O5 before the high-low pass) | PASS | 1.59 m |
| PLAY | BASELINE_CUT is timed to the commitment (O4 starts 0.05-0.5 s after the helper) | PASS | helper +2.77 s, cut +2.87 s |
| PLAY | O4 cuts BEHIND the help (along the baseline, y <= 1.8 m, while the helper is above y 3.0 at the pass) | PASS | O4 max y 1.45, X5 y 3.67 |
| PLAY | PASSING_LANE_OPEN measured (segment O5->O4 clear of every defender by >= 0.9 m) BEFORE the release | PASS | open +3.06 s, release +3.30 s |
| PLAY | the lane is still open at the release | PASS | X5 1.53 m |
| PLAY | X5 turns back to the rim only after the pass (cause >= 0.15 s) | PASS | +3.93 s |
| PLAY | O4 open at the catch (nearest defender >= 2.0 m) | PASS | X3 3.41 m |
| PLAY | catch to layup >= 0.65 s (legal 1-2 gather after the catch, Motion V4 lesson) | PASS | 0.67 s |
| PLAY | help is late at the release (nearest defender >= 1.0 m and NOT between O4 and the rim) | PASS | X5 1.98 m, between=False |
| PLAY | layup released within 1.5 m of the hoop (no dunk: layup event, hand 1, H 0.42) | PASS | 0.95 m |
| PLAY | no defender is motionless after the first pass (each moves >= 0.3 m) | PASS | all move |
| PLAY | X1: every movement onset follows a declared cause by >= 0.15 s | PASS | -0.13s <- pre-roll: top of the 3-2, on the ball (+0.467s); +2.41s <- first pass released to the wing: turns t (+1.508s) |
| PLAY | X2: every movement onset follows a declared cause by >= 0.15 s | PASS | +1.41s <- first pass released to O2: closes out on (+0.508s); +2.73s <- ball inside to O5: sinks one step toward (+0.233s) |
| PLAY | X3: every movement onset follows a declared cause by >= 0.15 s | PASS | +1.14s <- ball moves to the far wing: sinks toward (+0.242s); +3.43s <- ball moves to the far wing: sinks toward (+2.533s) |
| PLAY | X4: every movement onset follows a declared cause by >= 0.15 s | PASS | +1.18s <- ball to the wing + O1 cutting to the bal (+0.275s); +4.09s <- ball caught at the rim on the far side:  (+0.242s) |
| PLAY | X5: every movement onset follows a declared cause by >= 0.15 s | PASS | +1.14s <- ball moves to the far wing: slides to th (+0.242s); +2.73s <- O5 catches at the free-throw line and fa (+0.225s); +3.88s <- bounce pass released behind him: turns a (+0.583s) |
| PLAY | event timeline complete and in order (15 brief events; the flash may start while the first pass is in the air) | PASS | START_ALIGNMENT=0.0 FIRST_PASS_RELEASE=0.9 FIRST_PASS_CATCH=1.45 HIGH_POST_FLASH_START=1.258 HIGH_POST_CATCH=2.5 HIGH_POST_THREAT=2.62 DEFENDER_HELP_COMMIT=2.775 BASELINE_CUT_START=2.867 PASSING_LANE_OPEN=3.058 HIGH_LOW_PASS_RELEASE=3.3 CUTTER_CATCH=3.85 LAYUP_TAKEOFF=4.297 SHOT_RELEASE=4.525 BALL_THROUGH_RIM=4.942 PLAY_END=5.6 |

## Event timeline (owner seconds, measured from the engine dump where marked in the brief)

```json
{
 "START_ALIGNMENT": 0.0,
 "FIRST_PASS_RELEASE": 0.9,
 "FIRST_PASS_CATCH": 1.45,
 "HIGH_POST_FLASH_START": 1.258,
 "HIGH_POST_CATCH": 2.5,
 "HIGH_POST_THREAT": 2.62,
 "DEFENDER_HELP_COMMIT": 2.775,
 "BASELINE_CUT_START": 2.867,
 "PASSING_LANE_OPEN": 3.058,
 "HIGH_LOW_PASS_RELEASE": 3.3,
 "CUTTER_CATCH": 3.85,
 "LAYUP_TAKEOFF": 4.297,
 "SHOT_RELEASE": 4.525,
 "BALL_THROUGH_RIM": 4.942,
 "PLAY_END": 5.6
}
```

## Advantage

```json
{
 "helper": "X5",
 "helper_onset_s": 2.775,
 "helper_gain_toward_O5_m": 1.59,
 "lane_open_s": 3.058,
 "lane_clearance_at_release_m": 1.53,
 "lane_closest_at_release": "X5",
 "nearest_at_catch": {
  "id": "X3",
  "m": 3.41
 },
 "nearest_at_release": {
  "id": "X5",
  "m": 1.98
 },
 "helper_to_O4_at_catch_m": 4.69,
 "X3_to_O4_at_catch_m": 3.41,
 "X4_to_O4_at_catch_m": 7.61,
 "x1_to_O5_at_hp_catch_m": 2.03,
 "advantage": "X5 commits 1.59 m toward O5; the lane opens at +3.06 s; O4 catches 3.41 m from the nearest defender (X3) and releases 1.98 m from X5"
}
```
