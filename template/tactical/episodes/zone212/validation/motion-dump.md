# Motion validation: zone212-dump

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| elbow_limit | 4 |
| gaze_off_ball | 1 |
| leg_overreach | 6 |
| pelvis_pop | 2 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 3.09 | 18.4 @ 1.6833 | 9 | 0.004 | 0 | 59.2 | 60.6 | 271.0 | 4.71 |
| O2 | 1.51 | 18.0 @ 1.2833 | 6 | 0.005 | 0 | None | 57.5 | 266.0 | None |
| O3 | 0.06 | 2.0 @ 1.1167 | 2 | 0.0 | 0 | None | 62.8 | 54.0 | None |
| O4 | 1.1 | 14.6 @ 0.9667 | 5 | 0.013 | 0 | None | 67.8 | 285.0 | None |
| O5 | 5.1 | 71.0 @ 3.5167 | 7 | 0.007 | 1 | 70.3 | 59.7 | 252.0 | 1.33 |
| X1 | 0.77 | 35.7 @ 0.1 | 8 | 0.005 | 0 | None | 70.5 | 280.0 | None |
| X2 | 2.5 | 30.3 @ 0.0167 | 8 | 0.016 | 3 | None | 71.8 | 275.0 | 1.67 |
| X3 | 0.9 | 35.3 @ 0.1 | 9 | 0.01 | 0 | None | 70.2 | 270.0 | None |
| X4 | 2.25 | 30.0 @ 1.3333 | 8 | 0.005 | 1 | None | 74.7 | 345.0 | 6.32 |
| X5 | 4.69 | 202.2 @ 1.7833 | 9 | 0.005 | 2 | 66.0 | 77.8 | 288.0 | 3.12 |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| -0.6 |  | O1 | elbow_limit | 165.089 |  |
| -0.6 |  | O2 | elbow_limit | 167.763 |  |
| -0.6 |  | O5 | elbow_limit | 160.137 |  |
| -0.6 |  | X4 | elbow_limit | 161.802 |  |
| 0.3 |  | X2 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 1.067 |  | O2 | gaze_off_ball | 51.596 | before the catch |
| 1.167 |  | X5 | leg_overreach | 0.998 | 1 frames, root outruns the stride |
| 1.183 |  | X5 | pelvis_pop | 202.161 | 2 frames |
| 1.733 |  | X2 | leg_overreach | 0.997 | 1 frames, root outruns the stride |
| 1.75 |  | X4 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.75 |  | X5 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 2.917 |  | O5 | pelvis_pop | 70.953 | 1 frames |
| 3.05 |  | O5 | leg_overreach | 0.994 | 1 frames, root outruns the stride |
