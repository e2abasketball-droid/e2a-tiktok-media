# Tactical validation: HORNS, the defensive read (two branches)

Verdict: **PASS** (81 pass, 2 warn, 0 fail).

| Section | Check | Status | Value |
|---|---|---|---|
| ROLL PHYSICS | 10 players tracked for the whole play | PASS | 1153 frames, 9.60 s |
| ROLL PHYSICS | everyone in bounds (centre >= 0.15 m inside the lines) | PASS | ok |
| ROLL PHYSICS | top speed <= 7.5 m/s | PASS | max 5.12 m/s (X5 at +4.41 s) |
| ROLL PHYSICS | acceleration <= 20.0 m/s^2 | WARN | max 14.8 m/s^2 (O1 at +2.83 s) |
| ROLL PHYSICS | no bodies overlap (>= 0.5 m centre to centre) | PASS | min 0.86 m (O5-X1 at +1.73 s) |
| ROLL PHYSICS | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 15.6 m/s |
| ROLL PHYSICS | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| ROLL PASS | pass O1->O5 (bounce) clears every reach envelope (OPEN) | PASS | OPEN: closest X5 0.87 m at +3.83 s (ball z 1.04) |
| ROLL PASS | pass O1->O5 never passes through a body | PASS | ok |
| ROLL PASS | pass O1->O5 speed 6-14 m/s | PASS | 12.1 m/s over 5.08 m |
| ROLL HORNS | O1 central slot above the arc (|x| <= 1.0, outside 6.75 m) | PASS | O1 (0, 9.3) |
| ROLL HORNS | O4 LEFT elbow, O5 RIGHT elbow (|x| 2.0-2.9, y 5.4-6.2) | PASS | O4 (-2.45, 5.8), O5 (2.45, 5.8) |
| ROLL HORNS | O2 weak-side LEFT corner three, O3 strong-side RIGHT corner three | PASS | O2 (-6.95, 1), O3 (6.95, 1) |
| ROLL HORNS | every defender starts between his man and the rim (closer to the hoop than his man) | PASS | X1 6.8<7.7, X2 4.4<7.0, X3 6.0<7.0, X4 4.0<4.9, X5 4.0<4.9 |
| ROLL HORNS | X2 = the LOW MAN: sagged off O2 (1.5-3.5 m) toward the lane on the split line | PASS | X2-O2 2.95 m |
| ROLL HORNS | nobody moves during the set (<= 0.05 m before the action) | PASS | max 0.000 m (X5) |
| ROLL SCREEN | O5's screen is stationary (legal) from set to roll | PASS | max speed 0.000 m/s (1.75-2.60 s) |
| ROLL SCREEN | O5 screens X1 (X1 within 1.2 m and the nearest defender except X5, O5's own man who shows) | PASS | min 0.86 m |
| ROLL SCREEN | screen on X1's RIGHT hip (O5 right of X1, within 0.4 m in depth) | PASS | O5 0.50,8.35 / X1 -0.35,8.45 |
| ROLL SCREEN | O1 attacks over the screen to the RIGHT (from x < 0 to x > 3, passing above the screener) | PASS | O1 -0.50 -> 3.55 |
| ROLL SCREEN | O1 never closer than 0.7 m to his screener (uses the screen, no collision) | PASS | min 1.19 m |
| ROLL SCREEN | X1 goes OVER the top and TRAILS (behind O1: farther from the rim, 0.8-2.6 m away) | PASS | X1-O1 1.80-2.23 m |
| ROLL SCREEN | X5 shows high to contain O1 (>= 6.0 m from the rim, in O1's path) when O1 turns the corner | PASS | X5 7.30 m from the rim |
| ROLL SCREEN | O5 rolls (moves toward the rim, X5 still higher than him) | PASS | O5 5.47 m, X5 y 8.70 > O5 y 6.98 |
| ROLL SCREEN | O4 lifts to the left wing behind the arc and takes X4 with him (X4 <= 1.4 m from O4, >= 4 m from the roll) | PASS | O4 (-4.64,7.46), X4-O4 1.17, X4-O5 4.60 |
| ROLL SCREEN | X3 stays attached to the strong-side corner (<= 1.8 m from O3 until the finish) | PASS | max 1.66 m |
| ROLL SCREEN | O2 and O3 keep the corners (spacing) until the decision is made | PASS | ok |
| ROLL DECISION | X2 reacts to the ROLL (first move >= 0.15 s after the roll starts, not before) | PASS | roll +2.60, X2 3.04 s |
| ROLL DECISION | READ A: X2 STAYS home (<= 2.0 m from O2 from 1.1 s after the decision to the catch) | PASS | max X2-O2 1.77 m |
| ROLL DECISION | READ A: nobody tags the roll (nearest defender to O5 >= 1.3 m at release and catch) | PASS | rel X5 3.44 m, catch X5 3.84 m |
| ROLL DECISION | READ A: O5 catches IN MOTION (>= 1.5 m/s), below the free-throw line, closer to the rim than X5 | PASS | 3.15 m/s at (0.61,3.48) |
| ROLL DECISION | READ A: layup released <= 1.5 m from the hoop, nearest defender >= 1.0 m (real window, not automatic) | PASS | 1.24 m, X5 2.50 m |
| ROLL DECISION | defenders do not freeze for the finish (X2, X5 move >= 0.5 m after the pass) | PASS | X1 0.53, X2 3.16, X3 1.54, X4 1.35, X5 4.76 |
| ROLL DEFENSE | X1: every movement onset follows a declared basketball cause by >= 0.15 s | PASS | +0.35s <- O1 jabs left: X1 mirrors him; +2.17s <- O1 uses the screen to the right: X1 figh; +4.17s <- the ball leaves O1 (pocket pass): X1 sto |
| ROLL DEFENSE | X2: every movement onset follows a declared basketball cause by >= 0.15 s | PASS | +3.04s <- O5 starts the roll: X2 must decide (stay; +4.57s <- O5 catches at the rim: X2 rotates late |
| ROLL DEFENSE | X3: every movement onset follows a declared basketball cause by >= 0.15 s | PASS | +2.37s <- O1 drives to his side: X3 shades a step ; +4.54s <- O5 catches at the rim: X3 sinks late |
| ROLL DEFENSE | X4: every movement onset follows a declared basketball cause by >= 0.15 s | PASS | +2.27s <- O4 lifts to the left wing: X4 goes with ; +4.55s <- O5 catches at the rim: X4 sinks late |
| ROLL DEFENSE | X5: every movement onset follows a declared basketball cause by >= 0.15 s | PASS | +0.45s <- O5 walks up to screen: X5 follows him up; +3.67s <- O5 rolls behind him: X5 has to recover f |
| ROLL GRAPHICS | the corner is never open in read A (X2 stays) | PASS | [[5.333, 7.6]] |
| CORNER PHYSICS | 10 players tracked for the whole play | PASS | 1153 frames, 9.60 s |
| CORNER PHYSICS | everyone in bounds (centre >= 0.15 m inside the lines) | PASS | ok |
| CORNER PHYSICS | top speed <= 7.5 m/s | PASS | max 5.12 m/s (X2 at +5.20 s) |
| CORNER PHYSICS | acceleration <= 20.0 m/s^2 | WARN | max 14.8 m/s^2 (O1 at +2.83 s) |
| CORNER PHYSICS | no bodies overlap (>= 0.5 m centre to centre) | PASS | min 0.86 m (O5-X1 at +1.73 s) |
| CORNER PHYSICS | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 13.6 m/s |
| CORNER PHYSICS | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| CORNER PASS | pass O1->O2 (overhead) clears every reach envelope (OPEN) | PASS | OPEN: closest X2 0.65 m at +4.57 s (ball z 3.38) |
| CORNER PASS | pass O1->O2 never passes through a body | PASS | ok |
| CORNER PASS | pass O1->O2 speed 6-14 m/s | PASS | 12.1 m/s over 12.06 m |
| CORNER HORNS | O1 central slot above the arc (|x| <= 1.0, outside 6.75 m) | PASS | O1 (0, 9.3) |
| CORNER HORNS | O4 LEFT elbow, O5 RIGHT elbow (|x| 2.0-2.9, y 5.4-6.2) | PASS | O4 (-2.45, 5.8), O5 (2.45, 5.8) |
| CORNER HORNS | O2 weak-side LEFT corner three, O3 strong-side RIGHT corner three | PASS | O2 (-6.95, 1), O3 (6.95, 1) |
| CORNER HORNS | every defender starts between his man and the rim (closer to the hoop than his man) | PASS | X1 6.8<7.7, X2 4.4<7.0, X3 6.0<7.0, X4 4.0<4.9, X5 4.0<4.9 |
| CORNER HORNS | X2 = the LOW MAN: sagged off O2 (1.5-3.5 m) toward the lane on the split line | PASS | X2-O2 2.95 m |
| CORNER HORNS | nobody moves during the set (<= 0.05 m before the action) | PASS | max 0.000 m (X5) |
| CORNER SCREEN | O5's screen is stationary (legal) from set to roll | PASS | max speed 0.000 m/s (1.75-2.60 s) |
| CORNER SCREEN | O5 screens X1 (X1 within 1.2 m and the nearest defender except X5, O5's own man who shows) | PASS | min 0.86 m |
| CORNER SCREEN | screen on X1's RIGHT hip (O5 right of X1, within 0.4 m in depth) | PASS | O5 0.50,8.35 / X1 -0.35,8.45 |
| CORNER SCREEN | O1 attacks over the screen to the RIGHT (from x < 0 to x > 3, passing above the screener) | PASS | O1 -0.50 -> 3.55 |
| CORNER SCREEN | O1 never closer than 0.7 m to his screener (uses the screen, no collision) | PASS | min 1.19 m |
| CORNER SCREEN | X1 goes OVER the top and TRAILS (behind O1: farther from the rim, 0.8-2.6 m away) | PASS | X1-O1 1.80-2.23 m |
| CORNER SCREEN | X5 shows high to contain O1 (>= 6.0 m from the rim, in O1's path) when O1 turns the corner | PASS | X5 7.30 m from the rim |
| CORNER SCREEN | O5 rolls (moves toward the rim, X5 still higher than him) | PASS | O5 5.47 m, X5 y 8.70 > O5 y 6.98 |
| CORNER SCREEN | O4 lifts to the left wing behind the arc and takes X4 with him (X4 <= 1.4 m from O4, >= 4 m from the roll) | PASS | O4 (-4.64,7.46), X4-O4 1.17, X4-O5 4.60 |
| CORNER SCREEN | X3 stays attached to the strong-side corner (<= 1.8 m from O3 until the finish) | PASS | max 1.52 m |
| CORNER SCREEN | O2 and O3 keep the corners (spacing) until the decision is made | PASS | ok |
| CORNER DECISION | X2 reacts to the ROLL (first move >= 0.15 s after the roll starts, not before) | PASS | roll +2.60, X2 2.92 s |
| CORNER DECISION | READ B: X2 has LEFT the corner before the pass (>= 4.0 m from O2 at release) | PASS | X2-O2 6.42 m |
| CORNER DECISION | READ B: X2 is TAGGING the roll at the release (<= 2.2 m from O5, between O5 and the rim side) | PASS | X2-O5 2.14 m |
| CORNER DECISION | READ B: O1 releases only after X2 has visibly committed (>= 0.6 s after his first step) | PASS | X2 +2.92, release +4.05 |
| CORNER DECISION | READ B: O2 catches behind the corner three line (|x| > 6.6, y < 3.0) | PASS | O2 (-6.95,1.00) |
| CORNER DECISION | READ B: catch-and-shoot before the closeout lands (nearest defender >= 1.2 m at release, X2 still running) | PASS | X2 1.99 m, X2 3.24 m/s |
| CORNER DECISION | READ B: shot is a real catch-and-shoot (release >= 0.55 s after the catch) | PASS | 0.60 s |
| CORNER DECISION | READ B: X2 closes out (moves >= 3 m toward O2 after the pass) | PASS | 5.24 m |
| CORNER DECISION | defenders do not freeze for the finish (X2, X5 move >= 0.5 m after the pass) | PASS | X1 0.51, X2 5.43, X3 0.00, X4 0.42, X5 3.10 |
| CORNER DEFENSE | X1: every movement onset follows a declared basketball cause by >= 0.15 s | PASS | +0.35s <- O1 jabs left: X1 mirrors him; +2.17s <- O1 uses the screen to the right: X1 figh; +4.42s <- the ball leaves O1 (skip): X1 stops and  |
| CORNER DEFENSE | X2: every movement onset follows a declared basketball cause by >= 0.15 s | PASS | +2.92s <- O5 starts the roll: X2 must decide (stay; +4.47s <- O5 catches at the rim: X2 rotates late |
| CORNER DEFENSE | X3: every movement onset follows a declared basketball cause by >= 0.15 s | PASS | +2.37s <- O1 drives to his side: X3 shades a step  |
| CORNER DEFENSE | X4: every movement onset follows a declared basketball cause by >= 0.15 s | PASS | +2.27s <- O4 lifts to the left wing: X4 goes with ; +4.49s <- O5 catches at the rim: X4 sinks late |
| CORNER DEFENSE | X5: every movement onset follows a declared basketball cause by >= 0.15 s | PASS | +0.45s <- O5 walks up to screen: X5 follows him up; +4.08s <- O5 rolls behind him: X5 has to recover f |
| CORNER GRAPHICS | the corner is measured OPEN only AFTER X2 has left it (no premature reveal) | PASS | X2 left 3.167, corner open 3.342 |
| BRANCH REPLAY | both reads are the SAME play until the decision (every player and the ball within 1 mm) | PASS | max diff 0.00 mm (O5 at +2.74) |
| BRANCH REPLAY | the first visible difference is the LOW MAN's choice (X2 diverges first, after the decision) | PASS | X2 differs > 0.25 m from 3.06 s |
