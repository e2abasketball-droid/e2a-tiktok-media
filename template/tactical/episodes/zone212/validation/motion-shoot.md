# Motion validation: zone212-shoot

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| elbow_limit | 2 |
| leg_overreach | 1 |
| pelvis_low | 1 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 3.09 | 18.4 @ 1.6833 | 9 | 0.004 | 0 | 59.2 | 60.4 | 271.0 | 4.71 |
| O2 | 1.51 | 23.4 @ 2.45 | 8 | 0.005 | 0 | None | 57.3 | 269.0 | None |
| O3 | 0.06 | 2.0 @ 1.1167 | 2 | 0.0 | 0 | None | 63.1 | 54.0 | None |
| O4 | 0.44 | 14.6 @ 0.9667 | 4 | 0.013 | 0 | None | 61.8 | 285.0 | None |
| O5 | 1.75 | 15.6 @ 3.0667 | 4 | 0.001 | 0 | None | 55.8 | 270.0 | None |
| X1 | 0.79 | 35.7 @ 0.1 | 9 | 0.007 | 0 | None | 76.0 | 270.0 | None |
| X2 | 5.92 | 30.3 @ 0.0167 | 11 | 0.015 | 2 | 71.7 | 67.4 | 275.0 | 4.0 |
| X3 | 1.42 | 35.3 @ 0.1 | 9 | 0.009 | 0 | None | 70.5 | 260.0 | None |
| X4 | 1.03 | 56.5 @ 1.45 | 8 | 0.009 | 0 | None | 71.5 | 265.0 | None |
| X5 | 1.46 | 43.4 @ 1.9333 | 5 | 0.003 | 0 | None | 77.3 | 345.0 | None |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| -0.6 |  | O1 | elbow_limit | 165.362 |  |
| -0.6 |  | X2 | elbow_limit | 161.617 |  |
| 0.3 |  | X2 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 0.833 |  | X4 | pelvis_low | 0.618 | 2 frames, pelvis/leg |
