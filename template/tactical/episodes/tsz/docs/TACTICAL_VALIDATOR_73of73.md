# Triple Screen Zone Overload - tactical validator

73/73 PASS

| | scope | check | value |
|---|---|---|---|
| PASS | common | five attackers and five defenders | ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5'] |
| PASS | common | start spot O1 vs reference | 0.00 m |
| PASS | common | start spot O2 vs reference | 0.10 m |
| PASS | common | start spot O3 vs reference | 0.22 m |
| PASS | common | start spot O4 vs reference | 0.22 m |
| PASS | common | start spot O5 vs reference | 0.05 m |
| PASS | common | start spot X1 vs reference | 0.18 m |
| PASS | common | start spot X2 vs reference | 0.20 m |
| PASS | common | start spot X3 vs reference | 0.15 m |
| PASS | common | start spot X4 vs reference | 0.10 m |
| PASS | common | start spot X5 vs reference | 0.00 m |
| PASS | common | O5 starts in the LEFT dunker spot (not the corner) | (-2.65, 0.85) |
| PASS | common | O1 starts with the ball | O1 |
| PASS | common | O1 passes to O3 (left wing) | ('O3', [-5.55, 7.22]) |
| PASS | common | O2/O4 exchange without sharing a spot (min distance) | 1.83 m |
| PASS | common | O2 ends in the RIGHT corner behind the arc | [6.75, 1.45] |
| PASS | common | X1 steps out to the ball on the first pass (zone shift) | 1.91 m |
| PASS | common | zone adjusts as a unit (>= 3 defenders move on the pass) | 4 |
| PASS | common | SCREEN 1 O1 on X1: screener stationary from set to contact | 0.00 m/s |
| PASS | common | SCREEN 1: set >= 0.3 s before the contact (no moving screen) | 2.26 s |
| PASS | common | SCREEN 1: body contact distance (legal, no overlap) | 0.63 m |
| PASS | common | SCREEN 2 O4 on X2: screener stationary from set to contact | 0.00 m/s |
| PASS | common | SCREEN 2: set >= 0.3 s before the contact (no moving screen) | 2.16 s |
| PASS | common | SCREEN 2: body contact distance (legal, no overlap) | 0.60 m |
| PASS | common | SCREEN 3 O5 on X5: screener stationary from set to contact | 0.00 m/s |
| PASS | common | SCREEN 3: set >= 0.3 s before the contact (no moving screen) | 0.60 s |
| PASS | common | SCREEN 3: body contact distance (legal, no overlap) | 0.71 m |
| PASS | common | SCREEN 3 is blind: >= 1 normal step (0.9 m) from X5 when set | 1.00 m |
| PASS | common | SCREEN 3 outside X5's field of vision (angle ball-X5-screener > 100 deg) | 118 deg |
| PASS | common | O3 uses screen 1 (passes within 1.25 m of O1) | 0.99 m |
| PASS | common | O3 uses screen 2 (passes within 1.25 m of O4) | 1.17 m |
| PASS | common | O3 uses BOTH screens in order (1 then 2) with the ball | (5.272, 6.155) |
| PASS | common | no pass between the screens (O3 keeps the ball to the decision) |  |
| PASS | common | screen 3 timed between the two ball screens / before O3 reaches the right side | (5.272, 5.905, 6.155, 6.504, 7.476) |
| PASS | common | O3 path LEFT WING -> TOP -> RIGHT (no mirror) | (-5.55, 4.36) |
| PASS | common | X1 is alive (moves >= 0.8 m before the decision) | 7.97 m |
| PASS | common | X2 is alive (moves >= 0.8 m before the decision) | 4.92 m |
| PASS | common | X3 is alive (moves >= 0.8 m before the decision) | 2.43 m |
| PASS | common | X4 is alive (moves >= 0.8 m before the decision) | 1.93 m |
| PASS | common | X5 is alive (moves >= 0.8 m before the decision) | 2.54 m |
| PASS | common | X3 is the nearest defender to BOTH O3 and O2 (one defender, two threats) | ('X3', 'X3') |
| PASS | common | other defenders late to O3 (>= 2.0 m) and to O2 (>= 3.2 m): local, temporary 2 vs 1 | 2.78 / 6.76 m |
| PASS | common | X3 between the threats (< 3.6 m from each) | 2.48 / 3.41 m |
| PASS | common | O3 arrival spot = reference (inside the arc: long two, no +3) | 6.00 m from the rim |
| PASS | tsz-kick | identical to the other reads up to the decision state | 0.004 m |
| PASS | tsz-cut | identical to the other reads up to the decision state | 0.003 m |
| PASS | tsz-shoot | ball possession sequence | O1 -> O3 |
| PASS | tsz-shoot | no pass through a defender (min defender distance to the low ball in flight) | 1.57 m |
| PASS | tsz-shoot | no bodies through each other (min centre distance >= 0.5 m) | 0.58 m O4-X2 @6.67 |
| PASS | tsz-shoot | no teleport / superhuman speed (<= 7.5 m/s) | 4.63 m/s O3 |
| PASS | tsz-shoot | everyone inside the court | [] |
| PASS | tsz-shoot | READ 1: X3 stays with the corner (>= 2.4 m from the shooter at release) | 2.81 m |
| PASS | tsz-shoot | READ 1: shot window (nearest defender >= 1.6 m at release) | 2.36 m |
| PASS | tsz-shoot | READ 1: shot is a LONG TWO (inside the arc) -> no +3 graphic | 6.00 m |
| PASS | tsz-kick | ball possession sequence | O1 -> O3 -> O2 |
| PASS | tsz-kick | no pass through a defender (min defender distance to the low ball in flight) | 0.70 m |
| PASS | tsz-kick | no bodies through each other (min centre distance >= 0.5 m) | 0.58 m O4-X2 @6.67 |
| PASS | tsz-kick | no teleport / superhuman speed (<= 7.5 m/s) | 4.87 m/s X3 |
| PASS | tsz-kick | everyone inside the court | [] |
| PASS | tsz-kick | READ 2: X3 committed to O3 at the pass (<= 1.7 m) | 1.22 m |
| PASS | tsz-kick | READ 2: corner open at the catch (nearest defender >= 2.3 m) | 4.49 m |
| PASS | tsz-kick | READ 2: corner three (behind the line) | 6.75 |
| PASS | tsz-kick | READ 2: X3 recovers (closeout) instead of freezing |  |
| PASS | tsz-cut | ball possession sequence | O1 -> O3 -> O2 |
| PASS | tsz-cut | no pass through a defender (min defender distance to the low ball in flight) | 1.10 m |
| PASS | tsz-cut | no bodies through each other (min centre distance >= 0.5 m) | 0.58 m O4-X2 @6.67 |
| PASS | tsz-cut | no teleport / superhuman speed (<= 7.5 m/s) | 5.02 m/s O2 |
| PASS | tsz-cut | everyone inside the court | [] |
| PASS | tsz-cut | READ 3: X3 jumps the ball (<= 1.7 m from O3 at the pass) | 1.52 m |
| PASS | tsz-cut | READ 3: cutter open at the catch (nearest defender >= 1.4 m) | 1.85 m |
| PASS | tsz-cut | READ 3: cut ends in the short baseline area RIGHT of the lane (reference), not across the baseline | [2.77, 1.8] |
| PASS | tsz-cut | READ 3: finish at the rim (<= 1.6 m) | 1.20 m |
| PASS | tsz-cut | READ 3: interior help tries to arrive (X4/X5 within 2.6 m at release) | 1.02 m |
