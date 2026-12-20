# Generator-side motion feasibility — Innovation Lab Wave D (anim2, 2026-12-20)

**Status: Lab tool, tested, not adopted.** No generator, default, approved play or v2 play was changed. The three fixes
are NEW play files (`*-v3`). The rule set in §5 is a **[PROPOSAL]** for the owner.

Motion V5 (`README.md` in this folder) re-times runs *after* a play is written, and leaves the hard cases alone: the
choreography itself is too fast. Wave B suggested moving feasibility into the **generators**. This is that step: a generator
asks before it writes a move, and a linter says what is wrong with an existing play file, in plain terms.

## 1. Files
| file | role |
|---|---|
| `tools/lab/motion/feasible.py` | the helper: `plan_move` / `plan_path` (feasible timing or a report), `retime_run` (re-time an authored run on the same path), `go_feasible` (adapter for `learn/lib/playkit.Mover`), `EngineTrack` (python port of `play.ts posAt`) |
| `tools/lab/motion/lint_play.py` | linter: every infeasible segment with player, time and fix; exit 1 on ERROR; `--catalog` table |
| `tools/lab/motion/anim2_fix_plays.py` | writes `horns-rp-a-help-v3`, `horns-rp-b-stay-v3`, `lab-lm-right-v3` from the playfix v2 files |
| `tools/lab/motion/retime_probe.py` | in memory: how many qc2 errors a pure re-timing (same times) clears |
| `tools/tests/test_lab_feasible.py` | 13 tests (closed forms, report consistency, engine port vs node dump, linter vs qc2, v3 invariants, playkit adapter) |

The shared generator library is `template/learn/lib/playkit.py` (`Mover.go`: burst / min-jerk profiles, no feasibility
check; used by ~30 E2A Learn and tactical episode generators). `feasible.go_feasible(mover, t_arrive, pts)` plugs into it
without changing it; tactical `_gen-*.py` files have their own small `Mover` copies and can call `plan_move` directly.

## 2. Model
Same constants as Motion V5 (literature-scale estimates, not fitted, not live-verified):
- start profile `a_acc(v) = 7·max(0.35, 1 − v/9)` m/s²; braking ≤ 7 m/s²; runs are rest to rest (play.ts splits tracks
  at equal consecutive keys);
- turn cap `v ≤ sqrt(7.5/κ)`; speed ≤ 7 m/s; friction circle |a| ≤ 9 m/s² (tangential shrinks inside turns);
- a reversal (> 120° within ±0.15 m, e.g. jab step then drive) is a full stop, written as two equal keys (0.02 s) so the
  engine splits the spline there instead of bending one spline through 180°;
- keys every 0.04 s and no interval < 12 ms (micro intervals make the clamped spline spike).
`QC_SAFE` (a0 = brake = 10, lateral 10, circle 11.5) = the least change that clears qc2 (ERROR > 14 m/s² over 0.1 s) with
margin; `LIMITS` = design target.

A plan returns: `feasible`, `t_min`, `latest_start` (= arrival − t_min), `lead_needed`, `reach_m` / `shortfall_m` (how far
the player gets in the given time, how much the target must come in), peak tangential / lateral / total acceleration,
tightest turn radius, and the keys. Example (the authored X1 trail):
```
X1: 4.14 m from 5.50 to 6.95 s (1.45 s, needs >= 1.85 s): INFEASIBLE - start 0.40 s earlier (at 5.10 s), or arrive 0.40 s
later (at 7.35 s), or end the move 1.33 m shorter along its path (reachable: 2.81 m), or open the turn (tightest radius now 0.57 m)
```

## 3. Linter
`python3 -I tools/lab/motion/lint_play.py <play.json|id> [-q] [--json f]` — no node: tracks are sampled with the python
port of the engine sampler (max difference vs the node dump 0.00018 m = dump time rounding).
- **ERROR** `ACCEL(qc2)`: exactly qc2's measure (60 Hz, 0.1 s central window, > 14 m/s² for ≥ 6 frames). On the 23
  catalogue plays it finds **34** spans = the 34 authored ACCEL errors of `mv5_battery.json`; on horns-rp-b-stay-v2 the
  same 4 spans, times and values as qc2 (test pinned).
- **ERROR** `SPIKE(test-play)`: test-play.mts acceleration loop (1/120 s, > 22 m/s²), every span, not only the max.
- **WARN** `RUN_TOO_SHORT` (run shorter than the design limits allow) and `MICRO_KNOT` (key interval < 12 ms).
Each finding has a fix: "drop the key at 2.2845 s", "start ≥ 0.19 s earlier (≤ 6.61 s) or arrive at ≥ 7.74 s, or shorten
by 0.71 m", "open the turn", or "duration is enough: re-time the run (profile shape is the problem)".

