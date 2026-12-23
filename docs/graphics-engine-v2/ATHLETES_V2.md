# Athletes "A4" (Graphics Engine V2)

Five basketball athletes as skinned GLB files on the existing 27-bone skeleton. They replace nothing: the old player and its
pipeline are untouched. Files in `template/public/gev2/athletes/`, code in `tools/gev2/athletes/`.

## Files
| File | Content |
|---|---|
| `a4_<profile>.glb` | full athlete, `profile` = `base`, `escolta`, `alero`, `ala-pivot`, `pivot` |
| `a4_<profile>_lod1.glb` | distant player, same bones, materials, UVs and textures |
| `a4_<profile>_extras.glb` | optional meshes on the same skeleton: headband, two wristbands, right arm sleeve, left knee sleeve, other hair volumes |
| `a4-<profile>.rig.json` | rig of that profile, same structure as `e2a-off-v32.rig.json`. Always pair GLB and rig of the same profile |
| `materials.json` | three.js parameters per material for 3 finishes, kits, tones, characters, jersey UV recipe |
| `tex/` | shared textures (JPG / PNG), referenced by the GLBs with relative URIs `tex/...` |
| `jersey_uv_guide.png` | jersey UV with a 5 cm grid, number boxes, measured stretch |

| Profile | Height | Shoulder joints | Arm (shoulder-wrist) | LOD0 triangles / MB | LOD1 triangles / MB |
|---|---|---|---|---|---|
| `base` | 1.88 m | 0.44 m | 0.56 m | 25,517 / 1.46 | 5,949 / 0.38 |
| `escolta` | 1.96 m | 0.47 m | 0.59 m | 24,550 / 1.43 | 5,904 / 0.39 |
| `alero` | 2.02 m | 0.49 m | 0.61 m | 22,633 / 1.26 | 5,184 / 0.32 |
| `ala-pivot` | 2.07 m | 0.52 m | 0.62 m | 22,633 / 1.25 | 5,184 / 0.32 |
| `pivot` | 2.13 m | 0.55 m | 0.64 m | 24,916 / 1.44 | 6,132 / 0.40 |

Textures: 5.5 MB in total for six characters, six clean tones and four kits.

## Loading
1. `GLTFLoader` reads the files as they are (checked with three.js in headless Chrome: 27 bones, morphs, maps, vertex colours).
   The default look inside the GLB is character of the profile + white kit + finish `semi`.
2. Scale = `height_m / 2.10` (the rig keeps H = 2.10 m, like today). Hip, knee and ankle heights equal `e2a-off-v32`, so the feet of
   the existing baked `*.anim.json` stay planted. Bone names, order, parents and rest rotations are the same.
3. Morphs: the nine correctives of today (`knee.L elbow.L knee.R elbow.R hip.L hip.R trunk shoulder.L shoulder.R`, driven by
   `rig.correctives`), plus `face.f1` to `face.f5`. The default face is baked in, so all weights at 0 is correct. To change the head set one
   `face.*` to 1 on `E2A_Body`, `E2A_Eyes` and `E2A_Hair`.
4. Meshes found by name (`Jersey`, `Shorts`, `Trim`), attributes `_e2a_hem` and `_e2a_ease` are present on the garments and their trims.
5. Vertex colours carry baked ambient occlusion (white = open). Multiply them, as GLTFLoader does. Eyes carry a lid shadow there.
6. Hand-made materials: `texture.flipY = false`; without tangents use `normalScale (s, -s)`, as GLTFLoader does.

**Numbers.** In the old GLB the front of the jersey sits at u = 0.75 and the back at u = 0.25, so the engine paints its small number on
the back. A4 follows the contract: front u = 0.25, back u = 0.75, v = 0 at the top. On a 2:1 canvas 1 m of cloth is 1768 px across and
1337 px down, and the drape takes up 11.5 % across. Draw text with `ctx.scale(1, 0.669)`. Heights that work: wordmark 4 cm (v 0.42), front
number 16 cm (v 0.572), back number 26.5 cm (v 0.437). Measured stretch in the number zones after that: see the guide.

## Characters, kits, finishes
Characters `c1` to `c6` = face recipe + skin tone (1 light to 6 deep) + hair + beard; painted in `tex/skin_c*.jpg`. `tex/skin_tone*.jpg`
are clean (brows only), `tex/layers_buzz.png` and `layers_fade.png` hold hair (R), short beard (G), brows (B) for other combinations. Any
skin fits any profile. Kits: `white`, `navy`, `black`, `lab`. Finishes: `stylised`, `semi` (recommended), `realistic`.

