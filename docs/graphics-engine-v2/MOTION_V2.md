# E2A Graphics Engine V2 · body engine M2 (real basketball motion capture)

> What changed in V2.1 (steps before the screen, coil and landing of the dunk, guard, recovery, one-hand shot) and what is still open: `STATUS_V21.md` §1 and §3; every try with its result: `EXPERIMENT_LOG_V21.md`.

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
| Plan | `plan.py` | before the search: who reacts to a shot, landing space, screeners 0.2 s earlier, distance at a screen (section 6) |
| Behaviour | `behave.py` | contests, dribble stance, screens, pass, catch, follow-through, layup knee, eyes, on top of the captured bodies (section 6) |
| Screens that touch | `touch.py`, `screening.py` | distance of two skins, a set screener who takes the hit, a defender whose trunk runs into him (section 6a) |
| Dunk, life, contacts | `dunk.py`, `life.py`, `contacts.py` | two-hand dunk, waiting bodies that are alive from close, hands and shoes outside of the other players (section 6b) |
| Line-up | `lineup.py` | ten standing players for an opening picture, `row` or `wedge`, or media day with `five` (section 6b) |
| Hands | `handpose.py` | the `grip / open / flick / fist` channel of `CONTRACTS.md` 1b, from the ball states |
| Pictures | `meshstrip.py` | before / after sheets of the skinned A4 mesh with numpy and PIL: poses and contacts, not the look of the engine |
| Basketball judge | `behaviour.py` | contests, finish, stance, screens, overlaps for ANY `e2a.anim/v1` file |
| Detector | `slide.py` | foot sliding, floor penetration, pops, joint limits, intersections, naturalness, for ANY `e2a.anim/v1` file. Labels in the file are not trusted |

## 2. Commands
```
python3 tools/gev2/bodies.py <play ids> | --all [--out DIR] [--jobs 3]   # everything: bake, bodies, ball, hands, judges (about 39 s per play)
python3 tools/gev2/motion/behaviour.py x.anim.json [--play P.json] [--json out.json]     # basketball judge
python3 tools/gev2/motion/meshstrip.py before.anim.json after.anim.json --who O2,X2 --times 4.05,4.25,4.40 --labels BEFORE,AFTER --out s.jpg
                                                                      # the real athlete mesh WITHOUT a browser or the render lock, 0.2 s per cell
python3 tools/gev2/motion/library.py build <cmu-mocap/data>          # once, offline (9 s); the BVH never enters the repository
python3 tools/gev2/motion/compile.py --play template/tactical/plays/X.json --base X.v33.anim.json --out X.m2.anim.json --report X.m2.report.json
python3 tools/gev2/motion/slide.py X.v33.anim.json X.m2.anim.json [--per-player] [--pops] [--json out.json]
python3 -m pytest -q tools/tests/test_gev2_motion.py                  # 23 tests; the compiler tests need a V3.3 bake (GEV2_ANIM=<file>)
GEV2_ANIM=<folder> python3 -m pytest -q tools/tests/test_gev2_screens.py  # 11 tests of section 6a and of the lob
python3 tools/gev2/motion/touch.py x.anim.json --pair O5,X1 --t0 2.2 --t1 3.0   # distance of two trunks and of two whole bodies, skin to skin, in cm
GEV2_ANIM=<folder> python3 -m pytest -q tools/tests/test_gev2_bodies.py   # 20 tests of section 6 on the finished files of the ten plays
GEV2_ANIM=<folder> python3 -m pytest -q tools/tests/test_gev2_closeup.py  # 24 tests of section 6b
python3 tools/gev2/motion/lineup.py --help                                # the line-up: row, wedge or five, seconds, who holds the ball
```
A bundle holds a COPY of the animation files: run `scripts/gev2-bundle.sh` again after `bodies.py`, or the renders keep the old bodies
(test: `cmp /tmp/gev2/anim/<id>.anim.json <bundle>/public/gev2/anim/<id>.anim.json`).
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

## 6. Basketball behaviour (wave 2: `plan.py`, `behave.py`, `handpose.py`, `behaviour.py`)
The captured bodies move like people but do not know the game. This layer adds what a coach looks for. Everything is decided from
distances, speeds and events of the play, never per play; the authored basketball (who, when, which shot) stays.