### Results: 23 catalogue plays + 4 playfix v2 plays (`--catalog`, 14 s)
| play | ERROR qc2 | ERROR test-play | WARN run too short | WARN micro knot | worst qc2 acc |
|---|---|---|---|---|---|
| spain-a-roll | 1 | 0 | 6 | 0 | 19.0 (O5) |
| spain-b-pop | 4 | 0 | 8 | 0 | 18.8 (O5) |
| spain-d-drop | 0 | 0 | 7 | 0 | 13.2 (O1) |
| spain-e-switch | 0 | 0 | 10 | 0 | 12.5 (O2) |
| hammer-a-skip | 2 | 0 | 7 | 0 | 19.1 (O1) |
| hammer-b-rim | 2 | 0 | 6 | 0 | 18.5 (O1) |
| elevator-a-chase | 3 | 0 | 8 | 0 | 18.0 (X2) |
| elevator-b-switch | 2 | 0 | 5 | 0 | 17.7 (O2) |
| horns-rp-a-help | 6 | 0 | 12 | 0 | 18.3 (X4) |
| horns-rp-b-stay | 4 | 0 | 11 | 0 | 17.7 (X4) |
| chicago-v3-trail-drive | 2 | 0 | 6 | 0 | 17.4 (O2) |
| chicago-v3-under-three | 1 | 0 | 3 | 0 | 17.2 (X2) |
| floppy-a-curl | 1 | 0 | 2 | 0 | 16.1 (O2) |
| floppy-b-fade | 0 | 0 | 4 | 0 | 13.8 (X2) |
| pistol-a-under | 0 | 0 | 8 | 0 | 13.6 (O2) |
| pistol-b-over | 0 | 0 | 10 | 0 | 14.8 (O2) |
| slip-a-dive | 0 | 0 | 4 | 0 | 13.4 (X5) |
| slip-b-pullup | 1 | 0 | 5 | 0 | 17.4 (X1) |
| zone23-a-nail | 4 | 0 | 2 | 0 | 19.2 (X5) |
| zone23-b-skip | 0 | 0 | 4 | 0 | 14.0 (O5) |
| zone23-c-slow | 0 | 0 | 3 | 0 | 14.0 (O5) |
| e2al5-deny-good | 0 | 0 | 9 | 0 | 13.3 (O1) |
| e2al5-broken-good | 1 | 0 | 12 | 1 | 17.2 (O2) |
| lab-lm-right-v2 | 0 | 10 | 4 | 4 | 12.9 (X2) |
| lab-lm-wrong-v2 | 0 | 6 | 5 | 3 | 12.9 (X2) |
| horns-rp-b-stay-v2 | 4 | 0 | 10 | 0 | 17.7 (X4) |
| horns-rp-a-help-v2 | 2 | 0 | 12 | 0 | 16.5 (X1) |
| **27 plays** | **40** | **16** | **183** | **8** | 18 plays with an ERROR |

