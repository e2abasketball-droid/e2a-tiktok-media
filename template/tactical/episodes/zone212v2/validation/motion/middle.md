# Motion validation: zone212v2-middle

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| leg_overreach | 6 |
| pelvis_pop | 1 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 2.14 | 19.9 @ 0.6 | 8 | 0.012 | 0 | None | 60.7 | 277.0 | None |
| O2 | 1.68 | 19.6 @ 1.3667 | 5 | 0.002 | 0 | None | 57.6 | 274.0 | None |
| O3 | 0.0 | 7.2 @ 5.0333 | 2 | 0.0 | 0 | None | 60.7 | 58.0 | None |
| O4 | 2.08 | 90.1 @ 2.3167 | 7 | 0.01 | 3 | None | 58.3 | 278.0 | None |
| O5 | 0.75 | 7.0 @ 1.8833 | 4 | 0.011 | 0 | None | 55.3 | 269.0 | None |
| X1 | 0.89 | 34.9 @ 5.0833 | 7 | 0.014 | 0 | None | 68.3 | 271.0 | None |
| X2 | 2.89 | 34.6 @ 5.1 | 7 | 0.009 | 3 | 57.2 | 69.6 | 350.0 | 3.0 |
| X3 | 5.25 | 37.8 @ 5.1 | 13 | 0.011 | 0 | 68.0 | 67.4 | 273.0 | 3.45 |
| X4 | 1.32 | 41.4 @ 2.35 | 5 | 0.002 | 1 | None | 72.6 | 346.0 | None |
| X5 | 4.22 | 38.9 @ 5.1 | 7 | 0.002 | 1 | 70.3 | 72.4 | 287.0 | 3.93 |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| 1.35 |  | X2 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 1.367 |  | X5 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.717 |  | O4 | pelvis_pop | 90.128 | 1 frames |
| 1.717 |  | O4 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.8 |  | X4 | leg_overreach | 0.998 | 1 frames, root outruns the stride |
| 2.033 |  | O4 | leg_overreach | 0.992 | 2 frames, root outruns the stride |
| 3.083 |  | X2 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
