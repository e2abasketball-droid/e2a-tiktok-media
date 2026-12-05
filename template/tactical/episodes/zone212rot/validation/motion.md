# Motion validation: zone212rot

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| ball_teleport | 1 |
| floaty_run | 1 |
| foot_slide | 10 |
| leg_overreach | 5 |
| palm_gap | 3 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 0.0 | 9.4 @ 5.1833 | 2 | 0.0 | 0 | None | 57.2 | 269.0 | None |
| O2 | 0.0 | 9.2 @ 4.1667 | 8 | 0.056 | 0 | None | 57.4 | 270.0 | None |
| O3 | 0.0 | 9.0 @ 7.3667 | 9 | 0.022 | 0 | None | 65.8 | 275.0 | None |
| O4 | 0.0 | 9.0 @ 3.2167 | 9 | 0.03 | 0 | None | 62.8 | 268.0 | None |
| O5 | 0.0 | 9.0 @ 9.9667 | 10 | 0.025 | 0 | None | 61.1 | 268.0 | None |
| X1 | 5.81 | 26.7 @ 4.0333 | 48 | 0.018 | 1 | 80.0 | 80.6 | 408.0 | 5.06 |
| X2 | 5.81 | 36.6 @ 4.3 | 64 | 0.018 | 3 | 77.1 | 75.9 | 407.0 | 5.23 |
| X3 | 5.41 | 20.1 @ 12.75 | 44 | 0.018 | 1 | 77.8 | 82.2 | 352.0 | 4.45 |
| X4 | 5.32 | 20.3 @ 11.1833 | 26 | 0.03 | 0 | 77.9 | 82.6 | 341.0 | 5.78 |
| X5 | 5.4 | 20.8 @ 12.6833 | 33 | 0.019 | 0 | 78.2 | 80.7 | 286.0 | 4.18 |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| 0.0 |  | O2 | foot_slide | 0.022 | L toe 0.00-2.70 |
| 0.583 |  | X4 | foot_slide | 0.023 | R toe 0.58-2.68 |
| 2.733 |  | O3 | foot_slide | 0.022 | L toe 2.73-7.05 |
| 2.783 |  | X4 | foot_slide | 0.03 | R toe 2.78-4.83 |
| 2.8 |  | O2 | foot_slide | 0.056 | L toe 2.80-7.22 |
| 2.867 |  | O5 | foot_slide | 0.023 | L toe 2.87-6.87 |
| 2.95 |  | X2 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 4.05 |  | O2 | palm_gap | 0.077 | 1 frames |
| 4.35 |  | X2 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 4.95 |  | X4 | foot_slide | 0.025 | R toe 4.95-5.75 |
| 5.15 |  | O1 | palm_gap | 0.076 | 1 frames |
| 6.45 |  | X3 | leg_overreach | 0.987 | 1 frames, root outruns the stride |
| 6.5 |  | X2 | floaty_run | 0.015 | pelvis bob (m) in 0.5 s at > 3 m/s |
| 6.967 |  | O5 | foot_slide | 0.024 | L toe 6.97-11.18 |
| 7.333 |  | O4 | foot_slide | 0.03 | L toe 7.33-11.37 |
| 8.217 |  | X1 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 9.3 |  | O5 | foot_slide | 0.025 | R toe 9.30-13.20 |
| 12.55 |  | X2 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 16.8 |  | ball | ball_teleport | 0.852 |  |
| 16.8 |  | O1 | palm_gap | 0.678 | 1 frames |
