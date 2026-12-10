# HOW TO DEFEND A 2-1-2 ZONE · V2 · 02 Movement corrections

Each row of the issue register in `01-SOURCE-AND-ANIMATION-AUDIT.md` is fixed at its root cause in code or data. All engine changes
are **opt-in** behind `play.loco5`. With the flag off, the engine output is unchanged: the V1 motion dump was re-generated after
every change and stayed byte-identical. V1 files are untouched.

Measured numbers come from the same tools as the audit (motion dump of the solved skeleton, `motion_validate.py`,
`foot_contacts.py`, `zone212def_validate.py`). They are engineering tolerances for this style, not biomechanical benchmarks.

## 1. Footstep planning matched to root travel (fixes #1, #2, #3)

`src/t3d/realism-v3-3/library33.ts`, step planner inside `buildClip` (flag `L5`).

* Step rate = `max(cadence, v / stepLength)`, so the feet always cover the distance the root travels. The rate is capped at
  6.2 steps/s (closeout chop: 4.6–7 steps/s).
* Step length depends on the movement: run `clamp(0.4 + 0.12 v, 0.4, 0.95)` (× 0.82 while braking); shuffle 0.30–0.42 m;
  backpedal 0.30–0.48 m; closeout chop 0.30 m.
* First reaction step: a move that starts from rest gets a +0.5 phase offset, so the first foot lands early instead of 0.5 s late.
* Shuffle: the lead foot (the side of travel) steps first.
* Two steps of the same foot that land almost together are merged into one swing (earlier lift, later target). Found in the
  first full-render review: X5 at 18.54 s engine (corner closeout settle) had an off-ball step and a stance step overlapping,
  and the foot snapped 18 cm in one frame at touchdown. `foot_contacts.py` now measures this ("snap").
* Defensive run posture stays low: lean ≥ 0.26 → 0.16 and drop ≥ 0.15 → 0.07 as speed rises, with no stance ↔ run posture swap on
  short moves.

| Metric (defenders, whole play) | V1 | V2 |
|---|---|---|
| Min pelvis height / leg length | 0.09 (split collapse) | 0.765 |
| Max pelvis acceleration | 218 m/s² | 28.9 m/s² |
| Leg over-reach frames (hip → planted ankle ≥ 0.99 leg) | 30 | 1 (X4, 27.13 s engine, 1 frame) |
| Max knee flexion | 172° | 115° |
| Planted contacts | 90 | 193 |
| Motion validator flags | 59 | 11 (10 toe touchdown skims of 2.0–3.4 cm + 1 over-reach frame) |
| Planted contact drift (max, any player) | 1.2 cm | 0.02 cm |
| Touchdown snap (max one-frame velocity change of a foot near the floor) | 1.5 m/s | 2.4 m/s (before the merge fix X5 jumped 18 cm in one frame, ≈ 10 m/s estimated) |

## 2. Locomotion mode from the move, not from peak speed (fixes #4)

`src/t3d/realism-v3-3/compile33.ts` (flag `L5`).

* Zone slides stay shuffles (facing the ball) up to 2.4 m/s. The V4 shuffle limit was raised to 2.5 m/s to match.
* The spec now tells the engine what each move is (`kind`, see §4), so the engine no longer has to guess from speed.

## 3. Closeout, denial, box-out and rebound primitives (fixes #5, #6, #7, #8, #11)

**E2A_ELITE_CLOSEOUT** (`compile33.ts` + `library33.ts`): a `closeout` move is split at 55 % of its peak speed into a sprint and a
chop phase. In the chop phase the body faces the target, takes short, wide, braking steps, with lean 0.16 and drop 0.17. The arm goes
run → `brake` → closeout hand, which removes the elbow over-flexion (#11). The 7 phases (read, first step, sprint, brake, chop,
contest hand, balanced stance) can be checked in diagnostic B.

**E2A_HIGH_POST_DENIAL_V2**: new stance `deny` (width 0.12, lean 0.27, drop 0.2) and arm mode `deny` in `motion33.ts`. The ball-side
arm goes into the passing lane; the side is chosen from the live ball position. X3 fronts / denies O5 from S1(8.15) to the pass,
then denies O3 at the flash. It replaces the V1 trap pose.

