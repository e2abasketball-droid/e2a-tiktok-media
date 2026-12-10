# Tactical validation: Two screens / four ways, read inside

Verdict: **PASS** (44 pass, 0 warn, 0 fail).

| Event | owner t (s) |
|---|---|
| screens set | +1.95 |
| O1 dribble | +2.10 |
| DECISION POINT | +4.00 |
| O1 at his spot | +4.90 |
| X5 steps out | +4.30 |
| O5 dives | +4.64 |
| pass O1->O5 | +5.55 |
| O5 catch | +6.10 |
| layup | +6.65 |

| Section | Check | Status | Value |
|---|---|---|---|
| PHYSICS | 10 players tracked for the whole play | PASS | 1417 frames |
| PHYSICS | everyone in bounds | PASS | ok |
| PHYSICS | top speed <= 7.5 m/s | PASS | max 5.99 m/s (O1 at +3.50 s) |
| PHYSICS | acceleration <= 20.0 m/s^2 | PASS | max 9.4 m/s^2 (X1 at +4.76 s) |
| PHYSICS | no bodies overlap (>= 0.5 m) | PASS | min 0.54 m (O5-X2 at +4.95 s) |
| PHYSICS | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 15.2 m/s at +6.10 s |
| PHYSICS | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| PHYSICS | no travelling: a player without a dribble moves <= 1.3 m (gather / two steps) | PASS | ok |
| PASS | pass O1->O5@5.55 (overhead) clears every reach envelope | PASS | OPEN: closest X5 0.37 m at +5.69 s |
| PASS | pass O1->O5@5.55 never passes through a body | PASS | ok |
| PASS | pass O1->O5@5.55 speed 6-14 m/s | PASS | 10.7 m/s over 5.90 m |
| FORMATION | first frame reads 2-1-2: X1 / X2 highest, X5 centred (|x| <= 1.0) and >= 1.0 m above X3 / X4, X3 / X4 on opposite sides | PASS | X1 (-2.5, 7.0), X2 (1.6, 6.7), X3 (3.6, 2.3), X4 (-3.5, 2.3), X5 (0.0, 4.2) |
| FORMATION | nobody moves during the set (until -0.90 s) | PASS | max 0.000 m (X5) |
| FORMATION | V3 O2 starts deeper (closer to the basket) and travels >= 3 m up to X1 | PASS | 3.95 m, y 3.7 -> 7.7 |
| FORMATION | V3 O2's approach keeps >= 0.5 m from every other defender | PASS | min 1.63 m |
| FORMATION | V3 O5 starts deeper (closer to the basket) and travels >= 3 m up to X2 | PASS | 4.10 m, y 2.8 -> 6.8 |
| FORMATION | V3 O5's approach keeps >= 0.5 m from every other defender | PASS | min 1.51 m |
| FORMATION | V3 O1 stays at the top (<= 0.8 m from his spot) until the screens are set | PASS | max 0.60 m |
| SCREENS | O2 screen on X1 is stationary (legal) 1.95-4.45 s | PASS | max 0.000 m/s |
| SCREENS | O2 screen is set before O1 starts the dribble (>= 0.1 s) | PASS | set 1.95, drive 2.10 |
| SCREENS | O2 on X1's ball-ward shoulder (toward O1's route), 0.6-1.15 m | PASS | 0.92 m |
| SCREENS | X1 is held by O2 until the decision point (<= 1.15 m) | PASS | max 0.92 m |
| SCREENS | O1 really uses the O2 screen (passes <= 1.6 m from the screener) | PASS | min 1.16 m |
| SCREENS | O5 screen on X2 is stationary (legal) 1.95-4.33 s | PASS | max 0.000 m/s |
| SCREENS | O5 screen is set before O1 starts the dribble (>= 0.1 s) | PASS | set 1.95, drive 2.10 |
| SCREENS | O5 on X2's ball-ward shoulder (toward O1's route), 0.6-1.15 m | PASS | 0.82 m |
| SCREENS | X2 is held by O5 until the decision point (<= 1.15 m) | PASS | max 0.82 m |
| SCREENS | O1 really uses the O5 screen (passes <= 1.6 m from the screener) | PASS | min 1.39 m |
| STRUCTURE | O1 dribbles right, outside the arc the whole way (>= 6.9 m from the hoop) | PASS | min 7.01 m, ends x 4.40 |
| STRUCTURE | O3 lifts from the strong corner up the sideline, O4 lifts to the weak wing (spacing) | PASS | O3 (6.6, 3.6), O4 (-6.1, 4.0) |
| STRUCTURE | DECISION POINT: O1 past both screens, X1 / X2 still behind them, X3 / X5 in their zone spots | PASS | O1 (2.89, 8.13); O2 (-1.85, 7.65); O3 (6.60, 3.61); O4 (-6.11, 3.95); O5 (2.35, 6.85); X1 (-2.25, 7.05); X2 (1.65, 6.75); X3 (3.94, 2.48); X4 (-2.40, 2.45); X5 (0.45, 4.20) |
| STRUCTURE | X3 makes no decisive move before the decision point | PASS | 6.3 |
| STRUCTURE | X5 makes no decisive move before the decision point | PASS | 4.3 |
| READ | X5 LEAVES THE MIDDLE after the decision point (reaction >= 0.15 s) | PASS | +4.30 s |
| READ | O5 leaves the screen only after X5 commits (>= 0.15 s) | PASS | X5 +4.30, O5 +4.64 |
| READ | X3 stays near the corner threat until the pass | PASS | ok |
| READ | the middle is EMPTY at the pass (no defender within 1.8 m of the middle spot) | PASS | X2 2.68 m |
| READ | O5 catches open in the middle (nearest defender >= 1.0 m) | PASS | X4 2.83 m |
| READ | finish: layup released <= 1.5 m from the hoop | PASS | 0.64 m |
| DEFENSE | X1: every movement onset follows a declared cause by >= 0.15 s | PASS | +2.39s <- O1 dribbles right: X1 slides with the ba; +4.63s <- O1 is past both screens: X1 releases fro |
| DEFENSE | X2: every movement onset follows a declared cause by >= 0.15 s | PASS | +5.16s <- O5 leaves the screen and dives: X2 turns |
| DEFENSE | X3: every movement onset follows a declared cause by >= 0.15 s | PASS | +2.75s <- O3 lifts up the sideline: X3 shades up w; +6.30s <- O5 catches in the middle: X3 leaves the  |
| DEFENSE | X4: every movement onset follows a declared cause by >= 0.15 s | PASS | +2.75s <- ball moving to the right and O4 lifting:; +6.29s <- O5 catches in the middle: X4 comes over, |
| DEFENSE | X5: every movement onset follows a declared cause by >= 0.15 s | PASS | +3.07s <- ball crossing to the right: X5 shades ba; +4.30s <- O1 turns the corner and nobody can stop  |
