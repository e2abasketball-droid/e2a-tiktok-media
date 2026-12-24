# Motion States + Defensive Reaction + Ball Ownership suite (Innovation Lab S2, motion6, 2026-12-21)

All opt-in, Python only, no engine file touched. New play ids only (`<id>-dr`, written to /tmp by the battery; none committed).

| file | role |
|---|---|
| `tools/lab/motion/states.py` | Basketball Motion State machine: per-player states (17 + `hold`), transition table `ALLOWED`, `MIN_DUR`, timing rules, checker |
| `tools/lab/motion/defense_react.py` | opt-in defensive reaction layer (`-dr` plays) + before/after battery (metrics, lint, qc2, test-play, states) |
| `tools/lab/ball/ownership_suite.py` | ball ownership matrix: positive + negative per situation; new opt-in check `HAND_CHANGE_NO_FLOOR`; 7 new fixtures OS01–OS07 |
| `tools/lab/motion/dr_proof.py` | visual proof: IntegDemo props (top / player height), 2D trace sheet, still strip |
| `tools/tests/test_lab_motion6.py` | 15 tests |

```
python3 -I tools/lab/motion/states.py --catalog --recent --md table.md          # 35 plays, ~0.5 s
python3 -I tools/lab/motion/states.py template/tactical/plays/horns-rp-a-help.json --timeline
python3 -I tools/lab/motion/defense_react.py horns-rp-a-help --out /tmp/x/horns-rp-a-help-dr.json
python3 -I tools/lab/motion/defense_react.py --battery --recent --out-dir /tmp/lab/motion6/dr   # ~4 min (node test-play + qc2)
python3 -I tools/lab/ball/ownership_suite.py
python3 -m pytest -q tools/tests/test_lab_motion6.py
```

## 1. Motion State machine (`states.py`)
States from ball events (highest priority) > actions > kinematics (engine spline, 30 Hz). Offence: idle run sprint dribble
change-direction pass receive shoot jump set-screen roll pop cut hold. Defence: idle run sprint stance slide closeout recover
change-direction. Speed hysteresis 0.4/0.25 m/s (no idle/run flicker). Rules: ILLEGAL_TRANSITION, SHORT_STATE, SUDDEN_STOP /
SUDDEN_START (> 9 WARN, > 14 ERROR m/s²), ORIENTATION_SNAP (> 100° in 0.2 s at > 2.5 m/s), SCREEN_NOT_SET (screener still moving
< 0.15 s before the screen action), SCREEN_MOVING, CATCH_SHOOT_GATHER (< 0.25 ERROR / < 0.40 WARN), SHOT_ON_THE_RUN,
CATCH_AT_SPRINT, CLOSEOUT_NO_CHOP (arrival > 2.5 ERROR / > 1.6 WARN m/s), CARRY (> 1.2 m held without dribble outside gather
windows), STATIC_DEFENDER (> 1 s still while ball and man move). Thresholds: literature-scale estimates, not fitted.

Results, 23 catalogue + 12 recent v2/v3/gf plays (codes: ILL illegal transition, SHRT short state, STOP/STRT sudden stop/start,
SNAP, SCR screen not set, SCRM moving screen, GATH gather, SRUN, CSPR, CHOP closeout, CARRY, STAT static defender):

| play | ERR | WARN | ILL | SHRT | STOP | STRT | SNAP | SCR | SCRM | GATH | SRUN | CSPR | CHOP | CARRY | STAT |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| spain-a-roll | 1 | 4 | 0 | 1 | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| spain-b-pop | 1 | 6 | 0 | 2 | 1 | 1 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 1 |
| spain-d-drop | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| spain-e-switch | 1 | 5 | 0 | 4 | 0 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hammer-a-skip | 1 | 5 | 0 | 2 | 1 | 1 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| hammer-b-rim | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| elevator-a-chase | 0 | 6 | 0 | 0 | 2 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| elevator-b-switch | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| horns-rp-a-help | 2 | 3 | 0 | 2 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| horns-rp-b-stay | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| chicago-v3-trail-drive | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| chicago-v3-under-three | 1 | 2 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| floppy-a-curl | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| floppy-b-fade | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| pistol-a-under | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pistol-b-over | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| slip-a-dive | 0 | 3 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 1 |
| slip-b-pullup | 1 | 3 | 0 | 1 | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| zone23-a-nail | 0 | 2 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| zone23-b-skip | 1 | 7 | 0 | 2 | 2 | 2 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 0 |
| zone23-c-slow | 1 | 4 | 0 | 2 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| e2al5-deny-good | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| e2al5-broken-good | 0 | 6 | 0 | 1 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| horns-rp-a-help-v2 | 1 | 5 | 0 | 3 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| horns-rp-a-help-v3 | 1 | 4 | 0 | 2 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| horns-rp-a-help-gf | 2 | 4 | 0 | 3 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| horns-rp-b-stay-v2 | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| horns-rp-b-stay-v3 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| horns-rp-b-stay-gf | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lab-lm-right-v2 | 0 | 2 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lab-lm-right-v3 | 0 | 2 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lab-lm-wrong-v2 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| e2al5-deny-good-gf | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| e2al5-broken-good-gf | 0 | 2 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| e2al-c3-good-gf | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| **total (35)** | **24** | **85** | 0 | 39 | 20 | 13 | 0 | 19 | 2 | 5 | 0 | 1 | 7 | 0 | 3 |

