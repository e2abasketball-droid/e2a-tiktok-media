# PLAYFIX (Innovation Lab Wave C, 2026-12-20): defects from earlier Lab agents turned into fixes and tests

Branch `lab/playfix` (base `claude/project-thread-r27ykq` bcfdeffa). Originals were never overwritten: every repaired
play has a NEW id (`*-v2`, field `playfixOf`). All numbers below come from commands run in this session.

```
python3 -I tools/lab/ball/playfix_plays.py                       # (re)writes the 4 *-v2 plays
python3 -I tools/lab/ball/playfix_eval.py lab-lm-right lab-lm-right-v2 ... --out /tmp/x   # before/after table
python3 -m pytest -q tools/tests/test_lab_playfix.py              # 12 tests
```

## 1. qc2 `BALL_PALM_GAP` false positive on dribbles

**Real cause (dump side, verified).** `template/scripts/lab-qc-motion-dump.mts` writes `st = athleteV33(...).debug.state`.
`debug` only exists for players with a V3.3 clip (`motionV33` non-null). For `legacy-fallback` players (e.g. every player
of `onemore-b-commit`, `src = legacy-fallback`) `st` is `null`, while `ballV33` falls back to the engine dribble of
`play.ts` (the ball bounces to the floor). The check gate in `motion_checks.feet` was `'DRIBBLE' in st`, so it never
fired and every bounce was an ERROR (onemore-b-commit: 8 spans, worst 0.72 m).

A second, smaller cause: the dump's last sample is AT `t = duration`; no hold event covers it (`from <= t < to`), so
`ballV33` returns the engine ball while `sample()` still names a holder. A render of `duration` s never shows that frame.

**Fix.**
- Dump: new additive per-frame field `ball[i].drib` = the player whose live dribble covers t, from the play's own ball
  events, mirroring `play.ts` (bounces until the pick-up at `to - gw`, `gw = min(0.3, to - from)` before a shot/layup by
  the same player). Nothing else in the output changes.
- Check (`tools/lab/qc/motion_checks.py`): gate order = V3.3 `st` when present (what the renderer used) > dump `drib` >
  play events (`feet(mdump, play)`; qc2 now passes the play, so old dumps are fixed too). The last sample at
  `t >= duration` is skipped (documented, measured below).
- A dribbled ball is NOT waved through: new `DRIBBLE_DETACHED` check: ball xy to the nearest palm > 0.60 m = ERROR
  (no hand reaches it), 0.35-0.60 m = HEURISTIC, ball > 0.25 m above the highest palm = ERROR. Calibrated on a real
  legal dribble (onemore-b-commit: max 0.22 m over 4.15 s). Limits in `tools/lab/qc/limits.py`.

**Corpus (140 plays dumped with the new dump, 30 Hz; old gate = same dumps with `drib` removed):**

| | old gate | new gate |
|---|---|---|
| BALL_PALM_GAP ERROR spans (plays) | 73 (46) | 1 (1): ddtr-b-skip 2.87 s, 0.113 m, ball overhead load, kept |
| of which at the never-rendered last sample | 41 | 0 (skipped) |
| DRIBBLE_DETACHED ERROR | n/a | 1: ddtr-a-roll O1 2.57-2.67 s, ball 0.73 m from both palms at the end of a handed dribble (legacy pose): also flagged by the old gate, now named correctly |
| DRIBBLE_DETACHED HEURISTIC | n/a | 8 spans in 7 plays (V3.3 crossover bounces 0.36-0.46 m mid-switch) |

Regression (`tools/lab/qc/regressions/cases.py`, run by `test_lab_qc2.py`): R39 true float of a held ball with `st = null`
(ERROR BALL_PALM_GAP), R40 ball floating 0.8 m beside the hand under a dribble flag (ERROR DRIBBLE_DETACHED), C11 legal
legacy dribble, C12 same dribble from an OLD dump without `drib` (gated by the play events), C13 only the t = duration
sample off the hand. With the OLD `motion_checks.py` C11/C12/C13 all raise ERROR BALL_PALM_GAP (checked), R39/R40 are caught
by both.

## 2. Re-authored plays