## Pipeline
```
export E2A_MH_ASSETS=/tmp/gev2/mh/pkg/package/assets
B=/opt/venv-bpy/bin/python ; cd tools/gev2/athletes
../lock.sh $B drape.py                    # 25-50 s: cloth simulation of jersey and shorts on the reference body (alero)
$B build_a4.py --lod 0,1                  # 30-50 s: five profiles, LOD1, extras, rig JSONs
python3 textures.py                       # 60-90 s: skin, cloth normals / AO, kits, shoes, small maps (`guide` = UV guide)
$B build_a4.py --lod 0,1                  # only the first time: GLBs reference the textures that exist
python3 a4look.py                         # materials.json
$B qa_a4.py                               # skin through cloth in 120 animation frames per profile
python3 shots.py pose /tmp/p.json && $B view.py /tmp/p.json      # proof renders (view.py = pose viewer); sheets.py joins them
python3 three_check.py out.png semi [lod1] [close]               # the same poses in real three.js (headless Chrome, local server)
```
- **Body** (`a4lib.py`): MakeHuman young male + muscle / weight macros + local targets per profile (`PROFILES`), faces (`FACES`). One topology
  and one UV layout for all profiles, so every map is shared.
- **Clothes** (`drape.py`): flat pattern pieces (front, back, shorts tubes with gusset) sewn and dropped on the body with Blender cloth, then
  re-meshed in pattern space. The fine simulation is baked to the normal map against the game mesh. UV = the pattern, in metres.
- **Skinning** (`build_a4.py`): MakeHuman weights on 27 bones, spread round the joints; jersey hangs from chest and clavicles, shorts from
  hips and thighs. Correctives = delta mush in the key pose + push out of the posed body, carried back with a damped inverse. Skin under
  the kit takes the weights and correctives of the cloth above it. Skin that can never be seen is removed.
- **Accessories**: arm and knee sleeve are the skin surface itself moved out 3 mm (same weights and correctives, clean cut edges); headband
  and wristbands are tubes fitted to the body.
- **Hair**: buzz and fade are painted; twists, curls and afro add low-poly volumes over the painted scalp, so there is no cap edge.

## Body parameters
Macro and local targets with their weights are in `a4lib.py` (`PROFILES`): muscle rises from `base` (0.35 max-muscle) to `pivot`
(0.72 + 0.16 average-muscle / max-weight), torso width from 0.15 to 0.95, forearm length up to +0.28, head size down with height.

## Measured
Skin that comes through the kit (`qa_a4.py`, 120 frames of the baked plays per profile; about 460 skin vertices lie under the cloth):

| Profile | median of vertices > 2 mm outside | 95th percentile | typical worst vertex |
|---|---|---|---|
| `base` | 0.00 % | 1.08 % | 1.4 mm |
| `escolta` | 0.11 % | 1.29 % | 1.9 mm |
| `alero` | 0.00 % | 1.09 % | 1.7 mm |
| `ala-pivot` | 0.00 % | 1.09 % | 0.0 mm |
| `pivot` | 0.00 % | 0.88 % | 0.1 mm |

The worst frame of all profiles is `spain-a-roll-ss` X2 f44 (3.4-3.9 % of the vertices, 29-42 mm): the legs cross and the thigh of one leg
goes through the shorts of the other, which is in the animation. Six of the worst frames were rendered and looked at; an earlier build
showed skin at the crotch in a wide stance (X2 f192), that skin is now removed and the frame is clean.

## Proof images
`docs/graphics-engine-v2/athletes/*.jpg`: old against new, profiles, heads, kits, finishes, stress poses, accessories and LOD, real three.js.
The old player in 01 and 02 is `e2a_player_off_v32_fbcv.glb` (the variant with straps) in the same viewer with simple materials, not a
production frame.

## Known limits
- Heads are good at 60-250 px; closer than that the hair volumes show facets and the skin has no real pores on the light tones.
- The hands keep the rest curl of the 27-bone rig (three finger bones), nails are not modelled.
- With the thigh above horizontal the leg opening shows the inside of the shorts (dark, no hole). The cloth does not react to motion by
  itself: use the existing hem spring with `_e2a_hem`.
- LOD1 is for players below about 250 px: from close its strap edges have small nicks and the neck line is angular.
- Jersey over the back of the waistband: the blouse covers part of the elastic; in some poses the visible part looks like a small block.
- The proof renders are Cycles (soft studio light), not the engine. `09_three_js.jpg` and `10_three_js_close.jpg` are plain three.js with a
  room environment, not the E2A court lighting. The production components (`SkinnedAthlete.tsx`) were not changed or run with these files.
