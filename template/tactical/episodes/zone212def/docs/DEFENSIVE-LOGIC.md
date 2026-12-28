# 2-1-2 zone DEFENSE V1: defensive logic (one system for the whole possession)

Spec: `tactical/specs/_gen-zone212def.py` · play `tactical/plays/zone212def.json` · canonical (events, states, calls)
`tactical/zone212def/e2a_zone212def.json` · audit `tools/zone212def_validate.py` (report in `validation/`).

Axes: the offence's RIGHT is x < 0 (engine). X1 top left, X2 top right, X3 middle, X4 low left, X5 low right.
O1 top, O2 right wing, O3 left wing, O4 right corner, O5 weak-side (left) baseline.

| Ball | Ball defender | Others (where and why) |
|---|---|---|
| SET (top, 0–4.0 s) | none steps up while O1 dribbles outside the arc | two up (X1/X2 elbows-extended), X3 high post, X4/X5 blocks; **nobody moves** |
| Right wing (O2, 4.65 s) | X2 contains (arrives 5.48 s, under control) | X1 middle lane / high post · X3 shades ball side · X5 ready for the corner · X4 rim |
| Right corner (O4, 7.0 s) | X5 controlled closeout, baseline side | X3 in front of the ball-side low post (O5 arrives there on a baseline cut) · X4 rim (CUTTER!) · X2 elbow / return lane · X1 high post |
| Back to the wing (O2, 9.6 s) | X2 controlled closeout | X5 back to the ball-side block (O5) · X3 back up · X1 middle lane · X4 weak-side rim |
| High-post flash (O3, 11.36 s) | (ball still O2) | **X3 denies**: on the ball side of O3, arm in the lane (trap arms); X1 above; no pass |
| Top (O1, 12.85 s) | X2 steps out | X1 recovers to his side · X3 high post · X4/X5 blocks |
| Left wing (O3, 14.8 s) | X1 sprint-then-chop closeout (14.25 → 15.48 s), contest on the release 15.75 s (SHOT!) | X2 middle lane · X3 shades left · X4 ball-side block · X5 rim (HELP!) |
| Shot → miss (16.85 s) | X1 lands, turns, seals O3 | X5 boxes O5, X2 boxes O2, X3 boxes O1; X4 (nobody in his area) goes to the ball and **secures the rebound at 17.65 s** (two hands, above the shoulders, before it touches the floor) |

Event rules: every defensive move starts ≥ 0.15 s after a ball event (reaction), X2 does not move before
O1_PASS_RELEASE (first displacement 4.15 s), all moves are minimum-jerk (zero speed and acceleration at both ends,
peak ≤ 9 m/s²), defenders ≤ 5.6 m/s, no two bodies closer than 0.55 m.

Engine opt-in (new): a `hold` ball event with `rebound` starts on the loose ball of the last missed shot and is
secured into the rebounder's hands (`src/tactical/play.ts`); the rebounder's reach/catch uses the existing v33
`catch` primitive (arms up to the ball, give, pocket). Plays without the key are unchanged.
