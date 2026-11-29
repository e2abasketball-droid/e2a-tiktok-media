# Motion validation: hidden-layup-v4-b

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| foot_slide | 2 |
| knee_limit | 2 |
| leg_overreach | 16 |
| out_of_bounds | 1 |
| pelvis_low | 2 |
| pelvis_pop | 7 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 4.99 | 18.5 @ 2.4333 | 12 | 0.009 | 3 | 71.4 | 58.0 | 350.0 | 3.83 |
| O2 | 5.18 | 16.5 @ 3.5833 | 9 | 0.002 | 0 | 68.9 | 54.2 | 271.0 | 4.39 |
| O3 | 2.99 | 22.1 @ 4.75 | 7 | 0.009 | 1 | 65.0 | 70.6 | 381.0 | 3.87 |
| O4 | 5.39 | 18.9 @ 1.1167 | 15 | 0.005 | 1 | 68.5 | 64.1 | 291.0 | 3.36 |
| O5 | 3.96 | 171.4 @ 2.1333 | 11 | 0.007 | 3 | 59.3 | 58.9 | 285.0 | 2.78 |
| X1 | 4.57 | 64.0 @ 2.5333 | 11 | 0.012 | 4 | 67.9 | 81.2 | 347.0 | 3.46 |
| X2 | 4.93 | 231.1 @ 5.8 | 10 | 0.009 | 1 | 70.8 | 70.9 | 276.0 | 4.29 |
| X3 | 2.97 | 26.4 @ 4.8167 | 11 | 0.006 | 1 | 61.1 | 73.4 | 380.0 | 4.0 |
| X4 | 3.81 | 232.3 @ 1.2167 | 12 | 0.035 | 6 | 58.7 | 69.6 | 320.0 | 1.79 |
| X5 | 2.66 | 27.8 @ 3.6 | 13 | 0.019 | 2 | None | 74.9 | 366.0 | 3.93 |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| -1.2 |  | O3 | out_of_bounds | 309 |  |
| -1.2 |  | X2 | knee_limit | 154.861 |  |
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
| 0.917 |  | O5 | pelvis_pop | 171.37 | 2 frames |
| 0.933 |  | O5 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.05 |  | X5 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.083 |  | O1 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.217 |  | X2 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.317 |  | X1 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 1.333 |  | X1 | pelvis_pop | 64.029 | 1 frames |
| 1.517 |  | O5 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 2.533 |  | O4 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 2.783 |  | X5 | leg_overreach | 0.987 | 1 frames, root outruns the stride |
| 3.7 |  | X4 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 3.85 |  | O3 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 3.867 |  | X3 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 4.183 |  | X4 | leg_overreach | 0.998 | 1 frames, root outruns the stride |
| 4.383 |  | X2 | pelvis_low | 0.09 | 62 frames, pelvis/leg |
| 4.45 |  | O5 | pelvis_pop | 85.7 | 1 frames |
| 4.583 |  | O5 | leg_overreach | 0.988 | 1 frames, root outruns the stride |
| 4.583 |  | X2 | pelvis_pop | 231.129 | 2 frames |
