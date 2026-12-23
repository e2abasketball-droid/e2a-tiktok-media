# E2A Graphics Engine V2 · Cycles (tier CINEMATIC)

Status: bounded experiment, opt-in, nothing in the production path uses it. The same `Gev2Spec` that three.js renders goes to Blender Cycles
(path tracing on the CPU) and comes back as a picture of the same frame. Folder: `tools/gev2/cycles/`. Blender 5.3 as a Python module:
`/opt/venv-bpy/bin/python` (EEVEE does not work without a GPU).

## 1. Commands
```bash
# 1. the world of the spec as data: 1-2 s, no WebGL, no render lock
node tools/gev2/cycles/export.mjs tools/gev2/cycles/shots/iso.json /tmp/x --frames 5 --shutter 0.04          # still: 1/600 s
node tools/gev2/cycles/export.mjs tools/gev2/cycles/shots/iso.json /tmp/x --frames 0-35 --shutter 0.5        # clip: 180 degree shutter
# 2. picture (takes the render lock by itself, one frame at a time; the scene is built before)
/opt/venv-bpy/bin/python tools/gev2/cycles/render.py /tmp/x still.jpg --samples 16 --time log.json
/opt/venv-bpy/bin/python tools/gev2/cycles/render.py /tmp/x frames/ --scale 0.6667                           # 0000.jpg, 0001.jpg ...
#    --crop x0,y0,x1,y1  --samples 8,16,32  --set key_radius=1.5 (bscene.LOOK)  --no-lens  --no-blur  --exr (linear picture + depth)
/opt/venv-bpy/bin/python tools/gev2/cycles/check.py /tmp/x                           # two meshes in one plane would be painted black; no render, no lock
# 3. the same frame in three.js, and the comparison
SERVE=<bundle folder> python3 tools/gev2/cycles/gl.py tools/gev2/cycles/shots/iso.json gl.jpg PRODUCTION 5
python3 tools/gev2/cycles/compare.py match /tmp/x gl.jpg still.jpg overlay.jpg       # shift in pixels at toes, ankles, hands, heads, ring, board, ball
python3 tools/gev2/cycles/compare.py sheet both.jpg 1200 gl.jpg=PRODUCTION still.jpg=Cycles [crop=0.2,0.3,0.7,0.6]
python3 tools/gev2/cycles/compare.py knee reference.jpg a.jpg b.jpg                  # quality of a sample count against a slow reference
tools/gev2/lock.sh /opt/venv-bpy/bin/python tools/gev2/cycles/cost.py /tmp/x        # CPU seconds with one effect off at a time
# 4. a second of film from one picture (freeze, moving cover): section 5
/opt/venv-bpy/bin/python tools/gev2/cycles/render.py /tmp/x still.jpg --samples 12 --no-blur --plate
python3 tools/gev2/cycles/hold.py /tmp/x still.npz hold.mp4 --seconds 2 --start gl.jpg
# 5. baked animation for another program, checked by importing it again
/opt/venv-bpy/bin/python tools/gev2/cycles/exchange.py gev2-iso iso.usdc --verify    # also .fbx, .abc; --players O2,X2 --t0 2 --t1 3
python3 -m pytest tools/tests/test_gev2_cycles.py
```
The export folder is complete (it keeps its own copy of the animation): it can be rendered later or on another computer that has this repository and Blender.

## 2. One world, two renderers
`export.mjs` opens `page.ts` in a headless browser and runs the modules of the render core itself (`World`, `Arena`, `Court`, `kits`, `lights`, `styles`,
`floorLayer`), without WebGL. So camera, time map, focus, kits and numbers, boards, crowd, net and floor graphics are not written twice: a change in the
engine arrives in Cycles with the next export.

