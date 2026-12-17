# Shuffle Cut V1: timestamped audit (input for V2)

Source audited: the real V1 project, not only the MP4. Media commit `9d480b0`: play `tactical/plays/shuffle-cut-v1.json`,
canonical model `tactical/shuffle/e2a_shuffle_cut_v1.json`, edit `tactical/episodes/_gen-shuffle.py`, voice
`public/shuffle/` (Nathaniel, 731 cr), music bed `cine-10`, SRT, QC reports `tactical/episodes/shuffle/validation/`.

## Where things live (production inventory)

| Asset | V1 location | Note |
|---|---|---|
| Canonical play data | `tactical/specs/_gen-shuffle.py` -> `tactical/shuffle/e2a_shuffle_cut_v1.json` | one 5v5 model, K0-K6 sampled from the engine spline |
| Character rigs / animation | Remotion + three.js engine `src/t3d/realism-v3-3/` (MakeHuman CC0 skinned rig, procedural Motion Engine V4) | no keyframed Blender actions: motion is compiled from the play (`compile33.ts` -> `library33.ts` -> `motion33.ts`) |
| Blender | `tools/blender/iq_scene_from_play.py` (blocking scene builder, bpy 5.3 in a venv, Cycles CPU only) | Blender is NOT in the render path of these videos |
| Remotion composition | `Tactical3DV2` (`src/t3d/Tactical3D.tsx`), props from the edit generator | |
| Cameras | orbit rigs in the edit generator (`CAM_A`..`CAM_E`) | |
| Graphics | `overlays3d.tsx`, `telestration3d*.tsx` (in the 3D scene), screen layer in `Tactical3D.tsx` | |
| Voice / music / subtitles | `public/shuffle/*`, `tactical/episodes/shuffle/shuffle.words.json`, `e2a-shuffle-cut-v1.srt` | |
| Render config | 1080x1920, 30 fps, CRF 16, `--concurrency=1` (tiling bug with parallel tabs) | |
| Quality checks | `tools/shuffle_validate.py`, `tools/motion/motion_validate.py`, `qc-video.py`, `qc-floor-flicker.py`, `frame-fit.mts` | |

## Timeline audit (V1 video time)

| Time | V1 content | Problem found | Evidence | V2 decision |
|---|---|---|---|---|
| 0.00-4.30 | Hook: close-up on O1 / X1 / O5, freeze at 1.72 | The first frame shows the cluster at the right moment, but four bodies overlap and the collision X1 -> O5 is hard to read; three graphics arrive together (title, floor stencil, pin); the hook lasts 4.3 s | Render B/C stills, `_gen-shuffle.py` shot 01 | 1.9 s hook, low action camera on the collision (Camera A), one title + one pin, selective depth of field; two hook cuts built and compared |
| 4.30-7.95 | Full play, real time, fixed broadcast camera 20 m away | Players ~5 % of the frame height; the lower third of the frame is empty dark arena | contact sheet, `CAM_B` dist 20 / fov 84 | broadcast camera at 15.6 m from the cut side (yaw -56): 8 of 10 players in frame and ~2x larger; the static corner pair is shown in the tactical overhead |
| 7.95-14.85 | Setup: wing entry, big man, back screen, x0.25 hold | BACK SCREEN is said by the stencil, a title and a pin; 2 s near-freeze | shot 03 overlays | one label "THE BACK SCREEN" (title + floor stencil), screener ring first, then the cutter's route, then the defender (progressive reveal) |
| 14.85-20.50 | Cut: rewinds to the waiting cutter, slow... slow..., burst | Second time the same set-up is shown; 3.4 s of slow motion before the burst | remap of shot 04 | 4.95 s: change of pace, plant, burst, tight around the screener from a cutter-follow camera; trail = the real path |
| 20.50-23.55 | Chase replay x0.25 | Third pass over the same 0.6 s of play (screen contact) | remaps of shots 03-05 | merged into one "advantage" replay that adds NEW information: pursuit, open space, passing window |
| 23.55-27.45 | Pass + layup | Payoff arrives at 26.3 s (71 % of the video) | words: "layup!" 26.30 | payoff at ~22.5 s; finishing camera; ball tracked by the ball path |
| 27.45-36.75 | Overhead replay, TIMING > SPEED, close titles, logo | 9.3 s, including a frozen frame 30.25-32.70 and a logo card | `qc-floor-flicker` frozen span, shot 07 | 4.9 s: quick overhead replay SCREEN / CUT / FINISH, one statement, rewinds to the hook frame (loop), no logo outro |

## Animation audit (V1 play, `motion_validate`)

8 small defects: leg overreach at 6 moments (1-2 frames each: a straight support leg at push-off), a 5.5 cm palm gap at
the layup release (1 frame), a pelvis pop of 67 m/s^2 at the layup landing, and O1 stopping dead on the landing spot
(the track ended at rest on the landing). Foot slide max 0.02 m (within the 0.02 m tolerance), no body intersections
(closest pair O1-O5 0.55 m centre to centre), ball never in a body.

## Narration audit

Same approved narrator. The V1 script explained the screen three times ("big man", "back screen", "into the screen")
and used 36.75 s; the V2 script removes the repetition and moves "straight to the rim!" to ~22.5 s.
