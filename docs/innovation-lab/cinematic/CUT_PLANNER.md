# Lab cine2: Cut Planner + size-aware smart camera (v2) + 16:9 mode (branch `lab/cine2`, 2026-12-20)

Status: **PREVIEW** (works, tested on 3 plays for the planner and 6 plays for the measured table; not used in a delivered reel;
not reviewed by the owner). Builds on Lab Project 05 (`docs/innovation-lab/camera/README.md`, `tools/lab/camera/smart_camera.py`).

## Why
Wave A: the smart camera reaches 0 % out-of-safe-area in 9:16, but players get smaller (horns: 207 px vs 215 px hand, p10 166 px),
because one continuous shot must hold passer, receiver and rim at the moment of the kick-out. The editorial answer is a CUT on the
catch: wide tactical for the pass, tight player-height for the shot. Owner rule: only the two approved families (elevated
wide/overhead tactical + tight player-height oblique; `06-cameras.md`, Point Guard V3 "2 camera families using full 9:16").

## Files
| file | what |
|---|---|
| `tools/lab/camera/cut_planner.py` | play + ball events (+ narration words) -> shot list with cuts; each shot solved by the smart camera; Tactical3D shots + flattened `--camera-json` keys |
| `tools/lab/camera/smart_camera.py` | OPT-IN additions: `size_target` (v2 size-aware), `core`, `remap`, `yaws`, `action_screens`; verifier reports `player_h_pct_median`, `player_h_pct_min_p10`, `pct_core_out_safe`; `FRAME_H` per aspect; `SAFE_RELAXED`. v1 default output unchanged (keys + report fields identical on horns, checked) |
| `tools/lab/camera/episode_resolve.py` | Python port of the engine anchor maths (edit.ts `makeTacticalResolver`/`localResolver`, Tactical3D `layout`, play `mark`): numeric shots from approved episode edits, to measure HAND cameras |
| `tools/lab/camera/bench_size.py` | measured table: hand vs smart v1 vs smart v2 vs cut plan, same verifier, same subjects, the hand shot's own remap |
| `tools/lab/camera/preview_props.py` | Tactical3D / Tactical3DLandscape props for previews (camera keys or a cut plan) |
| `template/scripts/lab-camera-stills.mjs` | one-line opt-in: optional per-job `comp` (to render 9:16 and 16:9 from one bundle) |
| `tools/tests/test_lab_cut_planner.py` | 17 tests (planner logic, 3 real plays, narration, determinism, gen_brand3d_props feed, engine parity at the cut, v2, 16:9, resolver) |

## Cut planner: rules it encodes
1. Events from the play: pass release/catch (flight = release..catch), shot/layup release (flight = release..end), screens (per-player
   `screen` actions and `play.screens`).
2. Cut candidates only on events: **catch + 0.1 s**, **screen set**, **gather = shot release - 0.5 s**. With narration words a
   candidate snaps to the nearest word start within 0.25 s, only if that stays out of every flight.
3. **No cut during a pass or shot flight** (release..catch + 0.1 s): the angle is held from the release until the ball is secured
   (06-cameras: "keep the same angle until release + 6 frames").
4. Beat family: contains a pass flight or a screen -> `elevated` (both ends / the screen must read); contains a shot -> `player`;
   else `elevated`. Consecutive beats of the same family merge (no jump cuts); beats shorter than `--min-shot` (1.2 s) merge into a
   neighbour, iterated until stable.
5. Subjects per shot: ball + handler + both ends of every flight in the shot + screeners whose screen is set in it + rim for a shot
   + **actors named by the narration** while the shot is on screen (`screen` -> screener, `pass/kick/skip` -> passer and receiver,
   `shoot/three/layup` -> shooter, `rim/basket` -> rim). They are required subjects, verified 0 % out of frame and safe area:
   the narration cannot name a player the picture does not show.
6. Camera per shot: `smart_camera.solve` restricted to the shot's family (v1, or v2 with `--size-target`), the shot's own remap.
7. **180-degree rule**: at each cut the screen-x direction of the action line (passer -> receiver of the nearest pass, else handler ->
   rim) and of the court x axis must keep their sign between the outgoing and incoming camera; a yaw that breaks it is excluded and
   the shot re-solved. (With the approved yaw ranges, 0 and +-8 degrees behind the offence, it never triggered on the test plays;
   the check is unit-tested with a 180-degree pair.)
