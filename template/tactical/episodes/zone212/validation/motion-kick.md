# Motion validation: zone212-kick

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| elbow_limit | 1 |
| leg_overreach | 8 |
| palm_gap | 1 |
| pelvis_low | 1 |
| pelvis_pop | 1 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 3.09 | 18.4 @ 1.6833 | 9 | 0.004 | 0 | 59.2 | 58.4 | 271.0 | 4.71 |
| O2 | 1.51 | 16.8 @ 1.2333 | 7 | 0.003 | 0 | None | 59.1 | 268.0 | None |
| O3 | 0.11 | 26.4 @ 4.45 | 4 | 0.0 | 0 | None | 62.5 | 278.0 | None |
| O4 | 2.78 | 14.6 @ 0.9667 | 7 | 0.013 | 0 | 57.5 | 62.5 | 292.0 | 2.73 |
| O5 | 0.92 | 11.6 @ 1.8 | 4 | 0.006 | 0 | None | 57.1 | 267.0 | None |
| X1 | 6.92 | 35.7 @ 0.1 | 15 | 0.015 | 2 | 71.0 | 72.9 | 352.0 | 4.0 |
| X2 | 3.19 | 30.3 @ 0.0167 | 12 | 0.018 | 5 | 54.1 | 70.6 | 276.0 | 2.57 |
| X3 | 5.33 | 35.3 @ 0.1 | 10 | 0.01 | 1 | 69.3 | 77.0 | 272.0 | 4.8 |
| X4 | 2.27 | 57.5 @ 1.5167 | 8 | 0.014 | 2 | None | 63.8 | 285.0 | 2.5 |
| X5 | 4.69 | 208.9 @ 1.8 | 6 | 0.001 | 1 | 66.8 | 68.4 | 286.0 | 3.05 |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| -0.6 |  | O1 | elbow_limit | 165.365 |  |
| 0.3 |  | X2 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 0.817 |  | X4 | pelvis_low | 0.548 | 8 frames, pelvis/leg |
| 1.183 |  | X5 | leg_overreach | 0.998 | 1 frames, root outruns the stride |
| 1.2 |  | X5 | pelvis_pop | 208.915 | 2 frames |
| 1.3 |  | X2 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 1.9 |  | X3 | leg_overreach | 0.998 | 1 frames, root outruns the stride |
| 2.517 |  | X1 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 2.9 |  | O4 | palm_gap | 0.109 | 1 frames |
| 2.917 |  | X1 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 3.25 |  | X4 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 3.633 |  | X2 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
