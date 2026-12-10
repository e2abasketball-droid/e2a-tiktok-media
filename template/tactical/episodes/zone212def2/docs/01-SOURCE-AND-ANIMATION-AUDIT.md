# HOW TO DEFEND A 2-1-2 ZONE · V2 · 01 Source recovery + V1 animation audit

## 1. What the source really is (honest)

* V1 was **not** made in Blender and there is no Blender file, no FBX, no skeletal animation file of any kind. The
  exported MP4 contains pixels only; it holds no editable skeleton or keyframes.
* The real, editable source is code + data in the `e2a-tiktok-media` repo (branch `claude/project-thread-5436df`,
  V1 commit `585527e`):
  * play spec `template/tactical/specs/_gen-zone212def.py` → `template/tactical/plays/zone212def.json` (tracks = root
    waypoints per player, ball events, actions, explicit primitives);
  * engine: Remotion + three.js composition `Tactical3DV2`, athlete renderer `v33` (`template/src/t3d/realism-v3-3/`):
    `compile33.ts` (play → per-player script of motion primitives), `library33.ts` (script → clip: footsteps, trunk
    channels, arm / look timelines), `motion33.ts` (clip → solved skeleton every frame: feet, pelvis with leg-reach cap,
    arms, ball), on the rig of `src/t3d/realism-v3-2`;
  * edit `template/tactical/episodes/_gen-zone212def.py` (shots, remaps, cameras, graphics), narration / music / mix
    scripts in `template/tactical/episodes/zone212def/`.
* The animation is procedural: every frame is re-solved from the play data. So every defect below has a root cause in
  data or code, and the fix is made there (not on frames). V1 files are untouched; V2 lives beside them.

## 2. Method (what was measured, with which tool)

* `template/scripts/motion-dump-v4.mts`: per-frame dump (60 Hz) of the SOLVED skeleton (the same code path as the render).
* `tools/motion/motion_validate.py` (Motion Engine V4 validator, existing): pelvis pops (2nd difference), pelvis height /
  leg, leg over-reach (root outruns the stride), knee / elbow limits, toe/heel slide, yaw rate, gaze, ball / palm.
* `template/scripts/qc-realism-v33.mts` (120 Hz, existing): joint limits, pops per joint, foot slide.
* `tools/motion/foot_contacts.py` (NEW, this job): planted intervals, contact drift, hip → supporting-ankle reach.
* Frame grabs of the V1 master at the flagged timestamps (evidence: `evidence/v1-collapse-9.2-9.75s.png`).
* Video timestamps come from the V1 edit remaps (engine time → shot time).

Thresholds are engineering tolerances for this animation style, not biomechanical benchmarks.

## 3. Issue register (V1), ranked by severity

| # | Sev | Video time (V1 master) | Players | Defect | Measured | Root cause |
|---|---|---|---|---|---|---|
| 1 | **S1** | 9.4–10.2 (rule 1, "move while the pass is in the air"); replay 51.4–51.8 | X1, X3, X4 | bodies collapse into a split / sit on the floor for ~0.3 s as the first rotation starts | pelvis height 0.09 × leg length (19, 17, 18 frames); knee flexion 169–172° | **footstep scheduler**: steps came from a cadence integrated from speed (1.9 steps/s near rest), so the first landing came 0.5 s after the move started while the root (minimum-jerk, up to 9 m/s²) was already 1 m away; the planted foot stayed behind and the leg-reach cap pulled the pelvis down to reach it |
| 2 | **S1** | same moments + 26.0, 34.2, 47.0 | X1, X3, X4, X5 | pelvis / head "pops" (jerks) at movement onsets | up to 218 m/s² (17 events > 60) | same as #1 + stance ↔ run posture swap on every short move |
| 3 | S2 | every rotation | all X | knee locked straight on the support leg ("root outruns the stride") | 23 events, hip→ankle / leg 0.999 | same as #1 (step length not matched to root travel) |
| 4 | S2 | 9.4–10.2, 17.5–25 | X1, X3, X4 | 1–1.5 m zone slides compiled as **runs facing the path**: the defender turns away from the ball and back | 4 short "run" segments per rotation | locomotion mode chosen only from peak track speed (> 1.8 m/s → run); minimum-jerk moves of 1.4 m in 0.8 s peak at 3.3 m/s |
| 5 | S2 | 34.2–36.2, 23.0 (closeouts) | X1, X2, X5 | closeouts have no phases: run, then a standing pose; no braking, no chop steps | one run segment + one stand segment | no closeout primitive; one easing (symmetric minimum-jerk) for every action |
| 6 | S2 | 47.9–49.0 | X4 | rebound caught **standing**, no jump; gaze off the ball 0.4 s before the catch | 0 airborne frames; gaze 51° off | no rebound jump primitive; catch keys only |
| 7 | S2 | 25.2–30.3 | X3 | high-post denial shown with the **trap** pose (both hands high), not body position + lane arm | trap arms | no denial stance |
| 8 | S3 | 45.0–50.7 | X1, X2, X3, X5 | box-out shown as "help" (wall arms, facing the rim), no wide base, no arms out | help stance | no box-out stance |
| 9 | S3 | 0–6.7 and 11–17.5 | all 10 | **frozen players**: opening at 0.52× and wing section at ~0.13× (players nearly still while the camera moves) | remap speeds 0.52 / 0.13 / 0.09 / 0.11 | the possession was shorter than the narration; the edit stretched it |
| 10 | S3 | every pass | all X | uniform reactions (always the same order, X2 → X1/X3 → X5 → X4, fixed offsets 0.15–0.22 s) | identical per event | hand-set offsets |
| 11 | S4 | 15.3, 5.3, 7.7 (engine) | X1, X2, X5, X4 | elbow over-flexed while the arm mode switches | 160–170° for 1–3 frames | direct blend run → raised hand passes through the shoulder |
| 12 | S4 | never on screen | X4 / ball | last frame of the simulation: ball / palm jump | 0.75 m | dump artifact at the play's final frame (no shot shows it) |
| 13 | info | — | all | **foot sliding** | planted contact drift ≤ 1.2 cm (X3), validator toe skims 2.4–2.5 cm | contact points are anchored by construction; the 2+ cm values are toe tips skimming the floor in the last 1–2 frames before touchdown |

Totals (motion validator, V1): 59 flagged events: pelvis_pop 17, pelvis_low 7, leg_overreach 23, knee 3, elbow 3,
facing 1, foot_slide 2, gaze 1, ball 2.

## 4. Root causes vs symptoms

Fixing #1 by hand (moving feet on frames) would have hidden one shot and left every other rotation broken. The root
causes are four and all are in code / data:

1. **Footsteps not matched to root displacement** (library33 step planner) → #1, #2, #3.
2. **Locomotion mode chosen from speed only** (compile33 mode selection) → #4.
3. **One movement profile for every action** (spec Mover) and no closeout / denial / box-out / rebound primitives → #5–#8.
4. **Possession shorter than the narration** (spec timeline) → #9; hand-set reaction offsets → #10.

The fixes are in `02-MOVEMENT-CORRECTIONS.md`; the reusable modules in `03-REUSABLE-UPGRADES.md`.
