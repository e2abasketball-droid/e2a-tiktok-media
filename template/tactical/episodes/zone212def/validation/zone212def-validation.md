# 2-1-2 zone DEFENSE V1: defensive movement + coverage audit

PASS 70 · WARN 0 · FAIL 0


## FORMATION

| | check | value |
|---|---|---|
| PASS | frame 0 reads 2-1-2 (two up / one middle / two low, X1 left, X2 right) | `{"X1": [1.65, 7.05], "X2": [-1.65, 7.05], "X3": [0, 5.35], "X4": [1.95, 2.45], "X5": [-1.95, 2.45]}` |
| PASS | X1 holds his spot during the set (0-4.0 s) | `"max drift 0.000 m"` |
| PASS | X2 holds his spot during the set (0-4.0 s) | `"max drift 0.000 m"` |
| PASS | X3 holds his spot during the set (0-4.0 s) | `"max drift 0.000 m"` |
| PASS | X4 holds his spot during the set (0-4.0 s) | `"max drift 0.000 m"` |
| PASS | X5 holds his spot during the set (0-4.0 s) | `"max drift 0.000 m"` |
| PASS | O1 has the ball during the set | `"holder O1"` |

## X2_HOLD

| | check | value |
|---|---|---|
| PASS | X2 does not move before O1_PASS_RELEASE + 0.15 s | `"first displacement 4.300 s, O1_PASS_RELEASE 4.0 s"` |

## EVENTS

| | check | value |
|---|---|---|
| PASS | X1: every movement onset follows an event (>= 0.15 s) inside a moving state | `"6 onsets [4.27, 6.71, 9.29, 12.57, 14.35, 16.44]; bad []"` |
| PASS | X1: no hold state drifts more than 0.3 m | `"ok"` |
| PASS | X2: every movement onset follows an event (>= 0.15 s) inside a moving state | `"6 onsets [4.26, 6.67, 9.24, 12.56, 14.38, 16.01]; bad []"` |
| PASS | X2: no hold state drifts more than 0.3 m | `"ok"` |
| PASS | X3: every movement onset follows an event (>= 0.15 s) inside a moving state | `"7 onsets [4.27, 6.67, 9.26, 10.79, 12.57, 14.37, 16.0]; bad []"` |
| PASS | X3: no hold state drifts more than 0.3 m | `"ok"` |
| PASS | X4: every movement onset follows an event (>= 0.15 s) inside a moving state | `"6 onsets [4.31, 6.68, 9.3, 12.64, 14.38, 16.34]; bad []"` |
| PASS | X4: no hold state drifts more than 0.3 m | `"ok"` |
| PASS | X5: every movement onset follows an event (>= 0.15 s) inside a moving state | `"6 onsets [4.28, 6.66, 9.3, 12.64, 14.41, 15.98]; bad []"` |
| PASS | X5: no hold state drifts more than 0.3 m | `"ok"` |

## COVERAGE