| situation | what the bodies do now |
|---|---|
| Shot | the two nearest defenders within 2.3 m (three at a layup) react: a man closer than 1.0 m, or 1.9 m when he is not running, jumps straight up: both feet push, 27 cm, highest 0.10 s after the release, both feet land under him, knees give. A running man closes out with a high hand and stays on the floor. The nearest man at the rim goes up with both arms. Helpers within 4.8 m show a hand |
| Landing space | 0.98 m of room for a shooter, 0.84 to 1.14 m for a finisher (more in front of him), 0.96 m between two defenders at a finish |
| Shooter | arm stays up 0.55 s, wrist broken down within 0.12 s, the guide hand comes down first. Layup: the knee on the ball side goes up while that foot is in the air |
| Handler below 1.2 m/s | hips at 0.81 to 0.84 of standing, chest over them, feet 0.40 m or more, ball beside the hip (not where his own leg passes), the free forearm guards it |
| Pass and catch | a standing passer turns his trunk to the receiver, steps 0.20 m (the foot lands 0.05 s AFTER the release, before it the judge calls a travel) and his arms stay on the line of the pass. The receiver shows both palms from 0.6 s before the catch |
| Screen | the screener arrives 0.2 s earlier and holds one captured moment: both feet down, wide, hips at 0.87 of standing, fists. The defender runs into him and goes round, not through: section 6a. The screener turns out of the screen when that man has turned away, at 135 deg/s |
| Waiting | weight shift and breathing for everybody who stands; a swinging leg passes beside the standing one; free arms that snapped are spread over 0.2 s |
| Eyes | handler: rim and next receiver; attackers: ball; defenders off the ball: ball and man in turn; everybody: a shot. The head stays within 85 deg of the chest and turns below 620 deg/s |

### Judges, before / after (`bodies.py --all`; before = the state at the start of wave 2)
| before / after | gev2-spain | gev2-hammer | gev2-zone23 | gev2-iso | gev2-rotation | spain-a | hammer-a | zo | e2al9 | lab-lm |
|---|---|---|---|---|---|---|---|---|---|---|
| slides over 2 cm | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| largest drift (m) | 0.010 / 0.010 | 0.010 / 0.012 | 0.008 / 0.018 | 0.010 / 0.010 | 0.010 / 0.010 | 0.008 / 0.010 | 0.008 / 0.005 | 0.010 / 0.009 | 0.009 / 0.020 | 0.009 / 0.010 |
| pelvis pops | 0 / 0 | 0 / 0 | 1 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| pelvis acceleration, max (m/s2) | 52 / 52 | 49 / 50 | 60 / 52 | 43 / 44 | 37 / 37 | 43 / 44 | 55 / 55 | 52 / 52 | 56 / 56 | 35 / 35 |
| fast bones (frames) | 11 / 7 | 1 / 1 | 5 / 4 | 2 / 3 | 3 / 2 | 2 / 4 | 3 / 3 | 12 / 8 | 4 / 4 | 6 / 3 |
| fastest bone (deg/s) | 2253 / 1961 | 1709 / 1709 | 2296 / 1993 | 1843 / 1879 | 3021 / 2035 | 1777 / 1966 | 1760 / 1760 | 2509 / 2509 | 2042 / 2042 | 2307 / 1938 |
| feet / shins crossing (frames) | 4+4 / 3+0 | 4+3 / 0+0 | 15+16 / 7+6 | 8+5 / 6+0 | 9+8 / 7+0 | 0+3 / 0+1 | 5+1 / 0+0 | 0+0 / 0+0 | 0+0 / 0+0 | 1+6 / 0+0 |
| joint limits, arm in trunk (frames) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| frozen (player-seconds) | 1.2 / 0.0 | 2.3 / 0.0 | 1.5 / 0.1 | 3.1 / 0.5 | 1.0 / 0.0 | 1.8 / 0.1 | 1.0 / 0.0 | 0.5 / 0.0 | 1.2 / 0.1 | 2.3 / 0.3 |
| ball errors / warnings | 1-1 / 0-1 | 0-1 / 0-1 | 1-2 / 0-2 | 0-0 / 0-0 | 0-1 / 0-1 | 0-1 / 0-1 | 0-0 / 0-0 | 0-1 / 0-1 | 1-1 / 1-1 | 0-1 / 0-1 |
| bodies inside each other (frames) | 89 / 0 | 0 / 0 | 62 / 0 | 14 / 0 | 0 / 0 | 11 / 0 | 0 / 0 | 0 / 11 | 0 / 0 | 0 / 0 |
| error to the planned path, max (m) | 0.10 / 0.11 | 0.11 / 0.11 | 0.12 / 0.19 | 0.19 / 0.19 | 0.12 / 0.12 | 0.13 / 0.11 | 0.12 / 0.14 | 0.12 / 0.12 | 0.12 / 0.13 | 0.10 / 0.10 |
| planned path moved from the authored one, max (m) | 1.07 | 0.50 | 0.50 | 0.74 | 0.20 | 0.58 | 0.76 | 0.39 | 0.02 | 0.20 |
Read with care: the path error is measured against the PLANNED track (landing space, earlier screeners); the last line says how far that track is
from the authored one. The largest one, 1.07 m, is spain X3 in the second after the release, when he lands beside the shooter and not on him.

