# 2-1-2 Weak-Side Pin & Skip - tactical validator

61/61 PASS

| | scope | check | value |
|---|---|---|---|
| PASS | common | five attackers and five defenders | ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5'] |
| PASS | common | O1 starts with the ball at the top | O1 |
| PASS | common | offence 1-3-1: O2 right wing / O3 left wing behind the arc | ((5.35, 6.75), (-5.35, 6.75)) |
| PASS | common | offence 1-3-1: O4 at the high post, O5 low left | ((0.55, 6.05), (-3.05, 1.2)) |
| PASS | common | 2-1-2: two top defenders X1 (left) / X2 (right) above the FT line | ((-1.95, 7.25), (1.95, 7.25)) |
| PASS | common | 2-1-2: X5 in the middle at the high-post area (>= 4.3 m from the baseline, |x| < 0.8) | (0.05, 4.95) |
| PASS | common | 2-1-2: X5 clearly higher than the low pair (>= 2.2 m) = not a 2-3 centre | 2.70 m |
| PASS | common | 2-1-2: two low defenders X4 (left) / X3 (right) near the blocks | ((-2.85, 2.25), (2.85, 2.25)) |
| PASS | common | phase 0: ball to O3, X1 steps out to the left wing (zone follows the ball) | [-3.81, 6.88] |
| PASS | common | phase 0: ball back at the top, zone reset (X1/X2 symmetric within 0.6 m) | ((-1.8986236053416898, 7.518556913586187), (1.8947911689980765, 7.2112716748421395)) |
| PASS | common | O1 -> O2 (right wing) | O2 |
| PASS | common | X2 takes the ball (<= 1.6 m from O2) | 1.24 m |
| PASS | common | X1 sinks to the middle (|x| < 1.0, below 6.8) | (-0.35, 6.45) |
| PASS | common | X5 slides ball side (x > 0.8) and protects the post (y < 4.8) | (1.6, 4) |
| PASS | common | X3 shows help toward the ball then returns low | max y 3.05 |
| PASS | common | X4 stays as weak-side help in the lane (not all five leave the left side) | (-1.35, 2.3) |
| PASS | common | defence keeps coherent weak-side help (>= 2 defenders left of the middle at the skip) | 2 |
| PASS | common | O4 occupies the middle: ball-side elbow, X5 within 2.2 m (must respect him) | 1.59 m |
| PASS | common | O3 in the LEFT corner behind the line before the skip | (-6.85, 1.05) |
| PASS | common | O2 keeps the ball on the right wing until the skip (one ball) |  |
| PASS | common | O2 is a live threat (squares up / jabs >= 0.8 m of foot movement) | 1.05 m |
| PASS | common | PIN: O5 stationary from set through contact (no moving screen) | 0.00 m/s |
| PASS | common | PIN: set >= 1.0 s before the skip | 1.33 s |
| PASS | common | PIN is blind: >= 1 normal step (0.9 m) from X4 when set | 1.08 m |
| PASS | common | PIN outside X4's field of vision (angle ball-X4-screener > 110 deg) | 159 deg |
| PASS | common | PIN sits ON X4's straight recovery line to the corner (lateral offset <= 0.35 m) | offset 0.00 m, along 1.08 m |
| PASS | common | SKIP window: wherever the ball passes over a defender it is above standing reach (>= 2.75 m) | no defender under the flight |
| PASS | common | SKIP speed: flight 0.8-1.1 s over ~13 m (not a slow lob) | 1.02 s |
| PASS | common | SKIP height: apex 3.0-4.0 m (over the top line, not a balloon) | 3.47 m |
| PASS | zb212-inside | identical to the other read up to PIN_SKIP_DECISION_STATE | 0.000 m |
| PASS | common | X1 alive (moves >= 1.0 m before the decision) | 6.76 m |
| PASS | common | X2 alive (moves >= 1.0 m before the decision) | 7.00 m |
| PASS | common | X3 alive (moves >= 1.0 m before the decision) | 4.36 m |
| PASS | common | X4 alive (moves >= 1.0 m before the decision) | 2.76 m |
| PASS | common | X5 alive (moves >= 1.0 m before the decision) | 4.85 m |
| PASS | zb212-three | ball possession sequence | O1 -> O3 -> O1 -> O2 -> O3 |
| PASS | zb212-three | top/help defenders react DURING the skip flight (X1, X3, X5 move >= 0.6 m) | ['X1', 'X3', 'X5'] |
| PASS | zb212-three | X4 starts recovering during the flight (not after the catch) | 0.39 m in 0.45 s |
| PASS | zb212-three | no bodies through each other (min centre distance >= 0.5 m) | 0.61 m O5-X4 @6.70 |
| PASS | zb212-three | X4 meets the pin: contact distance 0.5-0.75 m (legal body contact, no overlap) | 0.61 m |
| PASS | zb212-three | no teleport / superhuman speed (<= 7.5 m/s) | 5.57 m/s X4 |
| PASS | zb212-three | X4 never parked on the screen (< 0.15 s below 0.4 m/s after the skip) | 0.03 s |
| PASS | zb212-three | everyone inside the court | [] |
| PASS | zb212-three | READ A: X4 delayed by the pin (>= 2.3 m from O3 at the catch) | 5.03 m |
| PASS | zb212-three | READ A: late contest, not a fabricated open three (X4 1.1-2.4 m at release) | 2.32 m |
| PASS | zb212-three | READ A: corner three behind the line | (-6.85, 1.05) |
| PASS | zb212-three | READ A: X4 keeps closing (contest) after the release | 1.28 m |
| PASS | zb212-inside | ball possession sequence | O1 -> O3 -> O1 -> O2 -> O3 -> O5 |
| PASS | zb212-inside | top/help defenders react DURING the skip flight (X1, X3, X5 move >= 0.6 m) | ['X1', 'X3', 'X5'] |
| PASS | zb212-inside | X4 starts recovering during the flight (not after the catch) | 0.47 m in 0.45 s |
| PASS | zb212-inside | no bodies through each other (min centre distance >= 0.5 m) | 0.57 m O5-X4 @6.60 |
| PASS | zb212-inside | X4 meets the pin: contact distance 0.5-0.75 m (legal body contact, no overlap) | 0.57 m |
| PASS | zb212-inside | no teleport / superhuman speed (<= 7.5 m/s) | 5.88 m/s X4 |
| PASS | zb212-inside | X4 never parked on the screen (< 0.15 s below 0.4 m/s after the skip) | 0.02 s |
| PASS | zb212-inside | everyone inside the court | [] |
| PASS | zb212-inside | READ B: X4 recovered (<= 1.3 m from O3 when O3 passes): no comfortable shot | 1.27 m |
| PASS | zb212-inside | READ B: inside window at the catch (nearest defender to O5 >= 1.2 m) | 1.43 m |
| PASS | zb212-inside | READ B: bounce pass never goes through a defender (min distance >= 0.6 m) | 0.77 m |
| PASS | zb212-inside | READ B: finish at the rim (<= 1.6 m) | 0.57 m |
| PASS | zb212-inside | READ B: X5/X3 rotate and arrive to contest (honest help, <= 2.0 m at release) | 0.99 m |
| PASS | zb212-inside | READ B: X5 is not frozen (moves >= 1.5 m to the paint) | 2.39 m |
