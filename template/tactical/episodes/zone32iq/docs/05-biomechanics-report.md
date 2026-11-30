# 05 · Biomechanics report

- **Tools:** `motion-dump-v4.mts` → `tools/motion/motion_validate.py` (Motion Engine V4, compiled with v33).
- **Thresholds:** provisional engineering tolerances, not biomechanical benchmarks.
- **Full table:** `validation/motion-validate.md`.

**Result:** 14 flags, with no `pelvis_low` (nobody sits on the floor). Most flags last 1 or 2 frames at 60 fps. Earlier E2A reels ranged from 2 to 13 flags, so this is at the high end of that range in count, but none of the flags is a fall or a frozen player.

| Owner t | Player | Issue | Severity | Fix / status |
|---|---|---|---|---|
| −0.6 → 2.1 | X2 | foot_slide 0.024 m (L toe) | low | Below a visible threshold at overhead scale. Left as is. |
| 0.38 | X1 | leg_overreach (2 fr) | low | Root outruns the stride while X1 tracks O1. Not visible in the rendered stills. |
| 1.07 | O2 | gaze_off_ball 52° before the catch | low | Lasts about 0.2 s. Left as is. |
| 1.55 | O5 | leg_overreach (1 fr) | low | First step of the flash. Left as is. |
| 1.90 / 1.95 / 2.80 | X2 | leg_overreach (1 fr) + pelvis_pop (2 × 1 fr) | low | Happens during X2's closeout and sink. Off the main action. |
| 2.00 | O2 | palm_gap 0.081 m (1 fr) | low | Happens at the pass release. |
| 2.48 / 2.85 | X4 | leg_overreach (2 + 1 fr) | low | X4 follows O1 to the corner, off the main action. |
| 2.90 | X1 | leg_overreach (2 fr) | low | Happens at the start of X1's sag. |
| 4.12 | X5 | pelvis_pop + leg_overreach (1 fr) | medium | Happens as X5 turns back to recover. This **is** on screen in the slow-motion section. In the stills it reads as a quick turn. |

## Fixed during production
| Problem | Cause | Fix |
|---|---|---|
| O4 sat on the floor (pelvis 0.09 m) after the cut was retimed | O4 started from a stand with a steep ramp. V4 left the right foot planted until about 3.45 s. | Restored a gradual ramp: 0.6 m/s from 2.75 s, then 1.4 and 2.4 m/s, with intermediate knots. Removing the burst alone did not fix it. |
| Acceleration spikes when X5, O1, O5 and X2 start moving | Splines going straight from standing to full speed | Added intermediate knots and gentler ramps; moved X5's commit to 2.68 s. |
| O5 overlapped X4 at the start | Starting spots too close | Moved X4 to (−2.75, 2.65). |
| test-play crashed on a FACE "path" action | Engine `posAt` undefined for that action | Removed O5's face action during the flash. |

## Known limitations (not fixed)
- O5's "threat" is a face-up turn only. There is no jab-step animation in the engine library.
- Players look small in the overhead shots (V6 camera family, dist 19).
