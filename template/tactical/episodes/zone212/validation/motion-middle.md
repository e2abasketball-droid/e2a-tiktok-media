# Motion validation: zone212-middle

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| elbow_limit | 1 |
| leg_overreach | 4 |
| pelvis_low | 1 |
| pelvis_pop | 1 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 3.09 | 18.4 @ 1.6833 | 9 | 0.004 | 0 | 59.2 | 60.2 | 271.0 | 4.71 |
| O2 | 1.51 | 16.8 @ 1.2333 | 7 | 0.003 | 0 | None | 59.2 | 268.0 | None |
| O3 | 0.11 | 2.3 @ 1.3167 | 2 | 0.0 | 0 | None | 63.3 | 52.0 | None |
| O4 | 2.78 | 28.8 @ 3.35 | 9 | 0.013 | 0 | 57.5 | 61.6 | 285.0 | 2.73 |
| O5 | 0.92 | 11.6 @ 1.8 | 4 | 0.006 | 0 | None | 57.5 | 267.0 | None |
| X1 | 1.91 | 35.7 @ 0.1 | 9 | 0.008 | 0 | None | 72.3 | 352.0 | None |
| X2 | 2.5 | 35.2 @ 2.9333 | 9 | 0.016 | 4 | None | 72.6 | 275.0 | 1.88 |
| X3 | 5.33 | 35.3 @ 0.1 | 13 | 0.01 | 1 | 68.1 | 69.7 | 277.0 | 4.0 |
| X4 | 1.65 | 57.5 @ 1.5167 | 6 | 0.014 | 0 | None | 67.8 | 347.0 | None |
| X5 | 4.69 | 208.9 @ 1.8 | 6 | 0.001 | 1 | 66.8 | 70.1 | 286.0 | 3.05 |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| -0.6 |  | O1 | elbow_limit | 165.365 |  |
| 0.3 |  | X2 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 0.817 |  | X4 | pelvis_low | 0.548 | 8 frames, pelvis/leg |
| 1.183 |  | X5 | leg_overreach | 0.998 | 1 frames, root outruns the stride |
| 1.2 |  | X5 | pelvis_pop | 208.915 | 2 frames |
| 1.3 |  | X2 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 1.9 |  | X3 | leg_overreach | 0.998 | 1 frames, root outruns the stride |
