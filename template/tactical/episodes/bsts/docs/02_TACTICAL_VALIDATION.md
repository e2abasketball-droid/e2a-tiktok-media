# BOX SCREEN-THE-SCREENER validator

**72/72 PASS** (engine dump /tmp/bsts/dump.json)

| | scope | check | value |
|---|---|---|---|
| PASS | box | five attackers and five defenders | ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5'] |
| PASS | box | O1 has the ball outside the arc (right slot) | [3.55, 9.45] |
| PASS | box | BOX: O4 low LEFT, O2 low RIGHT (near the blocks) | ([-2.55, 2.15], [2.55, 2.15]) |
| PASS | box | BOX: O5 left elbow, O3 right elbow (FT line level) | ([-2.55, 5.85], [2.55, 5.85]) |
| PASS | box | BOX is a rectangle (pairs aligned within 0.3 m) |  |
| PASS | box | X1 guards O1 (closest attacker at the start, between him and the rim) | 1.32 |
| PASS | box | X2 guards O2 (closest attacker at the start, between him and the rim) | 0.82 |
| PASS | box | X3 guards O3 (closest attacker at the start, between him and the rim) | 0.86 |
| PASS | box | X4 guards O4 (closest attacker at the start, between him and the rim) | 0.97 |
| PASS | box | X5 guards O5 (closest attacker at the start, between him and the rim) | 1.14 |
| PASS | box | action starts quickly (first screener moving before 0.5 s) |  |
| PASS | cross screen LOW | O2 stationary while screening (legal, no moving screen) | 0.00 m/s |
| PASS | cross screen LOW | O2 set before the contact (>= 0.25 s) | 1.16 s |
| PASS | cross screen LOW | X4 meets the screen (contact, centre distance <= 0.75 m) | 0.55 m |
| PASS | cross screen LOW | never through the body (O2-X4 >= 0.5 m) | 0.55 m |
| PASS | cross screen LOW | O4 uses the screen (passes within 1.6 m of O2) | 0.89 m |
| PASS | cross screen LOW | X4 recovers within 0.6 s of the contact (compact recovery, not frozen) | 0.43 s |
| PASS | cross screen LOW | X4 never frozen in the screen (< 70 % of any 0.6 s still) | 0 % |
| PASS | cross screen HIGH | O5 stationary while screening (legal, no moving screen) | 0.00 m/s |
| PASS | cross screen HIGH | O5 set before the contact (>= 0.25 s) | 1.02 s |
| PASS | cross screen HIGH | X3 meets the screen (contact, centre distance <= 0.75 m) | 0.52 m |
| PASS | cross screen HIGH | never through the body (O5-X3 >= 0.5 m) | 0.52 m |
| PASS | cross screen HIGH | O3 uses the screen (passes within 1.6 m of O5) | 0.79 m |
| PASS | cross screen HIGH | X3 recovers within 0.6 s of the contact (compact recovery, not frozen) | 0.39 s |
| PASS | cross screen HIGH | X3 never frozen in the screen (< 70 % of any 0.6 s still) | 0 % |
| PASS | cross screens | low action first, high action after (hierarchy: 0.2-1.0 s apart) | 0.48 s |
| PASS | cross screens | O4 ends on the RIGHT wing outside the arc, O3 on the LEFT wing | ([5.45, 6.95], [-5.55, 6.05]) |
| PASS | cross screens | X4 / X3 still attached after the screens (<= 2.4 m) | (2.4, 1.87) |
| PASS | handoff | O1 -> O4 pass on the wing catch (holder O4 after the pass) | O4 |
| PASS | handoff | HANDOFF O4 -> O1 hand to hand (chests <= 1.0 m through the exchange) | 0.90 m |
| PASS | handoff | hand to hand, not a throw: ball stays at hand height (0.85-1.35 m) and moves <= 0.8 m | z 1.05-1.14 m, 0.49 m |
| PASS | handoff | O1 owns the ball after the handoff | O1 |
| PASS | handoff | O4 stops to give it (<= 0.6 m/s at the exchange) | 0.00 m/s |
| PASS | handoff | O1 takes it on the move (>= 1.5 m/s) | 3.09 m/s |
| PASS | clear-out screen | O5 stationary while screening (legal, no moving screen) | 0.00 m/s |
| PASS | clear-out screen | O5 set before the contact (>= 0.25 s) | 1.28 s |
| PASS | clear-out screen | X4 meets the screen (contact, centre distance <= 0.75 m) | 0.58 m |
| PASS | clear-out screen | never through the body (O5-X4 >= 0.5 m) | 0.58 m |
| PASS | clear-out screen | O4 uses the screen (passes within 1.6 m of O5) | 0.95 m |
| PASS | clear-out screen | X4 recovers within 0.6 s of the contact (compact recovery, not frozen) | 0.45 s |
| PASS | clear-out screen | X4 never frozen in the screen (< 70 % of any 0.6 s still) | 0 % |
| PASS | clear-out | O4 ends on the LEFT side (still a threat, not vanished) | [-4.05, 7.9] |
| PASS | clear-out | O3 in the LEFT corner by the lob | [-6.75, 1.25] |
| PASS | screen the screener | the screener = earlier screener (O5 screened at least twice before being screened) |  |
| PASS | screen the screener | O2 stationary from set to contact (legal back screen) | 0.00 m/s |
| PASS | screen the screener | back screen set before O5 starts the cut (>= 0.25 s) | 0.30 s |
| PASS | screen the screener | BLIND screen: >= 1 normal step (0.9 m) from X5 when set (FIBA) | 1.35 m |
| PASS | screen the screener | O2 is on the RIM side of X5 (back screen, not a down screen) |  |
| PASS | screen the screener | X5's attention (O4) points away from the screener (> 100 deg) = he does not see it coming | 164 deg (ball 66 deg = peripheral) |
| PASS | screen the screener | X5 meets the screen (contact <= 0.75 m, never through) | 0.62 m |
| PASS | screen the screener | X5 recovers within 0.6 s (compact, accelerates to O5) | 0.49 s |
| PASS | screen the screener | no switch invented: X2 ends on O2 (the popper), X5 on O5 | 0.84 |
| PASS | screen the screener | O2 pops after the contact (second threat, >= 1.5 m) |  |
| PASS | cut + lob + finish | the cut is DIRECT (path <= 1.25 x straight line) | 5.31 / 5.22 m |
| PASS | cut + lob + finish | the cut is explosive (top speed >= 5.0 m/s) | 5.57 m/s |
| PASS | cut + lob + finish | window is REAL at the window mark (X5 behind O5: O5 closer to the rim) |  |
| PASS | cut + lob + finish | lob released AFTER the window opens | 0.08 s |
| PASS | cut + lob + finish | LOB over the defence (wherever it passes over a defender >= 2.75 m) | no defender under the flight |
| PASS | cut + lob + finish | it is a lob, not a bullet (apex >= 3.3 m) | 3.92 m |
| PASS | cut + lob + finish | O5 catches near the rim (<= 2.0 m) | 1.44 m |
| PASS | cut + lob + finish | separation from X5 at the catch is real but small (1.2-3.0 m) | 1.57 m |
| PASS | cut + lob + finish | help arrives: X3 within 1.8 m of O5 at the release (contest, late) | 1.30 m |
| PASS | cut + lob + finish | help is late: X3 > 1.0 m from O5 at the catch | 3.55 m |
| PASS | cut + lob + finish | X1 pressures the passer (<= 1.6 m at the lob) | 0.82 m |
| PASS | cut + lob + finish | finish = layup at the rim (no dunk invented) |  |
| PASS | cut + lob + finish | score only after the release (make > release) |  |
| PASS | defence alive | X1 never still > 1.5 s during the action | 1.08 s |
| PASS | defence alive | X2 never still > 1.5 s during the action | 1.22 s |
| PASS | defence alive | X3 never still > 1.5 s during the action | 0.90 s |
| PASS | defence alive | X4 never still > 1.5 s during the action | 0.15 s |
| PASS | defence alive | X5 never still > 1.5 s during the action | 1.13 s |
| PASS | ball | one ball, only legal holders (O1, O4, O5) | ['O1', 'O4', 'O5'] |