8. Checks in the output (`checks`): `min_shot_ok`, `no_cut_in_flight`, `families_approved`, `alternating_families`, `covers_range`,
   `screen_direction_ok`, `subjects_in_frame`, `subjects_in_safe`, `narration_ok`, `pass`. CLI exit 1 if any fails.

Outputs: `shots` = Tactical3D episode shots (numeric `at`, continuous remaps, play `A`); `keys` = the same sequence as ONE shot's
camera keys: each shot's first key sits AT the cut with ease `hold`, at the same time as the previous shot's last key. camera3d.ts
`camera3At` takes the first segment with `a.at <= lt <= b.at`, so the cut frame shows the outgoing shot and the next frame the
incoming one, and each shot keeps its own interpolation (tested with the engine camera through `lab-camera-parity.mts`).

## Commands
```bash
python3 -I tools/lab/camera/cut_planner.py --play horns-rp-a-help --t0 2.2 --t1 10.3 --dur 8.6 --title-until 3.9 \
  [--words words.json] [--size-target 0.08] [--aspect 16:9] --out /tmp/plan.json
python3 -c "import json;p=json.load(open('/tmp/plan.json'));json.dump({'keys':p['keys']},open('/tmp/keys.json','w'))"
python3 -I tools/lab/gen_brand3d_props.py template/src/lab/brands/DEMO_CLUB_01.json lab/brands/DEMO_CLUB_01_crest.png /tmp/p.json \
  --camera-json /tmp/keys.json          # same play / t0 / t1 / dur as the plan (defaults match horns 2.2-10.3 over 8.6 s)
python3 -I tools/lab/camera/preview_props.py --plan /tmp/plan.json /tmp/props.json   # multi-shot Tactical3D props
python3 -I tools/lab/camera/smart_camera.py solve --play stack-a-three --t0 1.2 --t1 5.0 --size-target 0.10 --aspect 16:9 --out k.json
python3 -I tools/lab/camera/bench_size.py --size-target 0.06 --out /tmp/bench.json
python3 -m pytest -q tools/tests/test_lab_cut_planner.py tools/tests/test_lab_smart_camera.py
```
Planner on horns 2.2-10.3: `s0` 0-6.47 s elevated (yaw 8, pitch 56, fov 44; O1, O4, O5 + ball) -> cut on the catch of O4 ->
`s1` 6.47-8.6 s player (pitch 74, fov 50; O4 + rim). ~6 s CPU per plan.

## Size-aware framing (v2)
Per key: the strict fit (v1). If the smallest key player is below `size_target` of the frame height: (1) fit everything in the
RELAXED margins (9:16: left 2 %, right 8 % (IG rail), top 10 %, bottom 12 %); if that is close enough, use it; (2) else stop
widening at the distance that gives `size_target`, but never closer than what holds the CORE (`ball,handler,live`: `live` = the
receiver from release - 1.0 s to catch + 0.3 s, the shooter from release - 0.8 s) in the strict safe area; context subjects (rim,
screeners, a far receiver) may then leave the strict area. Same temporal rules as v1 (fixed fov/yaw/pitch, zoom-rate envelope,
speed cap); the repair loop guards the core. Gate = core 0 % out of the strict safe area; v2 keeps the v1 camera of a candidate when
that scores better under the v2 objective (v2 is never smaller than v1 by construction of the choice).

## Measured table (9:16, 6 approved hand shots; same verifier, subjects `ball,handler,receiver,shooter,screener,rim`, screeners from
the play's `screen` actions, core `ball,handler,live`, the hand shot's own remap incl. slow-motion; no title band; size target 6 %)
Player height = (head - feet) on screen / frame height, over the required players (all frames). "Out of safe" = any required subject
outside the strict 9:16 safe area (left 4, right 10, top 17, bottom 19 %).

