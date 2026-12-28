# Tactical validation: Double Pin, read seal

Verdict: **PASS** (47 pass, 1 warn, 0 fail).

| Event | owner t (s) |
|---|---|
| T0 first pass | +0.00 |
| boomerang return | +0.95 |
| second swing | +2.05 |
| exchange starts | +1.95 |
| pins set | +4.00 |
| skip release | +4.10 |
| catch | +4.95 |
| X4 goes over | +4.21 |
| X5 slides | +4.37 |
| seal | +5.30 |
| pass | +6.08 |
| catch O3 | +6.55 |
| layup | +7.10 |

| Section | Check | Status | Value |
|---|---|---|---|
| PHYSICS | 10 players tracked for the whole play | PASS | 1595 frames |
| PHYSICS | everyone in bounds | PASS | ok |
| PHYSICS | top speed <= 7.5 m/s | PASS | max 6.17 m/s (X4 at +4.73 s) |
| PHYSICS | acceleration <= 20.0 m/s^2 | WARN | max 18.4 m/s^2 (O1 at +5.87 s) |
| PHYSICS | no bodies overlap (>= 0.5 m) | PASS | min 0.53 m (O4-X2 at +5.80 s) |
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
| PASS | pass O2->O1@4.10 (overhead) clears every reach envelope | PASS | OPEN: closest X4 0.36 m at +4.88 s |
| PASS | pass O2->O1@4.10 never passes through a body | PASS | ok |
| PASS | pass O2->O1@4.10 speed 6-14 m/s | PASS | 12.8 m/s over 10.92 m |
| PASS | pass O1->O3@6.08 (bounce) clears every reach envelope | PASS | OPEN: closest X5 0.32 m at +6.53 s |
| PASS | pass O1->O3@6.08 never passes through a body | PASS | ok |
| PASS | pass O1->O3@6.08 speed 6-14 m/s | PASS | 9.4 m/s over 4.41 m |
| FORMATION | first frame reads 2-3 (X1 / X2 up, X3 / X5 / X4 back, >= 3 m apart in depth) | PASS | X2 6.60 > X1 6.30 > X3 2.60 > X4 2.60 > X5 2.50 |
| FORMATION | nobody moves during the set | PASS | max 0.000 m (X5) |
| STRUCTURE | BOOMERANG: O1 -> O2 -> back to O1, then O1 -> O2 again | PASS | [('O1', 'O2', 'chest'), ('O2', 'O1', 'chest'), ('O1', 'O2', 'chest')] |
| STRUCTURE | SKIP: O2 throws an overhead pass over the zone to O1 | PASS | ('O2', 'O1', 'overhead') |
| STRUCTURE | the boomerang moves the zone: X1 jumps out to the wing ball and is back toward the top before the second swing | PASS | X1 out (-3.15), back (-1.66) |
| STRUCTURE | after the second swing the right side is thin: X4 sinks to the middle (x <= 2.0) and X2 to the nail (x <= 1.0) | PASS | X4 x 1.71, X2 x 0.55 |
| STRUCTURE | EXCHANGE: O3 runs DOWN and O4 runs UP, their paths cross | PASS | O3 y 7.0->3.0, O4 y 2.9->5.6 |
| SCREENS | O4 pin on X2 is stationary (legal) 4.00-6.30 s | PASS | max 0.097 m/s |
| SCREENS | O4 keeps X2 pinned until the catch (<= 1.15 m) | PASS | max 0.81 m |
| SCREENS | O3 pin on X4 is stationary (legal) 3.60-4.55 s | PASS | max 0.000 m/s |
| SCREENS | O3 keeps X4 pinned until the catch (<= 1.15 m) | PASS | max 1.07 m |
| SCREENS | DOUBLE PIN geometry: O4 on X2's outside (wing side), O3 on X4's outside, both before the skip | PASS | O4 (1.248550971726221, 5.60322041692016) X2 (0.5, 5.3) / O3 (2.55, 2.95) X4 (1.5975504701314138, 2.4959707174007892) |
| STRUCTURE | O1 relocates into the wing O3 vacated (O3 >= 3 m away) and catches outside the arc | PASS | O1 (5.20, 6.50), 7.16 m from the hoop |
| STRUCTURE | O1 does not start relocating before his pass is caught (no early reveal) | PASS | +2.40 s |
| READ | X4 fights over the top of O3's pin only once the skip is coming (>= skip - 0.1 s) | PASS | +4.21 s |
| READ | X4 closes out O1 (<= 1.6 m at catch + 0.5 s) | PASS | 0.99 m |
| READ | X5 slides to cover the block only after X4 leaves (>= 0.15 s) | PASS | X4 +4.21, X5 +4.37 |
| READ | SEAL: X5 is on O3's back (high side, 0.9-1.6 m) at the catch, O3 lower and closer to the baseline | PASS | X5 (1.45, 3.10) O3 (2.25, 2.05) |
| READ | the seal is legal: O3 stationary while X5 arrives (<= 0.2 m/s) | PASS | ok |
| READ | finish: drop step, layup <= 1.5 m from the hoop, nearest defender >= 0.9 m | PASS | 1.42 m, X5 1.40 m |
| DEFENSE | X1: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.34s <- O1 passes to the left wing: X1 jumps out; +1.49s <- BOOMERANG: the ball comes straight back ; +2.40s <- O1 swings it to O2 again: X1 closes out ; +4.42s <- skip over his head: X1 sprints back to t |
| DEFENSE | X2: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.28s <- ball to the left wing: X2 slides to the ; +1.20s <- boomerang back to O1: X2 recovers to his; +2.37s <- ball to the left wing again: X2 sinks to; +5.07s <- O1 catches: X2 tries to get out, runs in; +5.71s <- ball goes inside: X2 releases from the p |
| DEFENSE | X3: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.32s <- ball on his wing: X3 steps up toward the; +1.23s <- ball back at the top: X3 returns; +2.37s <- ball on his wing again: X3 steps up; +4.49s <- ball leaves his side: X3 sinks back to t; +6.38s <- pass goes inside: X3 rotates to the rim, |
| DEFENSE | X4: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.40s <- ball on the far wing: X4 sinks to the mi; +1.27s <- ball back at the top: X4 returns; +2.47s <- ball on the far wing again: X4 sinks to ; +4.21s <- reads the skip: X4 fights OVER the top o; +5.66s <- O1 rips to the baseline side: X4 slides  |
| DEFENSE | X5: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.37s <- ball on the left wing: X5 shades ball-si; +1.24s <- ball back at the top: X5 back to the mid; +2.42s <- ball on the left wing again: X5 shades b; +4.37s <- X4 has left the back-right: zone rule, X; +6.69s <- X4 has left the back-right: zone rule, X |
