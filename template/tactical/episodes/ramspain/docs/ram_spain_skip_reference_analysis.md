# RAM Spain PnR Skip: reference analysis

Source: `WhatsApp Video 2026-12-05 at 17.32.10.mp4` (owner upload, 5 Dec 2026). Third-party material: analysed only. No frame,
logo or broadcast footage is reused in any E2A export. Source stills live only in the private delivery folder
(`qa/reference_private/`), never in git.

## 1. Metadata (ffprobe, verified)
- Video: 384 × 848, 60 fps, 10.915 s, 425 frames. Audio track: 10.90 s.
- Layout: title band "Barcelona / Ram Spain PNR Skip" (top), game footage (middle, ~y 225–520), tactical diagram (bottom, ~y 500–848).
- Footage: EuroLeague broadcast, scoreboard "FC Barcelona 87 – Anadolu Efes 74", Barcelona (dark blue) on offence attacking the
  basket on the LEFT of the frame. Shot clock about 14 at the start, about 4 at the shot.
- Diagram 1 is shown for 0–~4.0 s. A diagonal wipe follows, then diagram 2 from ~4.3 s to the end.

## 2. Diagram 1 (verified, read from a 2× crop at t = 2.0 s)
Coach view: basket at the top. Positions converted to metres (lane 4.9 m wide, about 36 px/m in the crop):
| Player | Start | Movement |
|---|---|---|
| 1 | left, deep (≈ −5.4, 11.3) | dribbles toward the middle (wavy arrow) |
| 2 | left wing (≈ −5.4, 6.9) | goes up to set a screen (T bar at ≈ −3.5, 3.4), then relocates to the left (blue arrow) |
| 5 | left short corner (≈ −4.5, 1.8) | runs past 2's screen and up to the top of the key (≈ −0.6, 6.5) = the RAM cut |
| 3 | right block, outside the lane (≈ 3.0, 2.1) | flashes to the free-throw line area (top of the dashed circle) |
| 4 | right of the lane, short wing (≈ 2.9, 5.3) | cuts to the right corner |

## 3. Diagram 2 (verified, read at t = 8.0 s)
- 5 sets the ball screen high (T at ≈ −0.3, 9.9). 1 dribbles from the left of the top to the RIGHT wing (wavy arrow).
- 3, standing at the free-throw line, sets a screen near 5 (line with a slanted T) = the Spain back screen on 5's defender.
- 5 rolls to the rim (blue arrow, through the middle of the lane).
- Skip pass: blue dashed line from 1 (right wing) to 2 (left corner). 2 has a short arrow toward the baseline (fills the corner).
- 4 is in the right corner.

## 4. Footage (observed, low resolution)
- The ball screen happens above the top of the key. The ball handler comes off it to the right side of the offence
  (far side for the camera). Defenders collapse around the roll in the lane.
- The last frames (≈ 9.6–10.9 s): Barcelona #15 in the NEAR corner (= the offence's left corner) rises for a jump shot. The
  official raises an arm (three-point attempt signal). The clip ends before the result: **the make/miss is not shown**.
- Orientation matches diagram 2 (skip to the offence's left corner).

## 5. Verified / inferred / unresolved
Verified: the order RAM (2 for 5) → ball screen (5 for 1) → back screen (3 on 5's defender) → roll + skip to 2 in the left corner;
4 spaces the right corner; the final action is a corner catch-and-shoot attempt.

Inferred (E2A didactic choices, not visible with certainty):
- Defensive coverage: man-to-man, X5 forced into a drop by the RAM, X1 over the top, X3 stays with the back-screener (who pops),
  X4 stays with O4 (one pass away). The help on the roll comes from the weak-side low man X2 (O2's defender). The 384-px footage
  does not show clearly which defender tags the roller.
- O3's movement after the back screen (pop to the right slot) is not drawn in the diagram.
- Read 2 (helper stays → pass to the roller → layup) is an E2A counter, not in the source (the brief asks for it).

Unresolved:
- Diagram 2 has a black dashed line from the rim area to 2 in the corner. It may mean an alternative pass from the roller to
  the corner (roll and kick-out). It is not reproduced; the skip pass from 1 (blue) is the one the footage shows.
- Jersey numbers in the footage are not the diagram IDs (only #15, the shooter, is readable). The video keeps the diagram IDs O1–O5.
- Whether the shot went in.

## 6. Engine mapping
`template/tactical/specs/_gen-ramspain-skip.py` writes the tracks in diagram coordinates (negative x = offence's left) and
flips x once at output, because the engine draws +x on the left of a yaw-0 camera (checked on a still). The episode camera
looks from the sideline with the basket on the LEFT and the skip corner NEAR the camera, as in the footage.