| play (source, s) | camera | out of safe % (all) | core out of safe % | out of frame % (all) | player h median % | smallest key player p10 % | cam speed max m/s | cut plan `--rim-optional`: player h median % (p10) |
|---|---|---|---|---|---|---|---|---|
| horns-rp-a-help (D02 hand pan, 8.6) | hand | 44.57 | 17.05 | 13.95 | 11.2 | 10.56 | 4.34 | |
| | smart v1 (elevated 56) | 0.0 | 0.0 | 0.0 | 10.4 | 8.43 | 3.83 | |
| | smart v2 (elevated 56) | 0.0 | 0.0 | 0.0 | 10.37 | 8.42 | 3.57 | |
| | cut plan (elevated+player) | 18.6 | 0.0 | 0.0 | 14.2 | 8.81 | 2.31 | 13.98 (8.81) |
| ddtr-a-roll (ddtr-main-a#real, 4.62) | hand | 100.0 | 39.57 | 100.0 | 9.72 | 8.46 | 0.0 | |
| | smart v1 | 0.0 | 0.0 | 0.0 | 12.21 | 10.71 | 3.01 | |
| | smart v2 | 0.0 | 0.0 | 0.0 | 12.21 | 10.71 | 3.01 | |
| | cut plan (elevated+player) | 72.66 | 0.0 | 0.0 | 20.49 | 12.71 | 1.04 | 20.13 (12.71) |
| ddrag-a-pop (double-drag#hook, 5.7) | hand | 100.0 | 45.61 | 0.0 | 15.06 | 11.76 | 5.78 | |
| | smart v1 | 0.0 | 0.0 | 0.0 | 13.47 | 10.83 | 2.6 | |
| | smart v2 | 0.58 | 0.0 | 0.0 | 13.76 | 10.83 | 2.6 | |
| | cut plan (elevated+player) | 52.63 | 0.0 | 0.0 | 17.83 | 11.58 | 1.92 | 17.83 (11.58) |
| chicago-v3-under-three (chicago-action-v3#06-under, 4.87) | hand | 100.0 | 52.05 | 98.63 | 19.75 | 18.34 | 11.47 | |
| | smart v1 | 0.0 | 0.0 | 0.0 | 14.29 | 13.14 | 1.45 | |
| | smart v2 | 0.0 | 0.0 | 0.0 | 14.34 | 13.17 | 1.45 | |
| | cut plan (elevated+player) | 39.04 | 0.0 | 39.04 | 22.48 | 19.18 | 1.42 | 21.61 (18.53) |
| stack-a-three (stack-pick-and-roll#caseA, 7.61) | hand | 100.0 | 69.74 | 23.68 | 17.06 | 15.26 | 15.58 | |
| | smart v1 | 0.0 | 0.0 | 0.0 | 13.64 | 12.15 | 2.3 | |
| | smart v2 | 0.0 | 0.0 | 0.0 | 13.76 | 12.26 | 2.41 | |
| | cut plan (elevated+player) | 71.93 | 0.0 | 0.0 | 17.03 | 13.32 | 2.11 | 16.95 (13.32) |
| flex-a-elbow (flex-action#main, 5.9) | hand | 99.44 | 85.31 | 0.0 | 14.62 | 9.98 | 13.24 | |
| | smart v1 | 0.0 | 0.0 | 0.0 | 10.2 | 8.78 | 2.91 | |
| | smart v2 | 0.0 | 0.0 | 0.0 | 10.2 | 8.78 | 2.91 | |
| | cut plan (elevated+player) | 0.0 | 0.0 | 0.0 | 13.79 | 8.93 | 2.79 | 13.8 (8.93) |

Cut-plan rows: player height = frame-weighted mean of per-shot medians, p10 = worst shot, speed = max inside a shot. Its "all
subjects" columns use the table's fixed subject list; the plan's own per-shot subjects are 0 % out of frame and safe area (checks
PASS on all 6). Raw data: `SHOWROOM/cinematic/v2/data/bench06.json`, `bench10.json` (size target 10 %).

**Wave D (integ2) re-measure, `--rim-optional`** (`cut_planner.plan(..., rim_optional=True)`, CLI `--rim-optional`; default off,
default output unchanged: the default column above was reproduced exactly by the same script, and the 31 planner/camera tests pass).
In the tight `player` shot the rim of the shot flight is no longer a required subject (a rim named by the narration still is).
Result: **no size gain** (player h median -0.9 to +0.1 points; 6/6 plans still PASS their checks, core 0 % out of safe). The
per-shot camera distance stays the same (stack-a-three: 16.9-17.6 m both ways) because the binding subject is not the rim but the
**ball**: during the shot flight the ball travels to the rim, so "ball" keeps the rim area in frame anyway. Diagnostic (not a
feature): removing `ball` too from the player shot drops the distance to the 5 m floor and the per-shot median to ~61-64 %, i.e.
an unreadable extreme close-up. Next step, if wanted: require the ball only until shot release + 6 frames (06-cameras rule) and
let the flight leave the frame; that is an editorial choice for the owner. Raw data: `SHOWROOM/visual_intelligence/integ2/data/rimopt.json`.

Findings (plain):
- **A cut is what buys size.** Cut plan vs smart v1: player height median +37 % (horns 10.4 -> 14.2), +68 % (ddtr), +32 % (ddrag),
  +57 % (chicago), +25 % (stack), +35 % (flex), with the core 0 % out of the safe area. It reaches or beats the hand cameras' size on
  horns, ddtr, ddrag, chicago and stack while the hand cameras leave core subjects out of the safe area 17-85 % of the frames.
- **v2 alone barely helps** (0 to +2 % at 6 % and 10 % targets). Inside one continuous shot the width is forced by the core at the
  pass (passer + receiver) and by the zoom-rate cap (|d log dist/dt| <= 0.10/s), not by context subjects. At a 6 % target it never
  binds: v1's smallest key player p10 is already >= 8.4 % on all 6 plays.
- Hand cameras: the rim is the most frequent "out of safe" subject (top 17 % title zone), then the receiver before the catch; the hand
  shots also move fast (up to 15.6 m/s camera speed, i.e. cut-like moves inside a shot).
- Visual check of the sheets: in the cut plan's `player` shot the RIM is a required subject (it is a shot), so the camera backs off
  to hold shooter + rim and the shooter is not much bigger than in v1 on stack-a-three (the size gain there comes from the elevated
  shot, 5.46 s long). Next step: make the rim optional in the tight shot (or move it to the relaxed margins) and measure again.
- The tight `player` family drops the passer/screeners after the catch by design (chicago: 39 % frames with a fixed-list subject out
  of frame). Narration that keeps talking about the passer during the shot would be caught by `narration_ok` only if the word is in
  the keyword list.

## 16:9 (E2A Learn / YouTube)
Same solver with `--aspect 16:9`: safe area left/right 5 %, top 10 % (YouTube title overlay), bottom 14 % (controls, progress bar,
captions); player px measured on the 1080-px height. Stack-a-three (hand remap): v1 0 % out of safe, player h median 18.62 %, v2 18.97 %
(1.32 % context out of safe, core 0 %); horns: v1 19.27 %, v2 19.42 %. The cut planner runs unchanged in 16:9 (test).

## Previews (`/mnt/project-files/E2A_INNOVATION_LAB/SHOWROOM/cinematic/v2/`)
See the README there: `camera_ab_916.jpg`, `camera_ab_169.jpg` (hand vs v1 vs v2 vs cut plan, 3 moments, safe box drawn),
`cut_plan_stack_9x16.mp4` (3.8 s, 2 shots: elevated -> cut on the catch -> player).

## Limitations
- Event-driven only: no reading of "who is open" or defensive help; families picked by event type (pass/screen = elevated,
  shot = player). Drives without a shot or pass stay in one elevated shot.
- `player` family = pitch 74-78 (camera 4-5 m high), not eye level; oblique yaw limited to +-8 degrees.
- Narration keywords are a small fixed English list; it does not parse sentences or player names.
- Tight shots after a catch at the end of a range can be shorter than 1.2 s -> no cut (ddtr linear range).
- Hand vs smart comparisons use a fixed subject list that the hand editors did not necessarily intend (they framed the idea of the
  shot, e.g. let the rim sit under the title). The table measures the safe-area rule, not editorial quality.
- One 3D clip only (budget); 16:9 not rendered as video.