### Basketball judge, before / after (`behaviour.py`)
| what | before | after |
|---|---|---|
| highest hand of a defender within 2 m at the release, against his shoulder (8 contests) | -0.41 to -0.14 m | +0.51 to +0.55 m |
| smallest gap between his body and the shooter (0.2 s before to 0.6 s after) | -0.10 to 0.85 m | 0.24 to 0.91 m |
| hips of the probing handler, share of standing (12 stances) | 0.84 to 0.91 | 0.81 to 0.84 |
| his ankles apart | 0.24 to 0.77 m | 0.40 to 0.77 m |
| last foot of a screener down, against the authored start (9 screens) | -0.18 to +0.18 s | -0.29 to +0.18 s; before the contact by 0.41 s or more in all seven with a contact |
| hips of a set screener, share of standing | 0.89 to 0.95 | 0.87 |
| knee below the hip at the release of a layup (5 layups) | 0.26 to 0.45 m | 0.09 to 0.17 m |
| wrist of the shooter over his shoulder 0.45 s after the release (9 shots) | -0.01 to +0.32 m | +0.46 to +0.54 m |
| landing of the shooter: lowest hips, deepest knee | 0.81 of standing, 75 to 80 deg | the same (it was soft already) |

### Twelve plays that were not used while building (same command, new code against the code before wave 2)
| old / new | slides | frozen (player-s) | fast bones | fastest (deg/s) | pelvis pops | limits + arm in trunk | crossing feet + shins | ball errors | bodies inside (frames) | lowest contest hand (m) | handler hips |
|---|---|---|---|---|---|---|---|---|---|---|---|
| tri3-help | 0 / 0 | 2.9 / 0.8 | 6 / 2 | 2383 / 1971 | 0 / 0 | 0 / 0 | 15 / 2 | 1 / 1 | 5 / 4 | -0.24 / +0.52 | 0.90 / 0.82 |
| tsz-cut | 1 / 0 | 0.9 / 0.5 | 2 / 0 | 2318 / 1499 | 0 / 0 | 0 / 0 | 2 / 3 | 1 / 1 | 6 / 0 | -0.46 / +0.53 | 0.85 0.87 / 0.83 0.83 |
| twirl2-help | 0 / 0 | 0.2 / 0.4 | 5 / 4 | 1928 / 2036 | 0 / 0 | 1 / 5 | 9 / 2 | 0 / 0 | 0 / 0 | - / - | 0.88 / 0.82 |
| v4-horns-twist | 0 / 0 | 2.1 / 0.7 | 10 / 9 | 2865 / 2166 | 1 / 1 | 2 / 7 | 4 / 1 | 1 / 2 | 9 / 10 | - / - | 0.92 / 0.83 |
| veer-stay | 0 / 0 | 0.0 / 0.0 | 13 / 10 | 2349 / 2392 | 0 / 0 | 0 / 0 | 26 / 14 | 2 / 2 | 0 / 0 | -0.25 / +0.48 | 0.90 / 0.83 |
| xout2 | 0 / 0 | 1.2 / 0.1 | 10 / 3 | 2805 / 2959 | 0 / 0 | 7 / 7 | 4 / 1 | 3 / 2 | 5 / 0 | - / - | 0.90 / 0.82 |
| z131x-traps | 0 / 0 | 5.7 / 1.3 | 2 / 3 | 2084 / 2084 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | - / - | 0.90 / 0.82 |
| z23-main | 0 / 0 | 8.4 / 0.6 | 18 / 13 | 3753 / 2258 | 0 / 0 | 8 / 5 | 11 / 5 | 1 / 1 | 0 / 0 | - / - | - / - |
| zb212-inside | 0 / 0 | 0.5 / 0.1 | 12 / 6 | 3371 / 2534 | 0 / 0 | 0 / 2 | 5 / 4 | 5 / 5 | 0 / 0 | -0.50 / +0.53 | - / - |
| zerocut3-a-layup | 0 / 0 | 0.7 / 0.2 | 0 / 0 | 1681 / 1681 | 2 / 2 | 0 / 0 | 10 / 3 | 1 / 1 | 0 / 0 | - / - | - / - |
| zone131-a-corner-trap | 0 / 0 | 3.0 / 0.4 | 3 / 1 | 2118 / 2118 | 0 / 0 | 0 / 0 | 11 / 7 | 0 / 1 | 0 / 0 | - / - | - / - |
| zone32d-c-shot-boxout | 0 / 0 | 0.2 / 0.0 | 1 / 2 | 2510 / 2510 | 0 / 0 | 0 / 3 | 0 / 0 | 0 / 0 | 0 / 0 | -0.24 / +0.52 | - / - |