Reading: the dominant real finding is **SCREEN_NOT_SET (19)**: in every PnR family the screener is still arriving when the
screen action starts (0.00–0.13 s set) — the "unrealistic screens" complaint, measurable. Closeouts that arrive running
(CHOP 7: horns-rp-a-help X4 3.8 m/s, zone23 X2 4.8 m/s) improve in the v2/v3 re-authors (X4 1.8 m/s = WARN). 0 CARRY and 0
ILLEGAL_TRANSITION after fixes (the 3 early ILLEGAL were classifier bugs: layup window swallowing the catch). SHORT_STATE are
mostly 0.1 s recover/slide blips in defenders.

## 2. Defensive reaction layer (`defense_react.py`, version dr1)
Only authored STOPS (≥ 0.8 s) of man-to-man defenders are animated; every authored move, the offence, and zone plays are
untouched. Target = man-to-man ideal (on ball 1 m off on the man→rim line; one pass away deny 25 % toward the ball; two passes
away help 40 %, continuous blend 5–8 m), lag 0.25 s, gain 1.3, Whittaker-smoothed, **pinned exactly** at the stop ends and at
anchors (claim marks naming the defender or `open`, every shot/layup release, his own ball events, screens on him; frozen
until `reacts_after` claims are satisfied), then turned into **slide-step bursts** (hold, then a min-jerk slide when the target
is > 0.12 m away; a slow creep read as skating in qc2 FOOT_SKATE_PROXY). Limits: ≤ 3.5 m/s, ≤ 6 m/s² (0.1 s), ≤ 1.6 m,
separation ≥ 0.8 m from everyone (unless authored closer), passing lanes ≥ 0.8 m (unless authored closer), else scaled down.

Battery (35 plays; *statue* = frames inside a 1.5 s window where the defender stays within 0.10 m while the ball travels > 3 m;
*static (ball)* = defender < 0.15 m/s while the ball moves > 1 m/s; *man+ball* = also his man moving):

