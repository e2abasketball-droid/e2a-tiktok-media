# bi3r2 tactical validation: PASS (71 pass, 2 warn, 0 fail)

| section | check | status | value |
|---|---|---|---|
| read 1 | everyone except the thrower in bounds | PASS | ok |
| read 1 | top speed <= 7.5 m/s | PASS | 6.80 m/s (X2@2.44) |
| read 1 | acceleration <= 30.0 m/s2 (warn > 22.0) | PASS | 20.8 (O2@1.0) |
| read 1 | no overlap (>= 0.5 m centre to centre) | PASS | 0.56 m (O1-X1@3.1) |
| read 1 | throw-in: O3 out of bounds until the release | PASS | max y -0.55 m |
| read 1 | throw-in: released within 5 s of the ball at his disposal (owner 0), margin 0.5 s | PASS | 1.95 s |
| read 1 | throw-in: thrower does not move laterally > 1 m before the release (FIBA 17.3.1) | PASS | 0.02 m |
| read 1 | pass lane: ball never within 0.6 m of a defender below 2.65 m | PASS | 0.85 m (X3@2.04) |
| read 1 | O2 open at the catch (nearest defender >= 1.0 m) | PASS | 2.73 m (X3) |
| read 1 | ball owned by O2 after the catch | PASS | O2 |
| read 1 | screen 1 (O5 on X2): O5 stationary while set (1.00-1.78) | PASS | 0.000 m/s |
| read 1 | screen 1 (O5 on X2): set at least one normal step from X2 (>= 1.0 m) | PASS | 1.68 m |
| read 1 | screen 1 (O5 on X2): X2 runs into the screen (<= 1.0 m) | PASS | 0.81 m @ 1.77 |
| read 1 | X2 CAUGHT on the screen before the pass | PASS | [[1.683, 1.95], [2.225, 2.4]] |
| read 1 | O2 OPEN from the release to the catch | PASS | [[1.683, 2.658]] |
| read 1 | O2 lays up within 1.5 m of the rim | PASS | 0.94 m |
| read 1 | catch -> release 0.6-0.8 s (gather step + take-off after the catch, FBCV V4 method A) | PASS | 0.67 s |
| read 2 | everyone except the thrower in bounds | PASS | ok |
| read 2 | top speed <= 7.5 m/s | PASS | 7.19 m/s (X2@2.93) |
| read 2 | acceleration <= 30.0 m/s2 (warn > 22.0) | WARN | 25.4 (X1@3.3) |
| read 2 | no overlap (>= 0.5 m centre to centre) | PASS | 0.53 m (O1-X1@2.97) |
| read 2 | throw-in: O3 out of bounds until the release | PASS | max y -0.55 m |
| read 2 | throw-in: released within 5 s of the ball at his disposal (owner 0), margin 0.5 s | PASS | 4.27 s |
| read 2 | throw-in: thrower does not move laterally > 1 m before the release (FIBA 17.3.1) | PASS | 0.02 m |
| read 2 | pass lane: ball never within 0.6 m of a defender below 2.65 m | PASS | 0.78 m (X3@4.35) |
| read 2 | O1 open at the catch (nearest defender >= 1.8 m) | PASS | 3.26 m (X1) |
| read 2 | ball owned by O1 after the catch | PASS | O1 |
| read 2 | screen 1 (O5 on X2): O5 stationary while set (1.00-1.78) | PASS | 0.000 m/s |
| read 2 | screen 1 (O5 on X2): set at least one normal step from X2 (>= 1.0 m) | PASS | 1.68 m |
| read 2 | screen 1 (O5 on X2): X2 runs into the screen (<= 1.0 m) | PASS | 0.85 m @ 1.77 |
| read 2 | stagger screen 1 (O4 on X1): O4 stationary while set (1.78-3.30) | PASS | 0.000 m/s |
| read 2 | stagger screen 1 (O4 on X1): set at least one normal step from X1 (>= 1.0 m) | PASS | 5.41 m |
| read 2 | stagger screen 1 (O4 on X1): X1 runs into the screen (<= 1.0 m) | PASS | 0.56 m @ 3.19 |
| read 2 | stagger screen 2 (O5 on X1): O5 stationary while set (3.10-4.20) | PASS | 0.000 m/s |
| read 2 | stagger screen 2 (O5 on X1): set at least one normal step from X1 (>= 1.0 m) | PASS | 3.95 m |
| read 2 | stagger screen 2 (O5 on X1): X1 runs into the screen (<= 1.0 m) | PASS | 0.99 m @ 4.2 |
| read 2 | decision 1: X5 helps on O2's cut (O2 not open in the lane) | PASS | [[1.658, 2.125]] |
| read 2 | STAGGER: O4 set before O1 reaches him (3.06) | PASS | [[1.7, 3.308]] |
| read 2 | STAGGER: O5 set before O1 reaches him (3.71) | PASS | [[3.075, 4.208]] |
| read 2 | decision 2: X5 stays home through the pass | PASS | [[3.0, 4.8]] |
| read 2 | O1 OPEN from the release to the catch | PASS | [[4.05, 5.308]] |
| read 2 | O1 shoots from behind the 3-pt line (6.75 m + feet) | PASS | 7.06 m |
| read 2 | closeout arrives late (nearest defender at the release >= 1.2 m) | PASS | 2.06 m (X1) |
| read 3 | everyone except the thrower in bounds | PASS | ok |
| read 3 | top speed <= 7.5 m/s | PASS | 7.19 m/s (X2@2.93) |
| read 3 | acceleration <= 30.0 m/s2 (warn > 22.0) | WARN | 24.7 (O5@3.07) |
| read 3 | no overlap (>= 0.5 m centre to centre) | PASS | 0.53 m (O1-X1@2.97) |
| read 3 | throw-in: O3 out of bounds until the release | PASS | max y -0.55 m |
| read 3 | throw-in: released within 5 s of the ball at his disposal (owner 0), margin 0.5 s | PASS | 4.18 s |
| read 3 | throw-in: thrower does not move laterally > 1 m before the release (FIBA 17.3.1) | PASS | 0.02 m |
| read 3 | pass lane: ball never within 0.6 m of a defender below 2.65 m | PASS | 0.68 m (X3@4.24) |
| read 3 | O5 open at the catch (nearest defender >= 1.0 m) | PASS | 1.55 m (X1) |
| read 3 | ball owned by O5 after the catch | PASS | O5 |
| read 3 | screen 1 (O5 on X2): O5 stationary while set (1.00-1.78) | PASS | 0.000 m/s |
| read 3 | screen 1 (O5 on X2): set at least one normal step from X2 (>= 1.0 m) | PASS | 1.68 m |
| read 3 | screen 1 (O5 on X2): X2 runs into the screen (<= 1.0 m) | PASS | 0.85 m @ 1.77 |
| read 3 | stagger screen 1 (O4 on X1): O4 stationary while set (1.78-3.30) | PASS | 0.000 m/s |
| read 3 | stagger screen 1 (O4 on X1): set at least one normal step from X1 (>= 1.0 m) | PASS | 5.41 m |
| read 3 | stagger screen 1 (O4 on X1): X1 runs into the screen (<= 1.0 m) | PASS | 0.56 m @ 3.19 |
| read 3 | stagger screen 2 (O5 on X1): O5 stationary while set (3.10-3.72) | PASS | 0.000 m/s |
| read 3 | stagger screen 2 (O5 on X1): set at least one normal step from X1 (>= 1.0 m) | PASS | 3.95 m |
| read 3 | stagger screen 2 (O5 on X1): X1 runs into the screen (<= 9 m) | PASS | 2.78 m @ 3.72 |
| read 3 | decision 1: X5 helps on O2's cut (O2 not open in the lane) | PASS | [[1.658, 2.125]] |
| read 3 | STAGGER: O4 set before O1 reaches him (3.06) | PASS | [[1.7, 3.308]] |
| read 3 | STAGGER: O5 set before O1 reaches him (3.71) | PASS | [[3.075, 3.725]] |
| read 3 | decision 2: X5 SWITCHES onto O1 before the release | PASS | [[3.817, 5.0]] |
| read 3 | O1 covered by the switch at the release (X5 <= 1.6 m) | PASS | 0.90 m |
| read 3 | O5 OPEN from the release to the catch | PASS | [[3.7, 4.8]] |
| read 3 | O5 lays up within 1.5 m of the rim | PASS | 0.97 m |
| read 3 | catch -> release 0.6-0.8 s (gather step + take-off after the catch, FBCV V4 method A) | PASS | 0.67 s |
| branches | read 1 and read 2 draw the same positions before the decision (1.15 s) | PASS | max 0.4 cm (O2) |
| branches | read 2 and read 3 draw the same positions before the decision (3.15 s) | PASS | max 0.1 cm (X1) |
| branches | read 1 and read 3 draw the same positions before the decision (1.15 s) | PASS | max 0.4 cm (O2) |
