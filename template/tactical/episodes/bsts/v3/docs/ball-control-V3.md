# E2A Ball Control / Pass Orientation / Stationary Hand-off - bsts-v3

10/10 PASS (dump dump.json, 60 Hz). Automatic flags only: combine with visual + sports review.

| | scope | check | value |
|---|---|---|---|
| PASS | ball | BALL_SINGLE_STATE: one owner or in flight every frame before the score | "ok" |
| PASS | ball | BALL_CONTINUITY: ball speed <= 26 m/s every frame (no teleport / socket jump) | "ok" |
| PASS | ball | BALL_CONTINUITY: ball never below the floor (z >= 0.10 m) | "ok" |
| PASS | possession | NO_TRAVEL: no holder carries the ball without a dribble (<= 1.0 m after the gather, no run > 0.3 s) | "ok" |
| PASS | possession | DRIBBLE_CONTACT: a moving dribbler touches the floor at least every 0.75 s | "ok" |
| PASS | passing | PASS_ORIENTATION: body squared to the target at release and 0.2 s before (style limits) | [{"pass": "O1->O4", "t0": 4.1, "style": "chest", "body_vs_target_deg": 7.7, "at_t0_minus_0.2": 15.6, "limit": 35, "travel_facing_deg": [5, 0, 0]}, {"pass": "O4->O1", "t0": 5.849, "style": "handoff", "body_vs_target_deg": 12.2, "at_t0_minus_0.2": 44.6, "limit": 110}, {"pass": "O1->O5", "t0": 10.417, "style": "overhead", "body_vs_target_deg": 24.5, "at_t0_minus_0.2": 3.5, "limit": 50, "travel_facing |
| PASS | passing | PASS_LOWER_BODY: hips/feet travel facing agrees with the target at t0-0.2 / -0.1 / t0 (no "passing backwards" look) | "ok" |
| PASS | passing | PASS_FLIGHT: the ball leaves from the passer (first flight frame <= 0.6 m from his centre) | "ok" |
| PASS | handoff | STATIONARY_HOLDER O4: established after the catch, no travel until the transfer (4.77-5.85 s) | {"max_disp_m": 0.0, "max_speed": 0.0} |
| PASS | handoff | STATIONARY_HOLDER O4: next move starts only after the transfer | "ok" |