Better or equal in most cells. Worse: v4-horns-twist (one ball error more: 10 cm into his own thigh at 1.92 s; an arm in the trunk for 7 frames
against 2), twirl2-help, zone32d and zb212 (joint limits for 5, 3 and 2 frames), zone131 (O2 puts his pivot foot down 0.25 m away: TRAVEL).

Nine further plays (blindpig2-a-layup, e2al12-c9-nobox, e2al3-g1, e2al4-blitz-split, e2al7-mid-short, fbcv-v4t-a, iq01-open-player, pfh-keep,
stkr-roll) ran without a crash: every contest +0.53 m or more, no slide over 2 cm. Ball errors: none in five of them, old / new 1 / 1, 4 / 3, 12 / 2 and
2 / 4 (pfh-keep: a pass 0.33 s after the start leaves 13 cm beside the palm) in the other four.

### Tried and rejected
- Second arm of a contest out to the side: reaches into the shooter. Hands that rise in front of the body: push a finisher. They rise beside it.
- The arm of a screened defender "feeling" the screener with the hand: it ends behind his own back. He now tucks it in.
- Blending a hand in a straight line from one pose to another: passes through the chest and snaps. `reach` goes over a point beside the shoulder.
- An earlier screener by moving only his path: the captured step lands even later. He needs the held moment.
- Holding the screener until the authored end of the screen: his pelvis snaps at 1300 deg/s when he is let go. He leaves with the screened man.
- Arms of the screened defender at shoulder height with the elbows out: looks like a bird. Hands now at the ribs, elbows down.
- Hands ready for a passer behind the back (arm through the trunk) and before the V3.3 catch arms (up, down, up).
- Step of the passer landing before the release: travel. Forcing the pivot foot of a standing holder: the foot lock lets it go, the captured body steps.
- A screener whose pelvis stops in one frame (90 to 121 m/s2 in two unseen plays): `soft_stop` gives him a few frames.
- The ball of the handler always beside his hip: 5 and 11 cm through his own thighs in one unseen play (v4-horns-twist). The pull is off where
  his leg passes: the first of the two is gone, the second is still there.
- 1.04 m of room for a shooter: one 2.9 cm slide (gev2-iso X4). 0.98 m is the most the ten plays allow.

## 6a. Screens that touch (wave 4: `touch.py`, `screening.py`)
Up to wave 3 the screened defender stopped 11 to 34 cm in front of the screener: roots 0.64 m apart by the scenario, two trunks of 0.3 m, air. Now the SKINS meet. `touch.Skin` poses the light A4 mesh
(trunk, shoulders, or the whole body), a KD-tree gives the distance to the other man, the sign comes from the normals. `screening.py` works on both men inside `compile.py`, around the foot lock:

