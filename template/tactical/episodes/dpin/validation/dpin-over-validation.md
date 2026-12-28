# Tactical validation: Double Pin, read over

Verdict: **PASS** (46 pass, 1 warn, 0 fail).

| Event | owner t (s) |
|---|---|
| T0 first pass | +0.00 |
| boomerang return | +0.95 |
| second swing | +2.05 |
| exchange starts | +1.95 |
| pins set | +4.00 |
| skip release | +4.10 |
| catch | +4.95 |
| X2 goes over | +2.37 |
| drive | +5.15 |
| X5 helps | +5.34 |
| O4 dives | +5.72 |
| pass | +6.15 |
| catch O4 | +6.75 |
| layup | +7.15 |

| Section | Check | Status | Value |
|---|---|---|---|
| PHYSICS | 10 players tracked for the whole play | PASS | 1585 frames |
| PHYSICS | everyone in bounds | PASS | ok |
| PHYSICS | top speed <= 7.5 m/s | PASS | max 6.05 m/s (O4 at +3.21 s) |
| PHYSICS | acceleration <= 20.0 m/s^2 | WARN | max 19.6 m/s^2 (O1 at +5.78 s) |
| PHYSICS | no bodies overlap (>= 0.5 m) | PASS | min 0.63 m (O3-X4 at +4.88 s) |
| PHYSICS | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 15.7 m/s |
| PHYSICS | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| PHYSICS | no travelling: a player without a dribble moves <= 1.3 m (gather / two steps) | PASS | ok |
| PASS | pass O1->O2@0.00 (chest) clears every reach envelope | PASS | OPEN: closest X1 0.93 m at +0.16 s |
| PASS | pass O1->O2@0.00 never passes through a body | PASS | ok |
| PASS | pass O1->O2@0.00 speed 6-14 m/s | PASS | 10.0 m/s over 5.51 m |
| PASS | pass O2->O1@0.95 (chest) clears every reach envelope | PASS | OPEN: closest X1 1.00 m at +1.15 s |
| PASS | pass O2->O1@0.95 never passes through a body | PASS | ok |
| PASS | pass O2->O1@0.95 speed 6-14 m/s | PASS | 11.0 m/s over 5.51 m |
| PASS | pass O1->O2@2.05 (chest) clears every reach envelope | PASS | OPEN: closest X1 0.87 m at +2.22 s |
| PASS | pass O1->O2@2.05 never passes through a body | PASS | ok |
| PASS | pass O1->O2@2.05 speed 6-14 m/s | PASS | 10.0 m/s over 5.51 m |
| PASS | pass O2->O1@4.10 (overhead) clears every reach envelope | PASS | OPEN: closest X2 0.69 m at +4.77 s |
| PASS | pass O2->O1@4.10 never passes through a body | PASS | ok |
| PASS | pass O2->O1@4.10 speed 6-14 m/s | PASS | 12.8 m/s over 10.92 m |
| PASS | pass O1->O4@6.15 (overhead) clears every reach envelope | PASS | OPEN: closest X5 0.33 m at +6.22 s |
| PASS | pass O1->O4@6.15 never passes through a body | PASS | ok |
| PASS | pass O1->O4@6.15 speed 6-14 m/s | PASS | 7.3 m/s over 4.40 m |
| FORMATION | first frame reads 2-3 (X1 / X2 up, X3 / X5 / X4 back, >= 3 m apart in depth) | PASS | X2 6.60 > X1 6.30 > X3 2.60 > X4 2.60 > X5 2.50 |
| FORMATION | nobody moves during the set | PASS | max 0.000 m (X5) |
| STRUCTURE | BOOMERANG: O1 -> O2 -> back to O1, then O1 -> O2 again | PASS | [('O1', 'O2', 'chest'), ('O2', 'O1', 'chest'), ('O1', 'O2', 'chest')] |
| STRUCTURE | SKIP: O2 throws an overhead pass over the zone to O1 | PASS | ('O2', 'O1', 'overhead') |
| STRUCTURE | the boomerang moves the zone: X1 jumps out to the wing ball and is back toward the top before the second swing | PASS | X1 out (-3.15), back (-1.66) |
| STRUCTURE | after the second swing the right side is thin: X4 sinks to the middle (x <= 2.0) and X2 to the nail (x <= 1.0) | PASS | X4 x 1.71, X2 x 0.55 |
| STRUCTURE | EXCHANGE: O3 runs DOWN and O4 runs UP, their paths cross | PASS | O3 y 7.0->3.0, O4 y 2.9->5.6 |
| SCREENS | O3 pin on X4 is stationary (legal) 3.60-6.80 s | PASS | max 0.000 m/s |
| SCREENS | O3 keeps X4 pinned until the catch (<= 1.15 m) | PASS | max 1.08 m |
| SCREENS | DOUBLE PIN geometry: O4 on X2's outside (wing side), O3 on X4's outside, both before the skip | PASS | O4 (1.2486721999049262, 5.603057573721707) X2 (0.5940000000000661, 5.6930000000002705) / O3 (2.55, 2.95) X4 (1.5833935136085269, 2.4927309702086213) |
| STRUCTURE | O1 relocates into the wing O3 vacated (O3 >= 3 m away) and catches outside the arc | PASS | O1 (5.20, 6.50), 7.16 m from the hoop |
| STRUCTURE | O1 does not start relocating before his pass is caught (no early reveal) | PASS | +2.40 s |
| READ | OVER: X2 leaves BEFORE the pin is planted (anticipation) and goes over the top (y > 6.3 on his way) | PASS | X2 leaves +2.37, pins +4.00 |
| READ | OVER: X2 flies at the catch: <= 1.8 m from O1 before O1 picks up the dribble | PASS | min 1.65 m |
| READ | HELP: X5 steps up only after O1 starts the drive (>= 0.15 s) | PASS | drive +5.15, X5 +5.34 |
| READ | SCREENER: O4 dives only after X5 commits (>= 0.15 s) | PASS | X5 +5.34, O4 +5.72 |
| READ | the drive is a real threat: O1 dribbles to <= 5.5 m from the hoop and X5 is in front of him at the pass | PASS | O1 4.98 m, X5-O1 1.50 m |
| READ | O4 catches open (nearest defender >= 1.0 m) and moving to the rim | PASS | X3 2.04 m, 2.32 m/s |
| READ | finish: layup released <= 1.5 m from the hoop | PASS | 1.32 m |
| DEFENSE | X1: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.34s <- O1 passes to the left wing: X1 jumps out; +1.49s <- BOOMERANG: the ball comes straight back ; +2.40s <- O1 swings it to O2 again: X1 closes out ; +4.42s <- skip over his head: X1 sprints back to t |
| DEFENSE | X2: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.28s <- ball to the left wing: X2 slides to the ; +1.20s <- boomerang back to O1: X2 recovers to his; +2.37s <- ball to the left wing again: X2 sinks to; +3.73s <- reads O1 relocating to the empty wing: X; +6.08s <- O1 has driven past his closeout: X2 chas |
| DEFENSE | X3: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.32s <- ball on his wing: X3 steps up toward the; +1.23s <- ball back at the top: X3 returns; +2.37s <- ball on his wing again: X3 steps up; +4.50s <- ball leaves his side: X3 sinks back to t; +6.78s <- O4 has caught the lob at the rim: X3 lea |
| DEFENSE | X4: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.40s <- ball on the far wing: X4 sinks to the mi; +1.27s <- ball back at the top: X4 returns; +2.47s <- ball on the far wing again: X4 sinks to ; +4.37s <- skip pass in the air: X4 tries to get ou |
| DEFENSE | X5: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.37s <- ball on the left wing: X5 shades ball-si; +1.24s <- ball back at the top: X5 back to the mid; +2.42s <- ball on the left wing again: X5 shades b; +4.41s <- skip to the right wing: X5 slides back t; +5.34s <- O1 is driving at the rim with nobody in ; +6.40s <- pass goes past him: X5 turns and chases  |
