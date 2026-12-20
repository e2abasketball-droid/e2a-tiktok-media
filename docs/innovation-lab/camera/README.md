# Lab Project 05: Smart Camera + Lighting Lab (branch `lab/camera`, 2026-12-20)

Status: **PREVIEW** (works and is tested on one play; not used in any delivered reel; not reviewed by the owner).

## Problem
Lab D02 (`tools/lab/gen_brand3d_props.py`, horns-rp-a-help 2.2-10.3 s, 9:16): a push-in lost the kick-out shooter, a static wide
made players tiny, the owner fixed it by hand with a pan. The smart camera finds that camera from the play itself and proves it frame
by frame.

## What it reuses (no duplicate maths)
- `template/scripts/tactical_framing.py` (Tactical Master Camera, Box Elevator V3; already on this branch): `project` (three.js
  lookAt + vertical fov + aspect), `cam_of` (= camera3d.ts `toCam`), `fit_orbit` (smallest-distance safe-box fit), `cam_at`
  (key blend: log distance, eases), `remap_pt`.
- `v2_lib.mcam` idea (Mobile-First camera, VISUAL SYSTEM V2): candidate families, measure player px, basket at the top, SAFE2 margins.
- `template/scripts/dump-play-frames.mts`: exact engine positions (players, 3D ball, holder, in-flight).
- `06-cameras.md` rules: no roll / swings, hold the angle until release + ~6 frames, approved families.

## Files
| file | what |
|---|---|
| `tools/lab/camera/smart_camera.py` | solver + verifier (CLI `solve`, `verify`; library `solve()`, `verify()`) |
| `tools/lab/camera/make_sheet.py` | comparison contact sheets |
| `template/scripts/lab-camera-parity.mts` | projects points through the ENGINE camera (`camera3At`) + a real three.js camera (parity test) |
| `template/scripts/lab-camera-stills.mjs` | many stills from one bundle, timed per still (render-cost estimate) |
| `tools/lab/gen_brand3d_props.py` | new OPT-IN flags `--smart-camera [--smart-subjects ..] [--smart-action ..]` and `--camera-json`; default output byte-identical (checked with `cmp`) |
| `tools/tests/test_lab_smart_camera.py` | 14 tests (projection, fit, envelope, verifier, roles, engine parity, real solve) |

## How it works
1. Subjects by role (from the play's actions + dump): `ball`, `handler` (current holder; the passer stays required 0.25 s after the
   release), `receiver` (every pass target in the range, required for the WHOLE range: this is what the push-in missed), `shooter`,
   `screener` (from `play.screens`), `passer`, `rim`, or explicit ids (`O5`). Players = feet, head (real height), hips +-0.3 m.
2. For every candidate (yaw, pitch, fov) of the families (approved: `elevated` pitch 44-56, `player` pitch 74-78; experiments with
   `--experiments`: `overhead`, `diagonal`), keys every ~0.5 s: `fit_orbit` over all subject points in the key's window, with the
   9:16 safe area (left 4 %, right 10 % IG rail, top 17 %, bottom 19 % captions; top 25 % while a title is on screen: `--title-until`).
3. Temporal: fov, yaw and pitch fixed inside the shot (no digital zoom, no swings); distance = smallest log-space envelope with
   |d log dist/dt| <= 0.10/s (widens early, tightens slowly); target smoothed + speed-capped (1.2 m/s, forward/backward average);
   keys simplified; a repair loop widens keys around any failing frame and re-verifies.
4. Choice: 0 % out-of-safe first, then the action's preferred approved family (`kickout`/`pnr`/`set` -> elevated; `drive`/`shot` ->
   player), then score (player px x fill, minus speed/zoom/occlusion). `--pick best` = score only.
5. Verifier: every output frame through the blended camera; reports % frames with any subject outside the safe area / the frame,
   per-subject counts, player px (mean, p10), fill, occlusion, camera speed, angular speed, zoom rate, rim visible %, fov changes.

