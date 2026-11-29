# Tactical validation: hidden-layup-v3

Verdict: **PASS** (74 pass, 10 warn, 0 fail).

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
| motion | O4 top speed <= 7.5 m/s | PASS | 5.29 m/s at +3.49 s |
| motion | O4 acceleration <= 14.0 m/s^2 | WARN | 12.2 m/s^2 at +3.12 s |
| motion | O5 top speed <= 7.5 m/s | PASS | 3.94 m/s at +2.12 s |
| motion | O5 acceleration <= 14.0 m/s^2 | WARN | 12.9 m/s^2 at +1.23 s |
| motion | X1 top speed <= 7.5 m/s | PASS | 4.56 m/s at +2.98 s |
| motion | X1 acceleration <= 14.0 m/s^2 | WARN | 12.9 m/s^2 at +2.07 s |
| motion | X2 top speed <= 7.5 m/s | PASS | 4.92 m/s at +2.53 s |
| motion | X2 acceleration <= 14.0 m/s^2 | WARN | 10.8 m/s^2 at +3.30 s |
| motion | X3 top speed <= 7.5 m/s | PASS | 3.11 m/s at +4.61 s |
| motion | X3 acceleration <= 14.0 m/s^2 | WARN | 11.5 m/s^2 at +4.31 s |
| motion | X4 top speed <= 7.5 m/s | PASS | 3.83 m/s at +4.05 s |
| motion | X4 acceleration <= 14.0 m/s^2 | WARN | 13.9 m/s^2 at +3.99 s |
| motion | X5 top speed <= 7.5 m/s | PASS | 3.02 m/s at +4.32 s |
| motion | X5 acceleration <= 14.0 m/s^2 | WARN | 13.2 m/s^2 at +4.09 s |
| collisions | no bodies overlap (>= 0.5 m centre to centre) | PASS | min 0.53 m (O4-X4 at +0.33 s) |
| ball | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 11.7 m/s |
| ball | ball always in a hand or in flight until the layup | PASS | 0 orphan frames |
| pass | pass O3->O4 clears every reach envelope (OPEN) | PASS | OPEN: closest X3 0.54 m at +4.03 s, ball 1.23 m |
| pass | pass O3->O4 never passes through a body | PASS | ok |
| pass | pass O3->O4 passes under the backboard (>= 0.5 m below its lower edge) | PASS | 1.32 m below |
| pass | pass O3->O4 speed 6-14 m/s | PASS | 12.8 m/s over 5.78 m |
| screen1 | O4 is stationary while screen 1 is set (<= 0.15 m/s) | PASS | max 0.000 m/s from 1.25 to 2.25 s |
| screen1 | set with legal space from X1 (stationary, outside his vision: >= 1.2 m) | PASS | 1.22 m at 1.25 s; X1 0.00 m/s, screener at 160 deg from his facing |
| screen1 | screen 1 is effective: X1 reaches O4's body (contact <= 0.65 m) | PASS | min 0.55 m at +2.10 s |
| screen1 | X1 moves into the screener, not the reverse | PASS | at contact O4 0.00 m/s, X1 1.93 m/s |
| screen2 | O5 is stationary while screen 2 is set (<= 0.15 m/s) | PASS | max 0.000 m/s from 2.62 to 3.75 s |
| screen2 | set with legal space from X4 (stationary, outside his vision: >= 1.2 m) | PASS | 1.23 m at 2.62 s; X4 0.00 m/s, screener at 137 deg from his facing |
| screen2 | screen 2 is effective: X4 reaches O5's body (contact <= 0.65 m) | PASS | min 0.61 m at +3.51 s |
| screen2 | X4 moves into the screener, not the reverse | PASS | at contact O5 0.00 m/s, X4 0.90 m/s |
| screen-the-screener | the first screener is the one screened for (O4 sets screen 1, uses screen 2) | PASS | screen 1 by O4, screen 2 for O4 |
| screen-the-screener | screen 2 is set after screen 1 is released and before the cutter uses it (>= 0.15 s before his burst) | PASS | release 1 2.25, set 2 2.62, O4 burst 3.04 |
| cuts | exit: O1 does not burst before the screen is set (+0.15 s) | PASS | burst onset +1.57 s; set 1.25 |
| cuts | exit: O1 never passes through O4 (>= 0.5 m) | PASS | min 0.72 m at +2.11 s |
| cuts | exit: O1 cuts tight off O4 (brush <= 0.75 m) | PASS | min 0.72 m |
| cuts | exit: change of pace at the plant (cut >= 2.5x plant speed) | PASS | plant 0.50 m/s, cut 4.76 m/s |
| cuts | hidden cut: O4 does not burst before the screen is set (+0.15 s) | PASS | burst onset +3.04 s; set 2.62 |
| cuts | hidden cut: O4 never passes through O5 (>= 0.5 m) | PASS | min 0.65 m at +3.55 s |
| cuts | hidden cut: O4 cuts tight off O5 (brush <= 0.75 m) | PASS | min 0.65 m |
| cuts | hidden cut: change of pace at the plant (cut >= 2.5x plant speed) | PASS | plant 0.24 m/s, cut 5.30 m/s |
| cuts | a plant / first-step burst at the start of both cuts | PASS | O1 +1.44 s, O4 +2.87 s |
| coverage | X4 is delayed: >= 1.2 m from O4 at the catch | PASS | 2.33 m |
| coverage | X4 trails (farther from the hoop than O4) at the catch | PASS | X4 3.03 / O4 1.76 m from the hoop |
| coverage | X4 stays home: <= 1.4 m from O4 for the whole first screen | PASS | max 1.11 m |
| coverage | X4 does not help on O1 (>= 1.8 m from O1 while he exits) | PASS | min 1.84 m |
| coverage | X4 is on O4 before the second screen (<= 1.5 m): the screen, not the help, frees O4 | PASS | max 1.22 m |
| coverage | X5 never leaves O5 (<= 2.4 m: one hedge step, not a rotation) | PASS | max 1.24 m |
| coverage | X5 does not switch onto O4 (>= 1.5 m from him at the release) | PASS | 4.26 m |
| coverage | X5 does not switch onto O4 (>= 1.5 m from him at the throw-in release) | PASS | 1.64 m |
| coverage | X5 is too late to take O4 (>= 1.2 m at the catch) | PASS | 3.67 m |
| coverage | X1 stays with O1 on the wing (<= 1.2 m once he arrives) | PASS | max 0.95 m |
| coverage | X2 stays connected to O2 (<= 1.6 m) | PASS | max 1.44 m |
| coverage | X3 guards the thrower from the court (0.9-2.6 m until the pass) | PASS | 1.76-2.56 m |
| coverage | no defender is motionless (each moves >= 0.3 m) | PASS | all move |
| finish | O4's layup released within 1.5 m of the hoop | PASS | 0.97 m |
| finish | nearest defender >= 1.0 m at the release (late contest only) | PASS | X4 1.55 m |
| finish | catch to release 0.4-0.9 s (gather + two steps, no dribble) | PASS | 0.50 s |
| finish | left-side finish with the left hand off the glass | PASS | hand -1, x -0.85 |
| causes | X1: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.42s <- O1 jabs up and in: follows, basket side (+0.187s); +1.66s <- O1 plants and curls: chases (+0.238s) |
| causes | X2: every movement onset follows a declared cause by >= 0.15 s | PASS | +1.55s <- O2 clears: follows (+0.28s); +4.65s <- O4 catches: sinks to help (+0.2s) |
| causes | X3: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.77s <- O1/O4 action on the right: shades the right-side outlet (+0.537s); +4.22s <- O3 passes: turns and sinks (+0.225s); +5.49s <- O3 passes: turns and sinks (+1.492s) |
| causes | X4: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.24s <- O4 walks up around him: steps lane side, stays home (+0.242s); +2.32s <- O1 is gone, O4 is about to release: shifts with him (+0.217s); +3.09s <- O4 bursts left: slides left (basket side) (+0.242s) |
| causes | X5: every movement onset follows a declared cause by >= 0.15 s | PASS | +1.31s <- O5 crosses: slides with him, basket side (+0.208s); +4.01s <- O5 pops to the elbow: follows him (+0.258s); +5.24s <- O4 has caught: stays with O5 (+0.792s) |
| truth | SCREEN 1 SET is true from the set to O1's brush | PASS | [[1.25, 2.258]] |
| truth | SCREEN 2 SET is true from the set to X4's contact | PASS | [[2.625, 3.758]] |
| truth | X4 DELAYED is true from the contact to the catch | PASS | [[3.4, 4.958]] |
| truth | O4 OPEN (every defender >= 1.0 m) at the catch | PASS | [[3.592, 4.958]] |
