# Source analysis: owner reference (WhatsApp 2026-12-03 00.09.04)

Analysed frame by frame (ffmpeg, 10 fps crops of the court, plus 4 fps full frames) on 3 Dec 2026. The file is an
Instagram screen recording of a third-party 2D play diagram ("Play #29"). It is used as **tactical ground truth only**:
no frame, graphic, caption, music or account name from it is used or shown in the E2A video.

| Property | Value |
|---|---|
| Duration / size | 11.34 s, 384 × 848, 60 fps, with audio (not used) |
| Content | One possession drawn twice: 0.0–7.9 s (movement), 8.2–11.3 s (the set again, with the arrows) |
| View | Half court, basket on the LEFT of the screen, half-court line on the right |
| Colours | Offence = blue discs 1–5, defence = black discs 1–5, ball = orange |

## Orientation and coordinate mapping

The diagram is rotated 90° to the E2A overhead (basket at the top). Diagram top sideline = owner +x (right),
diagram bottom sideline = owner −x (left). Scale from the drawn lane (4.9 m ≈ 118 px across) and the three-point arc
(6.75 m ≈ 183 px from the hoop): lateral ≈ 24 px/m, depth ≈ 27 px/m. The diagram is not to scale (its basket sits too
close to the baseline), so positions below are **approximate (±0.5 m)** and were snapped to legal FIBA spots.

## Initial formation (diagram 0.0 s)

| Player | Diagram | Owner metres (x, y) | E2A spot used |
|---|---|---|---|
| O1 ball | bottom-right, deep | (−4.6, 10.4) | (−4.20, 9.40) deep left wing |
| O2 | just above the FT line, centre | (−0.1, 6.5) | (0.00, 6.60) high post |
| O5 | upper half of the lane | (1.8, 3.9) | (2.70, 3.40) right mid-post (outside the lane) |
| O3 | top corner | clipped at the sideline | (6.55, 1.30) right corner |
| O4 | bottom corner (partly off the crop) | clipped | (−6.55, 1.30) left corner |
| X1 | lower elbow | (−3.0, 7.5) | (−2.50, 7.00) |
| X2 | upper elbow | (1.5, 7.5) | (1.55, 6.65) |
| X5 | centre of the lane | (0.0, 3.7) | (0.00, 4.20) |
| X3 | upper low area | (4.5, 2.1) | (3.60, 2.30) |
| X4 | lower low area | (−4.2, 2.1) | (−3.50, 2.30) |

**Defence verified as a 2-1-2:** two defenders at the elbows (X1, X2 ≈ 7.5 m deep), one centred defender in the lane
(X5 ≈ 3.7 m deep, ~1.6 m higher than the low pair) and two low defenders (X3, X4 ≈ 2.1 m). A 2-3 with a high middle
looks similar; the centred, clearly higher X5 is why the narration may say "zone" and the graphics "2-1-2".
The player numbers in the diagram match the brief's IDs (O3 strong-side corner, O4 weak side, O2 / O5 screeners).

## Timeline of the action (diagram seconds)

| t (s) | Event |
|---|---|
| 0.0–0.8 | Set; arrows drawn: O5 curls from the lane up to X2, O2 down to X1 (both end in a screen bar), O1 dribble arrow up the right side, O3 arrow up the sideline |
| ~2.9 | O1 starts the dribble (left wing → over the top → right wing) |
| 3.0–3.4 | X3 starts to step up toward the ball side wing |
| 3.2–4.4 | O3 lifts from the corner up the sideline (to ≈ 4.9 m deep) |
| 4.2 | Both screens in place: O5 on X2's ball-side shoulder, O2 on X1's; both top defenders held |
| 4.4–5.0 | O1 turns the corner on the right wing; X3 is out at ≈ (4.4, 5.7), 1.6–1.8 m from O1 |
| 4.5–5.8 | O3 cuts back down along the baseline **behind X3** to the right block |
| ≈ 5.4–5.8 | Pass O1 → O3 (O1 at ≈ (3.4, 7.6), O3 catches at ≈ (2.6, 2.5)); the lane passes ≈ 1.1–1.3 m from X3 |
| ≈ 6.2 | O3 finishes at the rim |
| 5.0–6.2 | O5 drifts down from his screen toward the FT line; X5 shades ball-side to ≈ (1.5, 4.4); X4 slides into the lane |
| 4–6 | O4 lifts from the weak corner toward the weak wing (spacing) |

## What the E2A animation keeps (read 01 = reference)

- Same formation, same two screens on the same defenders, same O1 route (left wing → over the top → right wing).
- X3 steps up only after O1 has turned the corner; O3 lifts first and cuts **after** X3 commits (validator: ≥ 0.15 s).
- Pass into the cutter's path (bounce pass, lane OPEN in the validator), finish at the rim, O5 drifts down from the
  screen (as in the reference), O4 lifted on the weak side.
- Timing is slowed to athletic speed limits (the diagram moves O1 ≈ 9 m in ≈ 2.4 s; the E2A version takes 2.8 s).

## Hypothetical reads (NOT in the reference)

Reads 02 (open three), 03 (inside pass) and 04 (extra pass) are E2A teaching variations of the same possession, from
the same decision point (owner t = 4.00 s, every player and the ball identical in all four reads within 5 cm). They
are labelled HYPOTHETICAL in every canonical file and docs; the video presents them as "what if the defense…".

## Limitations

- The diagram is 2D and not to scale: exact distances are approximations.
- The reference shows no defensive reaction other than X3's; X1 / X2 / X4 / X5 behaviour after the pass is inferred.
- The diagram's audio and caption were not used.