| part | what it does |
|---|---|
| Screener | feet 0.57 to 0.64 m apart, hips at 0.87 of standing, chest over the knees, fists crossed in front of his own chest. Both feet are down 0.27 s or more before the authored start and take no step until he leaves (`footlock(still=...)`). The hit moves him 3 cm and 4.5 degrees back, then he stands again |
| Defender (`Meet`) | a horizontal shift (up to 0.25 m) and a lean of the trunk, corrected seven times from the measured skins (four times before the foot lock, three after it), so that trunk and shoulders lie on the screener for 0.37 s (`HOLD`) and never deeper. In 28 frames, out 30. The feet are planned again on the new path; the leg that swings goes round the legs of the screener (`step_round`) |
| His arms (`bar_arm`) | the near hand leads low along the front of the screener, elbow down, the other arm stays in front of his own ribs. `contacts.py` may push the arms of a set screener 5 cm, not more |

| before / after, skin to skin at the contact | ball screen O5 on X1 (spain) | back screen O2 on X5 (spain / dunk) | hammer O4 on X2 | under O5 on X1 |
|---|---|---|---|---|
| gap between the trunks (cm) | 11.1 / -0.7 | 33.7 / -0.5, +1.4 | 23.7 / -0.7 | - / 8.5 (hip and thigh touch) |
| trunks touch for (s) | 0 / 0.63 | 0 / 0.23, 0.20 | 0 / 0.60 | 0 / 0 |
| any part touches for (s) | 0 / 0.67 | 0 / 0.40, 0.30 | 0 / 0.60 | - / 0.23 |

`bodies.py` prints these numbers for every screen, `behaviour.py` writes them (`trunk_gap, touch_s, body_gap, body_s`). A gap from -2 to +3 cm is a contact. The user of the screen passes the outside shoulder at 6 cm (spain).
Overlapping bodies, slides, pelvis pops, joint limits: 0 in the four plays. The largest acceleration of a pelvis is 47 to 53 m/s2.

### Tried and rejected (wave 4)
- The contact solved on the upper arm (the arm is in, the chest is 15 cm away) or only before the foot lock (the lock moves the pelvis 3 cm again).
- One lean for every screen: 15 degrees more on a man who already leans is a dive. The limit is the lean he has at the end: 17 degrees, 11 when the screener comes from behind.
- Hand of the defender on the chest or on the far shoulder of the screener, or raised to the near one: it stands in front of his own face.
- A light smoothing of the shift (2.5 frames): 71 m/s2 at the pelvis. Now 4 frames, and the correction cannot wind up while nobody touches.

## 6b. Finishes, contacts and life from close (wave 3: `dunk.py`, `contacts.py`, `life.py`, `lineup.py`)
Order inside `bodies.py`: V3.3 bake, `compile.py`, `ball/refit.py`, `dunk.py` (only a layup event with `"dunk": true, "hands": 2`), `life.py`,
`contacts.py`, `handpose.py`, judges. The marks of the play (pelvis paths, events, ball flights) are not touched by `life` and `contacts`.

