# bbintel: text-to-play + decision branches (Innovation Lab S2, team A)

Status: PROTOTYPE FUNCIONAL, REVIEW_REQUIRED (coach). Deterministic, no LLM, no network, 0 credits.

```bash
python3 -I tools/lab/bbintel/text2play.py "1 has the ball at the top. 5 sets a ball screen for 1. 1 uses the screen going right, 5 rolls to the rim. 1 passes to 5. 5 lays it up." --out /tmp/b.json --explain
python3 -I tools/lab/playbook/pb2v.py /tmp/b.json --out /tmp/pb2v [--render]          # existing pipeline, unchanged
python3 -I tools/lab/bbintel/branches.py --text "1 has the ball at the top. 5 sets a ball screen for 1." --coverages drop,switch,blitz --out /tmp/f.json --validate /tmp/fv
python3 -m pytest -q tools/tests/test_lab_text2play.py                                  # 20 tests
```

## text2play.py
- Grammar: clauses (`.` `;` `then`), subject = 1-5 / X1-X5 / position names / he; verb phrases split on `,` / `and`; `while/as` = concurrent.
- Verbs: has the ball, is at SPOT, passes/swings/kicks/skips/hits to N (style chest/bounce/overhead), hands off to N, sets a (ball/down/back/flare/pin-down/stagger...) screen for N,
  uses the screen (left/right, to SPOT), rolls/short-rolls/pops/slips/flares, cuts (basket/backdoor/flash/shallow) to SPOT, dribbles/drives/attacks to SPOT, lifts/moves/fills/relocates to SPOT,
  shoots / pulls up / lays it up. Defence: Xn drops/switches/blitzes/hedges/ices/goes under/helps/closes out.
- Spots (board frame, +x = coach's right, basket at the top): top, slot, wing/45, corner/deep corner, elbow, block/low post, mid post, high post, nail/free-throw line, short corner, dunker spot,
  baseline, paint/lane, rim, logo, weak side / strong side / opposite (relative to the ball), left/right.
- Spanish: phrase table (tiene el balón, pasa al, bloqueo directo, sale del bloqueo, continúa, corta, lado débil, esquina, ala, codo, bandeja, tira...).
- Options: `Option A: ... Option B: ...`, `If X5 drops, ...; if X5 switches, ...`, or `then two options appear` after a ball screen (auto: branch engine drop + switch).
  Option branches use `inherits` + `diverge_at` (compiler resolve_branch), not a rebuild.
- Scheduler: beats -> human timing (speed per kind, accel cap 6L/T^2 <= 11.5), passer squares 0.5 s, receiver set 0.6 s before the catch, flight <= 0.52 s (and <= 13.5 m/s), gather 0.45 s.
- Automatic man-to-man: Xn guards On; on-ball 1.1 m; one pass away 28 %, help side 48 % toward the rim + ball shading; beaten cutter trails; passing lanes kept >= 0.9 m (a defender on the lane
  steps off BEFORE the release); late closeouts limited by physics; shot gap >= 2.05 m (jumper) / 1.2 m (layup) as test-play requires; defenders wait (0-1.6 s) or take one gentle detour
  instead of walking through bodies; ball-screen coverage drop (default) / switch / blitz / hedge / ice / under.
- Engine-sampling workarounds (documented in code): pass release placed just after a 60 Hz sample; flight cap (play.ts turns a standing receiver to the basket while the ball has no holder).

## branches.py
Decision time T = the base's ball-screen contact. Prefix = all legs/ball events ending by T (what resolve_branch keeps). The text2play Scheduler continues from the state at T per coverage:
drop -> pull-up, switch -> roll/seal + post entry, blitz -> pocket pass to the short roll + low-man help + kick-out three, hedge -> roll, ice -> baseline pull-up, help -> kick-out.
Branch 1 is flat; the others inherit it at T. `--validate` = board_to_play (schema, compile, structure, human limits, test-play, run_ball_suite) + ball_state V2 per branch + proof that
all dumps are identical up to T.

## Measured (2026-12-21, this container)
- Top PnR drop / switch / blitz: 3/3 PASS (test-play 11/11, 14/14, 18/18; ball suite 15/15; ball_state V2 0 FAIL; qc2 rc 0; lint rc 0); prefix identical to 0.000000 m up to 1.352 s.
  Contact sheet at the same frame (3.83 s): SHOWROOM/S2/A_bbintel/pnr_coverage_branches_t3.83s.jpg.
- pb2v phases 1-4 PASS for 3 descriptions (PnR roll, nail help, Spanish PnR). One `--render`: PASS (factory WARN script budget), 6.03 s 1080x1920 silent candidate.
- 6 new canonical plays installed (lab-s2-shallow-cut, lab-s2-nail-help, lab-s2-pnr-drop/switch/blitz/hedge). 6 attempts fail BODY_OVERLAP (see SITUATION_LIBRARY.md).

## Attacker collision avoidance (bbfix, S2 wave 2)
`text_to_board(..., avoid_offense='auto'|True|False)`, `branches.derive(..., avoid_offense=...)`. Default `auto`: the wave-1 schedule
is built first; only if two bodies come closer than `SEP_OK` = 0.45 m in the scheduler's model is the avoiding scheduler run (and
kept if better) - every board that already validated is byte-identical (tested). With avoidance:
- every attacker leg (`Scheduler.off_leg`) keeps 0.8 m from attackers / 0.55 m from where defenders stand: as written, else bent
  around the closest body (two offsets, both sides, new corner <= 75 deg), else waits 0.15-1.0 s, else bent + wait; durations
  >= `feasible_dur` = max(leg_time, 1.15 x feasible.py min time of the Catmull path, 1.3 x min time of the polyline the engine draws).