## Commands
```bash
python3 -I tools/lab/camera/smart_camera.py solve --play horns-rp-a-help --t0 2.2 --t1 10.3 --dur 8.6 \
  --subjects ball,handler,receiver,rim,O5 --title-until 3.9 --out /tmp/keys.json        # exit 1 if not 0 % out of safe
python3 -I tools/lab/gen_brand3d_props.py template/src/lab/brands/DEMO_CLUB_01.json lab/brands/DEMO_CLUB_01_crest.png \
  /tmp/p.json --smart-camera --smart-subjects ball,handler,receiver,rim,O5
python3 -I tools/lab/camera/smart_camera.py verify --props /tmp/p.json --subjects ball,handler,receiver,rim,O5 --title-until 3.9
python3 -m pytest -q tools/tests/test_lab_smart_camera.py
```

## Proof: horns-rp-a-help 2.2-10.3 s, 9:16 (verifier, 258 frames, subjects ball+handler+receiver O4+O5+rim)
| camera | out of safe % (title band) | out of safe % (no band) | out of frame % | subjects out of frame (frames) | player px mean / p10 | fill | cam speed max m/s | ang. speed max deg/s | zoom rate max /s |
|---|---|---|---|---|---|---|---|---|---|
| (a) hand pan (default) | 89.9 | 44.6 | 13.95 | O4 28, O1 12 | 215 / 209 | 0.50 | 4.34 | 1.5 | 0.04 |
| (b) old push-in | 100 | 100 | 50.8 | O4 100, O1 50, ball 64 | 245 / 222 | 0.75 | 1.42 | 4.3 | 0.06 |
| (c) smart (elevated, yaw 8, pitch 56, fov 44, 16 keys) | **0** | **0** | **0** | none | 207 / 166 | 0.52 | 3.57 | 0.0 | 0.10 |
Rim visible 100 % and no fov change (no digital zoom) in all three. Stills (start 0.5 s, pass 6.0 s, shot 7.6 s) rendered for each
variant: `SHOWROOM/cinematic/camera_ab_sheet.jpg`. Push-in end key: fov 44 assumed (not given).

Finding: at the release (local ~5.7 s) passer O1 (-3, 8), receiver O4 (4.95, 6.9), roller O5 and the rim span ~8.6 m across; in 9:16
with the safe margins that needs dist ~26 m, so the smart camera widens before the pass (players ~160 px at p10). The hand camera kept
players bigger by letting O4/O1 leave the frame. Holding everything AND big players needs a cut (two shots) or dropping the passer
after the release; that is an editorial choice, the tool reports it instead of hiding it.

## Lighting Lab (same play, frame 200 = catch, same characters `athletes: premium`, smart camera)
Each still timed twice at scale 1 (shared 4-CPU machine, noisy; minimum shown). Sheet: `SHOWROOM/cinematic/lighting_lab_sheet.jpg`.
| variant | env | look2 | s/still (min of 2) | realism | clarity | note |
|---|---|---|---|---|---|---|
| L6 cinema max | cinema | sport2, maple2, AO 0.7/2.6, ss 2, aces 0.95 | 17.7 | 1 | 2 | brightest, most detail, crowd visible |
| L1 game premium (D02 now) | game | sport2, AO, ss 1.5, aces 0.92 | 14.9 | 2 | 1 | balanced, dark stands keep focus on court |
| L4 arena neutral | arena | sport2, AO, ss 1.5, neutral 1.0 | 13.0 | 3 | 3 | strong shadows, orange floor |
| L3 cinema basic | cinema | (athletes only) | 10.0 | 4 | 4 | cheapest; warm, flat |
| L5 academy agx | academy | sport2, AO, ss 1, agx | 9.5 | 5 | 5 | desaturated and dim on phone |
| L2 game basic | game | (athletes only) | 12.3 | 6 | 6 | hot specular blob on the floor: reject |
Ranking is a visual judgement on one frame by the agent, not an owner decision. Cost differences between variants (~10-18 s/still)
are small next to the per-still overhead; a video-frame cost estimate needs a short timed clip (not done: 3D clip budget).

## Limitations
- One play tested end to end. Follow-targets (`{follow: ...}`) are verified without the engine's 0.35 s smoothing window.
- `player` family = pitch 74-78 (camera ~4-5 m high), not true eye level; eye-level framing in 9:16 needs a different solver.
- Keys are piecewise linear (dense, simplified); no inOut "move" shaping yet. Screeners from `play.screens` only (empty in horns, so
  O5 was passed explicitly).
- No 3D video clip rendered; stills only.