| play | windows | statue b/a | static (ball) b/a | static (man+ball) b/a | dist to man b/a | dev ideal b/a | lint ERR b/a | qc2 ERR b/a | qc2 HEUR b/a | test-play FAIL b/a | states ERR b/a |
|---|---|---|---|---|---|---|---|---|---|---|---|
| spain-a-roll | 2 | 417 / 277 | 309 / 243 | 65 / 65 | 1.639 / 1.64 | 2.064 / 2.063 | 1 / 1 | 1 / 1 | 21 / 21 | 0 / 0 | 1 / 1 |
| spain-b-pop | 2 | 544 / 386 | 413 / 349 | 62 / 62 | 1.916 / 1.919 | 2.196 / 2.192 | 4 / 4 | 4 / 4 | 35 / 35 | 0 / 0 | 1 / 1 |
| spain-d-drop | 0 | 481 / 481 | 264 / 264 | 35 / 35 | 1.473 / 1.473 | 1.756 / 1.756 | 0 / 0 | 1 / 1 | 14 / 14 | 0 / 0 | 1 / 1 |
| spain-e-switch | 2 | 449 / 287 | 255 / 199 | 37 / 37 | 2.134 / 2.136 | 2.277 / 2.273 | 0 / 0 | 0 / 0 | 24 / 24 | 1 / 1 | 1 / 1 |
| hammer-a-skip | 2 | 544 / 394 | 377 / 301 | 16 / 16 | 1.881 / 1.884 | 2.129 / 2.11 | 2 / 2 | 2 / 2 | 29 / 29 | 0 / 0 | 1 / 1 |
| hammer-b-rim | 0 | 315 / 315 | 257 / 257 | 31 / 31 | 1.617 / 1.617 | 1.705 / 1.705 | 2 / 2 | 3 / 3 | 19 / 19 | 0 / 0 | 1 / 1 |
| elevator-a-chase | 3 | 278 / 107 | 165 / 116 | 0 / 0 | 1.371 / 1.367 | 1.279 / 1.287 | 3 / 3 | 7 / 7 | 36 / 36 | 0 / 0 | 0 / 0 |
| elevator-b-switch | 1 | 158 / 112 | 100 / 91 | 16 / 16 | 1.986 / 1.988 | 2.017 / 2.02 | 2 / 2 | 2 / 2 | 31 / 31 | 0 / 0 | 0 / 0 |
| horns-rp-a-help | 3 | 449 / 420 | 329 / 306 | 7 / 7 | 1.364 / 1.365 | 1.987 / 1.992 | 6 / 6 | 6 / 6 | 37 / 37 | 0 / 0 | 2 / 2 |
| horns-rp-b-stay | 3 | 316 / 316 | 266 / 254 | 8 / 8 | 1.264 / 1.275 | 1.928 / 1.936 | 4 / 4 | 4 / 4 | 33 / 33 | 0 / 0 | 1 / 1 |
| chicago-v3-trail-drive | 0 | 103 / 103 | 201 / 201 | 16 / 16 | 1.834 / 1.834 | 1.539 / 1.539 | 2 / 2 | 2 / 2 | 32 / 32 | 0 / 0 | 1 / 1 |
| chicago-v3-under-three | 0 | 336 / 336 | 204 / 204 | 10 / 10 | 1.538 / 1.538 | 1.313 / 1.313 | 1 / 1 | 1 / 1 | 19 / 19 | 0 / 0 | 1 / 1 |
| floppy-a-curl | 0 | 351 / 351 | 195 / 195 | 8 / 8 | 1.423 / 1.423 | 2.075 / 2.075 | 1 / 1 | 1 / 1 | 12 / 12 | 0 / 0 | 0 / 0 |
| floppy-b-fade | 0 | 610 / 610 | 269 / 269 | 1 / 1 | 1.529 / 1.529 | 1.968 / 1.968 | 0 / 0 | 2 / 2 | 11 / 11 | 0 / 0 | 0 / 0 |
| pistol-a-under | 2 | 621 / 486 | 411 / 314 | 38 / 38 | 1.567 / 1.601 | 1.682 / 1.651 | 0 / 0 | 4 / 4 | 23 / 23 | 0 / 0 | 1 / 1 |
| pistol-b-over | 2 | 681 / 370 | 531 / 387 | 66 / 66 | 1.507 / 1.587 | 2.125 / 2.073 | 0 / 0 | 4 / 4 | 32 / 32 | 0 / 0 | 1 / 1 |
| slip-a-dive | 2 | 403 / 299 | 227 / 187 | 32 / 32 | 2.168 / 2.169 | 2.348 / 2.339 | 0 / 0 | 0 / 0 | 12 / 12 | 0 / 0 | 0 / 0 |
| slip-b-pullup | 1 | 498 / 442 | 286 / 260 | 10 / 10 | 1.628 / 1.627 | 1.608 / 1.607 | 1 / 1 | 1 / 1 | 18 / 18 | 0 / 0 | 1 / 1 |
| zone23-a-nail | 0 | 0 / 0 | 0 / 0 | 0 / 0 | None / None | None / None | 4 / 4 | 6 / 6 | 11 / 11 | 0 / 0 | 0 / 0 |
| zone23-b-skip | 0 | 0 / 0 | 0 / 0 | 0 / 0 | None / None | None / None | 0 / 0 | 1 / 1 | 18 / 18 | 0 / 0 | 1 / 1 |
| zone23-c-slow | 0 | 0 / 0 | 0 / 0 | 0 / 0 | None / None | None / None | 0 / 0 | 1 / 1 | 17 / 17 | 0 / 0 | 1 / 1 |
| e2al5-deny-good | 0 | 0 / 0 | 0 / 0 | 0 / 0 | None / None | None / None | 0 / 0 | 0 / 0 | 23 / 23 | 0 / 0 | 0 / 0 |
| e2al5-broken-good | 0 | 0 / 0 | 0 / 0 | 0 / 0 | None / None | None / None | 1 / 1 | 1 / 1 | 59 / 59 | 0 / 0 | 0 / 0 |
| horns-rp-a-help-v2 | 3 | 449 / 420 | 326 / 303 | 7 / 7 | 1.362 / 1.362 | 1.979 / 1.984 | 2 / 2 | 2 / 2 | 32 / 32 | 0 / 0 | 1 / 1 |
| horns-rp-a-help-v3 | 3 | 449 / 420 | 321 / 298 | 2 / 2 | 1.361 / 1.362 | 1.982 / 1.987 | 0 / 0 | 0 / 0 | 29 / 29 | 0 / 0 | 1 / 1 |
| horns-rp-a-help-gf | 3 | 450 / 383 | 265 / 242 | 0 / 0 | 1.371 / 1.371 | 1.999 / 2.004 | 0 / 0 | 0 / 0 | 35 / 35 | 0 / 0 | 2 / 2 |
| horns-rp-b-stay-v2 | 3 | 316 / 316 | 235 / 223 | 8 / 8 | 1.275 / 1.286 | 1.942 / 1.949 | 4 / 4 | 4 / 4 | 28 / 28 | 0 / 0 | 1 / 1 |
| horns-rp-b-stay-v3 | 3 | 306 / 306 | 218 / 206 | 3 / 3 | 1.283 / 1.294 | 1.94 / 1.947 | 0 / 0 | 0 / 0 | 22 / 22 | 0 / 0 | 1 / 1 |
| horns-rp-b-stay-gf | 3 | 310 / 310 | 207 / 194 | 0 / 0 | 1.26 / 1.273 | 1.921 / 1.932 | 0 / 0 | 0 / 0 | 30 / 30 | 0 / 0 | 1 / 1 |
| lab-lm-right-v2 | 1 | 157 / 157 | 121 / 121 | 3 / 3 | 2.237 / 2.267 | 1.609 / 1.581 | 10 / 10 | 0 / 0 | 10 / 10 | 2 / 2 | 0 / 0 |
| lab-lm-right-v3 | 1 | 157 / 157 | 158 / 158 | 7 / 7 | 2.289 / 2.319 | 1.66 / 1.631 | 0 / 0 | 0 / 0 | 11 / 11 | 1 / 1 | 0 / 0 |
| lab-lm-wrong-v2 | 1 | 518 / 450 | 290 / 273 | 3 / 3 | 2.622 / 2.629 | 2.036 / 2.023 | 6 / 6 | 0 / 0 | 16 / 16 | 2 / 2 | 0 / 0 |
| e2al5-deny-good-gf | 0 | 0 / 0 | 0 / 0 | 0 / 0 | None / None | None / None | 0 / 0 | 0 / 0 | 20 / 20 | 0 / 0 | 0 / 0 |
| e2al5-broken-good-gf | 0 | 0 / 0 | 0 / 0 | 0 / 0 | None / None | None / None | 0 / 0 | 0 / 0 | 48 / 48 | 0 / 0 | 0 / 0 |
| e2al-c3-good-gf | 0 | 0 / 0 | 0 / 0 | 0 / 0 | None / None | None / None | 0 / 0 | 0 / 0 | 4 / 4 | 1 / 1 | 1 / 1 |
| **total (35)** | 46 | **10666 / 9011** | **7200 / 6415** | **491 / 491** | | | **56 / 56** | **60 / 60** | **851 / 851** | **7 / 7** | **24 / 24** |

