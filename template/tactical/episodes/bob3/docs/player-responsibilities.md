# Baseline out-of-bounds, three reads: player responsibilities (bob3)

Owner coordinates (m): origin at the centre of the endline, x negative = LEFT of the diagram, y toward half court, basket at (0, 1.575).
Times are owner seconds: 0 = ball at the thrower's disposal (5-second count starts). Engine plays add the 0.6 s pre-roll.
Source of truth: `tactical/specs/_gen-bob3.py` (plays `bob3-r1/r2/r3`) and `tools/bob3_validate.py` (truth windows).
Evidence class per line: OBSERVED in the reference board, INFERRED (E2A design consistent with it), or RULE (FIBA).

## Shared phase (identical frames in all three reads until decision 1 at 1.15 s)

| player | job | class |
|---|---|---|
| O3 (inbounder) | Out of bounds left of the basket, ball overhead, reads X2 then X5. Never moves > 1 m sideways; must release by 4.5 s (0.5 s margin on the 5 s rule). Makes every pass. | OBSERVED / RULE |
| O5 | From the left mid-post (-3.4, 4.1) walks up and sets a stationary back screen on X2 at (-4.05, 6.30), set 1.00-1.78, more than one step from X2. | OBSERVED / RULE |
| O2 | Waits deep on the left wing, sets up X2, cuts off O5's back screen toward the rim. | OBSERVED |
| O4 | Holds at the top of the key, then walks to the stagger spot S4 (1.35, 7.55), set from 1.78. | OBSERVED (spot INFERRED) |
| O1 | Holds on the right wing (6.3, 4.4); starts his run toward the stagger only when O2's cut is read. | OBSERVED |
| X3 | Guards the inbounder on the court, shading left (-3.30, 1.00), hands up. | INFERRED |
| X2 | Denies O2 on the top side; runs into O5's back screen (contact 0.78 m at 1.70). | INFERRED |
| X5 | Guards O5. Decision 1 happens here. | INFERRED |
| X4, X1 | Guard O4 and O1 straight up. | INFERRED |

## Read 1: X2 caught (X5 stays home)

| player | job |
|---|---|
| X5 | Stays home near (-4.3, 5.4): nobody helps the lane. |
| O2 | Cuts free (open from the release to the catch), catches at C2 (-1.25, 3.35) at 2.36, gather step, layup at 3.03 (catch -> release 0.67 s). |
| O3 | Overhead lead pass at 1.95 (lane never within 0.6 m of a defender below 2.65 m). |
| Others | O4/O1 hold their spots: the stagger never starts. |

## Read 2: X5 helps on the cut, stays home after (shooter)

| player | job |
|---|---|
| X5 | Steps into the lane at (-3.15, 5.45) from 1.72 to stop O2, then recovers to (-2.35, 6.55) by 2.95 and stays home. |
| O2 | Not open: clears through to the right corner (empties the right side). |
| O5 | Leaves screen 1 at 2.25 and sets the second stagger screen S5 (-2.15, 7.55) by 3.08. |
| O4 | First stagger screen on X1 at S4, set 1.78-3.30. |
| O1 | Runs from the right wing over both screens (O4 at 3.06, O5 at 3.71) to the left wing; catches at C1 (-6.0, 5.3) at 4.80, 7.06 m from the basket (behind the arc), shoots at 5.22. |
| X1 | Trails through both screens; arrives 2.06 m away at the release (closeout late). |
| X3 | Shifts to (-2.85, 1.0) at 2.6-3.1. |
| O3 | Overhead skip pass at 4.27 (inside the 4.5 s limit). |

## Read 3: X5 switches out onto O1 (screener dives)

Identical to read 2 until decision 2 at 3.15.

| player | job |
|---|---|
| X5 | Switches out from 3.15 to take away O1's catch. |
| O5 | Finishes screen 2 (set 3.10-3.72), then slips to the rim: (-2.0, 7.15) at 3.92, (-1.6, 6.1) at 4.15, (-1.15, 4.9) at 4.38, catch at C5 (-0.75, 3.7) at 4.60; layup. |
| X1 | Trails to O5 but is 1.55 m away at the catch: nobody is left at the rim. |
| O3 | Overhead lead pass at 4.18. |

## Coaching points (what the video teaches)

1. The inbounder reads two defenders, in order: X2 (read 1), then X5 (reads 2 and 3).
2. Screens must be set and still before contact; the cutter waits for the screen.
3. O5 is the hidden threat: two screens, then the last option. Every screen creates a second threat.
4. All of it fits in the 5 seconds: the last pass leaves at 4.27 s at the latest.
