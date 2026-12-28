# Motion validation: zone212v2-dump

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| elbow_limit | 2 |
| gaze_off_ball | 2 |
| leg_overreach | 5 |
| pelvis_pop | 3 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 2.14 | 19.9 @ 0.6 | 8 | 0.012 | 0 | None | 62.5 | 277.0 | None |
| O2 | 1.68 | 19.6 @ 1.3667 | 5 | 0.002 | 0 | None | 58.3 | 268.0 | None |
| O3 | 0.0 | 0.8 @ 1.8667 | 2 | 0.0 | 0 | None | 62.5 | 58.0 | None |
| O4 | 0.86 | 11.0 @ 2.6 | 3 | 0.003 | 0 | None | 78.6 | 275.0 | None |
| O5 | 5.08 | 71.3 @ 3.7667 | 7 | 0.007 | 1 | 70.3 | 60.7 | 257.0 | 1.36 |
| X1 | 0.68 | 26.3 @ 0.6167 | 7 | 0.005 | 0 | None | 74.8 | 154.0 | None |
| X2 | 2.89 | 30.6 @ 2 | 5 | 0.009 | 2 | 57.2 | 78.2 | 350.0 | 3.0 |
| X3 | 0.9 | 33.9 @ 0.7 | 8 | 0.007 | 0 | None | 76.8 | 269.0 | None |
| X4 | 2.23 | 122.0 @ 2.6667 | 6 | 0.008 | 1 | None | 77.0 | 338.0 | 6.32 |
| X5 | 4.22 | 28.6 @ 2 | 9 | 0.013 | 3 | 71.6 | 80.0 | 287.0 | 3.67 |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| -0.6 |  | O5 | elbow_limit | 161.038 |  |
| -0.6 |  | X4 | elbow_limit | 161.907 |  |
| 1.333 |  | O2 | gaze_off_ball | 58.196 | before the catch |
| 1.35 |  | X2 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 1.367 |  | X5 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.917 |  | O5 | gaze_off_ball | 91.075 | before the catch |
| 2.067 |  | X4 | pelvis_pop | 122.049 | 1 frames |
| 2.067 |  | X4 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 2.2 |  | X4 | pelvis_pop | 69.497 | 1 frames |
| 3.117 |  | X5 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 3.167 |  | O5 | pelvis_pop | 71.26 | 1 frames |
| 3.3 |  | O5 | leg_overreach | 0.994 | 1 frames, root outruns the stride |