Verdict: statue frames −15.5 % overall (pistol-b-over 681→370, spain-a-roll 417→277), static-while-ball-moves −11 %;
**lint ERROR, qc2 ERROR, qc2 HEURISTIC, test-play FAIL (claims included) and states ERROR all identical before/after** on the
35 plays. Distance to the assigned man barely changes (the layer is deliberately small: median window peak 0.36 m, max 1.41 m).
Not done (honest): stance ORIENTATION is left to the existing `stance` actions (face man) — no face changes; help-and-recover
and chase-over-screens stay as authored (anchored, not regenerated); the "man+ball" static frames (491) mostly sit inside
screen anchors (a screened defender is held by the screen), so they do not move; zone defences are not handled.

## 3. Ball ownership suite (`ownership_suite.py`)
18/18 rows behave: dribble (FX01 / FX10, OS01), crossover (FX02 / OS02 new rule), pass (FX05, FX04 / FX12), catch (FX06 /
OS03 CATCH_MISS), shot (FX06 / OS04 PHANTOM_SCORE), layup (FX07 / FX08 TRAVEL), rebound (FX13 / OS05 WRONG_RECEIVER), change of
possession (OS06 intercept / OS07 TELEPORT). `HAND_CHANGE_NO_FLOOR` uses a ±0.12 m side hysteresis: 0 hits on engine dumps of
spain-a-roll, horns-rp-a-help, slip-b-pullup, pistol-a-under (without hysteresis horns gave 6 false positives).

