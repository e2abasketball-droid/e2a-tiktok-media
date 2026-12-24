# 04 — Realistic basketball animation (highest long-term priority)

Meaning of "make it more realistic" for E2A (consolidated from ~15 owner briefs, 13–28 Nov):
**planted feet that never slide; physically plausible acceleration/deceleration and weight transfer; coordinated
hip → torso → shoulder rotation; basketball-specific stances and footwork; hands that really hold, catch and release the
ball (ball never inside a body); believable jump/landing; head and gaze that read the play; verified at full speed, 0.4×,
muted and at phone size.** Owner verdicts so far: V3 "gains too small", V3.1 "visible but not enough"; the HORNS V2 look
(v33) is the current accepted standard. Tactical truth always comes before cosmetic realism.

## 1. Layers (what exists, verified in code) [CODE]
| Layer | What it does | Where / flag | Status |
|---|---|---|---|
| Legacy rig | 120 Hz footstep sim, 2-bone IK, lean, shoulder turn, blended actions | `rig.ts` | default engine (`athleteRenderer` default `legacy`) |
| Motion pass (13 Nov) | live dribble, loaded overhead pass, hand facing, landing absorb, headYaw, ball spin, load/brake anticipation, `bump`/`gather`, `face:'ball'`, `squareUp` | rig.ts / play.ts | in all newer engines |
| Screen plant + `roll` (18 Nov) | width/stagger/dip/turn/pivot from reference takes 5449–5452; global planted-ankle drag 125–167 mm/frame → 0 | rig.ts, `qc-contact.mts` | in lineage |
| `choreo` (18 Nov) | authored foot plants, pelvis/body keys, ball path (Eurostep gather → 1·LEFT → 2·RIGHT) | `choreo.ts`, `qc-choreo` | opt-in per player |
| Skinned player `e2a-player-v1` (19 Nov) | MakeHuman CC0 mesh + E2A kit, 21 bones, clip registry, retarget of rig/choreo | `player3d.ts`, `SkinnedAthlete.tsx`, `public/players3d/*.glb`, `tools/blender/build_player.py` | default look of Tactical3D(V2) on lineage; `players3d:"A"` = capsule; `faces` episodes stay capsule |
| catchV2 (19 Nov) | future-pose catch point, torso/ball collision, ball state machine, shared catchTime; `catchV2: 2` = over-shoulder catch for slips/backdoors | play.ts/rig.ts, `qc-catch.mts`, `regress-catch.sh` | opt-in, use for every new play |
| Phased overhead pass (20 Nov) | gather → chest pocket → load above forehead → release 2.00 m → follow-through | `"phased": true` on overhead pass | opt-in |
| `handBallClear`, hand-off style | ball clear of hands/torso; DHO grip (`style:'handoff'`) | play flags | opt-in |
| Realism V2 (21 Nov) | ball held in body frame, palm IK, open dribble, heading clamp 688°/s, apparel v2 + cloth2 | `"realism": 2`, preset `tactical/presets/realism-v2.json`, `qc-realism.mts`, `smoke-realism.sh`, `regress-poses.mts` | opt-in; legacy hash-identical |
| Realism V3 / V3.1 / V3.2 | AthleteV3 27 bones, correctives, athletic body, separate garments, hand-keyed motion, motion library (9 blocks), coupled jump shot | `athleteRenderer: v31/v32` | delivered, owner: not enough |
| **Realism V3.3** (23 Nov) | event compiler for all players (`v33:"compile"`), ball-body contact 0, foot slide 55.7→1.4 cm, deterministic; opt-ins `v33extra`, `v33still`, `v33grab`, event `H` | `realism-v3-3/compile33.ts`, `qc-realism-v33.mts`, `qc-anat33.mts`, `qc-determinism-v33.mts` | **current standard via visual standard v1** (per episode, not code default) |
| **Motion Engine V4** (28 Nov, IQ02 V2) | layup, burst, look, open/pivot primitives, trap/help stances, read+burst; `pass.ballistic`, `pass.load`; `motionTune.capLeg` (leg cap), decelerating landing spots | `play.v4: true`, `scripts/motion-dump-v4.mts`, `tools/motion/motion_validate.py` | used by IQ02 V2, Shuffle V2, Hidden Layup V3/V4 |
| Faces engine (17 Nov) | gaze/brow/blink/smile, `look 'rim'/'down'/player`, chest follows look target, eyelids | Athlete `face` | capsule only (psychology reels) |

## 2. How to create a new basketball animation (procedure that works)
1. Write/receive the canonical play (owner coordinates, times). Convert with the spec generator (`x = −owner x`).
2. Prefer **few via points** (1–2 per curve); many close points around a screen made players look seated. Use `mj()`
   minimum-jerk runs (zone specs) to avoid > 22 m/s² starts; `posAt` is a spline — sharp heading changes overshoot →
   add intermediate anchors and re-run `qc-contact` on the FINAL play.
3. Time decisions causally (defender reacts after the trigger, measured from tracks). Shared decision time across
   branches (A/B reads identical before the split; `test-branches.mts`).
