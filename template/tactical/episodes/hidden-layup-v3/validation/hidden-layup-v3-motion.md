# Motion validation: hidden-layup-v3

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| foot_slide | 2 |
| knee_limit | 2 |
| leg_overreach | 14 |
| out_of_bounds | 1 |
| pelvis_low | 2 |
| pelvis_pop | 7 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 4.99 | 18.5 @ 2.4333 | 12 | 0.009 | 3 | 71.4 | 58.0 | 350.0 | 3.83 |
| O2 | 5.18 | 16.5 @ 3.5833 | 9 | 0.002 | 0 | 68.9 | 54.2 | 271.0 | 4.39 |
| O3 | 2.99 | 22.8 @ 4.75 | 7 | 0.009 | 1 | 65.0 | 70.5 | 378.0 | 3.87 |
| O4 | 5.3 | 65.5 @ 5.7667 | 18 | 0.002 | 0 | 72.3 | 65.7 | 291.0 | 4.19 |
| O5 | 3.96 | 180.0 @ 2.1333 | 11 | 0.011 | 3 | 58.5 | 58.5 | 373.0 | 2.45 |
| X1 | 4.57 | 64.0 @ 2.5333 | 11 | 0.012 | 4 | 67.9 | 81.2 | 347.0 | 3.46 |
| X2 | 4.93 | 185.8 @ 5.8167 | 10 | 0.009 | 1 | 70.8 | 70.9 | 276.0 | 4.29 |
| X3 | 3.12 | 31.4 @ 4.8167 | 10 | 0.003 | 0 | 63.4 | 80.8 | 379.0 | 3.87 |
| X4 | 3.89 | 232.3 @ 1.2167 | 13 | 0.035 | 7 | 60.6 | 66.0 | 313.0 | 2.22 |
| X5 | 3.04 | 25.6 @ 4.6333 | 11 | 0.011 | 1 | 58.5 | 74.3 | 268.0 | 3.16 |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| -1.2 |  | O3 | out_of_bounds | 309 |  |
| -1.2 |  | X2 | knee_limit | 154.302 |  |
| -1.2 |  | X4 | foot_slide | 0.035 | R toe 0.00-1.35 |
| -1.2 |  | X4 | foot_slide | 0.031 | R heel 0.00-1.35 |
| -1.2 |  | X4 | knee_limit | 171.582 |  |
| -0.067 |  | X4 | pelvis_low | 0.091 | 27 frames, pelvis/leg |
| -0.017 |  | X4 | pelvis_pop | 232.256 | 4 frames |
| 0.083 |  | X4 | leg_overreach | 0.999 | 4 frames, root outruns the stride |
| 0.117 |  | X1 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 0.15 |  | O1 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 0.267 |  | X4 | pelvis_pop | 88.579 | 3 frames |
| 0.417 |  | X4 | pelvis_pop | 193.698 | 2 frames |
| 0.917 |  | O5 | pelvis_pop | 180.009 | 2 frames |
| 0.933 |  | O5 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.05 |  | X5 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.083 |  | O1 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.217 |  | X2 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.317 |  | X1 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 1.333 |  | X1 | pelvis_pop | 64.029 | 1 frames |
| 1.517 |  | O5 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 3.417 |  | X4 | leg_overreach | 0.996 | 1 frames, root outruns the stride |
| 3.8 |  | X4 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 3.85 |  | O3 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 3.917 |  | O5 | leg_overreach | 0.997 | 1 frames, root outruns the stride |
| 4.2 |  | X4 | leg_overreach | 0.998 | 1 frames, root outruns the stride |
| 4.383 |  | X2 | pelvis_low | 0.09 | 62 frames, pelvis/leg |
| 4.55 |  | O4 | pelvis_pop | 65.53 | 2 frames |
| 4.6 |  | X2 | pelvis_pop | 185.762 | 2 frames |
