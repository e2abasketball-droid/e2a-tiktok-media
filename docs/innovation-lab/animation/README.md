# Motion Constraints V5 — Project 01 Next-Generation Animation Engine (Innovation Lab, 2026-12-20)

**Status: OPT-IN prototype, measured, not adopted.** No default, no approved play, no master changed. Output is always a
NEW play file (`<id>--mv5`) outside `template/tactical/plays/`.

## What it is
A post-pass on a play's tracks that keeps every authored **path** and every **ball-event moment**, and changes only *when*
a player is where along his path, so the body centre obeys human limits. The engine's sampler (`play.ts` `posAt`, clamped
spline) draws the result unchanged (dense 30 Hz waypoints).

| file | role |
|---|---|
| `template/src/lab/motion/motionV5.ts` | the layer: `applyMotionV5(play, opts) -> {play, report}` |
| `template/src/lab/motion/bake.mts` | CLI: writes the new play + report (refuses `tactical/plays/`) |
| `tools/lab/motion/mv5_bake_safe.py` | **recommended**: bake + solved-body check loop (reverts runs that add body errors) |
| `tools/lab/motion/mv5_battery.py` | before/after measurement over the 23 catalogue plays + `lab-lm-right` |
| `template/src/t3d/rig.ts` | **engine edit, opt-in**: when `play.motionV5` is set (and `motionV5.yaw !== false`) the legacy rig heading anticipates 0.1 s and is capped at 10 rad/s outside rolls. Unflagged plays: byte-identical dump (test with stored sha). |
| `tools/tests/test_lab_motion_constraints.py` | 8 tests (real engine sampler, real plays) |

Use:
```
python3 -I tools/lab/motion/mv5_bake_safe.py --play horns-rp-a-help --out /tmp/x/horns-rp-a-help--mv5.json
cd template && node --experimental-strip-types src/lab/motion/bake.mts tactical/plays/<id>.json /tmp/x/<id>--mv5.json --report r.json   # centre-only, faster
python3 -I tools/lab/motion/mv5_battery.py --out /tmp/x/battery --skeleton --safe
```
Flag in the baked play: `motionV5: {yaw, version, limits, source}`; also sets the existing V3.3 opt-ins `turnSteps: true`,
`turnStepsAccel: 2.0` (Natural Pivot System) when the play has none.

## Rules (per run = stretch between two standing points, as `play.ts` splits tracks)
- **Start profile**: a_acc(v) = 7·max(0.35, 1 − v/9) m/s² (7 from rest, ~4 at 4 m/s); **braking** ≤ 7 m/s², ending at rest.
- **Turn-radius cap**: v ≤ sqrt(7.5/κ) (cuts slow down to a radius a human holds). Time-optimal forward/backward pass, then
  the cruise cap is lowered until the run lasts exactly its time; speed Hann-smoothed (0.1 s) for jerk.
