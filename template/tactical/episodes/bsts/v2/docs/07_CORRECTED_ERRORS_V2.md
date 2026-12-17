# BSTS V2 - corrected errors and their REAL causes (measured in the engine, 11 Dec 2026)

Measurements = `scripts/dump-play-frames.mts` (what the renderer draws, 60 Hz), court metres, centre to centre. Never on screen.

## 1. Dribble hand-off (V1 reel 9.0-13.5 s): "the receiver walks holding the ball"
Measured in V1 (`plays/bsts.json`):
- O1 took the ball at ~3.1 m/s and then **decelerated from the first step**: 3.1 -> 2.9 (5.6 s) -> 2.1 (5.8) -> 1.3 (6.0) -> 0.5 (6.2) -> 0 at 6.3 s.
- He then **stood still dribbling for ~1.4 s** (6.3-7.66 s) and held the ball until the lob (7.96 s).
- Causes in the code: the hand-off spot HO (4.85, 8.05) was only **1.9 m** from the lob spot (5.35, 6.2) and the exit used
  `run(..., dec=4.0)`, so the whole exit was a braking curve; the lob time was fixed later by the back screen, so O1 had to wait.
- Cause in the edit: shot s3 played the post-hand-off segment at **0.33x** (remap `[[0,3.4],[tho+0.05,hoT0+0.05],[d,5.75]]`): the
  decelerating dribble at one third speed reads as walking with the ball.
- (V1 QC also had one hand-off FAIL: O1 fingertip 5 cm inside the ball 0.24 s before the exchange.)

V2 fix (E2A HANDOFF SYSTEM V2, `specs/_gen-bsts-v2.py` phase 2):
- O4 brings the ball 2 dribbles UP to a higher spot HO (4.05, 8.45): ~3 m of downhill exit for O1.
- O1 drifts away after the pass (stop, V-cut, v0 = 0: no instant reversal) and comes back with intent: 3.1 m/s at the hand-off.
- Transfer hand to hand at 0.94 m centre distance, one ball, no teleport (ball <= 26 m/s every frame).
- Rip/gather 0.16 s, ball on the floor 0.37 s after the transfer; explosive exit to 4.8 m/s; 2 floor contacts on the exit; sporty
  stop (< 0.4 m/s 0.7 s after the peak); live read, hesitation probe at X1, one retreat dribble, pick-up = triple threat, jab, lob.
  No re-dribble. Hand-off reach QC PASS (fingertip 0.112 m from the ball centre >= 0.111).
- Edit: the hand-off and the exit play at **1.0x** (shot s3, speed locked 0.9-1.05 by the generator).
- Gates: `tools/bsts_v2_gates.py` handoff 10/10.

## 2. X1 left behind the receiver (V1 9.5-13.5 and 17.5-23.5 s)
Measured in V1: X1-O1 separation 1.31 m (4.8 s) -> **2.37 m max** (5.9 s); then 0.82 m by 6.9 s and **completely still
(v = 0.00 m/s) from ~6.9 s to 8.0 s+**.
Cause in the code: `X1_OVER` was a **static waypoint path** (round the outside: (5.05, 9.05) -> (5.75, 8.6) -> (6.0, 7.7)) ending at a
**fixed point (5.85, 6.85) chosen before O1's final spot**, followed by `hold()` = idle. The route did not know where O1 was, so it
kept X1 on the outside / top hip and then froze him.

V2 fix (E2A DEFENSIVE RECOVERY SYSTEM V3, `specs/def_recovery.py`, opt-in): a kinematic agent (120 Hz) whose target is recomputed
every step from O1's REAL track: perception delay 0.16 s, look-ahead, target = attacker + 1.0 m toward the rim (+ heading lead) =
INSIDE SHOULDER; O4 is the hand-off screen (contact at 6.05 s, 0.25 s real delay at 1.6 m/s, compact UNDER navigation, never through
the body); other bodies avoided by tangent steering (no pinning, no dragging); acceleration <= 7 m/s^2, turn-rate limit; stance =
small foot adjustments (+-6 cm) instead of a hold; drop step when O1 jabs (respects the drive).
Measured V2: always on the rim side of O1 (min projection 0.78 m); max separation 2.50 m at 6.63 s (the real, temporary advantage of
the hand-off); back to <= 1.3 m 0.52 s later; stabilised 0.99-1.10 m while O1 reads; <= 1.3 m during the probe; never frozen;
max speed 4.6 m/s. State log: ON_BALL_DEFENCE 4.74 -> HANDOFF_RECOGNITION 5.34 -> SCREEN_NAVIGATION 6.05 -> IMMEDIATE_RECOVERY 6.30
-> HIP_CONTAINMENT 6.79 -> BALL_BASKET_ALIGNMENT 7.08 -> DEFENSIVE_STANCE 7.23 (then alignment / stance as O1 probes).

## 3. The final pass after fixing X1
With X1 correctly on the inside shoulder at ~1 m, the V1-style lob straight over him measured 2.31 m over a defender (FAIL, it would
go through his hands). We did NOT weaken the defence: O1 creates a REAL window (retreat dribble for space, pick-up, JAB at the rim,
X1 respects the drive with a drop step, lob over the top). Measured: lob >= 2.82 m over every defender; X1 still 1.52 m from the
passer at the release (pressure kept).

## 4. Defence audit (all five)
V1: several defenders had frozen spans (holds) during live action. V2: `def_recovery.alive()` turns every frozen span > 0.6 s of a
defender into a balanced stance with small foot adjustments; screeners are never touched (a legal screen is still).
Gate: X1-X5 never frozen >= 0.8 s from 0 s to the make. Regression vs Stack PnR errors: no defender pinned in a screen (agent), no
long detours (tangent navigation), no hard corners (acceleration test-play 30/30: <= 22 m/s^2), no late reactions beyond the
perception delay.

## 5. Ball after the score (V1 ~27 s)
Cause: O5 landed at (0.32, 1.85), right under the net, and stayed there; the made ball drops through the net and bounces under it,
so it touched his head (10.1 s) and thigh (10.8-11.0 s). V2: O5 lands 0.6 m to the side and walks away after the landing absorb
(feet locked ~0.95 s, no foot slide), X3 steps out too. Gate: ball >= 0.4 m from every body centre after the make: PASS;
realism QC: no ball-body contact after the make.

## 6. Timing of the back screen (new in V2)
To show the decisive action without a replay, the back screen now comes after the clear-out is complete (STS_DELAY 1.6 s) and the
cut starts only once the screen is SET (o5cut = bsSet + 0.55 s, legal >= 1 step). X5's attention is on O4 / the ball (109 deg away
from the screener = blind screen).

## Known minor items (honest)
- O1 upper arm 8 cm into the ball for 0.025 s at 3.83 s (chest pass wind-up; about one frame at 30 fps). V1 had the same.
- O5 head 7 cm into the incoming lob 0.07 s before the catch (10.93 s): over-the-shoulder catch; V1 had 9 cm.
- The decisive screen and the cut play at 0.36-0.39x in the edit (the voice explains them); it is slow motion on the payoff,
  not a mask on an error (the same seconds play at 1x in technical preview TEST04).