| From the engine | New in Cycles |
|---|---|
| Camera position, lens, roll of the frame; focus point | Physical aperture (`lens`: share of the spec aperture) and shutter (camera, ball and every vertex) |
| A4 bodies: GLB, morphs, rig and world rotations of `e2a.anim/v1`, cloth hem motion (`a4pose.py`) | Subsurface skin with the mean free path of skin, pores, thin film of sweat; fabric with sheen |
| Painted jerseys and shorts, skin, shoes, hair maps | Shadows and occlusion come from the light, only a third of the baked occlusion is kept |
| Court shader evaluated in numpy (`court_maps.py`): boards, paint, FIBA lines, logo, lettering, floor graphics | Rough wood under a clear varnish: reflections of everything, sharper near the contact |
| Light preset: colours, directions, strengths, softbox environment | Key lights are round lamps of 0.75 m radius (`key_radius`): shadow edges hard at the shoe, soft further away; light bounces from the wood |
| Finishing pass of `post.ts` (haze, bloom, tone map, grade, vignette, grain) in numpy (`grading.py`) | Denoiser (OpenImageDenoise with albedo and normal guides) |

Axes: play space is Blender space (metres, z up). three.js = `(x, z, -y)`, quaternion `(qx, qz, -qy, qw)`.

## 3. Numbers
Machine of this test: 4 shared CPU cores, 3 threads for Cycles, no GPU, other workers active; `render.py --time log.json` writes seconds, CPU seconds, load and memory.

| Path-traced picture (`gev2-iso`, `gev2-spain`) | Time | CPU seconds | Memory | Load of the machine |
|---|---|---|---|---|
| 720x1280, 16 samples, 180 degree shutter | 44 s | 87 | 2.5 GB | 7 |
| 1080x1920, 12 samples, no shutter blur, iso | 120 s | 138 | 3.1 GB | 12 |
| 1080x1920, 12 samples, no shutter blur, spain | 118 s | 130 | 2.9 GB | 15 |
| Region of 324x231 at 1080x1920, 16 samples (for look tests) | 6 s | 11 | 2.4 GB | 9 |

- Settings (`render.settings()`): at most 4 bounces (2 diffuse, 2 glossy), no caustics, light tree, indirect light clamped, adaptive sampling (the sample count is a maximum), denoiser with
  albedo and normal guides, scene data kept between frames, 3 threads, `nice` 10.
- Outside the lock: export 1-2 s (36 frames: 1.2 s, 8 MB), scene 6-10 s (12-23 s the first time a style is used: court maps), pose 0.2-0.4 s, grade 0.4-2 s.
- Three free cores should need about CPU seconds / 3: 45 s at 1080x1920. That is an estimate, the machine was never free during the test.
- The same frames in three.js: `PRODUCTION` 8-10 s for a single still with browser start (1.1-2.4 s per frame inside a clip, RENDER_CORE.md), `CINEMATIC_GL` 37-73 s.
- The rule "clip only if a 720x1280 frame costs under 20 s" was not met (44 s), so no 24 fps clip was rendered. 36 frames would have been about 26 minutes of lock.
  With 8 samples on a free machine a frame should come to about 20 s (58 CPU seconds by the ratio of the table below; calculated, not measured).

Samples (`compare.py knee`, region of the face and the shoulder, against 128 samples with the same grain):

| Samples | 4 at 1.5x size | 8 | 16 | 32 | 64 | 128 |
|---|---|---|---|---|---|---|
| CPU seconds | 8.2 | 7.3 | 10.8 | 20.3 | 37.7 | 69.2 |
| PSNR, dB | 34.5 | 37.0 | 38.2 | 39.5 | 40.2 | - |
| Fine detail kept | 79 % | 98 % | 98 % | 99 % | 100 % | - |

The knee is at 8 to 16: at 200 % zoom 8 is usable and 16 is hard to tell from 128 (by eye). More pixels with fewer samples (`--over 1.5`) is worse at the same cost.

What the effects cost (`cost.py`, 16 samples, noise of the measurement 5 %): shutter blur about 20 % of the render, subsurface skin about 25 %; lens blur, fabric sheen and
varnish nothing measurable.

