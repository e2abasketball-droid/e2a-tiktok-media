# E2A Graphics Engine V2 · body engine M2 (real basketball motion capture)

Status: experimental, opt-in. Offline tool: play JSON + V3.3 bake -> `*.m2.anim.json` in the common format `e2a.anim/v1`
(`CONTRACTS.md`). The current engine, the plays and the defaults are untouched. Code: `tools/gev2/motion/`. Data licence: `LICENSES.md`.

## 1. What it does
The V3.3 body is a set of formulas: every player gets the same stance, the same arms and the same step. M2 looks for the best
sequence of REAL movement for every player and adapts it to the authored tactics.

| step | file | what happens |
|---|---|---|
| Library | `retarget.py`, `library.py` | 157 captured clips (8.4 min) moved to the E2A 27-bone rig at 60 fps, capture glitches repaired (2672 joint-frames), foot contacts, tags (dribble, hold, defence, free, shot...), mirrored copy: about 60,500 frames |
| Query | `query.py` | from the play: path, speed, facing, ball, events, screens. Off-ball defenders open the chest between man and ball unless the play says "face the ball" |
| Matching | `match.py` | the whole path is known, so one Viterbi pass over the FULL database finds the cheapest sequence. Costs: path error, tag, leaps, hands on the face, stiff legs, feet together, bent or twisted trunk, narrow screens, two team-mates with the same pose or in step, any change of pose while a screen is set |
| Synthesis | `engine.py` `synth` | contiguous playback at 0.83x to 1.17x, inertialised blends at the jumps, low-frequency correction to the tactical path, pelvis exact at pass and catch |
| Foot lock | `engine.py` `footlock` | one anchor per stance, heel / flat / toe-off about the right point, a foot left behind is released (the pelvis is not dragged down), a step happens when the captured foot travels, feet and shins kept apart, two-bone leg IK |
| Layers | `layers.py` | V3.3 arms where the ball decides (section 4), palm IK, look-at, elbow and flip repair, corrective morphs, cloth |
| Compiler | `compile.py` | command line, tags per frame (`slide:L`, `run`, `dribble`, `v33:shot`...), JSON report per player: path error, clips used, V3.3 windows |
| Detector | `slide.py` | foot sliding, floor penetration, pops, joint limits, intersections, naturalness, for ANY `e2a.anim/v1` file. Labels in the file are not trusted |

## 2. Commands
```
python3 tools/gev2/motion/library.py build <cmu-mocap/data>          # once, offline (9 s); the BVH never enters the repository
python3 tools/gev2/motion/compile.py --play template/tactical/plays/X.json --base X.v33.anim.json --out X.m2.anim.json --report X.m2.report.json
python3 tools/gev2/motion/slide.py X.v33.anim.json X.m2.anim.json [--per-player] [--pops] [--json out.json]
python3 -m pytest -q tools/tests/test_gev2_motion.py                  # 23 tests; the compiler tests need a V3.3 bake (GEV2_ANIM=<file>)
```
Needs numpy and scipy. Same input, same bytes (tested). Compile time on the shared 4-core machine: 4 to 10 s (up to 33 s while other jobs ran) per play.

