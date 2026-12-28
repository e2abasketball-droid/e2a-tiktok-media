# Tactical validation: Two screens / four ways, read three

Verdict: **PASS** (38 pass, 1 warn, 0 fail).

| Event | owner t (s) |
|---|---|
| screens set | +1.95 |
| O1 dribble | +2.10 |
| DECISION POINT | +4.00 |
| O1 at his spot | +4.90 |
| shot release | +5.15 |
| make | +6.20 |

| Section | Check | Status | Value |
|---|---|---|---|
| PHYSICS | 10 players tracked for the whole play | PASS | 1315 frames |
| PHYSICS | everyone in bounds | PASS | ok |
| PHYSICS | top speed <= 7.5 m/s | PASS | max 5.99 m/s (O1 at +3.50 s) |
| PHYSICS | acceleration <= 20.0 m/s^2 | WARN | max 14.4 m/s^2 (X2 at +5.90 s) |
| PHYSICS | no bodies overlap (>= 0.5 m) | PASS | min 0.58 m (O5-X2 at +5.68 s) |
| PHYSICS | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 10.2 m/s at +5.16 s |
| PHYSICS | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| PHYSICS | no travelling: a player without a dribble moves <= 1.3 m (gather / two steps) | PASS | ok |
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
| SCREENS | O5 screen on X2 is stationary (legal) 1.95-5.20 s | PASS | max 0.000 m/s |
| SCREENS | O5 screen is set before O1 starts the dribble (>= 0.1 s) | PASS | set 1.95, drive 2.10 |
| SCREENS | O5 on X2's ball-ward shoulder (toward O1's route), 0.6-1.15 m | PASS | 0.82 m |
| SCREENS | X2 is held by O5 until the decision point (<= 1.15 m) | PASS | max 0.82 m |
| SCREENS | O1 really uses the O5 screen (passes <= 1.6 m from the screener) | PASS | min 1.39 m |
| STRUCTURE | O1 dribbles right, outside the arc the whole way (>= 6.9 m from the hoop) | PASS | min 7.01 m, ends x 4.40 |
| STRUCTURE | O3 lifts from the strong corner up the sideline, O4 lifts to the weak wing (spacing) | PASS | O3 (6.6, 3.6), O4 (-6.1, 4.0) |
| STRUCTURE | DECISION POINT: O1 past both screens, X1 / X2 still behind them, X3 / X5 in their zone spots | PASS | O1 (2.89, 8.13); O2 (-1.85, 7.65); O3 (6.60, 3.61); O4 (-6.11, 3.95); O5 (2.35, 6.85); X1 (-2.25, 7.05); X2 (1.65, 6.75); X3 (3.93, 2.47); X4 (-2.40, 2.45); X5 (0.45, 4.20) |
| STRUCTURE | X3 makes no decisive move before the decision point | PASS | 5.25 |
| STRUCTURE | X5 makes no decisive move before the decision point | PASS | 5.48 |
| READ | THREE: O1's feet behind the arc at the release (>= 6.75 + 0.30 m from the hoop) | PASS | 7.22 m |
| READ | THREE: nearest defender >= 2.5 m at the release (window before any recovery) | PASS | X2 2.80 m |
| READ | the zone STAYS HOME: X3 low and X5 in the middle until O1 is on his spot | PASS | ok |
| READ | O1 is set (<= 0.3 m/s) before he shoots | PASS | 0.00 m/s |
| DEFENSE | X1: every movement onset follows a declared cause by >= 0.15 s | PASS | +2.39s <- O1 dribbles right: X1 slides with the ba; +4.63s <- O1 is past both screens: X1 releases fro |
| DEFENSE | X2: every movement onset follows a declared cause by >= 0.15 s | PASS | +5.43s <- O1 rises: X2 fights around O5's screen,  |
| DEFENSE | X3: every movement onset follows a declared cause by >= 0.15 s | PASS | +2.75s <- O3 lifts up the sideline: X3 shades up w; +5.25s <- O1 stops behind the arc: X3 leaves the c |
| DEFENSE | X4: every movement onset follows a declared cause by >= 0.15 s | PASS | +2.75s <- ball moving to the right and O4 lifting: |
| DEFENSE | X5: every movement onset follows a declared cause by >= 0.15 s | PASS | +3.07s <- ball crossing to the right: X5 shades ba; +5.48s <- shot in the air: X5 finds a body to box  |
