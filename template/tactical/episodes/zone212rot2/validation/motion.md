# Motion validation: zone212rot2

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| ball_teleport | 1 |
| foot_slide | 9 |
| leg_overreach | 5 |
| palm_gap | 1 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 0.0 | 9.0 @ 0.8667 | 2 | 0.0 | 0 | None | 57.5 | 269.0 | None |
| O2 | 0.0 | 9.1 @ 7.3667 | 10 | 0.027 | 0 | None | 58.1 | 269.0 | None |
| O3 | 0.0 | 9.0 @ 12.6167 | 11 | 0.021 | 0 | None | 65.8 | 274.0 | None |
| O4 | 0.0 | 9.1 @ 17.7167 | 12 | 0.017 | 0 | None | 63.0 | 269.0 | None |
| O5 | 0.0 | 9.0 @ 14.3167 | 11 | 0.032 | 0 | None | 60.3 | 268.0 | None |
| X1 | 5.81 | 24.9 @ 2.2833 | 52 | 0.026 | 1 | 80.5 | 83.3 | 377.0 | 4.85 |
| X2 | 5.81 | 29.3 @ 4.8333 | 59 | 0.031 | 5 | 76.3 | 80.0 | 350.0 | 5.0 |
| X3 | 5.41 | 19.6 @ 17.5667 | 47 | 0.016 | 0 | 77.7 | 82.9 | 348.0 | 4.88 |
| X4 | 5.32 | 23.8 @ 14.15 | 28 | 0.022 | 0 | 78.0 | 81.7 | 351.0 | 5.78 |
| X5 | 5.4 | 23.1 @ 18.7833 | 42 | 0.025 | 0 | 78.7 | 81.3 | 326.0 | 4.88 |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| 3.067 |  | X2 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 3.183 |  | X5 | foot_slide | 0.025 | L toe 4.38-6.37 |
| 3.35 |  | O2 | foot_slide | 0.027 | L toe 4.55-10.50 |
| 3.633 |  | O5 | foot_slide | 0.032 | R toe 4.83-9.20 |
| 5.833 |  | X2 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 5.95 |  | O3 | foot_slide | 0.02 | L toe 7.15-12.97 |
| 7.933 |  | X4 | foot_slide | 0.022 | L toe 9.13-9.98 |
| 8.883 |  | X2 | foot_slide | 0.02 | R toe 10.08-10.82 |
| 9.517 |  | X1 | foot_slide | 0.026 | R toe 10.72-12.98 |
| 9.717 |  | X2 | foot_slide | 0.031 | R toe 10.92-12.83 |
| 11.883 |  | O3 | foot_slide | 0.021 | L toe 13.08-17.28 |
| 12.183 |  | X2 | leg_overreach | 0.996 | 1 frames, root outruns the stride |
| 12.283 |  | X1 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 16.133 |  | X2 | leg_overreach | 0.997 | 1 frames, root outruns the stride |
| 19.883 |  | ball | ball_teleport | 0.852 |  |
| 19.883 |  | O1 | palm_gap | 0.678 | 1 frames |
