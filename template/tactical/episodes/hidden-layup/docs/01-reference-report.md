# The Hidden Layup: reference reconstruction and basketball validation (deliverables A and B)

Reference: `WhatsApp Video 2026-11-28 at 23.39.04.mp4` (576x1024, 13.37 s), inspected frame by frame at 4 fps.
It is a third-party clip (watermark @NIPLAS.JR): an animated overhead diagram followed by small live broadcast footage.
Used only as a coaching reference. No frame, graphic, music or watermark is reused.

## Evidence classes

| Class | Meaning | What falls in it |
|---|---|---|
| A, observed | Seen in the reference diagram | Box set; thrower right of the basket; O4 steps up and screens on the basket side of O1; O1 curls to the right corner; O2 clears to the top right; O5 crosses the lane and screens; O4 curls over the top of O5 and dives to the left of the rim; pass across under the basket; layup |
| B, reconstructed | Inferred from basketball logic | Exact spots and timings; O1's jab to set up the screen; O4 and O5 walking routes that avoid the defenders' anchors; the throw-in timing (released at 3.92 s of 5 s) |
| C, creative | Chosen by E2A, not in the reference | The whole defence (the live footage is too small to read): man-to-man, X4 shows on O1's curl, no switch on the second screen; camera, graphics, edit |

## Where the reference overrules the brief (corrections log, also in `e2a_hidden_layup.json`)

* All ten T0 anchors kept exactly as in the brief.
* O1 finishes in the right corner (6.90, 2.40), not the right wing (5.6, 6.5).
* O2 clears to the top right (2.60, 9.00), not (0.8, 8.2).
* Screen 2 is set at (1.70, 4.80) on the right side of the lane, not (-0.2, 3.7). With the brief's spot O4 would cut on the baseline side of O5, which is a different action.
* O4 and O5 walk around the defenders' anchors (straight lines would go through X4 and X5).
* First pass had 25 to 32 m/s² bursts; the play was re-timed (+0.6 s) and smoothed. Now every player is at or under 14 m/s².

## FIBA rules checked (validator `tools/hidden_layup_validate.py`, all PASS)

* Throw-in (art. 17): O3 stays at least 0.30 m behind the endline until the release, beside the backboard (|x| = 3.0 m), ball released at 3.92 s (limit 5 s), ball never leaves his hands before the pass, he steps in only after the release.
* Legal screens (art. 33.7): both screeners are stationary (≤0.15 m drift) when contact comes; screen 1 is set 1.22 m from X1 (one normal step, outside his vision), screen 2 is set at least 0.15 s before O4's burst and at least 1.6 m from a moving X4; the defender moves into the screener, never the reverse.
* No body overlap (closest 0.55 m centre to centre), pass lane open and below the backboard, pass speed in the 6 to 14 m/s band.

## Player responsibilities

| Player | Job |
|---|---|
| O3 | Inbounder. Reads X4 on the second screen; passes when O4 clears O5, away from X3 |
| O1 | Decoy. Jabs up and in to take X1 up, then curls hard off O4 to the right corner. Must look like the real option |
| O4 | First screener, then the real target. Holds screen 1 until O1 is gone, curls over the top of O5, dives to the left of the rim, catches, left-hand layup off the glass |
| O5 | Second screener. Crosses the lane above X5 and sets on X4's recovery line with time and space |
| O2 | Clears to the top right as the safety outlet and to empty the lane |

## Defensive coverage (Class C, one designed coverage)

Man-to-man. X1 chases O1. X4 shows on O1's curl (that is the "two defenders"), recovers on O4's basket side and runs into O5's screen. X5 takes a hedge step at O4 but does not switch. X3 stays on the court guarding the thrower and shades the right-side outlet. X2 follows O2 and sinks late.

Honesty note shown in the video: "VS. THIS COVERAGE: X4 HELPS ON THE FIRST CUT, NO SWITCH". If X4 stays home or X5 switches early, the layup is not there and the read changes (O5 slips to the rim, or O1 is the outlet).
