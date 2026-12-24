# Motion validation: zone23v6-dump

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| elbow_limit | 1 |
| leg_overreach | 5 |
| pelvis_pop | 2 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 1.82 | 17.9 @ 0.7833 | 7 | 0.012 | 1 | None | 63.4 | 320.0 | None |
| O2 | 0.15 | 3.7 @ 0.05 | 2 | 0.0 | 0 | None | 56.9 | 70.0 | None |
| O3 | 0.45 | 10.1 @ 0.05 | 4 | 0.007 | 0 | None | 64.3 | 223.0 | None |
| O4 | 5.21 | 17.8 @ 1.65 | 8 | 0.003 | 0 | 75.0 | 60.4 | 304.0 | 4.0 |
| O5 | 2.28 | 106.9 @ 2.95 | 7 | 0.006 | 1 | None | 60.0 | 280.0 | 0.0 |
| X1 | 1.29 | 30.4 @ 0.0167 | 8 | 0.012 | 0 | None | 75.1 | 313.0 | None |
| X2 | 1.5 | 29.4 @ 2.4167 | 8 | 0.011 | 0 | None | 68.0 | 297.0 | None |
| X3 | 3.61 | 34.6 @ 3.2167 | 9 | 0.011 | 3 | 61.5 | 65.1 | 345.0 | 3.0 |
| X4 | 3.26 | 40.5 @ 3.4833 | 7 | 0.018 | 2 | None | 78.8 | 270.0 | 3.0 |
| X5 | 2.82 | 58.4 @ 2.6333 | 7 | 0.004 | 0 | 61.3 | 82.6 | 280.0 | 2.22 |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| -0.6 |  | X4 | elbow_limit | 166.225 |  |
| -0.317 |  | O1 | leg_overreach | 0.99 | 1 frames, root outruns the stride |
| 2.35 |  | O5 | pelvis_pop | 106.855 | 1 frames |
| 2.35 |  | O5 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 2.8 |  | X3 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 3.167 |  | X4 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 3.4 |  | O5 | pelvis_pop | 93.026 | 1 frames |
| 3.45 |  | X3 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
