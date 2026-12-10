# X1 recovery after the screen: V1 vs V2 (real data)

Method: centre-to-centre horizontal distances in court metres, read from the same play tracks the renderer uses
(`tools/stkr_recovery_compare.py`). Same offensive animation for all variants. Nothing is estimated by hand.

## Root cause of the long V1 path (verified in the V1 tracks, commit cf70b05)
1. X1 followed a hand-made waypoint path over the top to a spot beyond O1's own path (diagram −1.15, 9.23).
2. He stood still 0.26 s after O1 started (3.876 → 4.139) and held at the bump spot for 0.30 s (4.495 → 4.799).
3. His end spot (−3.05, 8.25) was fixed: he did not pursue O1, so separation peaked at 2.84 m and was still 2.57 m at the decision.

## Variants
- A: V1 path. B: compact recovery (react 0.25, trail 1.35). C: competitive trailing (react 0.18, trail 0.9, high side). **C chosen.**

| metric (centre-to-centre, m / s) | A | B | C |
|---|---|---|---|
| sep_before_screen | 0.84 | 0.84 | 0.84 |
| sep_at_contact | 0.94 | 0.97 | 0.9 |
| max_sep | 2.84 | 2.26 | 2.05 |
| max_sep_t | 5.29 | 5.16 | 5.06 |
| sep_at_decision | 2.57 | 1.91 | 1.44 |
| sep_decision_plus_0_5 | 1.18 | 1.4 | 1.0 |
| recovery_starts_after_bump_s | 0.82 | 0.97 | 0.83 |
| path_bump_to_decision_m | 1.41 | 1.57 | 2.24 |
| min_centre_dist_screener | 0.61 | 0.62 | 0.62 |
| time_sep_over_2m_s | 0.82 | 0.56 | 0.21 |
| frozen_time_after_o1_go_s | 0.55 | 0.22 | 0.17 |
| contact_t | 4.389 | 4.339 | 4.264 |
| slow_time_after_contact_s | 0.7 | 0.67 | 0.65 |
| max_speed | 4.18 | 3.63 | 3.87 |
| max_accel_30hz | 14.8 | 11.4 | 10.4 |

## Why C
Smallest max separation (2.05 m) and shortest time over 2 m (0.21 s), real 0.65 s slowdown on contact, still a small advantage
at the decision (1.44 m, the offence keeps its read), never through the screener (0.62 m), lowest peak acceleration (10.4 m/s²).
Trailing on the high side (side −0.4) keeps both passing lanes open: lane A 0.93 m, lane B 1.03 m (side +0.25 blocked lane A, 0.49 m).

## Other defenders (rechecked with C)
Read B: X5–O5 2.59 m at the pass, 2.42 m at the catch. Read A: X2 helps to 0.77 m from O5; X2–O2 1.90 m at the release
(late closeout, so the shot is not called contested and no "OPEN THREE" label is used). X1 ~1.0 m from O1 at both passes.
Body twist QC: X1, O1, O5 pass. Known limit kept from V1: X5 1–2 frames at 48–53° (threshold 45°) during the show.
Top-down plot: `x1_recovery_topdown_ABC.png` in the delivery folder.