## 3. V3.3 against M2, same detector (each cell: V3.3 / M2)
| metric | spain-a-roll-ss | hammer-a-skip-ss | zo-main | e2al9-iso | lab-lm-right-v4 |
|---|---|---|---|---|---|
| slides2 | 0 / 0 | 0 / 0 | 4 / 0 | 0 / 0 | 3 / 0 |
| slides4 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 2 / 0 |
| drift_max | 0.011 / 0.008 | 0.009 / 0.008 | 0.031 / 0.010 | 0.017 / 0.009 | 0.042 / 0.009 |
| plant_speed | 0.008 / 0.008 | 0.006 / 0.008 | 0.043 / 0.009 | 0.023 / 0.007 | 0.045 / 0.010 |
| pops | 5 / 0 | 0 / 0 | 2 / 0 | 0 / 0 | 0 / 0 |
| pelvis_acc_max | 139 / 43 | 34 / 55 | 86 / 53 | 57 / 57 | 57 / 36 |
| bone_pops | 21 / 1 | 25 / 5 | 26 / 15 | 12 / 11 | 22 / 12 |
| ang_vel_max | 9370 / 1778 | 5020 / 1953 | 8224 / 3077 | 8977 / 2789 | 10247 / 2507 |
| limit_frames | 2 / 0 | 0 / 0 | 5 / 0 | 4 / 0 | 4 / 0 |
| feet_cross | 0 / 0 | 0 / 5 | 153 / 0 | 544 / 0 | 452 / 1 |
| shins_cross | 4 / 3 | 10 / 1 | 36 / 0 | 8 / 0 | 62 / 6 |
| arm_trunk | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| pen_max | 0.001 / 0.000 | 0.000 / 0.000 | 0.000 / 0.000 | 0.000 / 0.000 | 0.000 / 0.000 |
| knee_locked | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| frozen_s | 6.8 / 1.8 | 6.8 / 1.0 | 6.2 / 0.5 | 9.4 / 1.2 | 12.5 / 2.3 |
| clone_share | 0.10 / 0.03 | 0.15 / 0.05 | 0.28 / 0.01 | 0.69 / 0.00 | 0.38 / 0.01 |
| in_step | 0.92 / 0.00 | 0.06 / 0.00 | 0.00 / 0.00 | 0.00 / 0.00 | 0.83 / 0.64 |
| palm_ball_p90 | 0.182 / 0.180 | 0.193 / 0.188 | 0.184 / 0.182 | 0.183 / 0.183 | 0.185 / 0.185 |
| palm_in_ball | 16 / 16 | 11 / 10 | 32 / 34 | 17 / 17 | 32 / 31 |
| arm_phase | 0.79 / 0.55 | 0.77 / -0.05 | 0.91 / 0.71 | 0.40 / 0.64 | 0.76 / 0.59 |
| counter_amp | 22.2 / 10.2 | 21.8 / 13.8 | 19.5 / 14.0 | 22.5 / 20.2 | 20.6 / 14.5 |
| arm_amp | 0.520 / 0.495 | 0.347 / 0.369 | 0.375 / 0.446 | 0.335 / 0.507 | 0.353 / 0.455 |
| bob | 0.135 / 0.070 | 0.038 / 0.084 | 0.047 / 0.072 | 0.094 / 0.115 | 0.046 / 0.081 |
| wrist_jerk | 35 / 26 | 11 / 28 | 42 / 114 | 5 / 20 | 23 / 93 |
| cadence | 3.38 / 3.50 | 3.36 / 3.88 | 4.10 / 3.49 | 3.86 / 2.97 | 3.72 / 3.29 |

What the rows mean: *slides* = stances whose support point drifts more than 2 / 4 cm; *plant_speed* m/s of a planted foot; *pops* =
pelvis acceleration above 60 m/s2; *bone_pops* = frames with a bone faster than 1700 deg/s; *feet_cross* / *shins_cross* = frames
with the feet / shins inside each other; *frozen_s* = player-seconds completely still; *clone_share* = share of the time in which two
waiting team-mates hold the same pose; *in_step* = highest leg-phase correlation of two running team-mates; *palm_ball_p90* m from
palm to ball centre; *palm_in_ball* frames; *arm_phase* = arm swing against the opposite leg (1 = perfect metronome); *bob* m of
vertical pelvis movement; *wrist_jerk*, *cadence* (steps/s) = descriptive, no good or bad side.

Tactical path (low-pass, M2 against the play): median per player 0.013 to 0.050 m; worst moment 0.129 m (spain X1). At every pass and catch the
pelvis is where V3.3 had it (0.000 m; 0.003 to 0.005 m for the two catches inside a V3.3 window).

