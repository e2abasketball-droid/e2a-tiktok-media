# BSTS V2 gates (engine dump)

| | scope | check | value |
|---|---|---|---|
| PASS | handoff | APPROACH with intent: O1 >= 2.4 m/s when the ball is handed over | 3.12 |
| PASS | handoff | HANDOFF_CONTACT: giver and receiver within hand reach (0.6-1.05 m centre to centre) | 0.94 |
| PASS | handoff | POSSESSION_TRANSFER: one ball, no teleport (ball speed <= 26 m/s every frame) | max ok |
| PASS | handoff | DRIBBLE_INITIATION: first dribble starts <= 0.2 s after the transfer (one rip/gather beat) | 0.16 |
| PASS | handoff | DRIBBLE_INITIATION: ball on the floor <= 0.45 s after the transfer (no walking with the ball) | 0.37 |
| PASS | handoff | CONTROLLED_DRIBBLE: 2-4 floor contacts on the exit, live dribble never > 0.6 s without a floor contact | {'contacts': [6.52, 7], 'max_gap': 0.55} |
| PASS | handoff | EXPLOSIVE_EXIT: O1 accelerates after the catch (peak >= 4.2 m/s, >= +1.2 m/s over the catch speed) | {'catch': 3.49, 'peak': 4.8, 'peak_t': 6.4} |
| PASS | handoff | DECELERATION: sporty stop (< 0.4 m/s) within 1.1 s of the peak | 0.7 |
| PASS | handoff | TRIPLE_THREAT_OR_PASS_READY: after the pick-up only a legal jab/pivot (body <= 1.3 m/s, <= 0.4 m from the stop spot) | {'fast_frames': [], 'max_from_stop_m': 0.25} |
| PASS | handoff | no illegal re-dribble after the pick-up | 0 |
| PASS | X1 | X1 never behind the receiver: always on the rim side of O1 (projection > 0) from the hand-off to the pass | 0.78 |
| PASS | X1 | advantage is temporary: max separation <= 2.5 m | {'max': 2.5, 't': 6.63} |
| PASS | X1 | during the hesitation probe / retreat dribble X1 stays attached (<= 1.6 m) | 1.3 |
| PASS | X1 | stabilised separation 0.7-1.3 m (O1 stopped, before the jab) | {'min': 0.99, 'max': 1.1} |
| PASS | X1 | recovers to <= 1.3 m within 0.9 s of the max separation | 0.52 |
| PASS | X1 | no idle: X1 never frozen > 0.5 s (stance keeps small foot adjustments) | ok |
| PASS | X1 | no teleport: X1 speed <= 7.0 m/s | 4.63 |
| PASS | defence | X1 never frozen >= 0.8 s during live action | ok |
| PASS | defence | X2 never frozen >= 0.8 s during live action | ok |
| PASS | defence | X3 never frozen >= 0.8 s during live action | ok |
| PASS | defence | X4 never frozen >= 0.8 s during live action | ok |
| PASS | defence | X5 never frozen >= 0.8 s during live action | ok |
| PASS | after the score | the made ball drops through the net with nobody under it (ball >= 0.4 m from every body centre) | ok |

23/23 PASS