4. Ball: one owner at a time (`test-ball`), bounce passes when chest/overhead would be contested (IQ02 lesson),
   `t0 ≥ t1 + 0.6` between catch and auto `shoot` load, catch first then a short dribble leg before a layup.
5. Turn on `realism:2`, `catchV2`, `handBallClear`, `v33:"compile"` and (if needed) `v4:true`.
6. Dump (`dump-play-frames.mts`, `motion-dump-v4.mts`), validate (`motion_validate.py`, `qc-realism-v33.mts`,
   `qc-contact`, `qc-catch`, `qc-handoff`), then a silent preview (`v4-preview.py` / `tools/tactical_2d.py`).
7. Review at 1×, 0.4×, muted, phone size; and 4-camera diagnostic clips for contact moments (Blind Pig method).

## 3. How realism is evaluated (gates)
foot drift (planted foot ≤ ~1–2 cm), palm–ball gap (≤ ~4 cm), ball–body overlap (0), heading rate (≤ 688°/s),
acceleration peaks, IK reach, screen legality (screener stationary), cloth stretch/clip, determinism (seek = play),
plus human review. Tools: `qc-realism*.mts`, `qc-anat33`, `qc-contact`, `qc-catch`, `qc-handoff`, `motion_validate.py`,
`pose-compare.mts`, `regress-poses.mts`. Numbers are necessary, not sufficient: the owner judges by eye.

## 4. Investigations: Blender, mocap, rigging (honest status)
- **No Blender binary** in the cloud env; `pip install bpy==5.3.0` in a venv works headless (Cycles CPU; no EGL so no
  EEVEE/Workbench). Used for: building the player (`build_player.py`, iso-line cloth cut default, `--garment v2`),
  blocking scenes from plays (`iq_scene_from_play.py`), catch pilot. [CODE]
- **MPFB 2.0.18**: download/extension install blocked (403 / classifier). Owner upload of `mpfb-2.0.18.zip` +
  `makehuman_system_assets_cc0.zip` requested on 19 Nov — not received. [ASSUME still blocked]
- **Motion capture**: NOT operational. Phone reference takes (49 MOV in the owner's Drive "Videos jugador", e.g. 5440,
  5438, 5449–5452) were used to measure/author motion; one skeletal clip (screen-roll 5452, mirrored) was retargeted via
  mediapipe in a lab (`lab-skeletal-screen-roll`), ~3–5 h manual per gesture. [OUTPUT lab only]
- Cloth: LOD-B shader motion only; L2 cloth bake tested and rejected (41 % stretch); no Blender bake. [CODE]
- Licence keys for MakeHuman CC0 player (`3d/e2a-player-makehuman-cc0`) not added to `config/asset_licences.json`
  (needs owner OK). [ASSUME]

## 5. Known open defects (do not claim fixed)
O2 head jerk at quick-shot take-off; start-from-standstill pelvis/head jerks; fast wrist after hand-off/quick release
(V3.3 P1); minor wrist/ankle pops (HORNS); one-frame skeleton flags (Shuffle V2: 8; Hidden Layup V3: 28 short flags);
O1 moving ~3 m/s while throwing and 120° chest turn in 0.1 s (Double Drag V2 fix notes); jersey number reads as blob at
distance; trunk ~20° too inclined in screen block; ball hidden ~0.3 s mid-orbit (BLOB V2).

## 6. Proposed / agreed to explore [PROPOSAL]
Reusable basketball movement library (extend `motion-library.v1.json` / `library33.ts` with validated clips: jab,
crossover, eurostep, closeout, shuffle, box-out, layup L/R, jump shot); mocap-from-phone pipeline at scale; MPFB rig once
the ZIPs arrive; cloth bake in a real Blender; defensive footwork set (drop/hedge/ICE stances already partial); full-speed
movement tests against reference video; teaching overlays tied to body parts (see `05` legLoad / pivotArc).

## 7. Defensive movement rule [OWNER] (2026-12-21, Zone Overload V002)
"Los defensores deben reaccionar a la posición y trayectoria del atacante, no desplazarse artificialmente hacia
posiciones preestablecidas." (owner). Applies to every tactical video:
- A help defender starts at his spot, reacts at the moment the ball beats the first line (trigger from the attacker's
  track, e.g. `o1_crosses()` in `zoverload/plays_zo.py`), and steps FORWARD straight at the ball, between the ball and the
  basket (slightly diagonal only if needed). Never a lateral slide to the sideline or a run into empty space.
- Body: chest to the attacker, knees bent, low, active arms, natural defensive steps, progressive deceleration; contain at
  ~1 m, never through or onto the attacker. Engine: explosive first steps as 'run', then forced 'shuffle' piece
  (`play.v33pieces`) + `stance` act facing the attacker from ~0.3 s before the stop.
- The attacker's path drives the help: a vertical, shallow drive that keeps the pass to the cutter (not a drift to the
  baseline/sideline). Validate: forward >= 0.8 m (dy >= |dx|), contain distance, help closer to the rim than the ball,
  pass lane past the helper's rim-side hip (`tools/zo_validate.py`).