## 4. Visual proof (stills only, no clip: each v33 still took ~4–5 min under the shared render lock)
Showroom `S2/C_motion6/`: `pistol-b-over_traces.jpg`, `hammer-a-skip_traces.jpg` (2D, authored grey vs dr1 gold);
`pistol-b-over_strip.jpg` (real Tactical3D v33 through IntegDemo: top view t = 2.9 / 3.9 s + player-height view t = 2.9 s,
before/after), `hammer-a-skip_strip.jpg` (top view t = 1.9 s). The 3D top view is mirrored in x relative to the 2D traces
(engine camera convention, yaw 0). 8 stills rendered in total; human review needed to judge whether the slides read natural.


## 3. SCREEN_NOT_SET fix (bbfix, S2 wave 2, 2026-12-21)
Generator rule (OPT-IN, default behaviour unchanged): `feasible.screen_arrival(t_contact, screen_set_lead=0.15)` = contact - 0.15 -
0.05 s margin (spline tail), `feasible.plan_screen(...)`, and `go_feasible(..., screen_contact=t, screen_set_lead=0.15)`.
Fixer: `python3 -I tools/lab/motion/screen_set_fix.py --defects --out-dir DIR --validate [--install]` re-times ONLY the screener's
approach run (same engine-sampled path) so he arrives by `screen_arrival`: **shift** (whole run earlier, identical speed, eats
standing time), **compress** (feasible under LIMITS / QC_SAFE), or **fly** (a run that starts at t = 0 starts already moving: the
'fly' first waypoint play.ts supports; v0 <= 5 m/s, QC_SAFE). Ball events, claims, screens/actions, paths and other players are
untouched; new ids `<id>-ss` (never overwrites). Before -> after on the 19 plays (states, lint_play, qc2 --no-skeleton on the
engine dump, test-play.mts, run_ball_suite):

