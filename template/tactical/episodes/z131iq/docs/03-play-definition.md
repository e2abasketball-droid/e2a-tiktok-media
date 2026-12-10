# 03 · Play definition, coverage and advantage timeline

Source of truth: `tactical/specs/_gen-z131iq.py` (writes `tactical/plays/z131iq-{corner,inside}.json` and the canonical
model `tactical/z131iq/e2a_z131iq.json`). Owner coordinates: x negative = left of the overhead (basket at the top),
y = metres from the baseline; engine x = -owner x, engine t = owner t + 0.6 s.

## Roles
Offence: O1 ball handler (left slot), O3 right wing (receives the reversal), O2 baseline runner (left corner to right
corner, behind the zone), O4 high post / nail, O5 right short corner / low post.
Defence (one coherent half-court 1-3-1, scheme `1-3-1b`): X1 TOP (follows the ball, pressures O3 from above), X2 left
WING (sinks to the elbow after the reversal, late rim help in read B), X3 MIDDLE (stays within about 1 m of O4),
X4 right WING (sinks weak side, then takes the wing behind the skip), X5 BASELINE (tracks the runner and must choose).

## Timeline (owner seconds)
Common state (identical in both branches, checked ≤ 0.015 m): O1 dribble 0.0-0.9, overhead reversal O1 → O3 0.90-1.50,
O2 run starts 0.84, X5 tracks him, decision frame at **2.60** with X5 at (1.25, 1.78): between O2 (baseline, going to the
right corner) and O5 (short corner).

| | READ A: X5 stays inside | READ B: X5 flies out |
|---|---|---|
| X5 | stays in a help stance near O5 (≤ 1.5 m at the pass), late recovery from 3.14 | closeout onset 2.78 toward the corner |
| Pass | overhead skip O3 → O2, release 2.75 | overhead O3 → O5, release 3.40 (X5 2.27 m from O5) |
| Catch | 3.45, O2 ≥ 0.20 m outside the corner three line; nearest X5 3.89 m (0.45 s to contest) | 4.00, nearest X3 3.29 m (X3 stays 0.93 m from O4) |
| Finish | shot release 3.80 (0.35 s after the catch), X5 2.12 m away closing at 4.2 m/s; made | 1-2 gather after the catch, layup release 4.65, nearest X2 1.23 m (late help, contested but not in time); made |

## Validator (`tools/z131iq_validate.py`)
**PASS 72 / 2 warnings / 0 failures** (`validation/z131iq-tactical-validation.{json,md}`). Warnings: peak acceleration
13.4 and 13.6 m/s² (X2, both under the 14 limit, above the 10 comfort line). Checks include 1-3-1 shape at the start,
bounds, speed ≤ 7.5 m/s, collisions ≥ 0.5 m, ball continuity, OPEN pass lanes (reach envelopes of every defender), X3
on O4, X5 between both threats at the decision, O5 never in O2's lane, reaction order (O5 moves ≥ 0.15 s after X5),
three-point position, causes audit for every defender, and truth windows for every on-screen claim.

## Fixes found by the diagnostics (2026-11-29)
- Read B: O5 sat on the floor as he started his cut (diagnostic C, motion validator pelvis_low 0.09). Cause: a layup 0.35 s
  after the catch made the V4 engine place the 1-2 gather steps BEFORE the catch, so his feet froze during the run.
  Fix (data only): catch on the move, gather after the catch, release 0.65 s later. X4's one-step sink was too short
  for the stepping solver (left foot never lifted); now a smaller, slower step. Motion defects read B 27 → 11, no
  pelvis_low left; read A 12 (V6 branches had 2-8, IQ02 V2 13).

## Honesty
The advantages above are computed from the simulated tracks, not invented. They describe this designed possession, not
a real game. No coach reviewed this play.
