# E2A Lab A2 - ball/pass/body validation suite

## Fixtures: 12/12 behave as expected

| | fixture | planted violation(s) | missed by validators | false alarms |
|---|---|---|---|---|
| PASS | F01_clean_dribble_pass_finish - Legal dribble, clear chest pass, controlled catch, finish facing the rim | none (clean) | - | - |
| PASS | F02_carry_without_dribble - Runs 4 m holding the ball: travel | NO_TRAVEL | - | - |
| PASS | F03_dribble_never_touches_floor - Dribble flag on but the ball never reaches the floor | DRIBBLE_POCKET | DRIBBLE_CONTACT (known gap, still missed) | - |
| PASS | F04_ball_teleport - Ball jumps 3 m in one frame | BALL_CONTINUITY, HOLDER_DISTANCE | - | - |
| PASS | F05_pass_through_defender - Chest pass flies through X2 | PASS_LANE_CLEAR | - | - |
| PASS | F06_pass_to_defender - O1 passes straight to X2 | PASS_TARGET_TEAMMATE | - | - |
| PASS | F07_pass_without_squaring_up - Pass 90 deg away from the body heading | PASS_LOWER_BODY, PASS_ORIENTATION | - | - |
| PASS | F08_catch_not_completed - Ball arrives 2 m from the receiver, then snaps to his hands | BALL_CONTINUITY, CATCH_ARRIVAL | - | - |
| PASS | F09_bodies_interpenetrate - X2 stands inside O2 for 0.6 s | BODY_OVERLAP | - | - |
| PASS | F10_shot_back_to_rim_no_control - Catch-and-shoot in 0.03 s with the back to the basket | CATCH_CONTROL, SHOT_ORIENTATION | - | - |
| PASS | F11_stationary_dribble_legal - Standing pound dribble then a squared pass | none (clean) | - | - |
| PASS | F12_floating_ball - Holder O1, ball 1.5 m away from his body | BALL_CONTINUITY, HOLDER_DISTANCE | - | - |
