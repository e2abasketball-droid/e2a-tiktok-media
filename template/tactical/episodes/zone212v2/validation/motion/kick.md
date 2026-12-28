# Motion validation: zone212v2-kick

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| elbow_limit | 1 |
| leg_overreach | 8 |
| pelvis_pop | 2 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 2.14 | 19.9 @ 0.6 | 8 | 0.012 | 0 | None | 62.1 | 277.0 | None |
| O2 | 1.68 | 19.6 @ 1.3667 | 5 | 0.002 | 0 | None | 58.6 | 274.0 | None |
| O3 | 0.0 | 25.9 @ 5.05 | 4 | 0.0 | 0 | None | 62.4 | 280.0 | None |
| O4 | 2.08 | 90.1 @ 2.3167 | 5 | 0.01 | 3 | None | 61.6 | 290.0 | None |
| O5 | 0.75 | 7.0 @ 1.8833 | 4 | 0.011 | 0 | None | 56.6 | 269.0 | None |
| X1 | 6.92 | 30.6 @ 2.5833 | 13 | 0.011 | 1 | 70.8 | 71.4 | 277.0 | 4.0 |
| X2 | 2.89 | 34.0 @ 3.7167 | 7 | 0.011 | 3 | 57.2 | 75.5 | 350.0 | 3.0 |
| X3 | 5.25 | 33.9 @ 0.7 | 10 | 0.011 | 0 | 68.9 | 79.7 | 271.0 | 3.87 |
| X4 | 2.28 | 81.4 @ 4.2 | 7 | 0.002 | 2 | None | 80.8 | 288.0 | 2.5 |
| X5 | 4.22 | 31.0 @ 2.0167 | 7 | 0.002 | 1 | 70.3 | 81.6 | 287.0 | 3.93 |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| -0.6 |  | X1 | elbow_limit | 160.831 |  |
| 1.35 |  | X2 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 1.367 |  | X5 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.717 |  | O4 | pelvis_pop | 90.128 | 1 frames |
| 1.717 |  | O4 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.8 |  | X4 | leg_overreach | 0.998 | 1 frames, root outruns the stride |
| 2.033 |  | O4 | leg_overreach | 0.992 | 2 frames, root outruns the stride |
| 3.067 |  | X2 | leg_overreach | 0.998 | 1 frames, root outruns the stride |
| 3.283 |  | X1 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 3.583 |  | X4 | leg_overreach | 0.995 | 1 frames, root outruns the stride |
| 3.6 |  | X4 | pelvis_pop | 81.363 | 1 frames |