Same frame check (`compare.py match`, 1080x1920, Cycles against `PRODUCTION`): iso 15 windows, median shift 0.09 px, largest 1.05 px; spain 21 windows, median 0.21 px, ring 0.3-0.5 px,
feet 0.3 px or less. One corner of the board measured 13.8 px: it was black in Cycles (section 7).

Exchange files (`exchange.py --verify`, ten bodies of `gev2-iso`, 211 frames, 30 fps):

| Format | Size | Largest joint error after importing it again |
|---|---|---|
| USD (`.usdc`) | 18 MB | 0.016 mm |
| FBX | 30 MB | 0.018 mm |
| Alembic | 2,181 MB | no skeleton, rejected |

## 4. Where path tracing is visibly better, and where it is not
Same frame, same camera, same grade, side by side (`compare.py sheet`); judged by eye.

![Iso frame in PRODUCTION, CINEMATIC_GL and Cycles](cycles/iso.jpg)
![Close-up of the same frames](cycles/close.jpg)

(The first picture is cut above the shoes: it was rendered before the E2A shoe existed. Close-up: head from that first render, shoes and floor from the
same scene and camera with the present cast and shoe, 12 samples.)

Better than `PRODUCTION`:
- **Contours.** Hair, fingers, ball seams, jersey edges against the crowd are truly antialiased; three.js shows steps there at full size.
- **Dark skin.** The face of the defender in the iso frame can be read, in `PRODUCTION` it is almost a silhouette. Part of it is light that bounces from the wood, part is a weak
  lamp beside the camera that only the players receive (`fill` in `bscene.LOOK`). It stands for the value `body` of the engine's light presets, which lifts the ambient light evenly.
- **Contact.** One coherent shadow per lamp, hard at the sole and soft further away, so it can be read which shoe is on the floor.
- **Varnish.** Socks, shoes and boards are reflected where they should be, sharper near the contact. The engine paints lamp glints on the wood instead.
- **Skin and cloth in close shots**: less plastic, light wraps around the arm; folds have shading instead of a texture.

Not better, or worse:
- At phone size the two pictures of the same frame are close. In a moving shot of 2-3 s nobody would see the difference (opinion, not tested with viewers).
- The navy paint of the key is darker (mean of the lower quarter of the spain frame 33 31 44 against 62 52 62): the engine reflects lamps in the roof that Cycles does not have. The
  `PRODUCTION` floor looks richer there.
- `CINEMATIC_GL` equals `PRODUCTION` in light and material. Its 12 sub-frames smooth the contours, but they also carry the film shutter, which blurs a face in a fast frame: right for
  slow motion, wrong for a cover. The spec field `"shutter": 0` closes it: all sub-frames show the same moment, so contours stay smooth and nothing smears.

## 5. Hybrid pipeline
| Shot | Renderer | Why |
|---|---|---|
| Everything that teaches while it moves: tactical view, overhead, POV, floor graphics | `PRODUCTION` | 1-2.4 s per frame; clarity comes from the camera and the graphics, not from the light |
| Slow-motion close shot, up to about 3 s | `CINEMATIC_GL` | 7-8 s per frame, real shutter |
| **Cover, thumbnail, carousel picture** | **Cycles still**, 1080x1920, 12-16 samples, `--no-blur` | about two minutes for the picture everybody sees first |
| **Freeze of 1-3 s** ("stop: look at his hip") | **One Cycles picture + `hold.py`** | see below; two minutes of lock, then about 2 s per frame without the lock |
| Hero second with real movement | Cycles at 720x1280, up to 24 frames | 24 x 44 s = 18 minutes; only when the machine is free and the edit is approved |
| Never | - | wide tactical views, animated floor graphics, long clips, anything that is still being edited |

![Freeze: engine frame, path-traced frame, camera move with an arrow under the player](cycles/hold.jpg)

(Shoes and floor below the socks come from the later render of the same scene and camera, see above.)

