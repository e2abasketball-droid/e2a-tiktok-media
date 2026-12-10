# 2-1-2 ZONE ROTATIONS V1 · 01 Source analysis

Reference: owner upload `WhatsApp Video 2026-12-05 at 00.54.43.mp4` (third-party Instagram overhead diagram "DEFENSE 2-1-2 ZONE").
Analysed for choreography only. No frame, graphic, logo, font, audio or styling from it is used in the E2A video.

## File (ffprobe)
384 × 848, 60 fps, 669 frames, 11.133 s, AAC audio track present (not used, not listened to).

## Method
1. All 669 frames decoded (OpenCV). Colour masks: orange-red discs = defence, green discs = offence, light orange = ball.
2. Connected components (SciPy) → disc centres per frame; the logo strip (y < 140 px) is ignored.
3. Identities fixed in frame 0 and carried by Hungarian assignment frame to frame (max jump 25 px). A disc hidden under
   the ball or an app icon keeps its last position (X1 / X2 31 frames each, O1 27, X3 4).
4. Ball owner = nearest attacker within 38 px; otherwise the ball is in flight.
5. Pixels → metres: 30 px = 1 m (lane width 147 px = 4.9 m; three-point arc 6.75 m). Basket at px (339, 412.5).
   Repo axes: `x = (412.5 − py)/30` (source upper side → x > 0), `y = (386.3 − px)/30`.

Scripts: `analysis/ref_track.py`, `ref_assign.py`, `ref_phases.py`. Data: `analysis/reference-tracks.json`.

## Players (frame 0)
| Source | Role | Source px | Note |
|---|---|---|---|
| green 1 | top, has the ball | (73, 410) | |
| green 2 | upper wing | (164, 210) | |
| green 3 | lower wing | (159, 595) | |
| green 4 | upper corner | (362, 164) | |
| green 5 | lower corner | (351, 659) | **verified**: green disc under the app's save icon (829 px visible). The brief said O5 was unclear; colour detection confirms it, so O5 is used. |
| orange 1 | top guard (upper side), on the ball | (164, 388) | |
| orange 2 | top guard (lower side) | (192, 508) | |
| orange 3 | middle | (257, 409) | |
| orange 4 | low, lower side | (343, 486) | |
| orange 5 | low, upper side | (344, 332) | |

The five attackers never move. No dribble, cut, screen, drive, shot or steal appears anywhere in the file.

## Ball sequence (measured)
| # | Pass | Release → catch (s) | Note |
|---|---|---|---|
| 1 | O1 → O2 | 0.62 → 1.10 | |
| 2 | O2 → O4 | 1.52 → 1.93 | |
| 3 | O4 → O2 | 2.43 → 2.82 | |
| 4 | O2 → O1 | 3.33 → 3.75 | |
| 5 | O1 → O3 | 4.27 → 4.65 | |
| 6 | O3 → O5 | 5.17 → 5.52 | ball partly hidden by the app icons |
| 7 | O5 → O2 | 6.00 → 6.55 | **skip pass** across the paint (the "interior" movement of the brief) |
| 8 | O2 → O4 | 6.93 → 7.35 | |
| 9 | O4 → O3 | 7.77 → 8.35 | **skip pass** across the paint; receiver verified = O3 |
| 10 | O3 → O1 | 8.73 → 9.15 | then the loop restarts (O1 → O2 at 10.6 s = pass 1 again) |

## Defence after each catch (repo metres, measured)
| Ball at | X1 | X2 | X3 | X4 | X5 | Rule seen |
|---|---|---|---|---|---|---|
| O1 (set) | (0.73, 7.41) | (−3.25, 6.37) | (0.12, 4.32) | (−2.45, 1.44) | (2.68, 1.42) | 2 up, 1 middle, 2 low; X1 on the ball |
| O2 | (5.07, 5.76) | (0.30, 6.91) | (0.41, 3.92) | (−2.45, 1.43) | (3.14, 1.35) | nearest guard (X1) out, other guard (X2) to the middle, X5 shades up |
| O4 | (5.07, 5.76) | (0.15, 4.86) | (2.40, 1.14) | (−2.45, 1.43) | (6.25, 0.92) | low man (X5) closes out, X3 to the ball-side block, X2 drops to the middle |
| O2 again | (5.07, 5.76) | (0.21, 5.80) | (2.18, 1.57) | (−2.49, 1.48) | (5.81, 0.96) | X3 / X5 recover **late** (they start ~0.4 s after the catch) |
| O1 | (4.22, 5.93) | (−0.56, 7.28) | (0.23, 4.57) | (−2.50, 1.48) | (2.61, 1.33) | X2 steps up to the ball, X1 recovers |
| O3 | (−0.03, 6.42) | (−4.28, 5.91) | (−0.21, 3.46) | (−3.02, 1.41) | (2.60, 1.34) | mirror: X2 out, X1 to the middle |
| O5 | (0.43, 4.87) | (−3.80, 5.62) | (−2.42, 1.65) | (−6.14, 1.07) | (2.61, 1.33) | mirror: X4 closes out, X3 to the block, X1 drops |
| O2 (skip) | (5.32, 6.11) | (0.17, 6.54) | (0.14, 3.51) | (−2.41, 1.57) | (3.00, 1.28) | all five shift across |
| O4 | (5.08, 6.16) | (−0.06, 4.65) | (2.32, 1.49) | (−2.36, 1.52) | (6.13, 0.88) | same as the first corner |
| O3 (skip) | (0.24, 7.20) | (−4.26, 6.27) | (−0.71, 3.96) | (−2.82, 1.39) | (2.17, 1.30) | X2 long closeout, X1 to the top |
| O1 | = set | | | | | back to the 2-1-2 |

X4 only moves for the lower corner; X5 only for the upper corner. Defenders start moving 0.0–0.15 s before or at the release
(the diagram anticipates); the E2A version starts every move after the release (0.15–0.25 s reaction).

## Production reconstructions (documented, minimal)
* Attackers pulled in from ~8.5–8.9 m to ~7.3–7.8 m from the rim on the same angles (the diagram puts O4 / O5 outside the
  sideline). Corners at |x| = 6.85 m.
* Closeout end points moved to 1.0–1.2 m in front of the receiver on the same line (the diagram stops ~2 m short of a
  real-scale catch).
* Timing stretched from 11.1 s to ~17 s so 3D players move at real basketball speed (the diagram's X1 travels 4.6 m in
  0.73 s; a real closeout of that length takes ~1.4 s). Order, cause and spacing unchanged; no slow motion in the edit.
* Skip passes use an overhead pass with a higher arc; all other passes are chest passes.