| situation | what the bodies do now |
|---|---|
| Layup | the OUTSIDE hand finishes (left of the ring for the attack = left hand): `gev2-bake-v33.mts --outside-hand`, on for every play except the five classic ones. The ball lies on the hand from above (0.74 to 0.87 of the way from palm to ball is straight up), the fingers go to the ring, after the release the wrist rolls over in 0.15 s and hangs loose. A `hand` in the event wins |
| Catch before a layup | at the chest (1.30 m) also when the V3.3 run-up sinks to the floor (left-hand finish of zone23: it was 0.96 m, the hands dived 0.7 m for the ball) |
| Take-off | the last foot of a layup and BOTH feet of a jump shot are on the floor until the body rises (V3.3 labels only the first frames of that stance, so the foot lock kept them 8 cm in the air: every shot started from one leg or from none). The feet of a shooter stand 0.19 to 0.33 m apart, centred under him |
| Two-hand dunk | one-foot take-off after two legal steps, trunk to the ring, eyes up, both palms on the ball (gap 1.2 cm) until it is through, 0.29 s on the ring (it gives 3 cm, `extra.ball.events` k `hang`), legs that trail, both feet down with bent knees. `gev2-spain-dunk`: O5 is 2.06 m; pelvis 1.13 m standing, 2.05 m at the top = 0.91 m of rise (about 36 inches), 4.05 m/s up at the take-off, ball centre 3.20 m at its highest, 3.98 m/s at the landing, 1.19 s off the floor with the hang. `dunk.report.json` has these numbers for any dunk: read them before you use one for a smaller player |
| Hand or forearm in another body | goes back towards the own ribs over a quarter of a second, as far as needed: a light contact of 1 to 3 cm stays. Eight rounds, the best one is kept. An arm that is still more than 5 cm inside somebody (a man walked right through it, or it is caught between two) takes the shortest of 26 directions x 6 lengths that has room during the whole contact. A hand on the ball never moves. The elbow follows by IK |
| Two shoes in one place | the swinging foot passes beside the planted one, or the whole stance of one of them moves (3 to 13 cm in the six plays, chosen by trying who, where and how far). Nothing slides |
| Head in the way of a pass | the defender leans out of it with his trunk |
| Wrists | 62 % of a roll sits in the forearm; more than 105 degrees of roll or 85 of bend is not an arm and is replaced by the way between the nearest possible poses (free hands only). Frames with more than 70 degrees between hand and forearm: 311 in gev2-spain before, now 0 |
| Waiting | breath, trunk 2 degrees, upper arms 3, elbows 5, wrists 5 to 8, fingers 9 to 14, head 3, each man in his own slow time, seeds from his name. Never on a hand that has the ball, waits for a pass, shoots or contests; pelvis and legs are left alone |
| Line-up | `gev2-lineup` (row, 0.95 m) and `gev2-lineup-wedge` (captain in front), 9 s: real standing takes of five people, another take, moment, speed or side for everybody, one arm pose each, the captain with the ball under his arm, heads that turn to the camera side one after the other. Camera of the wedge about 7.3 m away at chest height |
| Media day | `gev2-lineup-five`: one team by height, close together, all eyes in the camera of the group (marks `group` to `group.end`); from `portrait` on every head turns into its own camera (`gev2.media` in the play: yaw of each player, distance, height) and lands there after half a second. Hide the other four and one bake gives a group picture and five portraits |

Play flag `"room": 0.78` (scenario `flags`, default 0.66): smallest distance between two defenders when the planner moves them. zone23 needs it, its low men met in the paint.

### Before / after (`bodies.py`, same judges; before = the files at the end of wave 2)
| before / after | gev2-spain | gev2-zone23 | gev2-hammer | gev2-iso | gev2-rotation |
|---|---|---|---|---|---|
| quality control: limb inside another body, FAIL + WARN | 2+2 / 0 | 1+3 / 0 | 0+2 / 0 | 0 / 0 | 0 / 0 |
| wrist turned over 70 degrees (frames) | 311 / 0 | 138 / 0 | 164 / 0 | 102 / 0 | 182 / 0 |
| fast bones (frames) | 7 / 4 | 4 / 3 | 1 / 0 | 3 / 1 | 2 / 2 |
| frozen (player-seconds) | 0.02 / 0.00 | 0.08 / 0.00 | 0.00 / 0.00 | 0.50 / 0.00 | 0.03 / 0.02 |
| feet + shins crossing (frames) | 3+0 / 3+0 | 7+6 / 9+3 | 0+0 / 0+0 | 6+0 / 6+0 | 7+0 / 7+0 |
| ball errors / warnings | 0-1 / 0-1 | 0-2 / 0-1 | 0-1 / 0-1 | 0-0 / 0-0 | 0-1 / 0-1 |
| largest move of a pelvis against the old file (m) | 0.00 | 0.15 | 0.00 | 0.00 | 0.00 |
Slides, pelvis pops, joint limits, arm in the own trunk, overlapping bodies: 0 before and after. The dunk play: 0 errors, 0 warnings, 3 fast bones, limbs in bodies 0.