**The freeze** is where path tracing pays in a teaching reel, because the play stands still anyway. `render.py --plate` keeps the linear picture, the depth and the player index;
`hold.py` moves a camera through it (0.28 m forward by default), each body with its own parallax, the basket as one rigid plane. It starts as the engine frame and dissolves into the
path-traced one while the camera is at rest: the frames match to a pixel, so only the light changes.
`hold.camera.json` contains the move as two camera keys of a `Gev2Spec`; the engine's own camera code gives the same positions (difference 2e-15 m), so overlays placed with
`projector()` stick to the players. `hold.matte.mp4` is white where a body or the ball is: a floor graphic goes between the floor and the players with it (picture:
last three frames; arrow and text were added by a test script to check the fit, the graphics of the engine are better). Commands: section 1, number 4.

Next steps, in this order (all in files of the render core):
1. A plate as background in `Gev2Scene`, so floor graphics and overlays are drawn on a freeze in one render.
2. The shutter as a field of the spec, so `CINEMATIC_GL` can make sharp stills: the cheap second choice for covers.
3. Static light of floor and stands baked once with Cycles and used as a light map by `PRODUCTION`: no cost per frame.
4. A graphics card for this tier.

## 6. Unreal Engine: analysis only
The owner's PC is not connected, so nothing here was tried in Unreal. What is known:
- **What would travel.** `exchange.py` writes one skeletal mesh per player (bind pose, weights, position morphs already applied) with a baked local animation for
  every bone, plus the ball. Imported again into Blender every joint is where our own reader puts it (table above). Alembic keeps the exact skin but no
  skeleton and is about a hundred times larger, so it only makes sense for the net and for cloth of single shots.
- **What does not travel.** Cloth hem motion, the painted kits of the engine (the base texture goes along; jerseys are painted in the browser), court shader, crowd,
  boards, floor graphics, light presets, grade and the React overlays. All of that is the E2A look, and it would have to be built a second time in Unreal materials.
- **What an importer has to settle.** Centimetres instead of metres, left-handed axes, one skeleton per body profile (A4 bodies differ in bone length) or a retarget onto a
  shared one, lens as focal length on a 24 mm high sensor, 60 fps curves without keyframe reduction. FBX is the older and safer way in, USD the smaller file.
- **What it would bring.** Path tracing or Lumen on a graphics card, that is seconds instead of minutes per frame; real cloth and hair. These are expectations, not measurements.
- **What it costs.** A Windows PC with a graphics card that is on whenever a video is made, a second look to maintain, licence terms to read, and a break in the automation: today everything
  renders in the cloud container without a person.
- **Recommendation.** Not now. If the PC is connected one day, its card should first run *this* tier: Cycles uses NVIDIA, AMD, Intel and Apple cards with the same scene, only the device in `render.settings()`
  changes and the export folder is already complete. Only if that is not enough does Unreal deserve its own experiment, starting with one player, one clip and one FBX file.

## 7. Limits
- Two frames were rendered at full size (iso, spain); the third planned still (hammer) was dropped to stay near the agreed render time. 15.4 minutes of lock were used, 14 were planned.
- The still of the spain frame shows black patches at the corners of the board (bars in the same plane). Corrected in `bscene.py`: `check.py` finds 55 such rays of 57,600 without the
  correction and 0 with it. The picture was not rendered again.
- The roof lamps of the engine (part of its sky shader) are missing in the reflections of Cycles; the glass of the board is clearer than in the engine.
- `hold.py`: behind a body there is nothing to show, the fill is a soft smear (seen beside the heads at the end of the move). What is seen through the glass of the board moves with
  the board, and the crowd beside it is stretched a little. Keep `--dolly` under 0.3 m at 5 m distance.
- Cloth moves as in the engine (hem motion), it is not simulated. Hair is the mesh of the athlete.
- `cost.py`: light sampling, bounces and the denoiser were not measured (the first version of the script did not apply those settings; corrected, not run again).
- Graphics cards, AMD/NVIDIA drivers and Unreal were not tested.
