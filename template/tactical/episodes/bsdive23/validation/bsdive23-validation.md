# Tactical validation: Destroy the 2-3 zone (baseline backscreen dive)

Verdict: **PASS** (47 pass, 0 warn, 0 fail).

## Event timeline (owner seconds, measured on the engine dump)

| Event | t (s) |
|---|---|
| T3 screen set (O4 stationary) | +3.95 |
| X2 first reaction to the corner | +4.35 |
| T6 backscreen set (O2 stationary) | +4.50 |
| T4 O1 in the gap (y <= 6.2, outside the lane) | +4.53 |
| T5 X5 commits | +5.05 |
| T7 O5 starts the dive | +5.29 |
| T8 pass release | +5.60 |
| T9 catch | +6.00 |
| T10 layup release | +6.30 |
| T11 make | +6.70 |

| Section | Check | Status | Value |
|---|---|---|---|
| PHYSICS | 10 players (5 O, 5 X) tracked for the whole play | PASS | 1813 frames, 15.10 s |
| PHYSICS | everyone in bounds (centre >= 0.2 m inside the lines) | PASS | ok |
| PHYSICS | top speed <= 7.5 m/s | PASS | max 5.52 m/s (O4 at +1.72 s) |
| PHYSICS | acceleration <= 20.0 m/s^2 | PASS | max 14.0 m/s^2 (X5 at +5.67 s) |
| PHYSICS | no bodies overlap (>= 0.5 m centre to centre) | PASS | min 0.70 m (O4-X2 at +5.78 s) |
| PHYSICS | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 15.4 m/s |
| PHYSICS | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| PASS | pass O1->O5 (bounce) clears every reach envelope (OPEN) | PASS | OPEN: closest X5 0.35 m at +5.93 s |
| PASS | pass O1->O5 never passes through a body | PASS | ok |
| PASS | pass O1->O5 speed 6-14 m/s | PASS | 9.8 m/s over 3.91 m |
| FORMATION | first frame reads 2-3: X1 / X2 highest (two up), X3 / X4 / X5 the back line (three back) | PASS | X1 6.50 > X2 6.40 > X4 2.75 > X5 2.60 > X3 2.50 |
| FORMATION | back line ordered X3 (left) - X5 (middle, in front of the rim) - X4 (right), within 0.5 m in depth | PASS | X3 (-3.40, 2.50), X5 (0.15, 2.60), X4 (3.60, 2.75) |
| FORMATION | nobody moves during the set (defenders <= 0.05 m before O1 starts) | PASS | max 0.000 m (X5) |
| FORMATION | O1 has the ball on the right wing during the set | PASS | O1 (4.70, 7.80) |
| OFFENSE | O1 dribbles from the right wing to the top (|x| <= 0.8, outside the arc) | PASS | (0.50, 8.95) |
| OFFENSE | O3 sinks to the deep left wing and stays wide (outside the arc, >= 4 m from O1, never in O1's lane) | PASS | (-5.85, 6.45), min to O1 4.09 m |
| OFFENSE | O4 loops along the free-throw line UNDER the top defenders (crosses x = 0 at y 4.6-6.2) | PASS | crosses at y 5.30, 5.30, 5.30, 5.30, 5.30,  |
| OFFENSE | O2 runs the BASELINE (under the rim, y < 1.2 at x = 0) to the ball side | PASS | ok |
| SCREENS | O4 screen on X2 is stationary (legal) from 3.95 to 5.70 s | PASS | max speed 0.000 m/s |
| SCREENS | O4 screens the RIGHT defender (X2 is his nearest defender, <= 1.1 m, while set) | PASS | min 0.70 m |
| SCREENS | O2 screen on X4 is stationary (legal) from 4.50 to 6.40 s | PASS | max speed 0.000 m/s |
| SCREENS | O2 screens the RIGHT defender (X4 is his nearest defender, <= 1.1 m, while set) | PASS | min 0.87 m |
| SCREENS | O4 is set on X2's lower / outside shoulder (between X2 and the gap O1 attacks) | PASS | O4 (3.20, 6.60) / X2 (2.55, 7.40) |
| SCREENS | O2 is set on X4's lane side, between X4 and the rim (backscreen) | PASS | O2 (2.85, 2.30) / X4 (3.60, 2.75) |
| OFFENSE | O1 reaches a threatening spot in the gap: <= 5.5 m from the hoop, between X2 (above) and X4 (below) | PASS | 5.25 m from the hoop at (3.85, 5.15) |
| OFFENSE | O1 arrives under control (<= 0.6 m/s at the pickup, balanced jump stop) | PASS | 0.03 m/s |
| OFFENSE | O1 turns the corner OUTSIDE O4 (never closer than 0.7 m to his screener) | PASS | min 0.77 m |
| CAUSAL | O4's screen is established BEFORE X2 reacts to it | PASS | screen +3.95, X2 +4.35 s |
| CAUSAL | O2's backscreen is established BEFORE X5 commits (the back line is occupied first) | PASS | pin +4.50, X5 +5.05 s |
| CAUSAL | O1 is a genuine threat in the gap BEFORE X5 commits (>= 0.15 s reaction) | PASS | gap +4.53, X5 +5.05 s |
| CAUSAL | X5 does NOT leave the rim early (<= 0.45 m from the paint middle until O1 is in the gap) | PASS | max 0.32 m |
| CAUSAL | O5 does NOT dive early: no movement before X5 commits, start >= 0.15 s after X5's first step | PASS | X5 +5.05, O5 +5.29 s |
| CAUSAL | X5 is committed when the pass leaves (>= 1.2 m up from his spot, y >= 3.8) | PASS | X5 (1.22, 4.16) |
| CAUSAL | the pass arrives while the window is open: O5 open at the catch (nearest defender >= 1.3 m) and still moving (>= 1.5 m/s) | PASS | X4 2.01 m, 2.93 m/s |
| CAUSAL | O5 catches in FRONT of the rim (y >= 1.7, <= 2.2 m from the hoop; never under / behind the board) | PASS | (1.39, 2.05), 1.47 m |
| CAUSAL | O5 receives BEHIND X5 (closer to the rim than X5 by >= 1.5 m) | PASS | O5 1.47 / X5 3.01 m |
| CAUSAL | finish: layup released <= 1.5 m from the hoop, right hand off the glass, no dunk | PASS | 1.03 m |
| CAUSAL | the finish beats the recovery (nearest defender >= 1.0 m at the release) | PASS | X3 1.47 m |
| CAUSAL | X2 is held by the pin while O1 attacks (<= 1.0 m from O4 and >= 1.8 m from O1 at the pickup) | PASS | X2-O4 0.78 m, X2-O1 2.32 m |
| CAUSAL | X4 is occupied by the backscreen (<= 1.0 m from O2 at X5's commitment) | PASS | 0.87 m |
| CAUSAL | defenders do NOT freeze for the score: X2, X3, X4 and X5 all move >= 0.5 m after the pass | PASS | X1 0.00, X2 1.07, X3 1.28, X4 1.34, X5 1.24 |
| DEFENSE | X1: every movement onset follows a declared basketball cause by >= 0.15 s | PASS | +0.76s <- O1 dribbles toward the top: X1 steps up to s; +3.20s <- O1 dribbles back to the right: X1 sinks towa; +5.05s <- O1 is in the gap: X1 drops to the nail to he |
| DEFENSE | X2: every movement onset follows a declared basketball cause by >= 0.15 s | PASS | +0.47s <- O1 dribbles to the top: X2 shuffles with the; +3.08s <- O1 dribbles back at him: X2 shuffles right t; +4.35s <- O1 turns the corner outside O4: X2 tries to ; +5.45s <- X5 has stepped up: X2 fights under the pin t |
| DEFENSE | X3: every movement onset follows a declared basketball cause by >= 0.15 s | PASS | +2.98s <- O2 leaves his area along the baseline: X3 si; +5.53s <- O5 dives to the rim: X3 rotates toward the r |
| DEFENSE | X4: every movement onset follows a declared basketball cause by >= 0.15 s | PASS | +5.55s <- O5 dives: X4 tries to get over O2's backscre |
| DEFENSE | X5: every movement onset follows a declared basketball cause by >= 0.15 s | PASS | +3.59s <- O2 crosses under the rim toward the ball sid; +5.05s <- O1 is in the gap, X2 is pinned, X4 is occupi; +6.01s <- bounce pass released behind him: X5 turns an |
| GRAPHICS | the SPACE behind X5 is closed while X5 is home and opens only after he commits | PASS | space windows [[5.45, 6.275]], X5 commits +5.05 |