- **Minimum run duration**: a run too short for the limits **starts earlier** into the standing time before it (never before
  the player's own last ball event + 0.12 s). Stops < 0.25 s without events and with < 57° direction change are merged.
- **Anchors**: the player's own ball events inside a run keep exact spot and authored speed. Any ball-event moment where
  the re-timed player would be > 0.3 m off becomes an extra anchor (sync guard).
- **Screen arrival**: a screener reaches his spot 0.15 s before his `screen` action (decelerate + set) when time allows.
- **Closeout**: defender run ending on a ball receiver → chop steps (≤ 1.6 m/s over the last 0.9 m, softer variants if the
  time does not allow) + a `closeout` action (high hand) when none is there.
- **Catch with momentum**: receiver crosses the catch spot at ≤ 2 m/s at the exact time, brakes ≤ 0.35 m after it (offset
  faded out over the next run). Not used before a hand-off (STATIONARY_HOLDER).
- **Never worse**: a run whose constrained peak is not ≥ 5 % lower than authored keeps its authored waypoints.
- **Separation**: a re-timed run that brings two centres < 0.9 m *and* ≥ 8 cm closer than authored loses its early start,
  then its re-timing. `mv5_bake_safe.py` then solves V3.3 bodies and reverts runs near any NEW body error (trunk
  interpenetration, overlap, ball validators); first it tries the yaw cap off.

## Results (23 catalogue plays + lab-lm-right, `mv5_battery.py --skeleton --safe`, full data `mv5_battery.json`)
| metric | authored | Motion V5 (body-checked) |
|---|---|---|
| ACCEL ERROR spans (> 14 m/s², ≥ 0.1 s) | 34 | **21** (−38 %) |
| ACCEL HEURISTIC spans (> 8 m/s²) | 460 | **315** (−32 %) |
| BODY_YAW_RATE ERROR / alerts (rig heading) | 19 / 79 | **4 / 5** |
| transition windows above 14 m/s² | 92 | 61 |
| new errors of any kind (root, ball validators, solved bodies) | – | **0** |
| ball suite (base + Lab ext) on the 24 baked plays | – | same verdicts, spain-b-pop 13/15 → 14/15 |
| player displacement at ball events (median of per-play max / worst) | – | 0.168 / 0.269 m |
| skeleton foot-slide alerts (5 plays with solved bodies) | 23 | 24 (flat; horns 5→7, 6→7) |
| runs re-timed / kept authored by the never-worse rule | – | 107 / 47 |

Centre-only bake (no body loop) reached **34 → 6** ACCEL ERROR and 0 yaw errors, but added a trunk interpenetration at a
screen in 4 plays (e.g. spain-a-roll: the ball handler starting earlier turns X1's stance into the screener) — that is why
the body-checked bake is the recommended path; the difference is the price of not breaking screens.

Per transition (window counts / acc median / p90 / share > 14 / share > 8 / yaw p90 deg/s / foot-slide share), before / after:

| transition | n | acc median | acc p90 | > 14 | > 8 | yaw p90 | slide share |
|---|---|---|---|---|---|---|---|
| T01 stand → run | 117/90 | 11.2 / 9.7 | 16.4 / 14.6 | 0.23 / 0.17 | 0.88 / 0.60 | 1009 / 573 | 0.52 / 0.48 |
| T02 run → stop | 142/124 | 11.1 / 9.8 | 15.5 / 14.3 | 0.16 / 0.12 | 0.87 / 0.65 | 1066 / 573 | 0.65 / 0.56 |
| T03 run → catch | 13/14 | 13.5 / 12.6 | 17.0 / 16.8 | 0.38 / 0.36 | 1.0 / 1.0 | 1249 / 573 | 0.90 / 0.55 |
| T04 catch → shot | 13/13 | 11.4 / 10.9 | 14.2 / 14.0 | 0.23 / 0.15 | 0.69 / 0.69 | 1179 / 573 | 0.67 / 0.50 |
| T06 dribble → pass | 6/6 | 11.0 / 7.8 | 14.9 / 12.6 | 0.17 / 0 | 0.67 / 0.50 | 862 / 630 | 0.8 / 0.8 |
| T07 dribble → shot | 5/5 | 11.9 / 9.1 | 16.0 / 11.1 | 0.2 / 0 | 0.6 / 0.6 | 308 / 307 | 1.0 / 1.0 |
| T08 closeout | 34/30 | 12.1 / 10.0 | 16.2 / 15.5 | 0.18 / 0.20 | 0.94 / 0.80 | 1003 / 573 | 0.69 / 0.80 |
| T10 run → set screen | 21/21 | 11.9 / 10.5 | 17.0 / 17.0 | 0.24 / 0.19 | 0.95 / 0.76 | 998 / 573 | 0.94 / 0.94 |
| T11 screen → roll/pop | 19/16 | 12.0 / 10.2 | 17.2 / 17.8 | 0.32 / 0.25 | 1.0 / 0.56 | 1661 / 573 | 0.53 / 0.29 |
| T12 cut | 22/21 | 14.4 / 13.4 | 17.7 / 17.7 | 0.64 / 0.43 | 1.0 / 0.95 | 720 / 573 | 0.56 / 0.47 |
| T14 pass → move | 6/6 | 10.0 / 7.9 | 12.4 / 11.1 | 0 / 0 | 0.67 / 0.33 | 1684 / 573 | 0.33 / 0.33 |
| T15 stance → slide | 20/23 | 4.9 / 5.1 | 8.2 / 7.0 | 0 / 0 | 0.10 / 0.04 | 429 / 362 | 0.41 / 0.53 |
(T05, T09, T13 have ≤ 4 windows; see json. Windows are re-detected on each version, so n differs.)

`horns-rp-a-help` (visual proof): O5 screen → roll 16.3 → 7.1 m/s² (starts 0.40 s earlier, same path, same arrival);
O4 11.1 → 7.1; X5 12.7 → 7.1; X4 first closeout 17.6 → 11.9; **X4's main closeout (7.95–9.1 s) stays authored (18.7)**:
anchoring his spot at O4's catch (8.2 s) leaves no feasible profile — that one needs re-authoring (more time / shorter path).

## Which of the 15 transitions already had dedicated logic (before this layer)
| transition | existing logic (file) |
|---|---|
| stand → run | V3.3 `turnStepsAccel` turn cap in first steps (library33); no speed profile (generator ease only) |
| run → stop | rig `brake` lean; V3.3 `v33legs` braking step rate (only on branch e0967w, not here); `gather` action |
| run → catch | `catchFacing` / `CATCH_OPEN`, `catchV2`, `squareUp`, `catchReady` action (play.ts) |
| catch → shot | `shotReady` (play.ts), 1-2 stop before take-off (compile33), `shoot` action |
| catch → pass | 0.3 s eased turn to the next receiver (`catchV2`, play.ts) |
| dribble → pass | pocket / phased pass PH_LOAD / PH_PUSH, 0.4 s square-up (play.ts) |
| dribble → shot | `gather` action, compile33 take-off |
| closeout | `closeout` action pose (rig, compile33), clips33 closeout shuffle |
| slide → sprint | none dedicated (compile33 shuffle / run pieces) |
| run → set screen | `screen` action stance width / dip (rig) — no arrival deceleration |
| screen → roll | `roll` action: open step on a pivot foot (rig, calibrated on references) |
| cut | compile33 `plant` (outside foot on sharp heading change) — no speed / radius cap |
| help → recover | V4 trap / help windows (compile33) |
| pass → move | `pass` action follow-through only |
| stance → slide | `stance` action, `turnSteps` Natural Pivot, `v33legs` defender windows (e0967w) |
Motion V5 adds the missing physical layer under all of them: speed profiles, radius cap, early starts, screen set,
chop steps, momentum catch, yaw anticipation + cap.

## Limitations
- Root (centre) motion only; legs come from the existing rig / V3.3 solvers. Foot slides are not reduced (flat).
- The inspector's yaw metric is the **legacy rig heading** (`rig.ts`), which this layer caps; V3.3 bodies use their own
  centred 6 rad/s limit (library33). Yaw numbers therefore describe the legacy renderer.
- Body-level safety needs the slow loop (~1 min per play); the never-worse and separation rules give back about half of
  the centre-only gain.
- Constants (7 m/s², 7.5 m/s² lateral, 2 m/s catch) are literature-scale estimates (not live-verified), not fitted to data.
- Defender closeouts anchored to the receiver's catch often stay infeasible: the choreography itself is too fast.

## What still needs mocap or a motion-matching database
Foot plants and step timing in decelerations, cuts and closeouts (chop-step cadence), the screener's set (feet landing
wide while the hips stop), momentum catches (stride adjustment), and turn-and-run. A motion-matching database of real
clips (velocity / turn-rate / phase features) would pick foot patterns that match these new root profiles; this layer
produces exactly the root trajectories such a database would be queried with.

## Visual proof (rendered 2026-12-20, under the render lock)
`/mnt/project-files/E2A_INNOVATION_LAB/SHOWROOM/animation/`: before/after 6-frame strips (overhead + player height) of
O5's screen → roll in `horns-rp-a-help`, and two separate 2.7 s clips (`clip_before_authored.mp4`, `clip_after_mv5.mp4`,
540x960, V3.3 athletes). The difference is timing: in V5 O5 is already striding at 6.1 s and builds speed instead of
exploding out of the screen at 6.0 s. At player height the defender X5 partly hides O5 around 6.2 s; the overhead strip
reads better. This is a short visual check, not an owner review.

## Next step (Wave D): generator-side feasibility
See `GENERATOR_RULES.md`: `tools/lab/motion/feasible.py` (plan a move before writing it), `lint_play.py` (infeasible segments + fixes), v3 fixes.

- **Shot arc + rebound bake (S2 wave 3, shotarc):** opt-in `play.shotArc = 'gravity'` and shot `missPath` bake — see [SHOT_ARC_REBOUND.md](SHOT_ARC_REBOUND.md).
