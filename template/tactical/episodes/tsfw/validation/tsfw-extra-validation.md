# Tactical validation: Two screens / four ways, read extra

Verdict: **PASS** (47 pass, 0 warn, 0 fail).

| Event | owner t (s) |
|---|---|
| screens set | +1.95 |
| O1 dribble | +2.10 |
| DECISION POINT | +4.00 |
| O1 at his spot | +4.90 |
| X3 steps up | +4.30 |
| O3 cuts | +4.67 |
| pass O1->O3 | +5.55 |
| O3 catch | +6.05 |
| X5 rotates | +5.83 |
| O5 dives | +5.18 |
| extra pass O3->O5 | +6.55 |
| O5 catch | +6.85 |
| layup | +7.20 |

| Section | Check | Status | Value |
|---|---|---|---|
| PHYSICS | 10 players tracked for the whole play | PASS | 1483 frames |
| PHYSICS | everyone in bounds | PASS | ok |
| PHYSICS | top speed <= 7.5 m/s | PASS | max 5.99 m/s (O1 at +3.50 s) |
| PHYSICS | acceleration <= 20.0 m/s^2 | PASS | max 13.1 m/s^2 (X2 at +5.82 s) |
| PHYSICS | no bodies overlap (>= 0.5 m) | PASS | min 0.64 m (O5-X2 at +5.38 s) |
| PHYSICS | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 15.0 m/s at +6.75 s |
| PHYSICS | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| PHYSICS | no travelling: a player without a dribble moves <= 1.3 m (gather / two steps) | PASS | ok |
| PASS | pass O1->O3@5.55 (bounce) clears every reach envelope | PASS | OPEN: closest X3 0.54 m at +5.63 s |
| PASS | pass O1->O3@5.55 never passes through a body | PASS | ok |
| PASS | pass O1->O3@5.55 speed 6-14 m/s | PASS | 11.4 m/s over 5.72 m |
| PASS | pass O3->O5@6.55 (bounce) clears every reach envelope | PASS | OPEN: closest X5 0.35 m at +6.57 s |
| PASS | pass O3->O5@6.55 never passes through a body | PASS | ok |
| PASS | pass O3->O5@6.55 speed 6-14 m/s | PASS | 7.3 m/s over 2.19 m |
| FORMATION | first frame reads 2-1-2: X1 / X2 highest, X5 centred (|x| <= 1.0) and >= 1.0 m above X3 / X4, X3 / X4 on opposite sides | PASS | X1 (-2.5, 7.0), X2 (1.6, 6.7), X3 (3.6, 2.3), X4 (-3.5, 2.3), X5 (0.0, 4.2) |
| FORMATION | nobody moves during the set | PASS | max 0.000 m (X5) |
| SCREENS | O2 screen on X1 is stationary (legal) 1.95-4.45 s | PASS | max 0.000 m/s |
| SCREENS | O2 screen is set before O1 starts the dribble (>= 0.1 s) | PASS | set 1.95, drive 2.10 |
| SCREENS | O2 on X1's ball-ward shoulder (toward O1's route), 0.6-1.15 m | PASS | 0.92 m |
| SCREENS | X1 is held by O2 until the decision point (<= 1.15 m) | PASS | max 0.92 m |
| SCREENS | O1 really uses the O2 screen (passes <= 1.6 m from the screener) | PASS | min 1.16 m |
| SCREENS | O5 screen on X2 is stationary (legal) 1.95-4.70 s | PASS | max 0.000 m/s |
| SCREENS | O5 screen is set before O1 starts the dribble (>= 0.1 s) | PASS | set 1.95, drive 2.10 |
| SCREENS | O5 on X2's ball-ward shoulder (toward O1's route), 0.6-1.15 m | PASS | 0.82 m |
| SCREENS | X2 is held by O5 until the decision point (<= 1.15 m) | PASS | max 0.82 m |
| SCREENS | O1 really uses the O5 screen (passes <= 1.6 m from the screener) | PASS | min 1.39 m |
| STRUCTURE | O1 dribbles right, outside the arc the whole way (>= 6.9 m from the hoop) | PASS | min 7.01 m, ends x 4.40 |
| STRUCTURE | O3 lifts from the strong corner up the sideline, O4 lifts to the weak wing (spacing) | PASS | O3 (6.6, 3.6), O4 (-6.1, 4.0) |
| STRUCTURE | DECISION POINT: O1 past both screens, X1 / X2 still behind them, X3 / X5 in their zone spots | PASS | O1 (2.89, 8.13); O2 (-1.85, 7.65); O3 (6.60, 3.61); O4 (-6.11, 3.95); O5 (2.35, 6.85); X1 (-2.25, 7.05); X2 (1.65, 6.75); X3 (3.90, 2.45); X4 (-2.40, 2.45); X5 (0.45, 4.20) |
| STRUCTURE | X3 makes no decisive move before the decision point | PASS | 4.3 |
| STRUCTURE | X5 makes no decisive move before the decision point | PASS | 5.83 |
| READ | X3 STEPS UP after the decision point (reaction >= 0.15 s) | PASS | +4.30 s |
| READ | O3 cuts only after X3 commits (>= 0.15 s, not early) | PASS | X3 +4.30, O3 +4.67 |
| READ | X3 is really on O1 at the pass (<= 2.0 m): O1 stayed a scoring threat | PASS | 1.53 m |
| READ | O3 catches BEHIND X3 (closer to the baseline) near the rim | PASS | O3 (2.26, 1.94) 2.29 m from the hoop |
| READ | SECOND ROTATION: X5 rotates to the cutter only after the pass to O3 (>= 0.15 s) | PASS | pass +5.55, X5 +5.83 |
| READ | X5 takes the finish away: <= 1.6 m from O3 when O3 makes the extra pass | PASS | 1.40 m |
| READ | O5 rolls off the screen with the cut (after O3 starts it), like the reference's screener | PASS | O3 +4.67, O5 +5.18 |
| READ | O5 enters the middle only after X5 has left it (>= 0.15 s after X5 commits) | PASS | X5 +5.83, O5 in the middle 6.175000000000001 |
| READ | O5 catches open (nearest defender >= 1.0 m), X4 has not arrived | PASS | X4 2.00 m |
| READ | finish: layup released <= 1.5 m from the hoop | PASS | 0.75 m |
| READ | O4 keeps X4 honest: O4 >= 4 m from the ball-side action, X4 between O4 and the rim | PASS | ok |
| DEFENSE | X1: every movement onset follows a declared cause by >= 0.15 s | PASS | +2.39s <- O1 dribbles right: X1 slides with the ba; +4.63s <- O1 is past both screens: X1 releases fro |
| DEFENSE | X2: every movement onset follows a declared cause by >= 0.15 s | PASS | +5.29s <- O5's screen releases: X2 goes around it  |
| DEFENSE | X3: every movement onset follows a declared cause by >= 0.15 s | PASS | +2.75s <- O3 lifts up the sideline: X3 shades up w; +4.30s <- O1 turns the corner on the wing and nobo; +6.06s <- pass to the cutter behind him: X3 turns  |
| DEFENSE | X4: every movement onset follows a declared cause by >= 0.15 s | PASS | +2.75s <- ball moving to the right and O4 lifting:; +7.15s <- extra pass to O5: X4 comes over from the |
| DEFENSE | X5: every movement onset follows a declared cause by >= 0.15 s | PASS | +3.07s <- ball crossing to the right: X5 shades ba; +5.83s <- pass to the cutter: X5 ROTATES to take t |