- after each beat `repair_beat` re-plans the leg moving at the closest-pair moment (any pair): wait (players not in a ball event),
  bend, stop short (defender), or an inserted 0.6-0.9 m step-off for a standing defender; kept only if the beat's closest pair improves.
- the screener's post-coverage hold shift is chosen among 6 shifts by separation; a flare user fades directly away (the wave-1 via ran
  him around the screener); a > 100-degree hook into the screen spot comes in on the bisector.
- `source.collision` on the board: model min separation + unresolved log.
- Fixes: `branches.scheduler_from` replayed post-T legs from the play START (collision checks saw standing players at their opening
  spots); the owner's literal sentence ("The player 3 ... and then two possible offensive options appear") now parses; a ball screener
  without a spot after a pass starts at the elbow on the new handler's side.
Measured: owner sentence pb2v phases 1-4 PASS (phase 5 factory FAIL on the DROP branch: BALL_PALM_GAP + BODY_YAW_RATE).
Author run: 13/15 plays pass every gate (zoom, wing-pnr-drop fail qc2 BODY_YAW_RATE). Tests: tools/tests/test_lab_bbfix_avoid.py.

## Known limits
- (wave 1, fixed by bbfix) Offensive movers were not routed around defenders. Remaining: the separation model is smoothstep legs, not the engine spline (0.45 m model threshold, engine 0.5/0.6 m); engine facing snaps (BODY_YAW_RATE) are not modelled.
  The owner's example now passes pb2v phases 1-4 (was: BODY_OVERLAP in phase 2); phase 5 still FAILs on the DROP branch.
- Plays are slower than real (8-10 s for a PnR read) because beats are sequential and defenders wait instead of colliding.
- Board title defaults to the first 60 chars of the text: pass `--name` (the rendered candidate shows the raw text as title).
- Coverage names are not drawn as engine graphics (only defender paths + board `coverages`).

## Owner sentence clean end to end (ownerfix, S2 wave 4)
Status: VALIDADO AUTOMÁTICAMENTE (gates) / LISTO PARA REVISIÓN HUMANA (coach: is the X2 trail path a good chase?).
- `tools/lab/bbintel/def_avoid.py` (new): defender path avoidance measured on the **engine** path (compiler.build_track +
  feasible.EngineTrack = exact play.ts clamped spline). The scheduler model said 0.76 m for the owner DROP branch; the engine
  blends consecutive legs into one spline and drew X2 through O2 at 0.55 m (TRUNK_INTERPENETRATION). Pairs with a defender
  closer than `FIX_BELOW` 0.70 m (screener vs screened defender exempt around the screen window) get the defender's leg
  re-planned: via BEHIND the attacker / around him / OVER or UNDER the screen spot, and/or a 0.1-0.7 s wait; duration >=
  `Scheduler.feasible_dur` (feasible.py min time); later legs pushed only if they overlap; kept only if the closest pair
  improves; legs before the lock (decision time / diverge_at) never move. Hooked into `text_to_board(..., avoid_defense=)`
  and `branches.derive(..., avoid_defense=)`; default `'auto'` = only when a defender pair < `TRIGGER` 0.56 m, so every
  installed wave-1/2 board is byte-identical (tested). Only `lab-s2-zoom` (never installed) is below the trigger and changes.
  `python3 -I tools/lab/bbintel/def_avoid.py BOARD.json [--out F.json] [--force]`
- Owner DROP: X2 leg `under+wait0.1` (waits for O2 to come off the screen, then trails him): 0.552 -> 0.841 m.
- `text2play.snap_contiguous`: a leg starting within 1.5 ms of the previous end starts exactly at prev t0 + dur (float the
  compiler computes) -> the BLITZ duplicate X2 track time (5.597 -> 5.597) from the owner sentence is gone.
- Short passes (< 1.8 m, the blitz pocket pass, 1.5 m at 5.1 m/s) fly at 6.5 m/s (test-play: 6-14 m/s); longer passes unchanged.
- New coverage `help_out` in branches.py: low man helps on a lane-line drive (driver stops at |x| 2.95 m, outside the restricted
  area) -> new play `lab-s2-pnr-low-man-help-out` (all gates + bb_checks 0 ERROR). `lab-s2-pnr-low-man-help` stays (never
  overwritten) and is marked superseded in situations.json (THREE_SECONDS ERROR O1 5.26 s).
Measured (21 Dec): owner sentence pb2v `--turn-budget` all 5 phases PASS on DROP and SWITCH (factory WARN = script budget); the
3-branch family (drop/switch/blitz) PASS on all three branches. Pipeline `--format three --render --turn-budget`: CANDIDATE
(23.2 s 1080x1920, qc2 0 real ERROR, video_score 66.8/85). Tests: `tools/tests/test_lab_ownerfix.py`.
Limits: avoidance only re-plans defenders (attackers: avoid_offense); it fixes pairs < 0.70 m, not every pair < 0.85 m;
the chase path is geometric (no coach-taught over/under rule per coverage); the owner DROP read text still says "goes over".