**Five plays that were not used to build the engine** (demo plays `gev2-spain`, `gev2-hammer`, `gev2-iso`, `gev2-rotation`, `gev2-zone23`).
Blind first run: 0 slides, 0 pelvis pops, 13 joint-limit frames, 9 frames with a forearm in the trunk. They also exposed a crash in the
stance planner, a runner with a trunk bent flat (a low-dribble clip) and waiting players with their feet together. All of it was fixed in
the engine, with no setting per play, so the table below (plays of 02:04 UTC, 23 Dec) is no longer a blind test. Median path error at most
0.044 m, worst moment 0.193 m (gev2-iso X1).

| metric | gev2-spain | gev2-hammer | gev2-iso | gev2-rotation | gev2-zone23 |
|---|---|---|---|---|---|
| slides2 | 6 / 0 | 2 / 0 | 4 / 0 | 3 / 0 | 2 / 0 |
| drift_max | 0.074 / 0.010 | 0.033 / 0.010 | 0.027 / 0.010 | 0.028 / 0.010 | 0.026 / 0.008 |
| plant_speed | 0.038 / 0.011 | 0.049 / 0.014 | 0.036 / 0.010 | 0.041 / 0.012 | 0.049 / 0.013 |
| pops | 2 / 0 | 0 / 0 | 1 / 0 | 11 / 0 | 4 / 1 |
| pelvis_acc_max | 151 / 52 | 55 / 49 | 98 / 44 | 182 / 37 | 156 / 61 |
| bone_pops | 40 / 23 | 28 / 5 | 38 / 2 | 63 / 4 | 53 / 16 |
| limit_frames | 12 / 0 | 0 / 0 | 6 / 0 | 5 / 0 | 18 / 0 |
| feet_cross | 162 / 4 | 664 / 4 | 288 / 8 | 324 / 9 | 883 / 15 |
| shins_cross | 29 / 4 | 193 / 3 | 71 / 5 | 82 / 8 | 114 / 16 |
| frozen_s | 9.7 / 1.2 | 8.6 / 2.3 | 12.3 / 3.1 | 7.1 / 1.0 | 5.0 / 1.5 |
| clone_share | 0.37 / 0.13 | 0.36 / 0.01 | 0.55 / 0.06 | 0.48 / 0.01 | 0.38 / 0.02 |
| in_step | 0.90 / 0.61 | 0.86 / 0.00 | 0.96 / 0.32 | 0.82 / 0.53 | 0.79 / 0.63 |
| palm_ball_p90 | 0.194 / 0.190 | 0.185 / 0.183 | 0.182 / 0.185 | 0.189 / 0.189 | 0.192 / 0.190 |
| palm_in_ball | 25 / 25 | 42 / 43 | 25 / 25 | 24 / 24 | 3 / 4 |

V3.3 whole-body windows there: gev2-spain O5 layup 4.23 to 5.77 s, gev2-hammer O2 shot 4.18 to 5.63 s, gev2-iso O2 shot 3.82 to 5.03 s,
gev2-rotation O3 shot 4.65 to 6.12 s, gev2-zone23 O4 layup 5.48 to 7.02 s.

### Where V3.3 is still better or equal
- **Ball in the hands**: same distance and the same frames with a palm inside the ball; M2 uses the V3.3 hands there by design.
- **Shots and layups**: still V3.3 whole-body (section 4). Arm snaps inside those windows are V3.3's.
- **hammer-a-skip-ss**: V3.3 has the softer pelvis (34 against 55 m/s2) and no frame with touching feet (M2: 5).
- **Metronome arm swing** (*arm_phase*): higher in V3.3 because every arm is a sine. In M2 the free runners of spain and zo keep it (0.79 to
  0.99), hammer O4 does not (0.22 over 0.8 s of running). Defenders who slide and the ball handler do not swing, so the average drops;
  by eye this is right for slides, not proven for every run.
- **Smooth stillness** (*wrist_jerk*): real arms are never quiet. If a frozen pose is wanted for a graphic, V3.3 is calmer.
- **Peak foot speed**: hammer 16.7 m/s against 15.2 and spain 15.5 against 13.9; equal or lower in M2 in the other three plays.