(Peaks of 14.0–14.8 without an ERROR are spans shorter than qc2's 0.1 s minimum.) The full fix text per finding is in
the `--json` output; 191 WARN in total.

`retime_probe.py`: re-timing every erroring run **on its own start and arrival** clears 10 of the 40 qc2 errors
(elevator ×2, chicago ×2, floppy-a, e2al5-broken: the profile shape was the problem). The other 30 need a choreography
change: lead time 0.07–0.31 s (spain O5 0.07/0.27, hammer O1 0.10/0.26, horns X1 0.09, X4 0.19–0.31, slip X1 0.16,
zone23 O5 0.20 at play start = must arrive later, X5 0.15). That is the argument for checking in the generator.

## 4. The three NEW-id fixes (from the playfix v2 files; ball events, marks, claims, actions identical — tested)
| play | change (same path, `retime_run`) | before → after |
|---|---|---|
| horns-rp-a-help-v3 | X1 trail over the screen 5.50–6.95 s → 5.25 (screenUse) – 7.10 s (next X1 move 7.15) | qc2 ERROR 2 → **0**; X1 peak 16.5 → **8.7** m/s²; HEURISTIC 32 → 29 (root), 50 → 46 (with skeleton) |
| horns-rp-b-stay-v3 | same X1 fix (next move 7.45) + X4 "stays with Four" 6.80–7.55 → 6.80–7.95 s (claim read at 8.10) | qc2 ERROR 4 → **0**; X1 16.5 → 8.7, X4 17.7 → **8.2**; HEURISTIC 43 → 37 (skeleton) |
| lab-lm-right-v3 | 4 micro keys (2–9 ms) dropped (O2, X3 ×2, X4); runs still > 22 m/s² re-timed on their own times (O2 jab+drive with a real stop at the jab, X3 ×2, X4 ×2) | test-play acceleration FAIL 37.6 (X4@2.28) → **PASS 17.5**; qc2 0 → 0 ERROR; peaks O2 12.5 → 10.3, X4 9.5 → 10.1, X3 8.5 → 10.1 (ACCEL HEURISTIC spans 7 → 10: the QC_SAFE profile spreads the acceleration) |

Gates run on all three v3 (and v2 for comparison), 2026-12-20, this checkout:
- `test-play.mts`: horns a 25/25, horns b 24/24 (all claims PASS); lm-right 11/12 — the remaining FAIL "pass O2→O3 lane open
  0.51 m (X2@2.99)" is pre-existing in the original and v2 (X2 is untouched).
- `run_ball_suite.py --plays`: 15/15 each. qc2 ball tools (`e2a_ball_control` 8/8, `e2a_ball_rules_ext` 8/8,
  `ball_state.py` + `fiba_travel.py` FAIL – WARN –) each.
- `qc2.py` with the V3.3 skeleton solve: 0 ERROR on all three; no new body / foot finding vs v2 (foot-slide geom 5 → 4, 5 → 5, 5 → 3).
- `lint_play.py`: 0 ERROR each.
Note: X1's earlier start brings him closer to O1 at the screen: centre distance minimum 0.91 m (v2) → 0.63 m at 5.59 s
(v3) (qc2 overlap error 0.40, warn 0.50; test-play needs ≥ 0.5). A coach should confirm it reads as "fighting over".

Preview (stills, rendered under the lock): `/mnt/project-files/E2A_INNOVATION_LAB/SHOWROOM/animation/v2/`
`horns-rp-a-help_X1_before_after_{overhead,player_height}.jpg` (v2 top, v3 bottom, t = 5.4–6.9 s).

## 5. [PROPOSAL] generator rules for the owner
Numbers from `feasible.min_time` (straight, rest to rest). "Design" = Motion V5 limits; "minimum" = QC_SAFE (clears qc2).

**R1 — minimum run duration (a move may not be shorter):**
| distance | 0.5 m | 1 m | 2 m | 3 m | 4 m | 5 m | 6 m | 8 m | 10 m |
|---|---|---|---|---|---|---|---|---|---|
| design (s) | 0.54 | 0.78 | 1.11 | 1.38 | 1.60 | 1.81 | 2.00 | 2.34 | 2.65 |
| minimum (s) | 0.46 | 0.65 | 0.94 | 1.17 | 1.36 | 1.54 | 1.70 | 2.00 | 2.29 |
Curved moves need more (the X1 trail: 4.14 m with a 0.6 m turn needs 1.81 s, not 1.60).

**R2 — reaction moves get their lead from the trigger, not from the arrival:** a move that must arrive by a fixed moment
(closeout at a catch, tag at a kick-out) starts at `arrival − t_min`; if that is before its trigger (decision frame,
screen use) the choreography is wrong — change the arrival spot (`shortfall_m`) or the arrival time, never squeeze the run.

**R3 — turn caps:** speed through a turn of radius r ≤ sqrt(7.5·r) m/s (design) / sqrt(10·r) (minimum):
r 0.5 m → 1.9 / 2.2 m/s, 1 m → 2.7 / 3.2, 2 m → 3.9 / 4.5, 3 m → 4.7 / 5.5. Screen navigation paths should use r ≥ 0.75 m.

**R4 — reversals are stops:** a jab, a V-cut or a hook back > 120° is written as a stop (two equal keys), never as one
spline through the turn.

**R5 — no key interval under 12 ms** (rounded dense keys plus an exact arrival key: the lab-lm 37.6 m/s² spike).

**R6 — gate:** every generator runs `lint_play.py` on its output; ERROR blocks the play like the ball validators do.

## 6. Limitations
- Root (centre) motion only; legs/feet come from the existing rig / V3.3 solvers (foot slides unchanged).
- Constants are literature-scale, not fitted; the WARN list (191) is long because the design limits are deliberately
  stricter than the qc2 error bound — it is a to-do list for generators, not a defect list.
- `retime_run` keeps the authored path; it cannot fix a path that is wrong (that is the generator's job: `plan_move` with
  new via points / spots).
- QC_SAFE re-timings can add 8–14 m/s² HEURISTIC spans (lab-lm-right-v3) while removing the ERRORs.
- No generator was edited; `go_feasible` is tested against `playkit.Mover` only.
