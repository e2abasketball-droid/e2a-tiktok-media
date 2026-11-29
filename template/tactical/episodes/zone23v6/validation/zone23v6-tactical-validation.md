# Tactical validation: The 2-3 Zone Breaker (V6.0)

Verdict: **PASS** (90 pass, 3 warn, 0 fail).

| Section | Check | Status | Value |
|---|---|---|---|
| common | all three branches draw the SAME common state (players until 1.65 s, ball until the catch) | PASS | max diff 0.0000 m (-) |
| common | ball events identical up to the catch (K3) in every branch | PASS | identical |
| SHOOT | 10 players (5 O, 5 X) all tracked for the whole play | PASS | 523 frames |
| SHOOT | catch state K3 reproduced within 0.03 m | PASS | max 0.000 m (X1) |
| common | brief table kept at the catch except documented corrections | PASS | O2 3.13 m, O5 5.40 m, X1 0.28 m, X2 0.28 m |
| SHOOT | everyone in bounds (centre >= 0.2 m inside the lines) | PASS | ok |
| SHOOT | top speed <= 7.5 m/s (all ten) | PASS | max 5.19 m/s (O4 at +0.72 s) |
| SHOOT | acceleration <= 14.0 m/s^2 (all ten) | WARN | max 12.0 m/s^2 (O4 at +1.08 s) |
| SHOOT | no bodies overlap (>= 0.5 m centre to centre) | PASS | min 1.11 m (O4-X2 at +2.95 s) |
| SHOOT | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 10.5 m/s |
| SHOOT | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| SHOOT | pass O1->O4 clears every reach envelope (OPEN) | PASS | OPEN: closest X2 0.75 m at +1.37 s, ball 1.43 m |
| SHOOT | pass O1->O4 never passes through a body | PASS | ok |
| SHOOT | pass O1->O4 speed 6-14 m/s | PASS | 10.5 m/s over 4.71 m |
| SHOOT | entry pass thrown between X1 and X2 (O4 in the gap, below their line) | PASS | X1 x -1.92, O4 x 0.25, X2 x 1.94 |
| SHOOT | O4 catches at the free-throw line (<= 0.6 m from the nail) | PASS | 0.39 m |
| SHOOT | O4 is stopped (balanced) at the catch (<= 0.3 m/s) | PASS | 0.00 m/s |
| SHOOT | X4 STAYS LOW (never above y 3.8 m after the catch) | PASS | max y 3.70 m |
| SHOOT | the jumper is open at the release (nearest defender >= 1.3 m) | PASS | X2 2.16 m |
| SHOOT | the top two are late (both >= 1.5 m from O4 at the catch + 0.4 s) | PASS | X1 2.99 m, X2 2.65 m |
| SHOOT | X4 cannot block it: >= 2.0 m from O4 at the release | PASS | 2.42 m |
| SHOOT | short jumper from the free-throw line (3.8-5.2 m from the hoop) | PASS | 4.53 m |
| SHOOT | catch to release 0.5-0.9 s (catch, square, shoot) | PASS | 0.65 s |
| SHOOT | no defender is motionless after the catch (each moves >= 0.3 m) | PASS | all move |
| SHOOT | X1: every movement onset follows a declared cause by >= 0.15 s | PASS | -0.21s <- pre-roll: top-left area, pressure on the (+0.392s); +1.27s <- entry pass released: drops a step toward (+0.217s); +1.78s <- O4 catches at the free-throw line: close (+0.283s) |
| SHOOT | X2: every movement onset follows a declared cause by >= 0.15 s | PASS | +1.27s <- entry pass released: drops a step toward (+0.217s); +1.77s <- O4 catches: closes from above, late (the (+0.275s) |
| SHOOT | X3: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.46s <- O4 flashes out of his area: drifts out t (+0.308s); +1.90s <- ball at the high post: sinks one step (+0.4s) |
| SHOOT | X4: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.47s <- O4 flashes high: one step up, talks (+0.317s); +1.75s <- O4 catches: X4 shows one step but STAYS  (+0.25s) |
| SHOOT | X5: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.62s <- ball set at the top: shades toward the c (+0.267s); +1.87s <- ball at the high post: sinks one step, s (+0.367s) |
| DUMP | 10 players (5 O, 5 X) all tracked for the whole play | PASS | 589 frames |
| DUMP | catch state K3 reproduced within 0.03 m | PASS | max 0.000 m (X1) |
| DUMP | everyone in bounds (centre >= 0.2 m inside the lines) | PASS | ok |
| DUMP | top speed <= 7.5 m/s (all ten) | PASS | max 5.19 m/s (O4 at +0.72 s) |
| DUMP | acceleration <= 14.0 m/s^2 (all ten) | WARN | max 12.0 m/s^2 (O4 at +1.08 s) |
| DUMP | no bodies overlap (>= 0.5 m centre to centre) | PASS | min 1.41 m (O4-X3 at -0.35 s) |
| DUMP | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 11.1 m/s |
| DUMP | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| DUMP | pass O1->O4 clears every reach envelope (OPEN) | PASS | OPEN: closest X2 0.75 m at +1.37 s, ball 1.43 m |
| DUMP | pass O1->O4 never passes through a body | PASS | ok |
| DUMP | pass O1->O4 speed 6-14 m/s | PASS | 10.5 m/s over 4.71 m |
| DUMP | pass O4->O5 clears every reach envelope (OPEN) | PASS | OPEN: closest X4 0.38 m at +2.44 s, ball 0.91 m |
| DUMP | pass O4->O5 never passes through a body | PASS | ok |
| DUMP | pass O4->O5 speed 6-14 m/s | PASS | 10.0 m/s over 3.99 m |
| DUMP | entry pass thrown between X1 and X2 (O4 in the gap, below their line) | PASS | X1 x -1.92, O4 x 0.25, X2 x 1.94 |
| DUMP | O4 catches at the free-throw line (<= 0.6 m from the nail) | PASS | 0.39 m |
| DUMP | O4 is stopped (balanced) at the catch (<= 0.3 m/s) | PASS | 0.00 m/s |
| DUMP | X4 STEPS UP to the catch (>= 1.2 m up before the pass) | PASS | +1.37 m (to y 4.62) |
| DUMP | X4 takes the jumper away (<= 1.8 m from O4 at the pass) | PASS | 1.74 m |
| DUMP | O5 receives BEHIND X4 (closer to the hoop than X4) | PASS | O5 1.69 / X4 3.12 m from the hoop |
| DUMP | O5 is open at the catch (nearest defender >= 1.4 m) | PASS | X5 2.39 m |
| DUMP | X5 stayed home: >= 1.5 m from O5 when the pass is thrown | PASS | 2.23 m |
| DUMP | O5 moves only AFTER X4 commits (onset >= 0.15 s after the catch) | PASS | onset +1.93 s |
| DUMP | finish released within 1.5 m of the hoop | PASS | 0.96 m |
| DUMP | help is late at the release (nearest defender >= 1.0 m) | PASS | X5 2.16 m |
| DUMP | right-side finish with the right hand off the glass | PASS | hand 1, x 0.80 |
| DUMP | no defender is motionless after the catch (each moves >= 0.3 m) | PASS | all move |
| DUMP | X1: every movement onset follows a declared cause by >= 0.15 s | PASS | -0.21s <- pre-roll: top-left area, pressure on the (+0.392s); +1.27s <- entry pass released: drops a step toward (+0.217s); +1.87s <- O4 catches: drops toward the high post (+0.367s) |
| DUMP | X2: every movement onset follows a declared cause by >= 0.15 s | PASS | +1.27s <- entry pass released: drops a step toward (+0.217s); +1.82s <- O4 catches: drops toward the high post (+0.325s) |
| DUMP | X3: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.46s <- O4 flashes out of his area: drifts out t (+0.308s); +2.60s <- dump pass released: rotates across from  (+0.2s) |
| DUMP | X4: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.47s <- O4 flashes high: one step up, talks (+0.317s); +1.71s <- O4 catches facing the rim: X4 STEPS UP t (+0.208s); +2.91s <- O4 catches facing the rim: X4 STEPS UP t (+1.408s) |
| DUMP | X5: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.62s <- ball set at the top: shades toward the c (+0.267s); +1.88s <- O4 catches: one step, stays home on the  (+0.375s); +2.67s <- dump pass released: rotates to O5, late (+0.275s) |
| KICK | 10 players (5 O, 5 X) all tracked for the whole play | PASS | 703 frames |
| KICK | catch state K3 reproduced within 0.03 m | PASS | max 0.000 m (X1) |
| KICK | everyone in bounds (centre >= 0.2 m inside the lines) | PASS | ok |
| KICK | top speed <= 7.5 m/s (all ten) | PASS | max 5.19 m/s (O4 at +0.72 s) |
| KICK | acceleration <= 14.0 m/s^2 (all ten) | WARN | max 13.3 m/s^2 (X5 at +2.52 s) |
| KICK | no bodies overlap (>= 0.5 m centre to centre) | PASS | min 0.82 m (O5-X5 at +2.85 s) |
| KICK | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 13.5 m/s |
| KICK | ball always in a hand or in flight until the finish | PASS | 0 orphan frames |
| KICK | pass O1->O4 clears every reach envelope (OPEN) | PASS | OPEN: closest X2 0.75 m at +1.37 s, ball 1.43 m |
| KICK | pass O1->O4 never passes through a body | PASS | ok |
| KICK | pass O1->O4 speed 6-14 m/s | PASS | 10.5 m/s over 4.71 m |
| KICK | pass O4->O2 clears every reach envelope (OPEN) | PASS | OPEN: closest X5 0.47 m at +2.99 s, ball 2.74 m |
| KICK | pass O4->O2 never passes through a body | PASS | ok |
| KICK | pass O4->O2 speed 6-14 m/s | PASS | 12.0 m/s over 7.79 m |
| KICK | entry pass thrown between X1 and X2 (O4 in the gap, below their line) | PASS | X1 x -1.92, O4 x 0.25, X2 x 1.94 |
| KICK | O4 catches at the free-throw line (<= 0.6 m from the nail) | PASS | 0.39 m |
| KICK | O4 is stopped (balanced) at the catch (<= 0.3 m/s) | PASS | 0.00 m/s |
| KICK | X4 STEPS UP to the catch (>= 1.2 m up before the pass) | PASS | +1.37 m (to y 4.62) |
| KICK | X4 takes the jumper away (<= 1.8 m from O4 at the pass) | PASS | 1.74 m |
| KICK | X5 COLLAPSES onto O5 (<= 1.0 m from O5 when the kick is thrown) | PASS | 0.82 m |
| KICK | X5 started inside only after X4 stepped up (cause >= 0.15 s) | PASS | onset +1.75 s |
| KICK | O2 is open at the catch (nearest defender >= 2.0 m) | PASS | X5 3.35 m |
| KICK | closeout is late at the release (nearest defender 0.9-2.5 m: contest, no block) | PASS | X5 2.13 m |
| KICK | O2 shoots from behind the three-point line | PASS | pos 6.90, 2.05 |
| KICK | catch to release 0.25-0.6 s (catch-and-shoot) | PASS | 0.35 s |
| KICK | the top defender on that side cannot recover to the corner (>= 4 m at the catch) | PASS | X2 7.29 m |
| KICK | no defender is motionless after the catch (each moves >= 0.3 m) | PASS | all move |
| KICK | X1: every movement onset follows a declared cause by >= 0.15 s | PASS | -0.21s <- pre-roll: top-left area, pressure on the (+0.392s); +1.27s <- entry pass released: drops a step toward (+0.217s); +1.87s <- O4 catches: drops toward the high post (+0.367s) |
| KICK | X2: every movement onset follows a declared cause by >= 0.15 s | PASS | +1.27s <- entry pass released: drops a step toward (+0.217s); +1.82s <- O4 catches: drops toward the high post (+0.325s); +2.86s <- kick pass released: turns and drifts tow (+0.258s) |
| KICK | X3: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.46s <- O4 flashes out of his area: drifts out t (+0.308s); +2.09s <- X4 has left the back line: X3 sinks to p (+0.242s) |
| KICK | X4: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.47s <- O4 flashes high: one step up, talks (+0.317s); +1.71s <- O4 catches facing the rim: X4 STEPS UP t (+0.208s); +2.94s <- kick pass released: recovers toward the  (+0.342s) |
| KICK | X5: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.62s <- ball set at the top: shades toward the c (+0.267s); +1.75s <- X4 steps up and O5 is alone behind him:  (+0.25s); +2.81s <- kick pass released: closes out to the co (+0.208s) |
