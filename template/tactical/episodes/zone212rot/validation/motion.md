# Motion validation: zone212rot

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| ball_teleport | 1 |
| foot_slide | 12 |
| leg_overreach | 2 |
| palm_gap | 1 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 0.0 | 9.4 @ 4.8833 | 2 | 0.0 | 0 | None | 56.9 | 269.0 | None |
| O2 | 0.0 | 9.7 @ 1.5333 | 8 | 0.014 | 0 | None | 58.3 | 268.0 | None |
| O3 | 0.0 | 9.0 @ 8.2167 | 9 | 0.039 | 0 | None | 65.7 | 276.0 | None |
| O4 | 0.0 | 9.0 @ 2.6333 | 10 | 0.039 | 0 | None | 63.2 | 270.0 | None |
| O5 | 0.0 | 9.0 @ 11.9667 | 10 | 0.02 | 0 | None | 61.9 | 268.0 | None |
| X1 | 5.81 | 25.9 @ 20.0167 | 49 | 0.018 | 1 | 80.1 | 82.0 | 409.0 | 5.08 |
| X2 | 5.81 | 27.8 @ 9.0667 | 66 | 0.015 | 1 | 77.0 | 79.5 | 364.0 | 5.57 |
| X3 | 5.41 | 20.2 @ 15.6 | 45 | 0.022 | 0 | 78.1 | 83.3 | 350.0 | 5.09 |
| X4 | 5.32 | 20.3 @ 13.1833 | 27 | 0.028 | 0 | 78.1 | 82.7 | 343.0 | 5.78 |
| X5 | 5.4 | 25.2 @ 20.0167 | 35 | 0.022 | 0 | 78.5 | 80.3 | 350.0 | 3.8 |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| 0.0 |  | X3 | foot_slide | 0.022 | L toe 0.00-1.05 |
| 2.733 |  | O3 | foot_slide | 0.036 | L toe 2.73-9.30 |
| 2.783 |  | X4 | foot_slide | 0.024 | R toe 2.78-5.48 |
| 2.867 |  | O5 | foot_slide | 0.02 | L toe 2.87-6.87 |
| 5.383 |  | X4 | foot_slide | 0.028 | L toe 5.38-7.70 |
| 6.967 |  | O5 | foot_slide | 0.02 | L toe 6.97-13.65 |
| 7.5 |  | X5 | foot_slide | 0.022 | R toe 7.50-9.82 |
| 9.0 |  | O4 | foot_slide | 0.039 | L toe 9.00-13.18 |
| 9.0 |  | X2 | leg_overreach | 0.99 | 1 frames, root outruns the stride |
| 9.1 |  | X1 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 9.333 |  | X4 | foot_slide | 0.021 | R toe 9.33-10.33 |
| 11.433 |  | O3 | foot_slide | 0.039 | R toe 11.43-15.27 |
| 13.483 |  | X4 | foot_slide | 0.023 | R toe 13.48-15.52 |
| 15.617 |  | X4 | foot_slide | 0.026 | R toe 15.62-16.90 |
| 20.033 |  | ball | ball_teleport | 0.852 |  |
| 20.033 |  | O1 | palm_gap | 0.68 | 1 frames |