| | check | value |
|---|---|---|
| PASS | [BALL WING 5.55 s] X2 contains the ball (<= 1.4 m from O2) | `1.17` |
| PASS | [BALL WING 5.55 s] X1 drops to the middle lane / high post (<= 0.9 m from the nail) | `0.57` |
| PASS | [BALL WING 5.55 s] X3 shades to the ball side (x < -0.8) | `-1.35` |
| PASS | [BALL WING 5.55 s] X5 ready for the corner (ball-side low, x < -2.4) | `-2.9` |
| PASS | [BALL WING 5.55 s] X4 protects the rim (<= 1.1 m) | `0.95` |
| PASS | [BALL WING 5.55 s] nobody else within 2.5 m of O2 (one contains, four cover) | `{"X1": 5.93, "X3": 4.56, "X4": 7.5, "X5": 5.17}` |
| PASS | [BALL CORNER 7.80 s] X5 closes out on O4 (<= 1.3 m) | `1.09` |
| PASS | [BALL CORNER 7.80 s] X5 protects the baseline (not above O4 by > 0.6 m: no straight line drive past the baseline side) | `0.4` |
| PASS | [BALL CORNER 7.80 s] X3 in front of the ball-side low post (<= 1.0 m from the right block) | `0.48` |
| PASS | [BALL CORNER 7.80 s] X4 stays at the rim (<= 1.2 m) | `0.76` |
| PASS | [BALL CORNER 7.80 s] X2 at the elbow / return lane (<= 1.0 m from the right elbow) | `0.74` |
| PASS | [BALL CORNER 7.80 s] X1 covers the high post (<= 0.8 m from the free-throw line middle) | `0.6` |
| PASS | [BALL CORNER 7.80 s] X3 is not a second trapper (> 2.5 m from O4) | `3.8` |
| PASS | [CUTTER ON THE BLOCK 8.10 s] X3 fronts O5: between the ball and O5 (0.5 < u < 1), <= 0.9 m off the passing line | `{"u": 0.66, "off": 0.75}` |
| PASS | [CUTTER ON THE BLOCK 8.10 s] no pass to O5 is thrown | `"none"` |
| PASS | [HIGH-POST FLASH 11.36 s] O3 is at the high post (<= 0.9 m from the free-throw line middle) | `0.57` |
| PASS | [HIGH-POST FLASH 11.36 s] X3 denies: on the ball side of O3 (0.6 < u < 1), <= 0.6 m off the lane | `{"u": 0.87, "off": 0.4}` |
| PASS | [HIGH-POST FLASH 11.36 s] X3 is in a denial posture (trap arms in the lane) | `"trap"` |
| PASS | [HIGH-POST FLASH 11.36 s] no pass to O3 at the high post; no fake steal (ball stays with O2) | `"O2"` |
| PASS | [BALL TOP 13.45 s] X2 steps out to O1 (<= 1.7 m) | `1.66` |
| PASS | [BALL TOP 13.45 s] X1 recovered to his side (x > 1.2) | `1.75` |
| PASS | [BALL TOP 13.45 s] X3 back at the high post (<= 0.7 m) | `0.1` |
| PASS | [BALL TOP 13.45 s] X4 / X5 back on the blocks | `"ok"` |
| PASS | [LEFT WING CLOSEOUT 15.75 s] X1 arrives (<= 1.3 m from O3 at the release) | `1.2` |
| PASS | [LEFT WING CLOSEOUT 15.75 s] controlled: a real closeout (peak > 2.5 m/s in the last 1.6 s) that has stopped (< 0.6 m/s) at the release | `[2.18, 1.29, 0.48, 0.03, 0.0, 0.0, 0.0]` |
| PASS | [LEFT WING CLOSEOUT 15.75 s] X1 never runs past O3 (always between O3 and the rim) | `"ok"` |
| PASS | [LEFT WING CLOSEOUT 15.75 s] X5 is the rim helper (<= 1.1 m) | `0.88` |
| PASS | [LEFT WING CLOSEOUT 15.75 s] O3 shoots from behind the arc | `7.48` |
| PASS | [BOX-OUT 17.40 s] X5 boxes out O5: contact distance 0.55-0.95 m, X5 closer to the rim | `{"dist": 0.72, "x_rim": 1.45, "o_rim": 2.12}` |
| PASS | [BOX-OUT 17.40 s] X2 boxes out O2: contact distance 0.55-0.95 m, X2 closer to the rim | `{"dist": 0.59, "x_rim": 3.67, "o_rim": 4.26}` |
| PASS | [BOX-OUT 17.40 s] X3 boxes out O1: contact distance 0.55-0.95 m, X3 closer to the rim | `{"dist": 0.69, "x_rim": 4.81, "o_rim": 5.49}` |
| PASS | [BOX-OUT 17.40 s] X1 boxes out O3: contact distance 0.55-0.95 m, X1 closer to the rim | `{"dist": 0.66, "x_rim": 6.34, "o_rim": 7.0}` |
| PASS | [REBOUND 17.65 s] X4 (the free defender in his area) secures it | `"X4"` |
| PASS | [REBOUND 17.65 s] the ball is caught above the shoulders (z >= 1.5 m) close to X4 (<= 0.75 m) | `{"z": 1.72, "dist": 0.65}` |
| PASS | [REBOUND 17.65 s] no offensive player closer to the ball than X4 at the catch | `"ok"` |
| PASS | [REBOUND 17.65 s] the ball never touched the floor before the catch | `1.77` |

## CALLS

| | check | value |
|---|---|---|
| PASS | BALL! by X2 at 4.8 s is real: X2 is on the catch: he has the ball | `"ok"` |
| PASS | CUTTER! by X4 at 7.7 s is real: O5 cuts along the baseline in front of X4 | `"ok"` |
| PASS | HELP! by X5 at 14.9 s is real: ball on the left wing: X5 is the helper at the rim | `"ok"` |
| PASS | SHOT! by X1 at 15.77 s is real: the shot leaves O3's hands | `"ok"` |

## KINEMATICS

| | check | value |
|---|---|---|
| PASS | X1: max speed <= 5.6 m/s, max |accel| <= 9.5 m/s^2 | `"v 3.58 m/s, a 8.99 m/s^2 @ 7.35 s"` |
| PASS | X2: max speed <= 5.6 m/s, max |accel| <= 9.5 m/s^2 | `"v 4.29 m/s, a 9.06 m/s^2 @ 17.00 s"` |
| PASS | X3: max speed <= 5.6 m/s, max |accel| <= 9.5 m/s^2 | `"v 4.40 m/s, a 9.10 m/s^2 @ 6.90 s"` |
| PASS | X4: max speed <= 5.6 m/s, max |accel| <= 9.5 m/s^2 | `"v 2.90 m/s, a 8.99 m/s^2 @ 16.50 s"` |
| PASS | X5: max speed <= 5.6 m/s, max |accel| <= 9.5 m/s^2 | `"v 3.99 m/s, a 8.99 m/s^2 @ 10.25 s"` |
| PASS | O1: max speed <= 7.0 m/s, max |accel| <= 9.5 m/s^2 | `"v 3.27 m/s, a 7.99 m/s^2 @ 16.95 s"` |
| PASS | O2: max speed <= 7.0 m/s, max |accel| <= 9.5 m/s^2 | `"v 4.04 m/s, a 8.02 m/s^2 @ 17.15 s"` |
| PASS | O3: max speed <= 7.0 m/s, max |accel| <= 9.5 m/s^2 | `"v 5.03 m/s, a 8.06 m/s^2 @ 12.35 s"` |
| PASS | O4: max speed <= 7.0 m/s, max |accel| <= 9.5 m/s^2 | `"v 0.00 m/s, a 0.00 m/s^2 @ 0.00 s"` |
| PASS | O5: max speed <= 7.0 m/s, max |accel| <= 9.5 m/s^2 | `"v 5.41 m/s, a 7.97 m/s^2 @ 16.15 s"` |
| PASS | no two bodies closer than 0.55 m (no interpenetration) | `"min 0.59 m O2-X2 @ 17.47 s"` |
| PASS | ball continuity: no frame-to-frame jump > 0.2 m at 120 fps (24 m/s) | `"max 0.092 m @ 14.800 s"` |
