# Double Pin — variant specification (what the engine plays)

Owner coordinates: origin = centre of the attacking baseline, x negative = LEFT on the overhead (basket at the top),
y = metres toward half court, hoop (0, 1.575). Engine x = −owner x, engine t = owner t + 5.0 s.
Source of truth: `tactical/specs/_gen-dpin.py` → `tactical/plays/dpin-{shooter,over,seal}.json` →
`tools/dpin_validate.py` (all three **PASS**; reports in `validation/`). Basis in the reference: see
`double-pin-reference-analysis.md` (diagram 18.5–22 s OBSERVED; reads tied to the on-screen labels).

## Roles (renumbered by role, no real players)

| E2A | Role | Start (owner m) |
|---|---|---|
| O1 | top, passer, then relocates to the right wing (shooter / driver) | (−1.00, 8.60) ball |
| O2 | left wing, boomerang partner, skip passer | (−6.00, 5.60) |
| O3 | right slot → **back-line pinner** (screens X4) | (4.30, 7.00) |
| O4 | right low → **top pinner** (screens X2) | (5.60, 2.90) |
| O5 | left block | (−2.85, 1.90) |
| X1 X2 | top of the 2-3 (left, right) | (−1.40, 6.30) (1.70, 6.60) |
| X3 X4 X5 | back line (left, right, middle) | (−3.00, 2.60) (3.10, 2.60) (0.10, 2.50) |

## Base action (identical in the three reads until the skip)

| Owner t (s) | Event | Validator evidence |
|---|---|---|
| 0.00 → 0.55 | O1 → O2 chest pass (**boomerang** out) | pass lane open, X1 jumps out 0.83–1.73 (`x1_out`) |
| 0.95 → 1.45 | O2 → O1 (boomerang back), X1 recovers | pass order check |
| 1.95 / 2.40 | O3 and O4 start the **exchange** (paths cross) | EXCHANGE crossing check |
| 2.05 → 2.60 | O1 → O2 again (swing), zone shifts left (X1, X2 to the nail, back line slides) | X4/X2 shift checks; right wing empty (`right_empty`) |
| 2.20 → 4.40 | O1 relocates behind the pins to the vacated right wing, outside the arc | relocation check |
| 3.60 | O3 plants on X4 (back-line pin) | pins stationary; `x4_pinned` from 3.53 |
| 4.00 | O4 plants on X2 (top pin) | `x2_pinned` from 3.94 |
| 4.10 → 4.95 | O2 overhead **skip** to O1 | skip lane open, overhead arc |

## Read 1 — SHOOTER (pins hold)
X2 and X4 stay pinned (to 6.0 / 6.08), O1 catches 4.95, shot 5.30, make 6.35. O1 open ≥ 2.5 m until 6.26.

## Read 2 — SCREENER (top defender goes OVER the pin)
X2 runs over the top of O4's pin from 3.50 (`x2_over` 4.45–5.25) and flies at the catch (≤ 1.8 m). O1 attacks the
closeout with a dribble 5.15 → pickup 5.90. X5 HAS to help (after the drive, `x5_help` 5.85–6.72). O4, no longer
screening anyone, dives (5.55) after X5 commits; overhead lob 6.15 → 6.75 to O4 open (`o4_open` 5.55–7.14); layup 7.15.

## Read 3 — SEAL (back defender fights over the pin)
X4 fights over O3's pin to close out O1 (from the skip, `x4_over` 4.72+). X5 slides to cover the block only after X4
leaves. O3 seals X5 on his back (5.30, `seal` 5.30+), O1 rips one dribble baseline side, bounce pass 6.08 → 6.55,
drop step 6.57 → 7.10, layup 7.10 (≤ 1.5 m, nearest defender 1.40 m).

## Not modelled (by decision)
Slip and Relocate: never captioned in the reference, so not shown. The video says **three reads**.
