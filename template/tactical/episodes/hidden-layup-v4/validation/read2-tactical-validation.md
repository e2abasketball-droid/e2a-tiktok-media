# Tactical validation: hidden-layup-v4-b

Verdict: **PASS** (80 pass, 10 warn, 0 fail).

| Section | Check | Status | Value |
|---|---|---|---|
| roster | 10 players: 5 offence, 5 defence, all tracked | PASS | 5 O / 5 X |
| roster | every defender guards one distinct attacker | PASS | O1,O2,O3,O4,O5 |
| fidelity | T0 anchors reproduced within 0.03 m | PASS | max 0.000 m (O4) |
| fidelity | brief T0 anchors kept except documented corrections | PASS | none moved (all ten anchors exactly as in the brief) |
| fidelity | K0..K7 reproduced within 0.03 m (all ten players) | PASS | max 0.016 m (O1@K3) |
| bounds | everyone except the thrower in bounds (centre >= 0.2 m inside the lines) | PASS | ok |
| throw-in | thrower out of bounds until the release (body centre >= 0.30 m behind the endline) | PASS | max y -1.10 m |
| throw-in | throw-in spot beside the backboard, not directly behind it (|x| > 0.9 m) | PASS | x +3.00 m |
| throw-in | released within 5 s of the ball being at his disposal (margin >= 0.5 s) | PASS | release 4.00 s (limit 5.00) |
| throw-in | the ball stays in the thrower's hands until the release | PASS | 478/478 frames |
| throw-in | the thrower steps onto the court only after the release | PASS | first on court +4.65 s |
| throw-in | the thrower's defender stays on the court (y >= 0.2 m) | PASS | min y 0.55 m |
| motion | O1 top speed <= 7.5 m/s | PASS | 4.99 m/s at +2.59 s |
| motion | O1 acceleration <= 14.0 m/s^2 | WARN | 13.7 m/s^2 at +3.23 s |
| motion | O2 top speed <= 7.5 m/s | PASS | 5.17 m/s at +2.43 s |
| motion | O2 acceleration <= 14.0 m/s^2 | WARN | 12.4 m/s^2 at +3.12 s |
| motion | O3 top speed <= 7.5 m/s | PASS | 2.98 m/s at +4.58 s |
| motion | O3 acceleration <= 14.0 m/s^2 | WARN | 10.8 m/s^2 at +4.26 s |
| motion | O4 top speed <= 7.5 m/s | PASS | 5.37 m/s at +3.52 s |
| motion | O4 acceleration <= 14.0 m/s^2 | WARN | 12.2 m/s^2 at +3.12 s |
| motion | O5 top speed <= 7.5 m/s | PASS | 3.94 m/s at +2.12 s |
| motion | O5 acceleration <= 14.0 m/s^2 | WARN | 12.9 m/s^2 at +1.23 s |
| motion | X1 top speed <= 7.5 m/s | PASS | 4.56 m/s at +2.98 s |
| motion | X1 acceleration <= 14.0 m/s^2 | WARN | 12.9 m/s^2 at +2.07 s |
| motion | X2 top speed <= 7.5 m/s | PASS | 4.92 m/s at +2.53 s |
| motion | X2 acceleration <= 14.0 m/s^2 | WARN | 10.8 m/s^2 at +3.30 s |
| motion | X3 top speed <= 7.5 m/s | PASS | 2.95 m/s at +4.61 s |
| motion | X3 acceleration <= 14.0 m/s^2 | WARN | 11.0 m/s^2 at +4.31 s |
| motion | X4 top speed <= 7.5 m/s | PASS | 3.77 m/s at +4.08 s |
| motion | X4 acceleration <= 14.0 m/s^2 | WARN | 13.9 m/s^2 at +3.99 s |
| motion | X5 top speed <= 7.5 m/s | PASS | 2.65 m/s at +3.73 s |
| motion | X5 acceleration <= 14.0 m/s^2 | WARN | 13.1 m/s^2 at +4.06 s |
| collisions | no bodies overlap (>= 0.5 m centre to centre) | PASS | min 0.53 m (O4-X4 at +0.33 s) |
| ball | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 8.4 m/s |
| ball | ball always in a hand or in flight until the layup | PASS | 0 orphan frames |
| pass | pass O3->O5 clears every reach envelope (OPEN) | PASS | OPEN: closest X5 0.45 m at +4.43 s, ball 1.19 m |
| pass | pass O3->O5 never passes through a body | PASS | ok |
| pass | pass O3->O5 passes under the backboard (>= 0.5 m below its lower edge) | PASS | never under the board plane |
| pass | pass O3->O5 speed 6-14 m/s | PASS | 9.6 m/s over 4.34 m |
| screen1 | O4 is stationary while screen 1 is set (<= 0.15 m/s) | PASS | max 0.000 m/s from 1.25 to 2.25 s |
| screen1 | set with legal space from X1 (stationary, outside his vision: >= 1.2 m) | PASS | 1.22 m at 1.25 s; X1 0.00 m/s, screener at 160 deg from his facing |
| screen1 | screen 1 is effective: X1 reaches O4's body (contact <= 0.65 m) | PASS | min 0.55 m at +2.10 s |
| screen1 | X1 moves into the screener, not the reverse | PASS | at contact O4 0.00 m/s, X1 1.93 m/s |
| screen2 | O5 is stationary while screen 2 is set (<= 0.15 m/s) | PASS | max 0.000 m/s from 2.62 to 3.50 s |
| screen2 | set with legal space from X4 (stationary, outside his vision: >= 1.2 m) | PASS | 1.23 m at 2.62 s; X4 0.00 m/s, screener at 137 deg from his facing |
| screen2 | screen 2 is effective: X4 reaches O5's body (contact <= 0.65 m) | PASS | min 0.61 m at +3.50 s |
| screen2 | X4 moves into the screener, not the reverse | PASS | at contact O5 0.03 m/s, X4 0.86 m/s |
| screen-the-screener | the first screener is the one screened for (O4 sets screen 1, uses screen 2) | PASS | screen 1 by O4, screen 2 for O4 |
| screen-the-screener | screen 2 is set after screen 1 is released and before the cutter uses it (>= 0.15 s before his burst) | PASS | release 1 2.25, set 2 2.62, O4 burst 3.04 |
| cuts | exit: O1 does not burst before the screen is set (+0.15 s) | PASS | burst onset +1.57 s; set 1.25 |
| cuts | exit: O1 never passes through O4 (>= 0.5 m) | PASS | min 0.72 m at +2.11 s |
| cuts | exit: O1 cuts tight off O4 (brush <= 0.75 m) | PASS | min 0.72 m |
| cuts | exit: change of pace at the plant (cut >= 2.5x plant speed) | PASS | plant 0.50 m/s, cut 4.76 m/s |
| cuts | hidden cut: O4 does not burst before the screen is set (+0.15 s) | PASS | burst onset +3.04 s; set 2.62 |
| cuts | hidden cut: O4 never passes through O5 (>= 0.5 m) | PASS | min 0.67 m at +3.54 s |
| cuts | hidden cut: O4 cuts tight off O5 (brush <= 0.75 m) | PASS | min 0.67 m |
| cuts | hidden cut: change of pace at the plant (cut >= 2.5x plant speed) | PASS | plant 0.24 m/s, cut 5.39 m/s |
| cuts | a plant / first-step burst at the start of both cuts | PASS | O1 +1.44 s, O4 +2.87 s |
| coverage | X4 trails (farther from the hoop than O4) at the catch | PASS | X4 3.20 / O4 2.71 m from the hoop |
| coverage | X4 stays home: <= 1.4 m from O4 for the whole first screen | PASS | max 1.11 m |
| coverage | X4 does not help on O1 (>= 1.8 m from O1 while he exits) | PASS | min 1.84 m |
| coverage | X4 is on O4 before the second screen (<= 1.5 m): the screen, not the help, frees O4 | PASS | max 1.22 m |
| coverage | X5 is attached to O5 until the decision (<= 1.2 m) | PASS | max 1.01 m |
| coverage | X5 has left O5 at the throw-in release (>= 2.0 m from O5) | PASS | 2.06 m |
| coverage | X5 takes O4 away at the release (<= 1.0 m from O4) | PASS | 0.60 m |
| coverage | X5 is between O4 and the hoop at the release (closer to the hoop) | PASS | X5 2.25 / O4 2.71 m from the hoop |
| coverage | O4 is covered while the ball is in the air (X4 or X5 <= 1.0 m) | PASS | min 0.56 m |
| coverage | O5 rolls as X5 commits (roll onset within 0.4 s of X5 leaving him, never before X4's contact) | PASS | X5 leaves +3.72 s, roll +3.57 s, X4 contact 3.40 |
| coverage | O5 is open at the catch (nearest defender >= 1.5 m) | PASS | X5 1.52 m |
| coverage | X5 recovers but is late (closer than at the release, still >= 1.2 m at the catch) | PASS | 1.52 m |
| coverage | X1 stays with O1 on the wing (<= 1.2 m once he arrives) | PASS | max 0.95 m |
| coverage | X2 stays connected to O2 (<= 1.6 m) | PASS | max 1.44 m |
| coverage | X3 guards the thrower from the court (0.9-2.6 m until the pass) | PASS | 1.76-2.56 m |
| coverage | no defender is motionless (each moves >= 0.3 m) | PASS | all move |
| finish | O5's layup released within 1.5 m of the hoop | PASS | 0.81 m |
| finish | nearest defender >= 1.0 m at the release (late contest only) | PASS | X5 1.24 m |
| finish | catch to release 0.4-0.9 s (gather + two steps, no dribble) | PASS | 0.40 s |
| finish | O5 finishes on the right side with the right hand | PASS | hand 1, x 0.62 |
| causes | X1: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.42s <- O1 jabs up and in: follows, basket side (+0.187s); +1.66s <- O1 plants and curls: chases (+0.238s) |
| causes | X2: every movement onset follows a declared cause by >= 0.15 s | PASS | +1.55s <- O2 clears: follows (+0.28s); +4.65s <- O4 catches: sinks to help (+0.2s) |
| causes | X3: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.77s <- O1/O4 action on the right: shades the right-side outlet (+0.537s); +3.16s <- O3 looks at O1 in the corner: shades the corner outlet (+0.308s); +4.23s <- O3 passes: turns and sinks (+0.233s); +5.52s <- O3 passes: turns and sinks (+1.517s) |
| causes | X4: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.24s <- O4 walks up around him: steps lane side, stays home (+0.242s); +2.32s <- O1 is gone, O4 is about to release: shifts with him (+0.217s); +3.09s <- O4 bursts left: slides left (basket side) (+0.242s) |
| causes | X5: every movement onset follows a declared cause by >= 0.15 s | PASS | +1.31s <- O5 crosses: slides with him, basket side (+0.208s); +3.09s <- O4 bursts toward the rim over the top of O5: X5 jumps to help on the cut (leaves O5) (+0.242s) |
| truth | SCREEN 1 SET is true from the set to O1's brush | PASS | [[1.25, 2.258]] |
| truth | SCREEN 2 SET is true from the set to X4's contact | PASS | [[2.625, 3.508]] |
| truth | X4 DELAYED is true from the contact to the catch | PASS | [[3.4, 4.683]] |
| truth | X5 HELPS is true at the throw-in release | PASS | [[3.717, 4.458]] |
| truth | 5 ROLLS is true from the release of the screen to the catch | PASS | [[3.558, 4.85]] |
| truth | O5 OPEN (every defender >= 1.5 m) at the catch | PASS | [[3.925, 4.467]] |
| truth | O4 is NOT open at the throw-in release (the help took him away) | PASS | [[3.592, 3.75], [4.392, 4.85]] |
