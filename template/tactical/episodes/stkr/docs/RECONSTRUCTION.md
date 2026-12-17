# Tactical reconstruction — Stack Pick-and-Roll Remastered

Source concept: the 16 Nov 2026 E2A "Stack pick-and-roll" reel (branch akohki; master untouched). The concept is kept exactly;
the play is rebuilt from scratch as a canonical 3 v 3 (generator `tactical/specs/_gen-stack-r.py`, validator
`tools/stkr_validate.py`, 55/55 PASS).

## Players (exactly 3 v 3)
| id | role |
|---|---|
| O1 | ball handler, top, uses the ball screen to the picture LEFT, reads X2 |
| O5 | screener, sets on X1 (stationary, legal), rolls to the rim |
| O2 | shooter, stacked right behind the screener, lifts to the picture RIGHT above the arc |
| X1 | O1's defender: hits the screen, goes over the top (detour 2.89 m vs 2.30 m straight) |
| X5 | screener's defender: shows high on the ball (contain shuffle), recovers to the roller |
| X2 | shooter's defender: THE decision (help the roll / stay home) |

Basket at the top of the frame, O1 turns the corner to the left, the shooter opens to the right (original directions).
No screen on X2's defender was added.

## Timeline (play seconds)
stack formed 1.73 · O5 goes 2.35 · screen set 3.56 · O1 goes 3.88 · bump 4.52 · use 4.57 (O1–O5 0.74 m) ·
roll 4.69 + lift 4.64 (together) · **STACK_PNR_DECISION_STATE 5.489** (both reads identical up to here: 0.000 m, same ball).

## Read A — X2 helps → shooter (stkr-three)
X2 helps (0.77 m from the roller, between roller and rim) → chest pass 6.32 → catch 7.02 (nearest defender 3.90 m) →
release 7.52 behind the arc (7.30 m from the rim) → late closeout 1.90 m → make 8.57 → **+3 shown only after the make, rim in frame**.

## Read B — X2 stays home → roller (stkr-roll)
X2 stays with O2 (1.72 m at the catch, never steps into the roll) → bounce pass 5.82 → catch 6.37 (window 2.43 m) →
layup, make 7.65 (0.70 m from the rim) → X5 late from behind (1.40 m at the release) → **+2 after the make**.

## Bounce pass (physically real)
Ballistic two-arc pass, coefficient of restitution 0.78. The ball centre touches the floor (0.136 m = radius + 1.4 cm),
the bounce point (39 % of the way) comes from physics, not from a fixed rule, it is 1.49 m clear of defenders' feet and the
ball rises back to 1.12 m (catch height). So the label/narration "hit the big" with a bounce pass is real.

## Distances shown on screen
Only measured values from the play (dualThreat `measure`: live distance shooter → nearest defender, e.g. "1.8 M" during the
closeout). No invented numbers.
