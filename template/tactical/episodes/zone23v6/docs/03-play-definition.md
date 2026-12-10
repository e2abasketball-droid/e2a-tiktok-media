# 03 · Play definition: one common state, three independent branches

Source of truth: `tactical/specs/_gen-zone23-v6.py` → `tactical/zone23v6/e2a_zone23_v6.json` (canonical, owner coordinates:
origin centre of the baseline, x negative = left of the overhead, y toward half court, hoop (0, 1.575)) and the engine plays
`tactical/plays/zone23v6-{perimeter,shoot,dump,kick}.json` (engine x = -owner x, engine t = owner t + 0.6 s).
Validator: `tools/zone23v6_validate.py` → `validation/zone23v6-tactical-validation.{json,md}`: **PASS, 90 pass / 3 warn / 0 fail.**

## zone23_common_state (identical in every branch: players until 1.65 s, ball until the catch at 1.50 s)

| t (owner s) | What happens | Defensive cause |
|---|---|---|
| 0.00 | O1 brings the ball to the top; 2-3 set: X1/X2 high, X3 left low, X4 middle, X5 right low | — |
| 0.15–1.38 | O4 flashes from the left block into the gap between X1 and X2, jump-stops at the free-throw line (0.25, 6.10) | X4 takes one step up and talks; X3 drifts out with O3 |
| 0.35 | O1 sets at the top (0, 10.80) | X5 shades toward the corner (O2) |
| 1.05–1.50 | chest pass O1 → O4, thrown between X1 and X2 (OPEN: closest reach 0.75 m) | X1/X2 drop a step toward the ball |
| 1.50 | **K3 catch** at the nail, O4 stopped and balanced | the middle defender must choose |
| 1.65 | read point: the branches start here | |

Documented corrections to the brief's table (kept in `corrections_log`): O2 moved to the right corner (a real corner
three needs it), O5 mirrored to the right short corner (behind X4 on the dump side), X1/X2 slightly narrower so the pass
lane is honest; the table is used as the catch state.

## zone23_read_shoot (X4 STAYS LOW)
X4 shows one step and goes back to (0, 3.30); X1/X2 close late from above. O4 squares and shoots at 2.15, make 3.05.
Checks: X4 max y 3.70 m; nearest defender at the release X2 2.16 m; X4 2.42 m away; shot 4.53 m; catch → release 0.65 s.

## zone23_read_dump (X4 STEPS UP)
X4 steps up to (-0.66, 4.62) by 2.42, holds, recovers late. O5 slides from the short corner into the space behind him and
catches **while moving** (bounce pass released 2.40, caught 2.80); right-hand layup off the glass, make 3.60. X5 stays home
and rotates late; X3 gives late weak-side help. Checks: X4 rises ≥ 1.2 m, O5 behind X4, O5 open ≥ 1.4 m, X5 ≥ 1.5 m.

## zone23_read_kick (X5 COLLAPSES)
X4 steps up as in the dump; X5 collapses onto O5 (2.55, 2.85) by 2.55. Overhead pass O4 → O2 (released 2.60, caught 3.25);
X5 closes out (5.80, 2.12) and is late; corner three released 3.60, make 4.65. X3 rotates to the weak side.
Checks: X5 within 1.0 m of O5 at the pass, O2 open ≥ 2.0 m at the catch, closeout 0.9–2.5 m, behind the arc, X2 ≥ 4 m.

## Physical checks (all branches)
Bounds, speed ≤ 7.5 m/s, no overlaps (≥ 0.5 m), ball always in a hand or in flight (no teleport, ≤ 16 m/s), passes OPEN
and 6–14 m/s, every defender moves after the catch (no mannequins), every defender movement follows a declared cause by
≥ 0.15 s. Warnings (honest): O4 12.0 m/s² at the jump stop (+1.08 s) and X5 13.3 m/s² at the collapse stop (+2.52 s), both
under the 14 m/s² limit.

## Fixed-camera diagnostic
`zone23v6-diagnostic-fixed-camera.mp4` (51.7 s, 16:9): title card, then RESET card + branch A, RESET + branch B,
RESET + branch C; each branch from the same start, real time then ×0.5, one static camera, no graphics, no narration, no cuts.
