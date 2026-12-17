# Motion validation: hidden-layup

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| foot_slide | 1 |
| knee_limit | 1 |
| leg_overreach | 12 |
| out_of_bounds | 1 |
| pelvis_low | 2 |
| pelvis_pop | 5 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 4.99 | 23.7 @ 2.1333 | 13 | 0.005 | 1 | 73.5 | 59.0 | 318.0 | 3.83 |
| O2 | 5.18 | 16.3 @ 3.5833 | 9 | 0.002 | 0 | 68.9 | 54.2 | 270.0 | 4.39 |
| O3 | 2.99 | 19.9 @ 5.0167 | 7 | 0.008 | 1 | 60.8 | 70.4 | 380.0 | 3.87 |
| O4 | 4.83 | 183.4 @ 1.05 | 16 | 0.005 | 1 | 72.6 | 66.0 | 354.0 | 3.56 |
| O5 | 3.72 | 15.7 @ 5.1667 | 9 | 0.012 | 1 | 65.3 | 61.4 | 272.0 | 3.12 |
| X1 | 4.57 | 48.4 @ 2.4167 | 11 | 0.018 | 4 | 67.5 | 81.4 | 339.0 | 3.46 |
| X2 | 4.93 | 178.6 @ 5.8167 | 10 | 0.009 | 1 | 70.8 | 70.9 | 276.0 | 4.29 |
| X3 | 3.12 | 19.9 @ 4.4167 | 10 | 0.009 | 0 | 58.9 | 80.7 | 377.0 | 3.87 |
| X4 | 3.09 | 159.5 @ 1.3833 | 12 | 0.024 | 4 | 58.9 | 69.7 | 312.0 | 3.27 |
| X5 | 2.6 | 25.8 @ 3.6833 | 12 | 0.01 | 2 | 55.6 | 72.5 | 281.0 | 2.07 |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| -1.2 |  | O3 | out_of_bounds | 305 |  |
| -1.2 |  | X2 | knee_limit | 154.347 |  |
| -1.2 |  | X4 | foot_slide | 0.024 | R toe 0.00-1.40 |
| -0.167 |  | O4 | pelvis_pop | 183.371 | 2 frames |
| -0.15 |  | O4 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 0.117 |  | X1 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 0.117 |  | X4 | pelvis_low | 0.568 | 6 frames, pelvis/leg |
| 0.167 |  | X4 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 0.183 |  | X4 | pelvis_pop | 159.497 | 1 frames |
| 0.3 |  | X4 | pelvis_pop | 110.69 | 2 frames |
| 0.883 |  | O5 | leg_overreach | 0.99 | 1 frames, root outruns the stride |
| 0.933 |  | O1 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.067 |  | X5 | leg_overreach | 0.994 | 1 frames, root outruns the stride |
| 1.2 |  | X1 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 1.217 |  | X2 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 2.2 |  | X4 | leg_overreach | 0.993 | 1 frames, root outruns the stride |
| 3.133 |  | X5 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 3.667 |  | X4 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 3.783 |  | O3 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 4.383 |  | X2 | pelvis_low | 0.09 | 62 frames, pelvis/leg |
| 4.533 |  | O4 | pelvis_pop | 100.097 | 2 frames |
| 4.617 |  | X2 | pelvis_pop | 178.563 | 1 frames |
