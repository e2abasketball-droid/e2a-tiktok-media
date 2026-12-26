# Motion validation: zone23v6-shoot

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| leg_overreach | 1 |
| pelvis_pop | 1 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 1.82 | 17.9 @ 0.7833 | 7 | 0.012 | 1 | None | 63.7 | 320.0 | None |
| O2 | 0.15 | 3.7 @ 0.05 | 2 | 0.0 | 0 | None | 56.9 | 48.0 | None |
| O3 | 0.45 | 10.1 @ 0.05 | 4 | 0.007 | 0 | None | 64.2 | 223.0 | None |
| O4 | 5.21 | 30.6 @ 2.9 | 10 | 0.003 | 0 | 75.0 | 58.8 | 303.0 | 4.0 |
| O5 | 1.42 | 19.4 @ 3.3167 | 4 | 0.003 | 0 | None | 57.3 | 276.0 | None |
| X1 | 1.81 | 30.4 @ 0.0167 | 11 | 0.014 | 0 | None | 68.7 | 382.0 | None |
| X2 | 2.29 | 30.6 @ 2.2833 | 11 | 0.012 | 0 | None | 66.1 | 380.0 | 2.86 |
| X3 | 1.14 | 29.6 @ 2.4167 | 6 | 0.009 | 0 | None | 74.6 | 267.0 | None |
| X4 | 1.31 | 31.4 @ 2.5667 | 5 | 0.015 | 0 | None | 78.3 | 269.0 | None |
| X5 | 1.11 | 64.8 @ 2.6833 | 4 | 0.004 | 0 | None | 73.7 | 271.0 | None |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| -0.317 |  | O1 | leg_overreach | 0.99 | 1 frames, root outruns the stride |
| 2.083 |  | X5 | pelvis_pop | 64.805 | 1 frames |
