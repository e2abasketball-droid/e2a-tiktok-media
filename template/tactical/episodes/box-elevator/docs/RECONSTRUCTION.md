# Box Elevator, two options — reconstruction of the reference (2026-12-06)

Source: third-party 2D whiteboard reel (WhatsApp copy, 576×1024, 15.4 s, offence only). Analysed only; never committed or
published. Calibration by pixel grid: basket px (288, 350), 32 px/m. Coordinates below: diagram metres, x < 0 = picture left
(O3/O4 side), y = metres from the baseline; the generator flips x once at output (engine +x is drawn on the left).

## What the reference shows
| phase | event |
|---|---|
| BOX | O1 top (0, 10.6) with the ball · O2 right block (2.8, 2.0) · O3 left block (−2.8, 2.0) · O4 left elbow (−2.8, 5.95) · O5 right elbow (3.0, 5.95) |
| STAGGER | O3 runs OUTSIDE O4 (screen 1 at −3.45, 4.75), then OUTSIDE O5 (screen 2 at −0.2, 7.1) and clears to the RIGHT wing (6.6, 6.35) |
| ELEVATOR | O4 and O5 reposition into a diagonal corridor centred on (−1.1, 4.23); O2 cuts from the right block through it to the LEFT wing (−4.85, 6.95) |
| FINISH | O1 → O2 for the three. The reference draws no defence and no second option |

## Corrections and E2A additions
- **C1** O1 starts at 10.6 m (reference draws him almost at half court) and takes two dribbles to the left slot to open the passing angle.
- **C2** the corridor keeps the reference centre and axis (146°), with athletic widths: open 2.20 m centre to centre (1.10 half-gap), shut 1.10 m (0.55).
- **C3** O2 makes a set-up step to (3.2, 1.6) before the cut, so the cut is a change of pace, not a walk.
- **C4** realistic speeds and accelerations (trapezoid profiles, ≤ 22 m/s², test-play) instead of the diagram's constant speed.
- **Defence = E2A model** (the reference has none): man-to-man, X2 chases O2 and is held by the closing doors (option 1);
  X4 switches out to the shooter and O4 slips to the rim (option 2, not in the reference). Both options are frame-identical until X4 decides (7.604 s).
- Doors close in 0.37 s (three steps) and are stationary ≥ 0.1 s before X2 arrives (legal screen).

Results: `VALIDATION.md` (`tools/box_elevator_validate.py` 29/29 PASS), `scripts/test-play.mts` 56/56 PASS,
2D reconstruction `overhead2d.py` (both options) delivered in project files 01_RECONSTRUCCION_2D/.
