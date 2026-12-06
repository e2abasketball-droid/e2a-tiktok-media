# Break the Zone from Within — reconstruction of the reference (2026-12-06)

Source: third-party 2D diagram reel (WhatsApp copy, 384×848, 60 fps, 8.96 s). Analysed only; never committed or published.
Tracker: `tools/reference/diagram_tracker.py --config tools/reference/configs/btz.json` (new `o_rule: blue` for blue offence
discs; the light-blue lane is excluded by `B−G > 45 & B > R+80`). Calibration: least-squares fit of the 3-pt arc (r 204.4 px =
6.75 m → 30.3 px/m, basket px 343.5/367.9). Numbers only in `reference/`.

**Frame 0 is the end of the previous loop, frame 1 a transition** (the owner was right): the play is read from 0.05 s.

## What the reference shows (ref seconds, u = m from baseline, v = lateral, + = O2/O4 side)
| ref s | event |
|---|---|
| 0.30–1.50 | O1 (10.5, 0.1) passes to O3 (7.3, −4.2, static all play) and relocates to the upper wing (9.1, 4.1) |
| 0.20–1.45 | O2 comes down from the upper wing (7.4, 4.5) to X1's upper side (7.7, 1.1); X2 steps out (5.8, 2.9 → 7.2, 3.5) |
| 1.45–2.15 | **SCREEN 1**: O2 on X1 (0.8 m), first black line |
| 2.15–3.30 | O1 back to the top (9.7, −0.9); O2 turns under X2; X2 drops (6.9, 2.1) |
| 3.30–3.80 | **SCREEN 2**: O2 under / inside X2, diagonal line (angle ≈150° from screen 1) |
| 3.80–4.95 | O2 dives into the lane, catch at (4.8, 0.5); pass O3 → O2 crosses the first line between X1 and X3 |
| 3.75–5.10 | at the same moment: O4 baseline run from the upper corner; O5 lifts towards the short corner; X4 leaves the upper block for the middle of the lane |
| 5.60–6.90 | X4 steps up to O2 (3.2, 0.2), X2 / X1 / X3 sink; O2 → O4, catch at (1.3, 2.6) |
| 6.90–8.95 | O4 to the rim; X5 rotates late (1.6, −2.5 → 1.4, −1.5). No finish drawn |

Zone: staggered 3-2 look (first line X2-X1-X3, second line X4-X5). No man assignments are used anywhere.

## Corrections (all documented in the fidelity report windows)
- **C1** the diagram draws the sidelines ~9.2 m out: corner players (O4, O5) are kept inside the court (|v| ≤ 6.85).
- **C2** a legal screen is stationary: O2 planted 0.72 m from X1 / X2 for each screen window (diagram drifts 0.2–0.4 m).
- **C3** O2 makes a two-step stop after the catch (diagram keeps drifting 0.6 m with the ball).
- **C4** O4 catches 0.15 m further from the board plane; one gather step and a simple baseline-side layup (the reference
  ends with the ball at the rim, no technique drawn). No dunk.
- Passes keep realistic flight times (≈0.5–0.65 s): O1→O3 chest, O3→O2 overhead over the first line (lead), O2→O4 bounce past X4.
- Time map t_play = (t_ref − 0.05) × 1.15 + 0.5.

Results: `FIDELITY.md` (all ten PASS outside the windows, max 0.12 m), `VALIDATION.md` (tools/btz_validate.py 23/23),
`scripts/test-play.mts` 26/26.
