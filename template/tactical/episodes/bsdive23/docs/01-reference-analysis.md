# 01 · Reference video analysis

Source: owner upload `WhatsApp Video 2026-12-01 at 20.35.02.mp4` (576×1024, 35.1 s, H.264/AAC). A third-party **2D
coaching board** titled "2-3 Baseline Backscreen Dive" (watermark of another coach's account). Used only as the
basketball source of truth: nothing from it (graphics, layout, title, music, watermark) is copied.
Frames: `ffmpeg -vf fps=2,tile=8x3` contact sheets + a 5 fps crop of 9.0–12.2 s (analysis kept in the scratch pad,
not committed: third-party frames are not allowed in this public repo).

## Reading the board
- Hoop on **screen-LEFT**, half court on screen-right. Blue numbered discs = offense (O1–O5), red = defense (X1–X5).
- Measured scale: lane width 87 px = 4.9 m (17.8 px/m across), baseline → free-throw line 124 px = 5.8 m (21.4 px/m deep).
- **Mapping to E2A owner coordinates** (basket at the top of the overhead): owner y = distance from the baseline;
  owner x = −(screen-lateral) → reference **screen-UPPER = owner RIGHT**, screen-lower = owner left.

## Class A — directly observable

| t (s) | Ball | Offense (owner x, y) | Defense (owner x, y) | What happens |
|---|---|---|---|---|
| 0.0–3.0 | O1 | O1 (4.7, 7.8) right wing · O3 (0, 9.1) top · O4 (−4.8, 7.3) left wing · O5 (2.6, 1.6) right block / baseline · O2 (−2.4, 1.6) left block | X2 (3.2, 6.3) · X1 (−1.2, 6.3) top line, shifted to the ball · X4 (3.7, 2.5) · X5 (0, 2.5) · X3 (−3.7, 2.5) back line | 2-3 set, ball on the right wing; arrows drawn |
| 3–7 | O1 | O1 dribbles to the top; O3 slides down to the left wing; O4 loops from the left wing along the free-throw line (in front of X1/X2) to the right side | top line follows the ball | phase 1 |
| 7–10 | O1 | O4 arrives below / outside X2 and sets a screen on him (screen symbol); O1 at the top | X2 at the right elbow-extended, above O4 | the pin |
| 9–11.5 | O1 | O1 dribbles back right, around the outside of O4, and turns down into the gap; O2 runs from the left block **along the baseline, under the rim**, to the right block | X2 stays on top of O4 | — |
| 11.5–13 | O1 | O1 at (3.7, 5.1): free-throw line extended, **outside the lane**, between X2 and X4 · O2 beside X4 on his lane side · O5 at the right block | X4 (3.7, 2.5) stays home | O1 in the gap |
| 13.5–15 | O1 | — | **X5 steps up** from the middle of the back line to ≈ (1.7, 4.2) | the trigger |
| 16–17 | O1 | **O5 dives** from the block into the front of the rim ≈ (1.2, 2.1) | X5 above him | the dive |
| 17–18 | O1 → O5 | pass from O1 to O5 (straight line on the board) | — | the pass |
| 18–20 | O5 | O5 finishes at the rim | — | score |
| 21–31 | — | the board replays the whole action | — | replay |
| 31–35 | — | creator's end card | — | not used |

## Class B — inferred (marked as such)
- **O2's action**: the play name says *backscreen*; on the board O2 ends next to X4 on his **lane side**, between X4
  and the rim, before X5 moves. Read as a baseline backscreen on X4 (screener's back to the basket) that keeps X4
  out of the lane where O5 dives. It is NOT a seal of X5 and NOT a screen for O1.
- **Pass type**: a 2D board cannot show it. A **bounce pass** past X5's step (behind his trail foot) was chosen
  because a chest pass on that line would cross X5's reach envelope (validator: reach clearance).
- **Timing**: the board moves players in turns; real overlaps (O2's run during O1's re-drive) are E2A choices,
  constrained by the causal order below.
- **Why X4 does not step up to O1**: O2 + O5 both around him and O2's screen on his lane side (coaching logic).

## Brief vs reference (resolved in favour of the reference, as the brief instructs)
- The brief says O1 "penetrates toward the nail". On the board O1 stops at the **ball-side elbow gap /
  free-throw line extended**, outside the lane, about 3.9 m from the nail. Moving O1 to the nail would put X5 on the
  passing line to O5 (the pass would go through him). The E2A version keeps the reference spot; narration and labels
  say **"the gap"**, not "the nail".
- O1's spot is still a genuine threat: 5.2 m from the hoop, X2 pinned, X4 occupied, nobody else in front of him.

## Supporting sources
fullcourt-training.com drill 14 / blog 2 and the FIBA/WABC Level 2 manual: **NOT live-verified** (the container's
network policy blocks most coaching sites, see CLAUDE.md §6). Principles used are standard zone-offense teaching
(occupy the back line, attack gaps, cut behind the help), not taken from those pages.