### lab-lm-right-v2 / lab-lm-wrong-v2 (double dribble)
Ball events of the originals (verbatim copies of `lm-right` / `lm-wrong`): O2 `hold 0-0.62 dribble`, `hold 0.62-0.66`
(no dribble), `hold 0.66-2.402 dribble` = FIBA 24.1.3 double dribble at 0.67 s.

**Exact cause in the Last Man generator** (`origin/claude/project-thread-b40wnr`, not edited):
`template/tactical/episodes/lastman/plays_lm.py` and `template/tactical/episodes/lastman/v2/plays_lm2.py`, function `shared()`:
```
73    p.dribble('O2', 0.0, 0.62, [(5.05, 6.6)], 'adjust')      # dribble hold ends at 0.62
75    t_go = 0.66
76    t_pick, _v = flow(p, 'O2', t_go, [...], v0=0.6, ...)       # flow(hold_ball=True) -> p._hold_to(0.66)
```
`flow()` (`tactical/episodes/veer/plays_veer_v2.py:58`) calls `p._hold_to(t0)`, which fills 0.62-0.66 with a NON-dribble
hold, then appends a new dribble. Same split in all four production files on that branch: `lm-right`, `lm-wrong`,
`lm2-right`, `lm2-wrong` (checked). The track has the same 0.04 s stop (keys 0.62 and 0.66 identical), so the drive
starts from 0 to 0.6 m/s in one key (test-play.mts: 70.6 m/s2 at 0.67 s).
**Fix line options:** (a) line 75 `t_go = 0.62` (removes both the hold and the stop; everything after moves 0.04 s
earlier), or (b) keep timing: `from playkit import merge_dribbles` and `merge_dribbles(d)` in `reg()` after
`d = p.to_dict()` (line 53) — the engine's own rule for back-to-back dribbles — plus dropping the duplicated 0.62 key.
The v2 plays here apply (b): `playkit.merge_dribbles` + the 0.62 key removed (positions move by millimetres).

### horns-rp-b-stay-v2 (travel after the catch)
Who was right: **ball_state V2** (CoM heuristic TRAVEL). The V3.3 feet say the same once read correctly: at the catch
(8.0 s) O5 is standing (speed 0) with ONE foot planted (foot 0) and the other in the air; foot 0 lifts at 8.13 s and
relands 0.32 m away at 8.43 s, before the release; the body runs 0.75 m at up to 2.27 m/s holding the ball (25.2.1).
**The feet mode had a false negative** (`fiba_travel._feet_mode`): it assumed both feet planted at a standing catch and
called the first foot to lift the free foot, so the airborne foot became the "pivot" and nothing was flagged. Fixed: with
exactly one foot planted at the catch, that foot is the pivot. Fixtures FX20 (one-foot catch, pivot relands 0.39 m:
TRAVEL in both modes; old code: feet mode clean) and FX21 (one-foot catch, the free foot lands, pivot stays: clean).
Catalogue (23 plays, `run_ball_v2.py catalog --feet`) old vs new feet mode: the only change is horns-rp-b-stay -> TRAVEL.

Play fix: the roll keeps going to the finishing spot (-0.36, 2.85) along the authored path (Hermite re-time from 6.75 s,
entry speed 4.3 m/s, stopped at 7.95 s); O5 catches standing and finishes from there. Pass release 7.55 and layup 8.85
unchanged; the pass flight is 0.55 s instead of 0.45 s (catch 8.10) because the 0.7 m deeper catch made the chest pass
fly 12.2 m/s and its first flight frame 0.61 m from O1 (base PASS_FLIGHT contract 0.6 m). All 9 claims + 24/24 generic
test-play.mts checks PASS.

### horns-rp-a-help-v2 (X4 closeout)
X4 tag 2.7 m in 0.9 s (17.0 m/s2) and closeout 4.49 m in 1.15 s (18.3 m/s2), both smoothstep. An earlier start is
forbidden by the play's own claim ("the help comes from the decision frame") and an earlier arrival by "Four is open
(>= 1.8 m) at popRelease". Fix: shallower tag spot (0.40, 4.35) (1.27 m from O5 at the kick-out, claim max 1.6),
closeout starts 0.15 s earlier (7.80) and stops 1.65 m short of O4 at (3.60, 5.95) by 9.20, both with a jerk-limited
trapezoid speed profile. Same ball events and marks; all 9 claims + 25/25 generic checks PASS (open for three: 2.70 m).

