# Tactical validation: How to beat a 2-1-2 zone V2 (four reads, opening gate, state audit)

Verdict: **PASS** (167 pass, 5 warn, 0 fail).

| Section | Check | Status | Value |
|---|---|---|---|
| common | DUMP draws the SAME common state as SHOOT (players until 0.97 s; the wing pass leaves at 0.90 s) | PASS | max diff 0.0015 m (dump:X2@+0.86) |
| common | MIDDLE draws the SAME common state as SHOOT (players until 0.97 s; the wing pass leaves at 0.90 s) | PASS | max diff 0.0015 m (middle:X2@+0.86) |
| common | KICK draws the SAME common state as SHOOT (players until 0.97 s; the wing pass leaves at 0.90 s) | PASS | max diff 0.0015 m (kick:X2@+0.86) |
| common | KICK is nested in MIDDLE: identical (players and ball) until O4's catch (2.45 s); the branches split at 2.60 s | PASS | max diff 0.0000 m (-) |
| common | ball events identical up to the wing catch in every branch | PASS | identical |
| SHOOT | 10 players (5 O, 5 X) all tracked for the whole play | PASS | 1117 frames |
| SHOOT | genuine 2-1-2 at the ball at the top: two up, X3 a separate middle layer at the free-throw line, two low | PASS | top y 7.68 / middle X3 (0.35, 5.35) / low y 2.55 |
| SHOOT | genuine 2-1-2 at the wing pass release: two up, X3 a separate middle layer at the free-throw line, two low | PASS | top y 7.60 / middle X3 (0.52, 5.27) / low y 2.55 |
| SHOOT | O2 catches in the wing gap (between the top line and the bottom line, >= 2.5 m from every defender) | PASS | nearest X2 4.40 m |
| SHOOT | O2 catches behind the three-point line | PASS | 6.96 m from the hoop |
| SHOOT | everyone in bounds (centre >= 0.2 m inside the lines) | PASS | ok |
| SHOOT | top speed <= 7.5 m/s (all ten) | PASS | max 5.07 m/s (X2 at +1.57 s) |
| SHOOT | acceleration <= 14.0 m/s^2 (all ten) | WARN | max 12.3 m/s^2 (X2 at +1.43 s) |
| SHOOT | no bodies overlap (>= 0.5 m centre to centre) | PASS | min 0.77 m (O4-X1 at +1.75 s) |
| SHOOT | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 11.8 m/s |
| SHOOT | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| SHOOT | pass O1->O2 clears every reach envelope (OPEN) | PASS | OPEN: closest X2 0.36 m at +0.98 s |
| SHOOT | pass O1->O2 never passes through a body | PASS | ok |
| SHOOT | pass O1->O2 speed 6-14 m/s | PASS | 9.8 m/s over 5.38 m |
| SHOOT | X5 STAYS INSIDE (never above y 3.3 m, >= 3 m from O2 at the release) | PASS | max y 2.87, 4.55 m from O2 |
| SHOOT | X2 is LATE: closing out, 1.6-2.8 m from O2 at the release (a late contest, not a block) | PASS | 2.32 m |
| SHOOT | X2 is far from the wing when the pass leaves (>= 4.0 m from O2's catch spot): the closeout is long | PASS | 5.21 m |
| SHOOT | the shot is open at the release (nearest defender >= 1.8 m) | PASS | X2 2.32 m |
| SHOOT | O2 shoots from behind the three-point line | PASS | 6.96 m |
| SHOOT | catch to release 0.3-0.6 s (catch-and-shoot) | PASS | 0.45 s |
| OPENING:SHOOT | X2 HOLDS his starting spot until O1_PASS_RELEASE + 0.10 s (<= 0.25 m from it, speed <= 0.5 m/s) | PASS | max 0.036 m from the spot, max speed 0.12 m/s |
| OPENING:SHOOT | O1_PASS_RELEASE is the frame the ball leaves O1's hands (holder O1 until then) | PASS | ball leaves O1 at +0.908 s (event +0.900 s) |
| OPENING:SHOOT | X2's first step comes after the pass (onset >= O1_PASS_RELEASE + 0.10 s) | PASS | onset +1.12 s |
| OPENING:SHOOT | no defender travels before the pass (each <= 0.35 m from his set spot until O1_PASS_RELEASE + 0.10 s) | PASS | max 0.21 m (X3) |
| FORMATION:SHOOT | the five defenders stand in their 2-1-2 spots for the whole set pre-roll (-5.6 to -0.6 s: <= 0.05 m, <= 0.1 m/s) | PASS | max 0.000 m (X5), max speed 0.00 m/s (X5) |
| FORMATION:SHOOT | first frame reads 2-1-2: X1/X2 highest, X3 in the middle, X4/X5 lowest | PASS | X2 8.07 > X1 7.68 > X3 5.35 > X5 2.55 > X4 2.35 |
| FORMATION:SHOOT | O1 has the ball at the top for the whole set (holder O1, dribbling in place) | PASS | O1 moves 0.013 m |
| OPENING:SHOOT | O1 never attacks X2 before the pass (O1 stays outside the arc, >= 1.3 m from X2) | PASS | O1 closest to the hoop 7.89 m, O1-X2 min 1.40 m |
| STATES:SHOOT | every hold state keeps its spot (<= 0.3 m): 37 states | PASS | ok |
| STATES:SHOOT | every defender movement onset happens in a moving state (not in ZONE_HOLD / BALL_TRACK) | PASS | ok |
| SHOOT | no defender is motionless after the catch (each moves >= 0.3 m) | PASS | all move |
| SHOOT | X1: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.22s <- O1_PASS_RELEASE: wing pass: drops back |
| SHOOT | X2: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.12s <- O1_PASS_RELEASE: the ball leaves O1's  |
| SHOOT | X3: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.15s <- O1_PASS_RELEASE: wing pass: slides to  |
| SHOOT | X4: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.18s <- O1_PASS_RELEASE: wing pass: sinks ball |
| SHOOT | X5: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.14s <- O1_PASS_RELEASE: shows one step to the |
| DUMP | 10 players (5 O, 5 X) all tracked for the whole play | PASS | 1153 frames |
| DUMP | genuine 2-1-2 at the ball at the top: two up, X3 a separate middle layer at the free-throw line, two low | PASS | top y 7.68 / middle X3 (0.35, 5.35) / low y 2.55 |
| DUMP | genuine 2-1-2 at the wing pass release: two up, X3 a separate middle layer at the free-throw line, two low | PASS | top y 7.60 / middle X3 (0.52, 5.27) / low y 2.55 |
| DUMP | O2 catches in the wing gap (between the top line and the bottom line, >= 2.5 m from every defender) | PASS | nearest X5 4.24 m |
| DUMP | O2 catches behind the three-point line | PASS | 6.96 m from the hoop |
| DUMP | everyone in bounds (centre >= 0.2 m inside the lines) | PASS | ok |
| DUMP | top speed <= 7.5 m/s (all ten) | PASS | max 5.05 m/s (O5 at +2.81 s) |
| DUMP | acceleration <= 14.0 m/s^2 (all ten) | WARN | max 11.5 m/s^2 (X5 at +2.18 s) |
| DUMP | no bodies overlap (>= 0.5 m centre to centre) | PASS | min 0.55 m (O5-X4 at +4.00 s) |
| DUMP | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 11.8 m/s |
| DUMP | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| DUMP | pass O1->O2 clears every reach envelope (OPEN) | PASS | OPEN: closest X2 0.36 m at +0.98 s |
| DUMP | pass O1->O2 never passes through a body | PASS | ok |
| DUMP | pass O1->O2 speed 6-14 m/s | PASS | 9.8 m/s over 5.38 m |
| DUMP | pass O2->O5 clears every reach envelope (OPEN) | PASS | OPEN: closest X5 0.48 m at +1.98 s |
| DUMP | pass O2->O5 never passes through a body | PASS | ok |
| DUMP | pass O2->O5 speed 6-14 m/s | PASS | 9.3 m/s over 4.63 m |
| DUMP | X5 CLOSES OUT to the wing (still closing at >= 2.5 m/s, <= 3.0 m from O2 and up >= 1.4 m from the block when O2 passes) | PASS | 2.83 m from O2, y 4.02 |
| DUMP | X5 leaves only after O1_PASS_RELEASE (onset >= 0.90 + 0.15 s - smoothing) | PASS | onset +1.13 s |
| DUMP | X3 STAYS with O4 at the high post (y >= 4.4 m when the dump is thrown) | PASS | X3 y 4.92 |
| DUMP | O5 receives BEHIND X5 (closer to the baseline and the rim than X5) | PASS | O5 3.77 / X5 5.31 m from the hoop |
| DUMP | O5 is open at the catch (nearest defender >= 1.4 m) | PASS | X5 3.40 m |
| DUMP | finish released within 1.5 m of the hoop | PASS | 1.43 m |
| DUMP | X4's rotation is late at the release (nearest defender >= 1.0 m) | PASS | X4 1.22 m |
| DUMP | no dunk: layup with the right hand off the glass | PASS | hand 1 |
| OPENING:DUMP | X2 HOLDS his starting spot until O1_PASS_RELEASE + 0.10 s (<= 0.25 m from it, speed <= 0.5 m/s) | PASS | max 0.036 m from the spot, max speed 0.12 m/s |
| OPENING:DUMP | O1_PASS_RELEASE is the frame the ball leaves O1's hands (holder O1 until then) | PASS | ball leaves O1 at +0.908 s (event +0.900 s) |
| OPENING:DUMP | X2's first step comes after the pass (onset >= O1_PASS_RELEASE + 0.10 s) | PASS | onset +1.16 s |
| OPENING:DUMP | no defender travels before the pass (each <= 0.35 m from his set spot until O1_PASS_RELEASE + 0.10 s) | PASS | max 0.21 m (X3) |
| FORMATION:DUMP | the five defenders stand in their 2-1-2 spots for the whole set pre-roll (-5.6 to -0.6 s: <= 0.05 m, <= 0.1 m/s) | PASS | max 0.000 m (X5), max speed 0.00 m/s (X5) |
| FORMATION:DUMP | first frame reads 2-1-2: X1/X2 highest, X3 in the middle, X4/X5 lowest | PASS | X2 8.07 > X1 7.68 > X3 5.35 > X5 2.55 > X4 2.35 |
| FORMATION:DUMP | O1 has the ball at the top for the whole set (holder O1, dribbling in place) | PASS | O1 moves 0.013 m |
| OPENING:DUMP | O1 never attacks X2 before the pass (O1 stays outside the arc, >= 1.3 m from X2) | PASS | O1 closest to the hoop 7.89 m, O1-X2 min 1.40 m |
| STATES:DUMP | every hold state keeps its spot (<= 0.3 m): 40 states | PASS | ok |
| STATES:DUMP | every defender movement onset happens in a moving state (not in ZONE_HOLD / BALL_TRACK) | PASS | ok |
| DUMP | no defender is motionless after the catch (each moves >= 0.3 m) | PASS | all move |
| DUMP | X1: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.89s <- O1_PASS_RELEASE: wing pass: drops towa |
| DUMP | X2: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.16s <- O1_PASS_RELEASE: the ball leaves O1's  |
| DUMP | X3: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.22s <- O1_PASS_RELEASE: wing pass: stays with |
| DUMP | X4: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.73s <- X5_LEAVES_BLOCK: X5 has left the block |
| DUMP | X5: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.13s <- O1_PASS_RELEASE: reads the pass: X2 is |
| MIDDLE | 10 players (5 O, 5 X) all tracked for the whole play | PASS | 1375 frames |
| MIDDLE | genuine 2-1-2 at the ball at the top: two up, X3 a separate middle layer at the free-throw line, two low | PASS | top y 7.68 / middle X3 (0.35, 5.35) / low y 2.55 |
| MIDDLE | genuine 2-1-2 at the wing pass release: two up, X3 a separate middle layer at the free-throw line, two low | PASS | top y 7.60 / middle X3 (0.52, 5.27) / low y 2.55 |
| MIDDLE | O2 catches in the wing gap (between the top line and the bottom line, >= 2.5 m from every defender) | PASS | nearest X5 4.24 m |
| MIDDLE | O2 catches behind the three-point line | PASS | 6.96 m from the hoop |
| MIDDLE | everyone in bounds (centre >= 0.2 m inside the lines) | PASS | ok |
| MIDDLE | top speed <= 7.5 m/s (all ten) | PASS | max 5.22 m/s (X3 at +2.03 s) |
| MIDDLE | acceleration <= 14.0 m/s^2 (all ten) | WARN | max 13.9 m/s^2 (X3 at +2.20 s) |
| MIDDLE | no bodies overlap (>= 0.5 m centre to centre) | PASS | min 0.89 m (O4-X1 at +1.25 s) |
| MIDDLE | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 12.3 m/s |
| MIDDLE | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| MIDDLE | pass O1->O2 clears every reach envelope (OPEN) | PASS | OPEN: closest X2 0.36 m at +0.98 s |
| MIDDLE | pass O1->O2 never passes through a body | PASS | ok |
| MIDDLE | pass O1->O2 speed 6-14 m/s | PASS | 9.8 m/s over 5.38 m |
| MIDDLE | pass O2->O4 clears every reach envelope (OPEN) | PASS | OPEN: closest X5 0.56 m at +2.02 s |
| MIDDLE | pass O2->O4 never passes through a body | PASS | ok |
| MIDDLE | pass O2->O4 speed 6-14 m/s | PASS | 9.6 m/s over 5.74 m |
| MIDDLE | X5 CLOSES OUT to the wing (still closing at >= 2.5 m/s, <= 3.0 m from O2 and up >= 1.4 m from the block when O2 passes) | PASS | 2.63 m from O2, y 4.17 |
| MIDDLE | X5 leaves only after O1_PASS_RELEASE (onset >= 0.90 + 0.15 s - smoothing) | PASS | onset +1.13 s |
| MIDDLE | X3 DROPS (>= 1.3 m below his spot when O2 passes) and takes O5 away (<= 1.6 m from O5 at O4's catch) | PASS | y 3.78 at the pass, 1.22 m from O5 at the catch |
| MIDDLE | order: X3 DROPS -> O4 flashes -> pass (onsets in that order) | PASS | X3 +1.18, O4 +1.29, pass +1.85 s |
| MIDDLE | O4 catches at the free-throw line (<= 0.6 m from the nail) | PASS | 0.23 m |
| MIDDLE | O4 is open at the catch (nearest defender >= 2.0 m) | PASS | X1 2.18 m |
| MIDDLE | nobody steps up: the jumper is open at the release (nearest >= 1.8 m) | PASS | X1 2.25 m |
| MIDDLE | X1 STAYS HOME (>= 2.0 m from O4 and closer to O3 than at O4's catch) | PASS | X1-O4 2.25 m, X1-O3 5.81 -> 5.61 m |
| MIDDLE | short jumper from the free-throw line (3.8-5.0 m) | PASS | 4.40 m |
| OPENING:MIDDLE | X2 HOLDS his starting spot until O1_PASS_RELEASE + 0.10 s (<= 0.25 m from it, speed <= 0.5 m/s) | PASS | max 0.036 m from the spot, max speed 0.12 m/s |
| OPENING:MIDDLE | O1_PASS_RELEASE is the frame the ball leaves O1's hands (holder O1 until then) | PASS | ball leaves O1 at +0.908 s (event +0.900 s) |
| OPENING:MIDDLE | X2's first step comes after the pass (onset >= O1_PASS_RELEASE + 0.10 s) | PASS | onset +1.16 s |
| OPENING:MIDDLE | no defender travels before the pass (each <= 0.35 m from his set spot until O1_PASS_RELEASE + 0.10 s) | PASS | max 0.21 m (X3) |
| FORMATION:MIDDLE | the five defenders stand in their 2-1-2 spots for the whole set pre-roll (-5.6 to -0.6 s: <= 0.05 m, <= 0.1 m/s) | PASS | max 0.000 m (X5), max speed 0.00 m/s (X5) |
| FORMATION:MIDDLE | first frame reads 2-1-2: X1/X2 highest, X3 in the middle, X4/X5 lowest | PASS | X2 8.07 > X1 7.68 > X3 5.35 > X5 2.55 > X4 2.35 |
| FORMATION:MIDDLE | O1 has the ball at the top for the whole set (holder O1, dribbling in place) | PASS | O1 moves 0.013 m |
| OPENING:MIDDLE | O1 never attacks X2 before the pass (O1 stays outside the arc, >= 1.3 m from X2) | PASS | O1 closest to the hoop 7.89 m, O1-X2 min 1.40 m |
| STATES:MIDDLE | every hold state keeps its spot (<= 0.3 m): 48 states | PASS | ok |
| STATES:MIDDLE | every defender movement onset happens in a moving state (not in ZONE_HOLD / BALL_TRACK) | PASS | ok |
| MIDDLE | no defender is motionless after the catch (each moves >= 0.3 m) | PASS | all move |
| MIDDLE | X1: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +2.80s <- O4_CATCH: O4 catches: X1 STAYS HOME, s |
| MIDDLE | X2: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.16s <- O1_PASS_RELEASE: the ball leaves O1's ; +2.72s <- O4_CATCH: O4 catches: shades toward O1 |
| MIDDLE | X3: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.18s <- X5_LEAVES_BLOCK: X5 has left the block; +3.03s <- time: on the block with O5 |
| MIDDLE | X4: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.45s <- X5_LEAVES_BLOCK: X3 has dropped: X4 pr |
| MIDDLE | X5: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.13s <- O1_PASS_RELEASE: reads the pass: X2 is |
| KICK | 10 players (5 O, 5 X) all tracked for the whole play | PASS | 1375 frames |
| KICK | genuine 2-1-2 at the ball at the top: two up, X3 a separate middle layer at the free-throw line, two low | PASS | top y 7.68 / middle X3 (0.35, 5.35) / low y 2.55 |
| KICK | genuine 2-1-2 at the wing pass release: two up, X3 a separate middle layer at the free-throw line, two low | PASS | top y 7.60 / middle X3 (0.52, 5.27) / low y 2.55 |
| KICK | O2 catches in the wing gap (between the top line and the bottom line, >= 2.5 m from every defender) | PASS | nearest X5 4.24 m |
| KICK | O2 catches behind the three-point line | PASS | 6.96 m from the hoop |
| KICK | everyone in bounds (centre >= 0.2 m inside the lines) | PASS | ok |
| KICK | top speed <= 7.5 m/s (all ten) | WARN | max 6.90 m/s (X1 at +4.12 s) |
| KICK | acceleration <= 14.0 m/s^2 (all ten) | WARN | max 13.9 m/s^2 (X3 at +2.20 s) |
| KICK | no bodies overlap (>= 0.5 m centre to centre) | PASS | min 0.89 m (O4-X1 at +1.25 s) |
| KICK | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 12.3 m/s |
| KICK | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| KICK | pass O1->O2 clears every reach envelope (OPEN) | PASS | OPEN: closest X2 0.36 m at +0.98 s |
| KICK | pass O1->O2 never passes through a body | PASS | ok |
| KICK | pass O1->O2 speed 6-14 m/s | PASS | 9.8 m/s over 5.38 m |
| KICK | pass O2->O4 clears every reach envelope (OPEN) | PASS | OPEN: closest X5 0.56 m at +2.02 s |
| KICK | pass O2->O4 never passes through a body | PASS | ok |
| KICK | pass O2->O4 speed 6-14 m/s | PASS | 9.6 m/s over 5.74 m |
| KICK | pass O4->O3 clears every reach envelope (OPEN) | PASS | OPEN: closest X1 0.37 m at +3.28 s |
| KICK | pass O4->O3 never passes through a body | PASS | ok |
| KICK | pass O4->O3 speed 6-14 m/s | PASS | 10.0 m/s over 6.53 m |
| KICK | X5 CLOSES OUT to the wing (still closing at >= 2.5 m/s, <= 3.0 m from O2 and up >= 1.4 m from the block when O2 passes) | PASS | 2.63 m from O2, y 4.17 |
| KICK | X5 leaves only after O1_PASS_RELEASE (onset >= 0.90 + 0.15 s - smoothing) | PASS | onset +1.13 s |
| KICK | X3 DROPS (>= 1.3 m below his spot when O2 passes) and takes O5 away (<= 1.6 m from O5 at O4's catch) | PASS | y 3.78 at the pass, 1.22 m from O5 at the catch |
| KICK | order: X3 DROPS -> O4 flashes -> pass (onsets in that order) | PASS | X3 +1.18, O4 +1.29, pass +1.85 s |
| KICK | O4 catches at the free-throw line (<= 0.6 m from the nail) | PASS | 0.23 m |
| KICK | O4 is open at the catch (nearest defender >= 2.0 m) | PASS | X1 2.18 m |
| KICK | ONLY X1 helps on O4 (X1 <= 1.4 m from O4 at the kick; X2 >= 2.4 m from O4 and <= 2.6 m from O1: stays home) | PASS | X1-O4 1.17 m, X2-O4 2.64 m, X2-O1 2.15 m |
| KICK | X1 left O3 to help (X1 was O3's nearest defender at O4's catch and is >= 0.8 m farther from him at the kick) | PASS | 5.81 -> 6.82 m |
| KICK | O3 is open at the catch (nearest defender >= 3.0 m) | PASS | X4 5.37 m |
| KICK | X1's closeout is late at the release (1.2-3.0 m: a contest, no block) | PASS | 2.87 m |
| KICK | O3 shoots from behind the three-point line | PASS | 7.04 m |
| KICK | catch to release 0.25-0.6 s (catch-and-shoot) | PASS | 0.40 s |
| OPENING:KICK | X2 HOLDS his starting spot until O1_PASS_RELEASE + 0.10 s (<= 0.25 m from it, speed <= 0.5 m/s) | PASS | max 0.036 m from the spot, max speed 0.12 m/s |
| OPENING:KICK | O1_PASS_RELEASE is the frame the ball leaves O1's hands (holder O1 until then) | PASS | ball leaves O1 at +0.908 s (event +0.900 s) |
| OPENING:KICK | X2's first step comes after the pass (onset >= O1_PASS_RELEASE + 0.10 s) | PASS | onset +1.16 s |
| OPENING:KICK | no defender travels before the pass (each <= 0.35 m from his set spot until O1_PASS_RELEASE + 0.10 s) | PASS | max 0.21 m (X3) |
| FORMATION:KICK | the five defenders stand in their 2-1-2 spots for the whole set pre-roll (-5.6 to -0.6 s: <= 0.05 m, <= 0.1 m/s) | PASS | max 0.000 m (X5), max speed 0.00 m/s (X5) |
| FORMATION:KICK | first frame reads 2-1-2: X1/X2 highest, X3 in the middle, X4/X5 lowest | PASS | X2 8.07 > X1 7.68 > X3 5.35 > X5 2.55 > X4 2.35 |
| FORMATION:KICK | O1 has the ball at the top for the whole set (holder O1, dribbling in place) | PASS | O1 moves 0.013 m |
| OPENING:KICK | O1 never attacks X2 before the pass (O1 stays outside the arc, >= 1.3 m from X2) | PASS | O1 closest to the hoop 7.89 m, O1-X2 min 1.40 m |
| STATES:KICK | every hold state keeps its spot (<= 0.3 m): 52 states | PASS | ok |
| STATES:KICK | every defender movement onset happens in a moving state (not in ZONE_HOLD / BALL_TRACK) | PASS | ok |
| KICK | no defender is motionless after the catch (each moves >= 0.3 m) | PASS | all move |
| KICK | X1: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +2.62s <- O4_CATCH: O4 catches at the nail: X1 s |
| KICK | X2: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.16s <- O1_PASS_RELEASE: the ball leaves O1's ; +2.72s <- O4_CATCH: O4 catches: shades toward O1 |
| KICK | X3: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.18s <- X5_LEAVES_BLOCK: X5 has left the block |
| KICK | X4: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.45s <- X5_LEAVES_BLOCK: X3 has dropped: X4 pr; +3.36s <- O4_PASS_RELEASE: skip pass: slides to  |
| KICK | X5: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.13s <- O1_PASS_RELEASE: reads the pass: X2 is |
