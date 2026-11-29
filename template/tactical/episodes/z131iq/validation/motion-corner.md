# Motion validation: z131iq-corner

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| elbow_limit | 1 |
| gaze_off_ball | 1 |
| leg_overreach | 7 |
| palm_gap | 1 |
| pelvis_pop | 2 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 2.15 | 15.2 @ 0.4 | 9 | 0.002 | 0 | None | 55.1 | 270.0 | 0.0 |
| O2 | 6.54 | 24.1 @ 4.55 | 17 | 0.002 | 0 | 78.0 | 58.2 | 271.0 | 4.49 |
| O3 | 0.72 | 9.5 @ 0.3667 | 6 | 0.009 | 0 | None | 66.3 | 268.0 | None |
| O4 | 0.57 | 9.1 @ 0.7 | 4 | 0.005 | 0 | None | 58.7 | 306.0 | None |
| O5 | 2.09 | 28.2 @ 3.5167 | 5 | 0.007 | 0 | None | 71.8 | 364.0 | None |
| X1 | 5.97 | 63.3 @ 1.9167 | 13 | 0.018 | 4 | 72.0 | 79.0 | 350.0 | 3.85 |
| X2 | 3.49 | 30.9 @ 4.4833 | 10 | 0.015 | 2 | 59.5 | 75.2 | 339.0 | 1.76 |
| X3 | 2.03 | 73.4 @ 2.05 | 7 | 0.011 | 1 | None | 72.0 | 303.0 | None |
| X4 | 4.47 | 35.1 @ 1.3 | 14 | 0.017 | 2 | 66.0 | 76.8 | 353.0 | 3.21 |
| X5 | 5.64 | 29.9 @ 0.0167 | 17 | 0.004 | 1 | 69.6 | 65.3 | 378.0 | 3.67 |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| -0.6 |  | X5 | elbow_limit | 160.877 |  |
| 0.5 |  | X5 | leg_overreach | 0.986 | 1 frames, root outruns the stride |
| 0.617 |  | X4 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 1.117 |  | O3 | gaze_off_ball | 109.382 | before the catch |
| 1.3 |  | X1 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 1.317 |  | X1 | pelvis_pop | 63.292 | 1 frames |
| 1.417 |  | X2 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.45 |  | X3 | pelvis_pop | 73.444 | 1 frames |
| 1.45 |  | X3 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.783 |  | X2 | leg_overreach | 0.994 | 1 frames, root outruns the stride |
| 2.383 |  | X1 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 2.75 |  | O3 | palm_gap | 0.112 | 1 frames |