### Tried and rejected (wave 3)
- Dunk: the V3.3 one-hand body as a base, a two-foot power gather, a ball centred by the net (it falls on the dunker), palms behind the ball.
- Layup from under the ball: with the hand of the rig the forearm is turned 175 degrees. The overhand finish needs 0 to 105.
- Hand out of a body along the surface normal, or in one constant direction for the whole contact: 9 to 16 cm stay inside. Taking the last round instead of the best one: a last tiny
  contact pushed a hand 14 cm back into the trunk (iso, 2.33 s).
- Clamping the wrist roll at a limit: jumps at 180 degrees (17 fast bones in one play).
- Take-off feet put down without a wider base: the shoes of the shooter stand on each other (ankles 9 cm apart).
- The first, smaller amplitudes of `life`: not visible from 2.5 m. Life on the dribbling hand: the judge finds the palm off the ball.
- 0.86 m of room between the zone defenders: 27 frames of overlap, 0.78 m has none.
- Line-up: takes with a forward lean or steps, a bowling-pin triangle.

## 6c. Hands outside of the clothes (wave 4: `clearance.py`)
The arms are solved without the garments, so a relaxed hand or a forearm lay inside the shorts or the jersey of its own body in about a quarter of all player frames.
`clearance.py in.anim.json out.anim.json [--report r.json]` is the last stage on a finished file; `apply(anim) -> anim` does the same in Python, `clearance.py --check x.anim.json ...`
only measures. It poses the real garments of the A4 athletes (skinning, correctives and sway like the engine) and asks for 14 mm of air between them and 96 points of skin per arm. The whole
arm turns about the shoulder, never the wrist alone, at most 24 degrees; the turn is spread over 9 frames on each side and smoothed, zero where nothing is wrong.
Hands on the ball stay to the millimetre (V2.1: the file says which ones; only the elbow swings about the line shoulder - wrist, 42 degrees at most), the hands of the line-up that lie on the own body are left alone; a turn that would touch another player is shortened or dropped. The crossed arms of a screener
(wrists less than 10 to 18 cm apart, without the ball) stay crossed: both go together, 8 degrees at most, and the fists may press the cloth by 12 mm. Without this rule one arm of
the screener came out straight along the back of the defender, which reads as an illegal screen. Frames that are not touched stay the same bit for bit.
It is the slowest stage of the chain: about half of the 39 s that a play of 7.4 s takes, because every hand is compared with the posed garments in every frame.

| Play | Player frames with skin of a hand or forearm more than 5 mm inside the clothes, before / after | more than 20 mm | Deepest, mm | Largest turn | Largest added speed |
|---|---|---|---|---|---|
| gev2-spain | 30.38 / 3.37 % | 23.98 / 2.92 % | 109 / 69 (O5 2.77 s) | 23.7° | 127 °/s |
| gev2-spain-dunk | 30.25 / 3.26 % | 23.75 / 2.83 % | 110 / 65 (O5 2.77 s) | 23.7° | 127 °/s |
| gev2-hammer | 30.31 / 2.83 % | 24.58 / 1.46 % | 78 / 67 (O4 3.82 s) | 19.8° | 117 °/s |
| gev2-under | 32.19 / 2.55 % | 27.12 / 2.47 % | 93 / 69 (O5 2.75 s) | 23.9° | 120 °/s |
| gev2-zone23 | 31.27 / 0.0 % | 25.64 / 0.0 % | 84 / 2 | 19.2° | 90 °/s |
| gev2-iso | 28.38 / 0.0 % | 19.1 / 0.0 % | 82 / 0 | 18.5° | 81 °/s |
| gev2-rotation | 30.91 / 0.02 % | 23.41 / 0.0 % | 86 / 16 (X1 3.90 s) | 23.6° | 109 °/s |
| gev2-lineup | 4.99 / 0.0 % | 3.36 / 0.0 % | 41 / 0 | 4.0° | 6 °/s |
| gev2-lineup-wedge | 4.99 / 0.0 % | 3.36 / 0.0 % | 41 / 0 | 4.0° | 6 °/s |
| gev2-lineup-five | 0.0 / 0.0 % | 0.0 / 0.0 % | 0 / 0 | 0.0° | 0 °/s |

Measured on the bodies of wave 4 (contacts of the screens included) with all vertices of hands and forearms. The fists of a screener that press his own cloth count as inside.
A second run on a finished file changes nothing (0 arm moves).

