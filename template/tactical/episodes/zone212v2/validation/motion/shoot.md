# Motion validation: zone212v2-shoot

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| elbow_limit | 1 |
| leg_overreach | 1 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 2.14 | 19.9 @ 0.6 | 8 | 0.012 | 0 | None | 63.0 | 277.0 | None |
| O2 | 1.68 | 25.2 @ 2.4 | 7 | 0.002 | 0 | None | 57.7 | 270.0 | None |
| O3 | 0.0 | 0.8 @ 1.8667 | 2 | 0.0 | 0 | None | 62.8 | 58.0 | None |
| O4 | 0.0 | 0.8 @ 0.9167 | 2 | 0.0 | 0 | None | 57.9 | 136.0 | None |
| O5 | 1.75 | 15.8 @ 3.2667 | 4 | 0.001 | 0 | None | 57.6 | 272.0 | None |
| X1 | 0.75 | 35.6 @ 1.8333 | 7 | 0.005 | 0 | None | 78.5 | 266.0 | None |
| X2 | 5.16 | 33.5 @ 1.9833 | 7 | 0.002 | 1 | 69.1 | 71.5 | 355.0 | 3.93 |
| X3 | 1.35 | 33.9 @ 0.7 | 8 | 0.007 | 0 | None | 74.8 | 264.0 | None |
| X4 | 0.97 | 33.9 @ 1.75 | 7 | 0.004 | 0 | None | 72.8 | 280.0 | None |
| X5 | 1.4 | 53.2 @ 2.1 | 5 | 0.005 | 0 | None | 78.3 | 346.0 | None |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| -0.6 |  | X2 | elbow_limit | 161.107 |  |
| 1.317 |  | X2 | leg_overreach | 0.993 | 1 frames, root outruns the stride |
