# 2-1-2 zone V2: reusable systems (owner brief 2026-11-30 17:19Z, P13)

Engine: Remotion + three.js (Tactical3DV2, Motion Engine V4 / v33). No Blender is used. Everything below is opt-in and
used only by the files that import it, so earlier productions render exactly as before.

## 1. Event-driven movement states: `tactical/specs/_e2a_states.py`

- **Events come from the ball timeline**, never from a frame number. `events_from_ball(ball, offset)` turns every pass,
  shot and layup into `O1_PASS_RELEASE`, `O2_CATCH`, `O2_SHOT_RELEASE`, `O5_MAKE` and so on (owner seconds).
- **A state plan per player**: `(state, trigger, delay, reason)`. `resolve()` gives `[state, from, to, trigger, reason]`.
  States: ZONE_HOLD, BALL_TRACK, PASS_RECOGNITION, LATERAL_ADJUSTMENT, CLOSEOUT, HELP_ROTATION, RECOVERY,
  CUT_PREPARATION, CUT_ACCELERATION, CATCH_PREPARATION, PASS_RELEASE, SHOT_PREPARATION, SHOT_RELEASE, LANDING
  (+ SET, RELOCATE, DRIBBLE for offensive players).
- **Track knots are tied to events**. Example (2-1-2 V2): `X2_GO = O1_PASS_RELEASE + 0.18 s`; X2's closeout ramp
  starts at `X2_GO`. If the pass moves, X2's reaction moves with it.
- `causes()` feeds the validator's declared defensive causes. `export()` writes the resolved plan into the canonical
  file (`branches.*.movement_states`). No duplicated cause lists.

## 2. Validator gates: `tools/zone212v2_validate.py`

- **OPENING gate**: X2 stays within 0.25 m of his starting spot, at 0.5 m/s or less, until `O1_PASS_RELEASE + 0.10 s`.
  The release frame is checked against the frame where the ball leaves O1's hands. X2's first step must come after
  the pass. No defender travels more than 0.35 m before the pass. O1 stays outside the arc and never closes in on X2.
- **STATE audit**: every hold state keeps its spot (0.30 m or less). Every defender's movement onset falls inside a
  moving state, not inside ZONE_HOLD or BALL_TRACK.
- Plus the V1 checks: shape, common state identical in all branches, nested KICK, pass envelopes, speeds,
  accelerations, collisions, ball continuity, and truth windows that gate every graphic.

## 3. E2A_CAUSE_AND_EFFECT: `tactical/episodes/_e2a_cause_effect.py`

DEFENDER MOVES → SPACE OPENS → OFFENSE ATTACKS. Every time and place is measured on the simulation (120 fps frames):

| Step | How it is measured | What is drawn |
|---|---|---|
| MOVES | first frame where the defender's speed passes 0.6 m/s | red ring, red ghost at the spot he left, red trail that grows with his real path |
| OPENS | first frame where the space point is at least `min_clear` m from every defender and the defender is at least 0.5 m from his origin | gold floor highlight until the catch |
| ATTACKS | the pass release from the ball events | gold pass lane to the real catch spot |

- The effect **asserts the order MOVES < OPENS ≤ ATTACKS**. If the simulation does not show the cause before the
  effect, the edit build fails instead of drawing a false claim.
- `chips()` gives one short phrase per step, one at a time.
- In V2 it is used in DUMP (X5 → baseline → O5), MIDDLE (X3 → high post → O4) and KICK (X1 → O3 → skip pass).

## 4. Time warp from a validated play: `warp()` in `_gen-zone212v2.py`

V2 keeps V1's validated knots (ramps, catch spots, finishes) and re-times each read with a piecewise-linear map anchored
on the ball events. Only the changed players are re-authored. A smoothed (C1) warp was tried and made the motion audit
worse (32 → 41 short defects), so it was not kept.

## 5. Edit rules (in `_gen-zone212v2.py`)

- **Every claim is gated**: `gate()` uses the validator truth windows. The edit also asserts that the defender is
  moving when the narrator names his move ("jumps out", "drops", "helps").
- **Timing**: `check_speed()` keeps forward play at 1.2x or slower. The rewinds play backwards on purpose.
- **Cameras**: the decision part of each read is a close elevated 3/4 view from `scripts/fit-search.mts`, run over
  that shot's engine window with a safe band of y 430–1380. The camera eases wider only for the shot or finish.
  Yaw stays within ±24°.
- **Labels**: the read tabs are 56 px at the top, and every numbered stamp matches the lit tab
  ("READ 4 · IF THE TOP HELPS" with tab 4).
