# Motion validation: zone32iq

Thresholds are provisional engineering tolerances (see THRESH in tools/motion/motion_validate.py), not biomechanical benchmarks.

| kind | count |
|---|---|
| foot_slide | 1 |
| gaze_off_ball | 1 |
| leg_overreach | 7 |
| palm_gap | 1 |
| pelvis_pop | 4 |

| player | v max | pelvis acc max | contacts | slide max | overreach fr | run knee | stand knee | yaw rate max | cadence |
|---|---|---|---|---|---|---|---|---|---|
| O1 | 5.81 | 16.3 @ 1.75 | 15 | 0.01 | 0 | 76.8 | 55.5 | 281.0 | 4.32 |
| O2 | 0.95 | 27.0 @ 0.9167 | 6 | 0.008 | 0 | None | 59.3 | 363.0 | None |
| O3 | 0.19 | 10.1 @ 0.05 | 5 | 0.003 | 0 | None | 64.7 | 168.0 | None |
| O4 | 3.86 | 68.4 @ 5.3167 | 9 | 0.003 | 0 | 66.5 | 59.0 | 278.0 | 3.58 |
| O5 | 5.13 | 20.9 @ 2.1667 | 6 | 0.011 | 1 | 72.5 | 58.0 | 350.0 | 3.33 |
| X1 | 1.92 | 34.2 @ 1 | 14 | 0.018 | 4 | None | 62.8 | 350.0 | None |
| X2 | 1.47 | 98.3 @ 3.4 | 5 | 0.024 | 1 | None | 80.7 | 351.0 | None |
| X3 | 2.01 | 31.6 @ 4.0167 | 6 | 0.02 | 0 | None | 77.7 | 273.0 | None |
| X4 | 2.03 | 31.0 @ 3.9667 | 10 | 0.003 | 3 | None | 75.5 | 156.0 | None |
| X5 | 4.15 | 75.3 @ 4.7167 | 13 | 0.011 | 1 | 67.6 | 78.8 | 275.0 | 2.61 |

| owner t | video | player | defect | value | note |
|---|---|---|---|---|---|
| -0.6 |  | X2 | foot_slide | 0.024 | L toe 0.00-2.13 |
| 0.383 |  | X1 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 1.067 |  | O2 | gaze_off_ball | 52.092 | before the catch |
| 1.55 |  | O5 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.9 |  | X2 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 1.95 |  | X2 | pelvis_pop | 85.388 | 1 frames |
| 2.0 |  | O2 | palm_gap | 0.081 | 1 frames |
| 2.483 |  | X4 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 2.8 |  | X2 | pelvis_pop | 98.313 | 1 frames |
| 2.85 |  | X4 | leg_overreach | 0.994 | 1 frames, root outruns the stride |
| 2.9 |  | X1 | leg_overreach | 0.999 | 2 frames, root outruns the stride |
| 4.117 |  | X5 | pelvis_pop | 75.317 | 1 frames |
| 4.117 |  | X5 | leg_overreach | 0.999 | 1 frames, root outruns the stride |
| 4.717 |  | O4 | pelvis_pop | 68.446 | 1 frames |
