# Motion validation: z131iq-inside

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| elbow_limit | 2 |
| gaze_off_ball | 1 |
| leg_overreach | 6 |
| pelvis_pop | 2 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 2.15 | 15.2 @ 0.4 | 9 | 0.002 | 0 | None | 55.3 | 270.0 | 0.0 |
| O2 | 6.54 | 16.8 @ 1.1167 | 15 | 0.002 | 0 | 76.8 | 58.2 | 314.0 | 4.49 |
| O3 | 0.72 | 9.5 @ 0.3667 | 6 | 0.009 | 0 | None | 68.7 | 268.0 | None |
| O4 | 0.57 | 9.3 @ 3.35 | 5 | 0.013 | 0 | None | 59.1 | 306.0 | None |
| O5 | 2.76 | 93.7 @ 5.45 | 9 | 0.001 | 0 | None | 67.0 | 274.0 | 3.16 |
| X1 | 5.97 | 30.4 @ 4.0667 | 13 | 0.009 | 1 | 73.6 | 78.0 | 350.0 | 3.85 |
| X2 | 5.16 | 30.5 @ 1.2833 | 13 | 0.01 | 2 | 68.2 | 73.3 | 339.0 | 3.08 |
| X3 | 2.03 | 73.4 @ 2.05 | 8 | 0.008 | 1 | None | 68.8 | 304.0 | None |
| X4 | 3.51 | 35.1 @ 1.3 | 10 | 0.017 | 2 | 60.8 | 64.7 | 297.0 | 2.57 |
| X5 | 5.73 | 34.2 @ 4.5833 | 18 | 0.008 | 1 | 71.7 | 59.0 | 378.0 | 3.35 |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| -0.6 |  | O5 | elbow_limit | 161.454 |  |
| -0.6 |  | X2 | elbow_limit | 160.982 |  |
| 0.5 |  | X5 | leg_overreach | 0.986 | 1 frames, root outruns the stride |
| 0.617 |  | X4 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 1.117 |  | O3 | gaze_off_ball | 109.382 | before the catch |
| 1.3 |  | X1 | leg_overreach | 0.997 | 1 frames, root outruns the stride |
| 1.417 |  | X2 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.45 |  | X3 | pelvis_pop | 73.444 | 1 frames |
| 1.45 |  | X3 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.783 |  | X2 | leg_overreach | 0.994 | 1 frames, root outruns the stride |
| 4.85 |  | O5 | pelvis_pop | 93.718 | 1 frames |
