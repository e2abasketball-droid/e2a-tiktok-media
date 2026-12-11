# Box Screen the Screener: reference analysis (11 Dec 2026)

Source: owner WhatsApp video (11 Dec, 10.87 s, ~7 s useful). Top half = real pro game footage (low resolution),
bottom half = animated coach diagram. Frames were extracted and studied locally only; **no frame, crop or footage of the
reference is stored in this public repo**, and the club/source is never named on screen.

## What the reference shows (confirmed = seen in footage and diagram)
| Phase | Observation | Status |
|---|---|---|
| Set | Box: O4 low-left block, O2 low-right block, O5 left elbow, O3 right elbow, O1 with the ball at the right slot (deep) | confirmed |
| Cross screen low | O2 screens across for O4, O4 curls to the right wing | confirmed |
| Cross screen high | O5 screens across for O3 at elbow level, O3 goes to the left wing | confirmed |
| Order | low action starts first, high action a beat later | diagram + footage |
| Entry | O1 passes to O4 on the right wing | confirmed |
| Exchange | O4 dribbles back toward O1 and gives it back hand to hand (diagram handoff symbol) | diagram confirmed, footage consistent but too low-res to prove the hands |
| Clear | O5 slides to the right slot and screens O4, who clears to the left | confirmed |
| Screen the screener | O2 comes up the right lane and back-screens O5 | confirmed |
| Cut | O5 cuts straight to the rim on the right side | confirmed |
| Pass | O1 throws a high lob from the right wing | confirmed (ball arc) |
| Finish | catch high near the rim and finish at the rim | finish type NOT provable (could be a dunk); E2A engine has no dunk animation, so we use a layup and never claim a dunk |
| Spacing | O2 pops to the top, O3 lifts to the left corner | confirmed |
| Defence | man-to-man, no visible switch | confirmed; no zone claim |

## Terminology used (validated against the reference)
cross screen, handoff (wing exchange), back screen / screen the screener, cut to the basket, lob.
"Box Screen-the-Screener" is our working name, not an official system name.

## E2A reconstruction
`template/tactical/specs/_gen-bsts.py` → `tactical/plays/bsts.json` (+ `STS_DECISION_STATE.json`).
Validation: `scripts/test-play.mts` 30/30 + claims, `tools/bsts_validate.py` 72/72 (see 02_TACTICAL_VALIDATION.md).
Diagram: `_diagram-bsts.py` (4 panels drawn from the play file, our own graphics).
Honest choices: X4/X3/X5 meet each screen and fight through (0.25-0.35 s), never frozen; X5 is beaten because his
attention is on O4's clear (look target) and O2 sets on his blind side; X3 help arrives late (>1 m at the catch).