| play | new id | method (screener) | SCREEN_NOT_SET | states ERR | lint_play ERR | qc2 ERR | test-play | ball suite | installed |
|---|---|---|---|---|---|---|---|---|---|
| spain-a-roll | spain-a-roll-ss | fly O5 | 1 -> 0 | 1 -> 0 | 1 -> 1 | 1 -> 1 | 21/21 -> 21/21 | 13/15 -> 13/15 | yes |
| spain-b-pop | spain-b-pop-ss | fly O5 | 1 -> 0 | 1 -> 0 | 4 -> 4 | 4 -> 4 | 22/22 -> 22/22 | 13/15 -> 13/15 | yes |
| spain-d-drop | spain-d-drop-ss | fly O5 | 1 -> 0 | 1 -> 0 | 0 -> 0 | 1 -> 1 | 16/16 -> 16/16 | 15/15 -> 15/15 | yes |
| spain-e-switch | spain-e-switch-ss | fly O5 | 1 -> 0 | 1 -> 0 | 0 -> 0 | 0 -> 0 | 18/19 -> 18/19 | 15/15 -> 15/15 | yes |
| hammer-a-skip | hammer-a-skip-ss | shift O4 | 1 -> 0 | 1 -> 0 | 2 -> 2 | 2 -> 2 | 21/21 -> 21/21 | 15/15 -> 15/15 | yes |
| hammer-b-rim | hammer-b-rim-ss | shift O4 | 1 -> 0 | 1 -> 0 | 2 -> 2 | 3 -> 4 | 16/16 -> 16/16 | 15/15 -> 15/15 | no (qc2 +1 BODY_YAW_RATE O4) |
| horns-rp-a-help | horns-rp-a-help-ss | shift O5 | 1 -> 0 | 2 -> 1 | 6 -> 6 | 6 -> 6 | 25/25 -> 25/25 | 15/15 -> 15/15 | yes |
| horns-rp-b-stay | horns-rp-b-stay-ss | shift O5 | 1 -> 0 | 1 -> 0 | 4 -> 4 | 4 -> 4 | 24/24 -> 24/24 | 15/15 -> 15/15 | yes |
| chicago-v3-trail-drive | chicago-v3-trail-drive-ss | fly O4 | 1 -> 0 | 1 -> 0 | 2 -> 2 | 2 -> 2 | 23/23 -> 23/23 | 15/15 -> 15/15 | yes |
| chicago-v3-under-three | chicago-v3-under-three-ss | fly O4 | 1 -> 0 | 1 -> 0 | 1 -> 1 | 1 -> 1 | 23/23 -> 23/23 | 15/15 -> 15/15 | yes |
| pistol-a-under | pistol-a-under-ss | shift O5 | 1 -> 0 | 1 -> 0 | 0 -> 0 | 4 -> 4 | 22/22 -> 22/22 | 15/15 -> 15/15 | yes |
| pistol-b-over | pistol-b-over-ss | shift O5 | 1 -> 0 | 1 -> 0 | 0 -> 0 | 4 -> 4 | 25/25 -> 25/25 | 15/15 -> 15/15 | yes |
| slip-b-pullup | slip-b-pullup-ss | shift O5 | 1 -> 0 | 1 -> 0 | 1 -> 1 | 1 -> 1 | 17/17 -> 17/17 | 15/15 -> 15/15 | yes |
| horns-rp-a-help-v2 | horns-rp-a-help-v2-ss | shift O5 | 1 -> 0 | 1 -> 0 | 2 -> 2 | 2 -> 2 | 25/25 -> 25/25 | 15/15 -> 15/15 | yes |
| horns-rp-a-help-v3 | horns-rp-a-help-v3-ss | shift O5 | 1 -> 0 | 1 -> 0 | 0 -> 0 | 0 -> 0 | 25/25 -> 25/25 | 15/15 -> 15/15 | yes |
| horns-rp-a-help-gf | horns-rp-a-help-gf-ss | shift O5 | 1 -> 0 | 2 -> 1 | 0 -> 0 | 0 -> 0 | 25/25 -> 25/25 | 15/15 -> 15/15 | yes |
| horns-rp-b-stay-v2 | horns-rp-b-stay-v2-ss | shift O5 | 1 -> 0 | 1 -> 0 | 4 -> 4 | 4 -> 4 | 24/24 -> 24/24 | 15/15 -> 15/15 | yes |
| horns-rp-b-stay-v3 | horns-rp-b-stay-v3-ss | shift O5 | 1 -> 0 | 1 -> 0 | 0 -> 0 | 0 -> 0 | 24/24 -> 24/24 | 15/15 -> 15/15 | yes |
| horns-rp-b-stay-gf | horns-rp-b-stay-gf-ss | shift O5 | 1 -> 0 | 1 -> 0 | 0 -> 0 | 0 -> 0 | 24/24 -> 24/24 | 15/15 -> 15/15 | yes |

19/19 SCREEN_NOT_SET cleared; 0 new test-play / ball-suite / lint failures; states ERR never increases (horns-rp-a-help(-gf) 2 -> 1);
1 regression: hammer-b-rim-ss gains a qc2 BODY_YAW_RATE on O4 (the screener now stands longer and the rig snaps his turn) - not
installed. spain-e-switch's test-play claim FAIL (X1-O5 1.70 m) is pre-existing and identical. 18 `-ss` plays installed.
Classification: VALIDADO AUTOMÁTICAMENTE (geometry/physics); the fly starts (spain x4, chicago-v3 x2) need a human look.
Still at player height (one before/after): SHOWROOM/S2/A_bbfix/screen_set_spain-d-drop_before_after.jpg.

motionfix S2 (2026-12-21): `hammer-b-rim-ss`'s BODY_YAW_RATE regression (and the approved play's own O4 open-up snap) fixed
by turn_budget.py -> `hammer-b-rim-ss-tb` installed (qc2 ERR 2 = the O1 ACCEL of the source; yaw 0). See TURN_BUDGET.md.
