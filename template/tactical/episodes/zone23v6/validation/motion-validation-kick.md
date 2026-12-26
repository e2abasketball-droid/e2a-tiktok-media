# Motion validation: zone23v6-kick

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| elbow_limit | 1 |
| leg_overreach | 3 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 1.82 | 17.9 @ 0.7833 | 7 | 0.012 | 1 | None | 62.9 | 320.0 | None |
| O2 | 0.47 | 23.8 @ 4.35 | 5 | 0.001 | 0 | None | 58.6 | 280.0 | None |
| O3 | 0.45 | 10.1 @ 0.05 | 4 | 0.007 | 0 | None | 64.5 | 223.0 | None |
| O4 | 5.21 | 17.8 @ 1.65 | 8 | 0.003 | 0 | 75.0 | 63.4 | 304.0 | 4.0 |
| O5 | 1.04 | 11.2 @ 3.25 | 4 | 0.009 | 0 | None | 53.9 | 300.0 | None |
| X1 | 1.29 | 30.4 @ 0.0167 | 8 | 0.012 | 0 | None | 75.0 | 313.0 | None |
| X2 | 1.5 | 37.5 @ 2.3 | 11 | 0.004 | 0 | None | 70.2 | 296.0 | None |
| X3 | 2.73 | 31.0 @ 2.65 | 8 | 0.009 | 1 | 59.7 | 77.0 | 273.0 | 3.33 |
| X4 | 3.26 | 31.4 @ 4.1667 | 7 | 0.002 | 1 | None | 78.9 | 270.0 | 2.61 |
| X5 | 3.65 | 43.4 @ 1.9833 | 10 | 0.004 | 0 | 62.5 | 75.5 | 271.0 | 3.41 |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| -0.6 |  | X5 | elbow_limit | 160.85 |  |
| -0.317 |  | O1 | leg_overreach | 0.99 | 1 frames, root outruns the stride |
| 2.3 |  | X3 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 3.117 |  | X4 | leg_overreach | 0.992 | 1 frames, root outruns the stride |
