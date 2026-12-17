# Tactical validation: hidden-layup

Verdict: **PASS** (71 pass, 10 warn, 0 fail).

| Section | Check | Status | Value |
|---|---|---|---|
| roster | 10 players: 5 offence, 5 defence, all tracked | PASS | 5 O / 5 X |
| roster | every defender guards one distinct attacker | PASS | O1,O2,O3,O4,O5 |
| fidelity | T0 anchors reproduced within 0.03 m | PASS | max 0.000 m (X5) |
| fidelity | brief T0 anchors kept except documented corrections | PASS | none moved (all ten anchors exactly as in the brief) |
| fidelity | K0..K7 reproduced within 0.03 m (all ten players) | PASS | max 0.015 m (O4@K5) |
| bounds | everyone except the thrower in bounds (centre >= 0.2 m inside the lines) | PASS | ok |
| throw-in | thrower out of bounds until the release (body centre >= 0.30 m behind the endline) | PASS | max y -1.10 m |
| throw-in | throw-in spot beside the backboard, not directly behind it (|x| > 0.9 m) | PASS | x +3.00 m |
| throw-in | released within 5 s of the ball being at his disposal (margin >= 0.5 s) | PASS | release 3.92 s (limit 5.00) |
| throw-in | the ball stays in the thrower's hands until the release | PASS | 468/468 frames |
| throw-in | the thrower steps onto the court only after the release | PASS | first on court +4.58 s |
| throw-in | the thrower's defender stays on the court (y >= 0.2 m) | PASS | min y 0.55 m |
| motion | O1 top speed <= 7.5 m/s | PASS | 4.99 m/s at +2.47 s |
| motion | O1 acceleration <= 14.0 m/s^2 | WARN | 13.7 m/s^2 at +3.12 s |
| motion | O2 top speed <= 7.5 m/s | PASS | 5.17 m/s at +2.43 s |
| motion | O2 acceleration <= 14.0 m/s^2 | WARN | 12.4 m/s^2 at +3.12 s |
| motion | O3 top speed <= 7.5 m/s | PASS | 2.98 m/s at +4.50 s |
| motion | O3 acceleration <= 14.0 m/s^2 | WARN | 10.7 m/s^2 at +4.18 s |
| motion | O4 top speed <= 7.5 m/s | PASS | 4.81 m/s at +3.49 s |
| motion | O4 acceleration <= 14.0 m/s^2 | WARN | 13.0 m/s^2 at +0.22 s |
| motion | O5 top speed <= 7.5 m/s | PASS | 3.71 m/s at +2.14 s |
| motion | O5 acceleration <= 14.0 m/s^2 | WARN | 12.6 m/s^2 at +1.23 s |
| motion | X1 top speed <= 7.5 m/s | PASS | 4.56 m/s at +2.87 s |
| motion | X1 acceleration <= 14.0 m/s^2 | WARN | 12.9 m/s^2 at +1.94 s |
| motion | X2 top speed <= 7.5 m/s | PASS | 4.92 m/s at +2.53 s |
| motion | X2 acceleration <= 14.0 m/s^2 | WARN | 10.8 m/s^2 at +3.30 s |
| motion | X3 top speed <= 7.5 m/s | PASS | 3.11 m/s at +4.53 s |
| motion | X3 acceleration <= 14.0 m/s^2 | WARN | 11.5 m/s^2 at +4.23 s |
| motion | X4 top speed <= 7.5 m/s | PASS | 3.08 m/s at +4.03 s |
| motion | X4 acceleration <= 14.0 m/s^2 | WARN | 12.1 m/s^2 at +3.42 s |
| motion | X5 top speed <= 7.5 m/s | PASS | 2.60 m/s at +1.88 s |
| motion | X5 acceleration <= 14.0 m/s^2 | WARN | 12.4 m/s^2 at +3.52 s |
| collisions | no bodies overlap (>= 0.5 m centre to centre) | PASS | min 0.55 m (O4-X1 at +1.98 s) |
| ball | ball 3D speed <= 16 m/s frame to frame (no teleports) | PASS | max 10.9 m/s |
| ball | ball always in a hand or in flight until the layup | PASS | 0 orphan frames |
| pass | pass O3->O4 clears every reach envelope (OPEN) | PASS | OPEN: closest X3 0.53 m at +3.95 s, ball 1.21 m |
| pass | pass O3->O4 never passes through a body | PASS | ok |
| pass | pass O3->O4 passes under the backboard (>= 0.5 m below its lower edge) | PASS | 1.31 m below |
| pass | pass O3->O4 speed 6-14 m/s | PASS | 11.9 m/s over 5.96 m |
| screen1 | O4 is stationary while screen 1 is set (<= 0.15 m/s) | PASS | max 0.000 m/s from 1.15 to 2.25 s |
| screen1 | set with legal space from X1 (stationary, outside his vision: >= 1.2 m) | PASS | 1.22 m at 1.15 s; X1 0.00 m/s, screener at 160 deg from his facing |
| screen1 | screen 1 is effective: X1 reaches O4's body (contact <= 0.65 m) | PASS | min 0.55 m at +1.98 s |
| screen1 | X1 moves into the screener, not the reverse | PASS | at contact O4 0.00 m/s, X1 1.95 m/s |
| screen2 | O5 is stationary while screen 2 is set (<= 0.15 m/s) | PASS | max 0.000 m/s from 2.75 to 3.60 s |
| screen2 | set with legal space from X4 (moving, inside his vision: >= 1.6 m) | PASS | 1.97 m at 2.75 s; X4 2.10 m/s, screener at 56 deg from his facing |
| screen2 | screen 2 is effective: X4 reaches O5's body (contact <= 0.65 m) | PASS | min 0.60 m at +3.60 s |
| screen2 | X4 moves into the screener, not the reverse | PASS | at contact O5 0.02 m/s, X4 1.56 m/s |
| screen-the-screener | the first screener is the one screened for (O4 sets screen 1, uses screen 2) | PASS | screen 1 by O4, screen 2 for O4 |
| screen-the-screener | screen 2 is set after screen 1 is released and before the cutter uses it (>= 0.15 s before his burst) | PASS | release 1 2.25, set 2 2.75, O4 burst 2.92 |
| cuts | exit: O1 does not burst before the screen is set (+0.15 s) | PASS | burst onset +1.44 s; set 1.15 |
| cuts | exit: O1 never passes through O4 (>= 0.5 m) | PASS | min 0.72 m at +1.99 s |
| cuts | exit: O1 cuts tight off O4 (brush <= 0.75 m) | PASS | min 0.72 m |
| cuts | exit: change of pace at the plant (cut >= 2.5x plant speed) | PASS | plant 0.42 m/s, cut 4.82 m/s |
| cuts | hidden cut: O4 does not burst before the screen is set (+0.15 s) | PASS | burst onset +2.92 s; set 2.75 |
| cuts | hidden cut: O4 never passes through O5 (>= 0.5 m) | PASS | min 0.61 m at +3.37 s |
| cuts | hidden cut: O4 cuts tight off O5 (brush <= 0.75 m) | PASS | min 0.61 m |
| cuts | hidden cut: change of pace at the plant (cut >= 2.5x plant speed) | PASS | plant 0.87 m/s, cut 4.83 m/s |
| cuts | a plant / first-step burst at the start of both cuts | PASS | O1 +1.32 s, O4 +2.74 s |
| coverage | X4 is delayed: >= 1.2 m from O4 at the catch | PASS | 1.87 m |
| coverage | X4 trails (farther from the hoop than O4) at the catch | PASS | X4 2.19 / O4 1.94 m from the hoop |
| coverage | X4 shows on O1's exit (the first action draws him: <= 1.6 m from O1) | PASS | min 1.27 m |
| coverage | X5 never leaves O5 (<= 2.4 m: one hedge step, not a rotation) | PASS | max 2.27 m |
| coverage | X5 does not switch onto O4 (>= 1.5 m from him at the release) | PASS | 2.98 m |
| coverage | X5 is too late to take O4 (>= 1.2 m at the catch) | PASS | 2.26 m |
| coverage | X1 stays with O1 on the wing (<= 1.2 m once he arrives) | PASS | max 0.94 m |
| coverage | X2 stays connected to O2 (<= 1.6 m) | PASS | max 1.44 m |
| coverage | X3 guards the thrower from the court (0.9-2.6 m until the pass) | PASS | 1.76-2.56 m |
| coverage | no defender is motionless (each moves >= 0.3 m) | PASS | all move |
| finish | layup released within 1.5 m of the hoop | PASS | 1.06 m |
| finish | nearest defender >= 1.0 m at the release (late contest only) | PASS | X4 1.07 m |
| finish | catch to release 0.45-0.9 s (gather + two steps, no dribble) | PASS | 0.50 s |
| finish | left-side finish with the left hand off the glass | PASS | hand -1, x -0.92 |
| causes | X1: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.42s <- O1 jabs up and in: follows, basket side (+0.187s); +1.54s <- O1 plants and curls: chases (+0.242s) |
| causes | X2: every movement onset follows a declared cause by >= 0.15 s | PASS | +1.55s <- O2 clears: follows (+0.28s); +4.65s <- O4 catches: sinks to help (+0.23s) |
| causes | X3: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.77s <- O1/O4 action on the right: shades the right-side outlet (+0.537s); +4.15s <- O3 passes: turns and sinks (+0.23s); +5.44s <- O3 passes: turns and sinks (+1.522s) |
| causes | X4: every movement onset follows a declared cause by >= 0.15 s | PASS | +0.36s <- O4 walks up to screen: opens to let him up, basket side (+0.258s); +1.54s <- O1 curls over the screen: shows (help) (+0.242s); +2.48s <- O4 releases: recovers to him (+0.225s) |
| causes | X5: every movement onset follows a declared cause by >= 0.15 s | PASS | +1.32s <- O5 crosses: slides with him, basket side (+0.217s); +3.44s <- O5 crosses: slides with him, basket side (+2.342s); +4.32s <- O4 curls past O5: hedge step at him (no switch) (+0.997s) |
| truth | SCREEN 1 SET is true from the set to O1's brush | PASS | [[1.15, 2.258]] |
| truth | SCREEN 2 SET is true from the set to X4's contact | PASS | [[2.75, 3.608]] |
| truth | X4 DELAYED is true from the contact to the catch | PASS | [[3.3, 4.783]] |
| truth | O4 OPEN (every defender >= 1.0 m) at the catch | PASS | [[3.358, 3.575], [3.983, 4.925]] |
