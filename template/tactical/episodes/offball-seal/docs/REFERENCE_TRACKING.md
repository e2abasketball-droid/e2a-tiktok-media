# Off-ball screen to seal: reference tracking (Option 1 source of truth)

Source: third-party diagram reel (384x848, 60 fps, 15.9 s). Analysed only. No frame, crop or still of it is in this repository;
only numbers derived from it (`reference/reference_tracking_0p1s.{json,csv}`, `reference_tracking_60fps.json`).

## Method
- Tracker: `tools/reference/diagram_tracker.py` with `tools/reference/configs/offball-seal.json` (colour-disc masks, Hungarian
  assignment with velocity prediction, 25 px gate; flags `occluded`, `partial`, `edge`). Ball = small red blob 30-200 px.
- Calibration: 3-pt arc circle fit, 32.7 px/m, basket (359.0, 407.2) px. `u = 1.575 + (359 - x)/32.7` (distance from baseline),
  `v = (407.2 - y)/32.7` (lateral, + = upper side = initial O2/O4 side). The diagram is not to scale (lane 4.47 m, FT 4.56 m):
  absolute uncertainty about ±0.4 m. Frame-edge discs corrected with `cx = xmin + 14`.
- Principal sequence: ref 1.0-11.9 s (the clip then repeats; it is not a second variation).
- Time map to the 3D play: `t_play = (t_ref - 1.05) * 1.3 + 0.6` (K 1.3 slows the diagram tweens to human speeds; 0.6 s opening hold).

## Persistent identities
O1-O5 offence, X1-X5 defence. Identity never changes; assignment does. Start: Xn guards On. After the switch (Option 1):
X3 guards O4, X4 guards O3. Option 2: assignments unchanged.

## Event table (reference seconds)
| ref s | event | ball holder |
|---|---|---|
| 1.0-1.5 | five-out spacing; O1 top-left with ball | O1 |
| 1.5-2.6 | O2 cuts from upper wing through the lane: CLEAR THE SIDE (X2 follows) | O1 |
| 2.0-3.3 | O1 advances to the cleared upper wing | O1 |
| 3.35 -> 4.2 | pass O1 -> O4 (upper corner), PASS & RELOCATE: O1 continues to the upper baseline | O1 -> O4 |
| 3.0-4.5 | SAME MOMENT: O3 fills the top, O5 lifts on the lower side | O4 |
| 5.0 -> 5.85 | return pass O4 -> O1 | O4 -> O1 |
| 4.5-6.4 | O4 moves to the angled off-ball screen on X3 (screen line centre u 6.53, v 3.73, 42 deg in picture) | O1 |
| 5.5-6.5 | O2 clears to the lower corner | O1 |
| 6.33 | DECISION point (fork of Option 1 / Option 2) | O1 |
| 6.3-7.6 | O3 curls tight off the screen through the paint to the lower side; X4 switches onto O3, X3 onto O4 | O1 |
| 7.6-8.6 | O4 seals X3 (inside position, X3 on his back) | O1 |
| 8.7 -> 9.75 | pass O1 -> O4 over the top (passing window) | O1 -> O4 |
| ~11.45 | close-range finish | O4 |

Ball hidden 6.0-8.55 s (O1 at the frame edge): holder inferred from the pass sequence (only one ball, O1 holds).

## Uncertainty flags
- O1 at the left frame edge 6.0-8.6 s (`edge`): x from the disc edge + 14 px.
- O3 and X3 overlap around 6.4-6.8 s (`occluded`): positions interpolated with velocity prediction.
- Exact screen contact geometry: in the diagram O4 sets on X3's ball/upper side and O3 passes about 1.1 m below X3. Reproduced
  faithfully with X3 on O4's chest.

## Corrections applied in the 3D play (documented, small)
- C1 O2 corner arrival shifted v -0.45 m (stays inside the sideline with a real body).
- C3 screen spot: O4 -> (6.42, 3.98), X3 -> (6.86, 3.48) between tp(6.1) and the fork (contact distance for real bodies).
- C4 soft sideline/baseline clamp |v| <= 7.0 (knee 6.4), u >= 0.55 (diagram corners are drawn outside the court lines).
- C5 O1 u >= 1.15, X1 u >= 0.95 (behind-the-backboard positions in the diagram).
- Speed caps: smoothing window 21 frames, keyframes every 0.1 ref s; all players <= 7.5 m/s, <= 22 m/s^2 (test-play 26/26).

## Fidelity (Option 1, `tools/reference/fidelity_report.py`)
Mean error per player (m): O1 .21, O2 .18, O3 .03, O4 .22, O5 .11, X1 .15, X2 .02, X3 .03, X4 .02, X5 .02.
Only out-of-tolerance sample: O4 0.65 m at ref 4.3 s = correction C4 (corner clamp), inside its documented window.
Option 2 is identical to Option 1 up to the fork (test-branches: 0.00 cm before the fork).

## Option 2 (E2A addition, labelled NO SWITCH)
Same pre-screen state. X3 is caught on the screen (bump) and trails, X4 stays with O4, O1 passes to O3 on the cut (lead pass),
layup. X5 rotates late; the narration says the pass disappears if help arrives in time (no guarantee implied).
