# Tactical validation: How to beat a 2-1-2 zone (four reads)

Verdict: **PASS** (125 pass, 5 warn, 0 fail).

| Section | Check | Status | Value |
|---|---|---|---|
| common | DUMP draws the SAME common state as SHOOT (players until 0.82 s; the wing pass leaves at 0.75 s) | PASS | max diff 0.0004 m (dump:X5@+0.82) |
| common | MIDDLE draws the SAME common state as SHOOT (players until 0.82 s; the wing pass leaves at 0.75 s) | PASS | max diff 0.0004 m (middle:X5@+0.82) |
| common | KICK draws the SAME common state as SHOOT (players until 0.82 s; the wing pass leaves at 0.75 s) | PASS | max diff 0.0004 m (kick:X5@+0.82) |
| common | KICK is nested in MIDDLE: identical (players and ball) until O4's catch (2.10 s); the branches split at 2.25 s | PASS | max diff 0.0000 m (-) |
| common | ball events identical up to the wing catch in every branch | PASS | identical |
| SHOOT | 10 players (5 O, 5 X) all tracked for the whole play | PASS | 481 frames |
| SHOOT | genuine 2-1-2 at the ball at the top: two up, X3 a separate middle layer at the free-throw line, two low | PASS | top y 7.55 / middle X3 (0.11, 5.45) / low y 2.52 |
| SHOOT | genuine 2-1-2 at the wing pass release: two up, X3 a separate middle layer at the free-throw line, two low | PASS | top y 7.60 / middle X3 (0.50, 5.30) / low y 2.54 |
| SHOOT | O2 catches in the wing gap (between the top line and the bottom line, >= 2.5 m from every defender) | PASS | nearest X5 4.47 m |
| SHOOT | O2 catches behind the three-point line | PASS | 6.96 m from the hoop |
| SHOOT | everyone in bounds (centre >= 0.2 m inside the lines) | PASS | ok |
| SHOOT | top speed <= 7.5 m/s (all ten) | PASS | max 5.90 m/s (X2 at +1.62 s) |
| SHOOT | acceleration <= 14.0 m/s^2 (all ten) | WARN | max 13.7 m/s^2 (X2 at +1.13 s) |
| SHOOT | no bodies overlap (>= 0.5 m centre to centre) | PASS | min 0.76 m (O2-X2 at +2.42 s) |
| SHOOT | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 12.8 m/s |
| SHOOT | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| SHOOT | pass O1->O2 clears every reach envelope (OPEN) | PASS | OPEN: closest X2 0.35 m at +0.78 s |
| SHOOT | pass O1->O2 never passes through a body | PASS | ok |
| SHOOT | pass O1->O2 speed 6-14 m/s | PASS | 9.1 m/s over 5.01 m |
| SHOOT | X5 STAYS INSIDE (never above y 3.3 m, >= 3 m from O2 at the release) | PASS | max y 2.87, 4.54 m from O2 |
| SHOOT | X2 is LATE: closing out, 1.6-2.8 m from O2 at the release (a late contest, not a block) | PASS | 2.74 m |
| SHOOT | X2 was occupied: guarding the ball (<= 1.5 m from O1) when the wing pass left | PASS | 1.40 m |
| SHOOT | the shot is open at the release (nearest defender >= 1.8 m) | PASS | X2 2.74 m |
| SHOOT | O2 shoots from behind the three-point line | PASS | 6.96 m |
| SHOOT | catch to release 0.3-0.6 s (catch-and-shoot) | PASS | 0.40 s |
| SHOOT | no defender is motionless after the catch (each moves >= 0.3 m) | PASS | all move |
| SHOOT | X1: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +0.05s <- pre-roll: top-left area, the ball arri; +1.06s <- wing pass in the air: X1 drops back to |
| SHOOT | X2: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +0.97s <- wing pass released: X2 closes out from |
| SHOOT | X3: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +0.99s <- wing pass: X3 shifts to the ball-side  |
| SHOOT | X4: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +0.17s <- the ball moves right: X4 sinks to the  |
| SHOOT | X5: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +0.99s <- wing pass: X5 shows a step but STAYS I |
| DUMP | 10 players (5 O, 5 X) all tracked for the whole play | PASS | 505 frames |
| DUMP | genuine 2-1-2 at the ball at the top: two up, X3 a separate middle layer at the free-throw line, two low | PASS | top y 7.55 / middle X3 (0.11, 5.45) / low y 2.52 |
| DUMP | genuine 2-1-2 at the wing pass release: two up, X3 a separate middle layer at the free-throw line, two low | PASS | top y 7.60 / middle X3 (0.50, 5.30) / low y 2.54 |
| DUMP | O2 catches in the wing gap (between the top line and the bottom line, >= 2.5 m from every defender) | PASS | nearest X5 3.79 m |
| DUMP | O2 catches behind the three-point line | PASS | 6.96 m from the hoop |
| DUMP | everyone in bounds (centre >= 0.2 m inside the lines) | PASS | ok |
| DUMP | top speed <= 7.5 m/s (all ten) | PASS | max 5.05 m/s (O5 at +2.57 s) |
| DUMP | acceleration <= 14.0 m/s^2 (all ten) | WARN | max 13.4 m/s^2 (X2 at +0.60 s) |
| DUMP | no bodies overlap (>= 0.5 m centre to centre) | PASS | min 0.55 m (O5-X4 at +3.60 s) |
| DUMP | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 12.3 m/s |
| DUMP | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| DUMP | pass O1->O2 clears every reach envelope (OPEN) | PASS | OPEN: closest X2 0.35 m at +0.78 s |
| DUMP | pass O1->O2 never passes through a body | PASS | ok |
| DUMP | pass O1->O2 speed 6-14 m/s | PASS | 9.1 m/s over 5.01 m |
| DUMP | pass O2->O5 clears every reach envelope (OPEN) | PASS | OPEN: closest X5 0.41 m at +1.73 s |
| DUMP | pass O2->O5 never passes through a body | PASS | ok |
| DUMP | pass O2->O5 speed 6-14 m/s | PASS | 9.3 m/s over 4.65 m |
| DUMP | X5 CLOSES OUT to the wing (still closing at >= 2.5 m/s, <= 3.0 m from O2 and up >= 1.4 m from the block when O2 passes) | PASS | 2.65 m from O2, y 4.15 |
| DUMP | X5 leaves only after the wing pass is released (onset >= 0.75 + 0.15 s - smoothing) | PASS | onset +0.92 s |
| DUMP | X3 STAYS with O4 at the high post (y >= 4.4 m when the dump is thrown) | PASS | X3 y 4.93 |
| DUMP | O5 receives BEHIND X5 (closer to the baseline and the rim than X5) | PASS | O5 3.77 / X5 5.93 m from the hoop |
| DUMP | O5 is open at the catch (nearest defender >= 1.4 m) | PASS | X5 3.95 m |
| DUMP | finish released within 1.5 m of the hoop | PASS | 1.43 m |
| DUMP | X4's rotation is late at the release (nearest defender >= 1.0 m) | PASS | X4 1.22 m |
| DUMP | no dunk: layup with the right hand off the glass | PASS | hand 1 |
| DUMP | no defender is motionless after the catch (each moves >= 0.3 m) | PASS | all move |
| DUMP | X1: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +0.05s <- pre-roll: top-left area, the ball arri; +1.60s <- wing pass: X1 drops toward O4 |
| DUMP | X2: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.07s <- wing pass: X5 takes the wing, X2 sinks |
| DUMP | X3: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.04s <- wing pass: X3 stays with O4 at the hig |
| DUMP | X4: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +0.17s <- the ball moves right: X4 sinks to the ; +1.47s <- X5 has left the block: X4 starts acros |
| DUMP | X5: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +0.92s <- wing pass in the air, X2 is late: X5 C |
| MIDDLE | 10 players (5 O, 5 X) all tracked for the whole play | PASS | 565 frames |
| MIDDLE | genuine 2-1-2 at the ball at the top: two up, X3 a separate middle layer at the free-throw line, two low | PASS | top y 7.55 / middle X3 (0.11, 5.45) / low y 2.52 |
| MIDDLE | genuine 2-1-2 at the wing pass release: two up, X3 a separate middle layer at the free-throw line, two low | PASS | top y 7.60 / middle X3 (0.50, 5.30) / low y 2.54 |
| MIDDLE | O2 catches in the wing gap (between the top line and the bottom line, >= 2.5 m from every defender) | PASS | nearest X5 3.79 m |
| MIDDLE | O2 catches behind the three-point line | PASS | 6.96 m from the hoop |
| MIDDLE | everyone in bounds (centre >= 0.2 m inside the lines) | PASS | ok |
| MIDDLE | top speed <= 7.5 m/s (all ten) | PASS | max 5.31 m/s (X3 at +1.53 s) |
| MIDDLE | acceleration <= 14.0 m/s^2 (all ten) | WARN | max 13.7 m/s^2 (X3 at +1.85 s) |
| MIDDLE | no bodies overlap (>= 0.5 m centre to centre) | PASS | min 0.81 m (O4-X1 at -0.07 s) |
| MIDDLE | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 12.4 m/s |
| MIDDLE | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| MIDDLE | pass O1->O2 clears every reach envelope (OPEN) | PASS | OPEN: closest X2 0.35 m at +0.78 s |
| MIDDLE | pass O1->O2 never passes through a body | PASS | ok |
| MIDDLE | pass O1->O2 speed 6-14 m/s | PASS | 9.1 m/s over 5.01 m |
| MIDDLE | pass O2->O4 clears every reach envelope (OPEN) | PASS | OPEN: closest X5 0.72 m at +1.70 s |
| MIDDLE | pass O2->O4 never passes through a body | PASS | ok |
| MIDDLE | pass O2->O4 speed 6-14 m/s | PASS | 9.5 m/s over 5.72 m |
| MIDDLE | X5 CLOSES OUT to the wing (still closing at >= 2.5 m/s, <= 3.0 m from O2 and up >= 1.4 m from the block when O2 passes) | PASS | 2.88 m from O2, y 3.99 |
| MIDDLE | X5 leaves only after the wing pass is released (onset >= 0.75 + 0.15 s - smoothing) | PASS | onset +0.92 s |
| MIDDLE | X3 DROPS (>= 1.3 m below his spot when O2 passes) and takes O5 away (<= 1.6 m from O5 at O4's catch) | PASS | y 3.87 at the pass, 1.22 m from O5 at the catch |
| MIDDLE | order: X3 DROPS -> O4 flashes -> pass (onsets in that order) | PASS | X3 +1.03, O4 +1.12, pass +1.50 s |
| MIDDLE | O4 catches at the free-throw line (<= 0.6 m from the nail) | PASS | 0.23 m |
| MIDDLE | O4 is open at the catch (nearest defender >= 2.0 m) | PASS | X1 2.18 m |
| MIDDLE | nobody collapses: the jumper is open at the release (nearest >= 1.8 m) | PASS | X2 1.88 m |
| MIDDLE | short jumper from the free-throw line (3.8-5.0 m) | PASS | 4.40 m |
| MIDDLE | no defender is motionless after the catch (each moves >= 0.3 m) | PASS | all move |
| MIDDLE | X1: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +0.05s <- pre-roll: top-left area, the ball arri; +1.18s <- wing pass: X1 holds the top-left (O3, ; +2.42s <- O4 catches in the middle: X1 steps up, |
| MIDDLE | X2: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +0.98s <- wing pass: X5 takes the wing, X2 holds; +2.37s <- O4 catches: X2 sinks, late |
| MIDDLE | X3: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.03s <- X5 closes out: X3 DROPS to the ball-si; +2.68s <- O4 catches the jumper: X3 recovers up, |
| MIDDLE | X4: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +0.17s <- the ball moves right: X4 sinks to the ; +1.28s <- the ball moves right: X4 sinks to the  |
| MIDDLE | X5: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +0.92s <- wing pass in the air, X2 is late: X5 C |
| KICK | 10 players (5 O, 5 X) all tracked for the whole play | PASS | 733 frames |
| KICK | genuine 2-1-2 at the ball at the top: two up, X3 a separate middle layer at the free-throw line, two low | PASS | top y 7.55 / middle X3 (0.11, 5.45) / low y 2.52 |
| KICK | genuine 2-1-2 at the wing pass release: two up, X3 a separate middle layer at the free-throw line, two low | PASS | top y 7.60 / middle X3 (0.50, 5.30) / low y 2.54 |
| KICK | O2 catches in the wing gap (between the top line and the bottom line, >= 2.5 m from every defender) | PASS | nearest X5 3.79 m |
| KICK | O2 catches behind the three-point line | PASS | 6.96 m from the hoop |
| KICK | everyone in bounds (centre >= 0.2 m inside the lines) | PASS | ok |
| KICK | top speed <= 7.5 m/s (all ten) | WARN | max 6.90 m/s (X1 at +3.77 s) |
| KICK | acceleration <= 14.0 m/s^2 (all ten) | WARN | max 13.7 m/s^2 (X3 at +1.85 s) |
| KICK | no bodies overlap (>= 0.5 m centre to centre) | PASS | min 0.81 m (O4-X1 at -0.07 s) |
| KICK | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 12.4 m/s |
| KICK | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| KICK | pass O1->O2 clears every reach envelope (OPEN) | PASS | OPEN: closest X2 0.35 m at +0.78 s |
| KICK | pass O1->O2 never passes through a body | PASS | ok |
| KICK | pass O1->O2 speed 6-14 m/s | PASS | 9.1 m/s over 5.01 m |
| KICK | pass O2->O4 clears every reach envelope (OPEN) | PASS | OPEN: closest X5 0.72 m at +1.70 s |
| KICK | pass O2->O4 never passes through a body | PASS | ok |
| KICK | pass O2->O4 speed 6-14 m/s | PASS | 9.5 m/s over 5.72 m |
| KICK | pass O4->O3 clears every reach envelope (OPEN) | PASS | OPEN: closest X1 0.37 m at +2.92 s |
| KICK | pass O4->O3 never passes through a body | PASS | ok |
| KICK | pass O4->O3 speed 6-14 m/s | PASS | 10.0 m/s over 6.52 m |
| KICK | X5 CLOSES OUT to the wing (still closing at >= 2.5 m/s, <= 3.0 m from O2 and up >= 1.4 m from the block when O2 passes) | PASS | 2.88 m from O2, y 3.99 |
| KICK | X5 leaves only after the wing pass is released (onset >= 0.75 + 0.15 s - smoothing) | PASS | onset +0.92 s |
| KICK | X3 DROPS (>= 1.3 m below his spot when O2 passes) and takes O5 away (<= 1.6 m from O5 at O4's catch) | PASS | y 3.87 at the pass, 1.22 m from O5 at the catch |
| KICK | order: X3 DROPS -> O4 flashes -> pass (onsets in that order) | PASS | X3 +1.03, O4 +1.12, pass +1.50 s |
| KICK | O4 catches at the free-throw line (<= 0.6 m from the nail) | PASS | 0.23 m |
| KICK | O4 is open at the catch (nearest defender >= 2.0 m) | PASS | X1 2.18 m |
| KICK | X1 AND X2 COLLAPSE onto O4 (both <= 1.4 m from him at the kick) | PASS | X1 1.17 m, X2 1.16 m |
| KICK | O3 is open at the catch (nearest defender >= 3.0 m) | PASS | X4 5.36 m |
| KICK | X1's closeout is late at the release (1.2-3.0 m: a contest, no block) | PASS | 2.86 m |
| KICK | O3 shoots from behind the three-point line | PASS | 7.04 m |
| KICK | catch to release 0.25-0.6 s (catch-and-shoot) | PASS | 0.40 s |
| KICK | no defender is motionless after the catch (each moves >= 0.3 m) | PASS | all move |
| KICK | X1: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +0.05s <- pre-roll: top-left area, the ball arri; +1.18s <- wing pass: X1 holds the top-left (O3, ; +2.27s <- O4 catches in the middle: X1 COLLAPSES |
| KICK | X2: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +0.98s <- wing pass: X5 takes the wing, X2 holds; +2.23s <- O4 catches: X2 COLLAPSES onto him (ove; +3.05s <- skip pass released: X2 recovers to O1 |
| KICK | X3: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +1.03s <- X5 closes out: X3 DROPS to the ball-si |
| KICK | X4: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +0.17s <- the ball moves right: X4 sinks to the ; +1.28s <- the ball moves right: X4 sinks to the ; +3.01s <- skip pass released: X4 slides toward t |
| KICK | X5: every movement onset follows a declared cause (>= 0.15 s, minus the 0.08 s smoothing lead) | PASS | +0.92s <- wing pass in the air, X2 is late: X5 C |