## 4. Where V3.3 is still used, and why
| play | player | window (s) | tag | reason |
|---|---|---|---|---|
| spain-a-roll-ss | O5 | 2.68 to 3.80 | `v33:layup` | |
| hammer-a-skip-ss | O2 | 2.47 to 3.65 | `v33:shot` | |
| zo-main | O3 | 5.33 to 6.85 | `v33:layup` | |
| e2al9-iso | O2 | 3.23 to 4.43 | `v33:layup` | |
| lab-lm-right-v4 | none | | | |

Reason for all four: the release point, the take-off and the ball flight are authored exactly, and the library holds only a handful of
real shots (06_14, 06_15, 124_03 to 124_06). That is 0 to 2.2 % of the player time. V3.3 ARMS on an M2 body are also used at passes,
catches, two-hand holds, contests, and for the hand that dribbles (the ball path belongs to the play).

## 5. The transitions, and where to look at them
Strips V3.3 above, M2 below: `/tmp/gev2/out/motion/cmp_attack.jpg`, `cmp_defence.jpg`, `cmp_ball.jpg` (not in the repository).

| transition | play, player, time |
|---|---|
| run -> stop | hammer O4 0.4 to 2.0 s; lab X2 1.4 to 2.8 s |
| dribble -> pass | hammer O1 1.1 to 2.3 s |
| catch -> shot | hammer O2 2.4 to 3.8 s (V3.3 body) |
| run -> screen | hammer O4 0.4 to 2.0 s |
| screen -> roll | spain O5 0.9 to 2.55 s |
| help -> recover | lab X3 3.0 to 4.65 s |
| slide -> sprint, close-out | lab X4 3.1 to 4.75 s |
| drive | e2al9 O2 0.6 to 2.0 s; zo O1 2.1 to 3.7 s |

Judged by eye: weight goes into the first step and out of the stop, the off arm is alive, five defenders are five different people.
V3.3 repeats one raised elbow and stiff legs.

## 6. Known defects of M2
- Finger poses are synthetic (the capture has no fingers).
- Screens inside the authored window. A set screener now keeps both feet down: spain O2 stands still from 1.92 to 5.00 s, hammer O4 from
  1.95 to 3.22 s. The last foot still lands 0.20 to 0.22 s AFTER the authored start of the screen, and hammer O4 leaves 0.18 s early;
  V3.3 has no step there. When the play itself moves the screener (zo O2, O4, O5) both engines step.
  Median distance between the ankles, V3.3 / M2: spain O2 0.30 / 0.63 m, spain O5 0.65 / 0.48, hammer O4 0.63 / 0.59, zo O2 0.29 / 0.62,
  zo O4 0.30 / 0.67, zo O5 0.32 / 0.57.
- lab X3, about 3.9 to 4.6 s: the left elbow stays high (V3.3 contest arm). lab X2 and X3 run partly in step (0.64).
- Off-ball defenders with the ball more than 90 degrees from the chest, share of the time they stand, V3.3 / M2: hammer 0.54 / 0.32 (X5 still
  0.88 of his time, X3 0.42), spain 0.11 / 0.03, the rest 0.02 or less. The head turns towards the ball.
- Arm snaps that come from the V3.3 hands: e2al9 O2 3.65 s, zo O3 6.05 s, zo O1 2.25 s, gev2-zone23 O5 4.27 s, gev2-spain O5 4.98 s.
- The ball of zo-main jumps at 2.23 to 2.25 s (about 30 m/s). It is already in the V3.3 bake.
- No contact between bodies: a defender does not feel the screen, a dribbler does not bump.

## 7. Next
1. Real jump shots and layups from 124_05, 124_06, 06_14, 06_15, warped to the authored release point.
2. More capture of screens, box-outs and close-outs (the CMU set has almost none).
3. Contact on the screen: hip and forearm targets for screener and defender.
4. Refit the ball to the new hands (ball module), then drop the V3.3 dribbling arm.