Slides, foot drift, pelvis, joint limits, frozen frames, ball errors, contests and bodies through each other are the same before and after (`slide.py`, `validate.py`, `behaviour.py`).
What is left is the fists of the screeners while they touch the other man (`gev2-spain` O5 2.1 to 2.9 s, O2 2.9 to 3.3 s; `gev2-hammer` O4 3.8 to 4.2 s): there is no room to bring them out.
About 35 s per play.

**Two corrections after the blind jury** (23 December, `test_gev2_closeup.py`)
- *Toes in the air* (`contacts.py swing_toes`, last step of the contacts). The motion library keeps the bend of the push-off, up to 82 degrees, until the next step: in the close shot of the feet the sole bent up like rubber.
  The bend goes as far as the floor allows; a foot that pushes off or lands on its ball keeps what it needs. Frames in the air with more than 20 degrees: `gev2-iso` 909 -> 82, `gev2-spain-dunk` 1,188 -> 80, `gev2-rotation` 1,413 -> 87.
- *Two men who jump at one shot* (`plan.py second_later`): the one who is farther away leaves the floor 0.13 s later. Before, X3 and X5 were a mirror image of each other beside the dunk.

## 7. Known defects of M2
- `gev2-under`: only hip and thigh touch (0.23 s), the trunks stay 8.5 cm apart. Back screen: the trunks touch 0.2 s, then hip and thigh. The upper arm of the hammer defender presses 1 to 5 cm into the screener.
- One kind of dunk only: two hands, one-foot take-off, from in front of the ring. A `dunk` without `"hands": 2` is still solved as a layup. The finishing hand is the outside
  hand of the floor side, not the hand away from the defender.
- The hand mesh has one curl for all four fingers: from less than 2 m a relaxed hand still looks simple.
- A screen set late by the play itself: zo O4 lands his last foot 0.18 s after the authored start (0.48 s before the contact), because his track still
  moves; spain-a O5 moves 0.39 m while he "stands".
- The five classic plays keep their old files: their screened defenders still stop in front of the screener. `bodies.py <play>` builds them with section 6a.
- zo O5 and X4: thigh 4 cm inside thigh for 0.18 s when the screener arrives. zone23: 13 frames in 8.4 s with feet or shins of the same player crossing.
- tri3-help: the guide hand of the shooter touches the head of the close-out man 0.4 s after the release.
- A travel that the play asks for stays: e2al9 O2 at 0.0 s (two captured steps before the first dribble).
- Fingers: the mesh of this wave shows them only when the athlete GLB has the morph targets of `CONTRACTS.md` 1b.
- lab X3, about 3.9 to 4.6 s: the left elbow stays high (V3.3 contest arm). lab X2 and X3 run partly in step (0.64).
- Fast arms that remain come from V3.3 hands on the ball: about 2000 deg/s in overhead passes, 2509 in zo-main (dribble).

## 8. Next
1. Real jump shots and layups from 124_05, 124_06, 06_14, 06_15, warped to the authored release point; a one-hand dunk and an alley-oop.
2. More capture of screens, box-outs and close-outs (the CMU set has almost none).
3. Layup hand from the position of the nearest defender (today: outside hand of the floor side); an underhand finish with a real forearm.
4. Play generator: screeners who are still 0.3 s before the contact, layups of 0.50 s or more.

## 6b. PIVOT LOCK (opt-in, 24 Dec 2026, E2AL-002 thread)
- `"pivotLock": true` in the play or `GEV2_PIVOT_LOCK=1` (Learn bridge). A holder who stands (no dribble, authored place moves < 0.25 m, < 0.6 m/s)
  keeps one foot down from the catch (+0.2 s only when he caught on the run) to the release: `compile.pivot_windows` -> that foot's contacts stay on
  and the frames go to the foot lock's `still`; `guard.paths` gives him no jab / size-up (and his man no answer). The free foot may still step.
- Why: the size-up of `guard.paths` (up to 0.26 m) moved standing passers and the captured body replanted the pivot foot 0.25-0.52 m (TRAVEL 25.2.1).
  15 E2AL-002 plays: final ball errors 15 -> 2 (left: a 3-step pull-up gather in e2al2-full, the ball 3.5 cm into the board in e2al2-c5-bad). Test: tools/tests/test_gev2_pivot_lock.py.
