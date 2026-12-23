# E2A Graphics Engine V2 · Cycles (tier CINEMATIC)

Status: bounded experiment, opt-in, nothing in the production path uses it. The same `Gev2Spec` that three.js renders goes to Blender Cycles
(path tracing on the CPU) and comes back as a picture of the same frame. Folder: `tools/gev2/cycles/`. Blender 5.3 as a Python module:
`/opt/venv-bpy/bin/python` (EEVEE does not work without a GPU).

## 1. Commands
```bash
# 1. the world of the spec as data: 1-2 s, no WebGL, no render lock
node tools/gev2/cycles/export.mjs tools/gev2/cycles/shots/iso.json /tmp/x --frames 5 --shutter 0.12          # still: 1/200 s
node tools/gev2/cycles/export.mjs tools/gev2/cycles/shots/iso.json /tmp/x --frames 0-35 --shutter 0.5        # clip: 180 degree shutter
# 2. picture (takes the render lock by itself, one frame at a time; the scene is built before)
/opt/venv-bpy/bin/python tools/gev2/cycles/render.py /tmp/x still.jpg --samples 16 --time log.json
/opt/venv-bpy/bin/python tools/gev2/cycles/render.py /tmp/x frames/ --scale 0.6667                           # 0000.jpg, 0001.jpg ...
#    --crop x0,y0,x1,y1  --samples 8,16,32  --set key_radius=1.5 (bscene.LOOK)  --no-lens  --no-blur  --exr (linear picture + depth)
# 3. the same frame in three.js, and the comparison
SERVE=/tmp/gev2/bundle/v2 python3 tools/gev2/cycles/gl.py tools/gev2/cycles/shots/iso.json gl.jpg PRODUCTION 5
python3 tools/gev2/cycles/compare.py match /tmp/x gl.jpg still.jpg overlay.jpg       # shift in pixels at feet, ring, ball, court corners
python3 tools/gev2/cycles/compare.py sheet both.jpg 1200 gl.jpg=PRODUCTION still.jpg=Cycles [crop=0.2,0.3,0.7,0.6]
# 4. baked animation for another program, checked by importing it again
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
