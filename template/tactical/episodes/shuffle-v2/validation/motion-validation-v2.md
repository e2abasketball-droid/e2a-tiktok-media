# Motion validation: shuffle-cut-v2

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| leg_overreach | 6 |
| palm_gap | 1 |
| pelvis_pop | 1 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 5.13 | 244.8 @ 3.7 | 14 | 0.01 | 1 | 77.5 | 66.6 | 280.0 | 3.96 |
| O2 | 1.77 | 14.4 @ 0.6 | 6 | 0.008 | 0 | None | 54.6 | 271.0 | None |
| O3 | 1.93 | 13.4 @ 0.9 | 5 | 0.001 | 1 | None | 67.1 | 348.0 | None |
| O4 | 0.28 | 12.7 @ 0.05 | 4 | 0.002 | 0 | None | 62.2 | 52.0 | None |
| O5 | 2.18 | 23.4 @ 3.5 | 6 | 0.008 | 1 | None | 66.3 | 272.0 | None |
| X1 | 6.26 | 41.9 @ 0.0167 | 17 | 0.02 | 0 | 74.0 | 71.4 | 290.0 | 3.45 |
| X2 | 1.55 | 40.0 @ 3.2833 | 8 | 0.012 | 0 | None | 64.6 | 269.0 | None |
| X3 | 2.69 | 33.5 @ 0.0167 | 8 | 0.005 | 1 | 60.5 | 64.2 | 275.0 | 1.94 |
| X4 | 1.54 | 32.1 @ 5.1 | 4 | 0.011 | 0 | None | 78.5 | 274.0 | None |
| X5 | 2.63 | 46.2 @ 3.5 | 11 | 0.012 | 2 | None | 65.4 | 345.0 | 2.93 |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| 0.383 |  | O3 | leg_overreach | 0.989 | 1 frames, root outruns the stride |
| 0.717 |  | O5 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 0.85 |  | X5 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.8 |  | X3 | leg_overreach | 0.994 | 1 frames, root outruns the stride |
| 3.1 |  | O1 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 3.133 |  | X5 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 3.5 |  | O1 | palm_gap | 0.055 | 1 frames |
| 3.7 |  | O1 | pelvis_pop | 70.638 | 1 frames |