**Box-out**: new stance `boxout` (width 0.2, lean 0.22, drop 0.27, wide base) and arm mode `boxout` (arms out). A `boxout` move
(peak ≤ 1.8 m/s, ≥ 0.35 s) is the contact step into the offensive player. Known limit: the turn is a heading turn while stepping,
not an explicit reverse pivot.

**E2A_REALISTIC_DEFENSIVE_REBOUND**: new segment `{k:'rebound', t, H}`. It is a jump with a 1-2 stop (both feet take off and land
together), apex at the catch + 0.03 s, height H = 0.48 m. Arms: brake (t − 0.72) → reach (t − 0.5) → give (t) → chin (t + 0.34);
the head tracks the ball. Measured: feet 0.47 m off the floor; the palm meets the ball near the apex (no magnet catch).

## 4. Movement-specific easing, limits and reactions (fixes #5, #10)

New module `tactical/specs/_e2a_locomotion.py`, used by `tactical/specs/_gen-zone212def2.py`.

* Every move has a kind with its own speed, acceleration and minimum duration (shuffle 2.4 m/s; adjust 1.6; backpedal 2.6; run 5.4 /
  9.0 m/s²; closeout 6.0 / 9.2 with an early-peak profile and long braking; boxout 1.8; cut 6.0; jog 3.2).
* The duration of a move is the longest of: the requested time, the minimum duration, the speed limit and the acceleration limit.
  A move is never faster than its kind. When a move would overlap the next one, it is delayed and logged (`LATE`): none remain.
* Reactions: `0.15 s + per-player constant + 0–40 ms per-event jitter`. Measured spread per pass: 0.16–0.24 s, and the order of
  the defenders changes from pass to pass.

## 5. Real-time possession instead of slow motion (fixes #9)

`_gen-zone212def2.py`: the V1 possession was shorter than the narration and the edit stretched it (0.52×, 0.13×, 0.09×). V2 inserts
real-time holds where the offense reads (O1 probes, O2 jabs and looks, O4 corner jab, O3 pop-out) and the defense answers (X2 retreat
steps, X5 retreat, split-vision glances). Mapping `S1(t)` = V1 engine time + holds before t. V2 play: 32.99 s.

In the edit (`episodes/_gen-zone212def2.py`), the opening and the closing play at 1.0×, the wing at ~0.94×, the corner at
0.62–1.0×. Slower segments (0.37–0.64×) are deliberate teaching moments that V1 also had.

## 6. Off-ball micro-movement (part of #9)

`compile33.ts`: deterministic adjustment steps for players standing still for long (defenders > 1.6 s, every ~1.05–1.5 s; offense
> 2.2 s). They are skipped near shots, catches, the rebound takeoff (−0.9 … +1.3 s) and inside `play.loco5calm` windows (all
defenders are calm before the first pass: rule "X2 does not move before O1's pass").

## 7. Tactical rules kept

`tools/zone212def_validate.py` on V2: **PASS, 70 checks, 0 warnings, 0 failures** (positions, coverage, "move on the pass, arrive on the catch", speeds,
accelerations ≤ 9.5 m/s², ball tracking). Two checks were generalised, not loosened: the block mark is read from the play
(`marks.block`) instead of a hardcoded 8.1 s, and the denial check accepts the new `deny` action as well as the trap.

## 8. What is not fully solved (honest)

* X2 arrives about 1 s after some catches: the acceleration limits make the long slides slower than V1's.
* Reaction spread is 60–80 ms between defenders: realistic, but subtle on screen.
* One over-reach frame (X4, 27.13 s engine).
* Toe tips skim the floor for 1–2 frames before touchdown (2.0–3.4 cm, 10 events). V2 has more, lower and quicker defensive steps
  than V1, so the snap value is a little higher than V1's (2.4 vs 1.5 m/s), with no one-frame jump. Planted contacts do not slide (see `04-QA-V2.md`).
* The box-out turn is a stepping turn, not a pivot.
