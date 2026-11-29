# Screen advantage: O4 off O5's screen on X4

Verdict: **PASS**. Gates are E2A editorial lines, not universal basketball thresholds.

| Question | Result | Measurements | Gate |
|---|---|---|---|
| Q1_defender_close_before_screen | PASS | max_sep_m=1.22, mean_sep_m=1.13 | max <= 1.5 m in the 0.6 s before the screen is set |
| Q2_screen_legal | PASS | screener_drift_while_set_m=0.0, space_to_defender_at_set_m=1.23, closest_defender_screener_m=0.61, closest_at_s=4.108 | drift <= 0.15 m and >= 1.0 m of space when set (moving defender) |
| Q3_defender_route_changes | PASS | closest_to_screener_m=0.61, heading_change_deg=38.0, speed_before_mps=2.3, min_speed_after_mps=0.9 | closest <= 0.9 m AND (heading change >= 35 deg OR speed dip >= 40 %) |
| Q4_cutter_gains_advantage | PASS | sep_at_contact_m=0.79, sep_at_release_m=2.18, sep_at_catch_m=2.33, growth_m=1.24 | separation at catch >= 2x the closest pre-screen separation and >= 1.8 m |
| Q5_defender_recovery | PASS | defender_top_speed_observed_mps=3.9, shortest_path_m=4.22, route=around left of body at (-1.22,4.55), earliest_guarding_arrival_s=5.19, pass_release_s=4.6, catch_s=5.05 | even at his own top speed on the shortest path around the bodies, the defender arrives after the catch |
| Q6_help_switch | PASS | help_to_cutter_at_brush_m=1.36, at_release_m=1.64, at_catch_m=3.67 | help defender >= 1.5 m from the cutter at release (did not complete a switch) |
| Q7_cutter_available | PASS | nearest_defender=X4, nearest_m=2.33, defender_farther_from_passer_than_cutter=True | nearest defender >= 1.5 m at the catch and the defender is behind the cutter (farther from the passer) |
| Q8_passing_lane | PASS | min_defender_to_ball_m=1.64, defender=X3, at_s=4.65 | no defender within 1.0 m of the ball's flight (2D, ball moving at release->catch) |
| Q9_pass_legal | ref | tools/hidden_layup_validate.py (throw-in and finish sections) | |
| Q10_finish | ref | tools/hidden_layup_validate.py (throw-in and finish sections) | |