## 3. Validators, before / after (`playfix_eval.py`, real runs)

| play | base+A2 suite FAIL | ball_state CoM FAIL | ball_state V3.3 feet FAIL | qc2 ERROR | qc2 ERROR / HEUR | peak accel (m/s2) |
|---|---|---|---|---|---|---|
| lab-lm-right | - (15/15) | DOUBLE_DRIBBLE | DOUBLE_DRIBBLE | BALL_DOUBLE_DRIBBLE x1 | 1 / 28 | X2 12.9, O2 12.5, X4 9.5 |
| lab-lm-right-v2 | - (15/15) | - | - | - | 0 / 28 | X2 12.9, O2 12.5, X4 9.5 |
| lab-lm-wrong | - (15/15) | DOUBLE_DRIBBLE | DOUBLE_DRIBBLE | BALL_DOUBLE_DRIBBLE x1 | 1 / 31 | X2 12.9, O2 12.5, X3 11.1 |
| lab-lm-wrong-v2 | - (15/15) | - | - | - | 0 / 31 | X2 12.9, O2 12.5, X3 11.1 |
| horns-rp-b-stay | - (15/15) | TRAVEL | TRAVEL (after the fiba_travel fix; was clean) | ACCEL x4, BALL_TRAVEL x1 | 5 / 47 | X4 17.7, X1 16.5, X5 15.5 |
| horns-rp-b-stay-v2 | - (15/15) | - | - | ACCEL x4 | 4 / 43 | X4 17.7, X1 16.5, X5 15.5 |
| horns-rp-a-help | - (15/15) | - | - | ACCEL x6 | 6 / 55 | X4 18.3, X1 16.5, O5 15.9 |
| horns-rp-a-help-v2 | - (15/15) | - | - | ACCEL x2 | 2 / 50 | X1 16.5, O5 15.9, X4 12.8 |

mv5_bake_safe (`tools/lab/motion/mv5_bake_safe.py`, output kept in /tmp, not a play file) then qc2:

| input | mv5 runs changed / kept | X4 peak | qc2 ERROR | remaining ERRORs |
|---|---|---|---|---|
| horns-rp-a-help | 8 / 24 | 18.3 (closeout untouched by mv5) | 4 | X1 turn 16.5 x2, X4 closeout 18.1 / 18.3 |
| horns-rp-a-help-v2 | 9 / 23 | 8.3 | 2 | X1 turn 16.5 x2 |

## 4. Known, not fixed here
- X1 16.5 m/s2 "turn" at 5.87 and 6.15 s (screen navigation) in every horns-rp-* variant, also after mv5; and the X4
  "stays with Four" move in horns-rp-b-stay (17.7 m/s2) is untouched (outside this brief).
- lab-lm-*: test-play.mts still fails `acceleration <= 22` (X4 37.6 m/s2 at 2.28 s, LOWMAN_SET arrival, hidden before by
  the O2 70.6 spike) and `pass lane open` (X2 0.51 m at 2.99 s) in originals and v2 alike.
- The dump `drib` field mirrors play.ts by duplication (two copies of the gather-window rule: dump + check); if play.ts
  changes its pick-up rule both must follow (test_dribble_holder_mirrors_play_ts_gather pins the current rule).

## 5. Previews (stills only, rendered under /tmp/lab/render.lock)
`/mnt/project-files/E2A_INNOVATION_LAB/SHOWROOM/ball_physics/playfix/`: `lab-lm-right_before_after.jpg`,
`horns-rp-b-stay_before_after.jpg`, `horns-rp-a-help_before_after.jpg` (V3.3 overhead stills, VIGallery, 4 times per row;
lm-wrong shares lm-right's first 2.4 s) and `ball_state_timeline_before_after.png` (state band: the double dribble and the
travel marker disappear in v2). The double dribble is not visible in an overhead still; the timeline shows it.
Two of 24 stills came out black in the batch render and were re-rendered singly.
