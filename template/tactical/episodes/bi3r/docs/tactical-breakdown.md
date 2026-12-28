# E2A_BASELINE_INBOUND_THREE_READS (bi3r): tactical breakdown

Reference: @playfiveout 2D board, "Saca de fondo del Real Madrid" (owner upload 4 Dec, 19.4 s; the 5 Dec brief's clip was not
attached and describes the same board). Club attribution NOT verified: no club named on screen or in the copy.
Choreography: isolated copy of the 4 Dec bob3 plays (`tactical/plays/bi3r-r1/r2/r3.json`, generator `tactical/specs/_gen-bi3r.py`).

## Numbering (constant in every shot, matches the reference board)
| player | role | start (owner m: x left -, y from baseline) |
|---|---|---|
| O3 | inbounder, out of bounds left of the basket, makes every pass | (-3.00, -0.55) |
| O2 | first cutter (read 1) | (-5.20, 7.60) deep left wing |
| O5 | screens for O2, 2nd screen of the stagger, dives (read 3) | (-3.40, 4.10) left post |
| O4 | 1st screen of the stagger | (0.60, 7.20) top |
| O1 | shooter off the stagger (read 2) | (6.30, 4.40) right wing |
| X1-X5 | man-to-man, X# guards O#; X3 on the court facing the thrower | |

## The three reads (alternative possessions from the same formation; rewinds between them)
1. **Basket cut**: O5 screens X2, O2 cuts to the rim, X2 caught -> O3 -> O2 layup. Pass 1.95 s.
   Not labelled "backdoor": the cut comes off a teammate's screen, not behind an overplay.
2. **Staggered screens**: X5 steps in and takes the cut away; O2 clears right; O4 then O5 screen X1 (off-ball stagger);
   O1 runs right wing -> left wing over both screens; X5 stays home -> O3 -> O1 catch behind the arc (7.06 m), three. Pass 4.27 s.
3. **Defense switches, big dives**: same stagger; X5 switches out onto O1 (visible from 3.82 s); nobody left with O5 ->
   O5 dives down the lane -> O3 -> O5 finish. Pass 4.18 s.

## Rules
FIBA (Spanish source): throw-in released within 5 s (last pass 4.27 s), thrower stays out of bounds and moves <= 1 m,
legal stationary screens (validator checks). Rule texts not re-verified live today.

## Validation
`tools/bi3r_validate.py` on 120 fps engine dumps: PASS, 0 fail, 3 warnings (accelerations 24.6-25.4 m/s2 at screen
contacts, fail threshold 30). Shared prefixes before each decision <= 0.4 cm. Graphics gated by the truth windows.
