# Athletes "A4" (Graphics Engine V2)

Twelve fictional basketball players on five skinned bodies and the existing 27-bone skeleton. They replace nothing: the old player and its
pipeline are untouched (`"cast": "v32"` brings it back). Files in `template/public/gev2/athletes/`, builders in `tools/gev2/athletes/`,
engine side in `template/src/gev2/Athlete.tsx`, `cast.ts` (who plays), `hands.ts` (what every hand does).

## Files
| File | Content |
|---|---|
| `a4_<profile>.glb` | full athlete, `profile` = `base`, `escolta`, `alero`, `ala-pivot`, `pivot` |
| `a4_<profile>_lod1.glb` | distant player, same bones, materials, UVs, morphs and textures (tier `DEVELOPMENT` uses it) |
| `a4_<profile>_extras.glb` | optional meshes on the same skeleton: accessories and other hair volumes, see below |
| `a4-<profile>.rig.json` | rig of that profile, same structure as `e2a-off-v32.rig.json`. Always pair GLB and rig of the same profile |
| `materials.json` | three.js parameters per material for 3 finishes, kits, tones, characters, morph names, jersey UV recipe |
| `tex/` | shared textures (JPG / PNG), referenced by the GLBs with relative URIs `tex/...` |
| `jersey_uv_guide.png` | jersey UV with a 5 cm grid, number boxes, measured stretch |

| Profile | Height | Shoulder joints | Arm (shoulder-wrist) | LOD0 triangles / MB | LOD1 triangles / MB |
|---|---|---|---|---|---|
| `base` | 1.88 m | 0.44 m | 0.56 m | 28,243 / 1.66 | 6,919 / 0.50 |
| `escolta` | 1.96 m | 0.47 m | 0.59 m | 27,276 / 1.64 | 6,874 / 0.51 |
| `alero` | 2.02 m | 0.49 m | 0.61 m | 25,359 / 1.46 | 6,154 / 0.44 |
| `ala-pivot` | 2.07 m | 0.52 m | 0.62 m | 25,359 / 1.45 | 6,154 / 0.44 |
| `pivot` | 2.13 m | 0.55 m | 0.64 m | 27,642 / 1.66 | 7,102 / 0.53 |

Textures: 7.8 MB in total for twelve characters, six clean tones and four kits. The engine loads only the skins of the players in the shot.

## Hands
The first build bent the fingers sideways and kept 87 triangles per hand (claws). Now the MakeHuman hand is posed joint by joint, with its own
decimation (about 1,100 triangles per hand in LOD0, 500 in LOD1), and the finger bones of the rig move no vertex any more.

Morph targets on `E2A_Body`, both LODs, sides `.L` and `.R`, weights 0 to 1 (CONTRACTS.md 1b):

| Weight | Shape |
|---|---|
| all 0 | relaxed: soft curl that grows towards the little finger, thumb beside the index |
| `grip` | fingers spread on a ball of radius 0.121 m whose centre is where `tools/gev2/ball/common.py: hands()` puts it (palm point + 0.133 m) |
| `open` | flat hand, fingers apart: defence, target hand, pass |
| `flick` | the follow-through of a shot: wrist and fingers dropped |
| `fist` | loose fist: runs, screens |

- The solver (`a4hands.py`) closes every finger until the skin touches the ball and pushes what is left to the surface: nothing is inside
  the ball, `tools/tests/test_gev2_athletes.py` checks that for all bodies and both hands (skin never deeper than 1.2 mm, at least 60
  vertices within 12 mm). The wrist gives 9 to 13 degrees, because a ball does not fit a straight wrist.
- `hands.ts`: the baked file says the weights (`players[id].hands`); without them they are derived once per file from the ball, the arms and
  the tags (ball near the palm = grip, high or wide arms of a defender = open, half a second after the shot = flick, run = loose fist),
  smoothed, and only sampled per frame. Same frame, same hands, in any order.
- Baked animations were made on the V3 rig, whose palms are 0.8 to 2.9 cm from the palms of these bodies. `Athlete.reach()` turns upper arm and
  forearm by a few degrees so that the ball point of the hand stays where the animation has it.

## Characters
`CAST` in `cast.ts`. Skin, hairline, brows and beard are painted (`tex/skin_c*.jpg`); face = a mix of five recipes `f1` to `f5`; hair volume and
accessories are meshes. Any character fits any body. On court by default: O1 to O5 = c1 to c5, X1 to X5 = c10, c9, c11, c8, c7 (ten different
heads); c6 and c12 are on the bench. All invented; no real person was used as a model.

| | Body | Tone | Hair | Beard | Wears |
|---|---|---|---|---|---|
| c1 | base | 5 | twists | goatee | headband, wristband |
| c2 | escolta | 1 | curls | stubble | wristband |
| c3 | alero | 3 | buzz | none | arm sleeve |
| c4 | ala-pivot | 6 | fade | short | knee pads |
| c5 | pivot | 4 | afro | goatee | two wristbands |
| c6 | escolta | 2 | curls | none | nothing |
| c7 | pivot | 2 | brown crop | full | knee sleeve |
| c8 | ala-pivot | 6 | shaved | full | arm sleeve |
| c9 | escolta | 4 | cornrows | chin strap | headband, knee sleeve |
| c10 | base | 1 | light brown crop, freckles | none | protective glasses |
| c11 | alero | 3 | bun | moustache | wristband |
| c12 | base | 5 | high top | stubble | knee pad, wristband |

```json
"players": {"O2": {"character": {"skin": "c7", "tone": 2, "face": {"f4": 0.6, "f2": 0.4}, "hair": "crop", "ink": "#3A281B", "wear": ["Glasses", "KneePad_L"], "finish": "realistic"}}}
```
- Hair: `twists`, `curls`, `afro`, `crop`, `hightop`, `bun` are volumes over the painted scalp; `false` = painted only.
- Accessories (trim colour of the kit): `Headband`, `Glasses`, `Wristband_`, `ArmSleeve_`, `KneeSleeve_`, `KneePad_` + `L` / `R`.
- `Headband` sets the morph `band` of the hair to 1: the hair under the band is pressed flat, nothing comes through (tested for every volume).

## Finishes
`character.finish` = `stylised`, `semi` (default) or `realistic`; numbers in `FINISH` (`Athlete.tsx`).
Same meshes and textures, other material parameters:

| | `stylised` | `semi` | `realistic` |
|---|---|---|---|
| Painted relief of the skin | 0.25 | 1 | 1.45 |
| Skin gloss: roughness factor, specular, second coat | 1.35, 0.45, none | 1.12, 0.66, none | 1.0, 0.8, 0.1 |
| Painted detail kept | 40 % | 90 % | 100 % |
| Damp patches (never one even film) | none | 0.38 | 0.5 |
| Soft terminator (cheap subsurface look) | wide | normal | narrow |
| Knit of the cloth, seen from close only | none | 0.55 | 1 |
| Folds of the cloth | 0.75 | 1 | 1.25 |

**Recommendation: `semi`, and it is the default.** All three stand beside the production player in `03_finishes.jpg` (same pose, camera, light,
kit). From the tactical camera nobody can tell the three apart: body, hair, shoes and kit carry the picture, so the choice is made by the close shot.
There `stylised` loses the beard and the modelling of the face and turns reddish; `realistic` puts sharp wet highlights on shoulders and neck, which
read as plastic under arena light, and darkens the face; `semi` keeps the face readable and gives the shoulder one broad soft light. Judged by eye.

The knit is procedural and fades out before one cell is two pixels wide, so it cannot shimmer or make moire at a distance; the herringbone of the
sole does the same.

## Skin V2.1
Numbers per finish in `SKIN` (`template/src/gev2/skin.ts`), paint in `skinmap.py` (called by `textures.py skin()`), form in `build_a4.py`. A spec can
change the look of one player for a test or a portrait: `"players": {"O5": {"character": {"look": {"pores": 12}}}}`.

| Number | What it does | V2 | `semi` now |
|---|---|---|---|
| `pores` | two grains of fine relief (2.6 and 1.3 mm), height in hundredths of a millimetre, from noise with exact gradients; grooves are matte and 16 % darker, so a highlight breaks up. Gone before a grain is two pixels wide: nothing to shimmer, nothing to pay from the tactical camera | none | 8 |
| `bleed` | red light sees the form, blue light sees every pore: the cheap look of light that runs under the skin | 0 | 0.7 |
| `through` | light from behind through ears and fingers, coloured by the skin | 0 | 0.5 |
| `rim` | bright edge against the dark; 0.55 looked like wax | 0.55 | 0.30 |
| `open` | more fill on dark skin only (nothing above a luminance of 0.30), like the white board of a portrait photographer | 0 | 0.7 |
| `sat` | how much of the colour of light skin stays (dark skin keeps all of it, see `pigment`) | 0.80 | 0.88 |
| `pigment` | keeps dark tones dark and brown while they are lit (`DEEP`: one number per person, 0 for the light tones) | none | 1.25 |
| `limit` | film shoulder for lit skin: no burnt light shoulders | 0 | 1.3 |
| `fold` | how much of the painted relief and of the pores goes away on the front of the shoulder (18 cm around the crease, soft edge). With the arm forward the triangles there are squeezed and the relief turned over: facets and black specks under a side light, seen on the close-ups of the Showcase | none | 1 |
| `rough`, `spec`, `sweat` | gloss of the whole body, specular, damp patches | 1.24, 0.56, 0.34 | 1.12, 0.66, 0.38 |

`skinmap.py` paints what one flat colour does not have: nails with half moon and edge, folds over the finger joints, tendons, veins on forearm, biceps
and calf (all of them also in the normal map), palms, darker (dark skin) or redder (light skin) elbows, knees and knuckles, a lighter inside of the arm,
a tanned neck, mottling, and gloss by region. `close_seams()` gives both sides of every cut of the UV layout the same colour: the wrist had a step of 5
to 10 of 255. `TONES` (`a4look.py`) now have the hue of skin (18 to 20 degrees before the light) instead of roof tile and butter.

`build_a4.py`: arms, shoulders, neck, knees and calves get one step of interpolating subdivision (`refine()`, linear, so weights, morphs and hands use the
same matrix) before the collapse, `ROUND` lets the collapse see shoulders and elbows bigger than they are, `LIMB_SHARE` is the number of triangles that stay
(`GEV2_LIMBS=1.40` builds bodies for close shots: 37500 triangles a player, over the limit of the tests), `WRIST` spreads the bend of the wrist over the
forearm. `NO_SPECKS` (white dots at the edge of a shadow on the neck) belongs in `shader.ts`; it lives in `skin.ts` until the shadow code takes it.

**Lesson of the pale skin (23 December).** Four good settings of four people (fill for dark skin, more light, less colour, a brighter grade) added up: tone 4 went from 24 to 45 of L* and lost a third of
its colour. Each sheet alone looked right; only the picture of V2 beside it showed the fault. Every change of light or skin is checked with `bench21.py` and `compare_film.py` beside V2, all tones, before a film is drawn.

## Kits
`kits.ts`; new: `black` (black, gold, off-white numbers) and `lab` (light grey body for explanations, no team colour). Two teams must differ in lightness,
not only in hue: phones in sunlight and colour-blind viewers lose the hue. `engine_shots.py numbers` measures it (difference of L* of the two
jerseys in greyscale, 25 and more is clearly apart; colour difference dE for a simulated deuteranope):

| | navy | black | gold | lab |
|---|---|---|---|---|
| **white** | 79.8 / 87 | 86.2 / 87 | 29.3 / 61 | **1.7 / 5: do not pair** |
| **navy** | | **6.4 / 31: do not pair** | 50.4 / 104 | 78.0 / 83 |
| **black** | | | 56.9 / 85 | 84.4 / 84 |
| **gold** | | | | 27.6 / 64 |

In a rendered picture (style `signature`, dark arena, belly of the jersey) the same differences shrink: white to navy 49, white to black 50, black to gold 33,
navy to gold 32, gold to lab 18, white to gold 17. First choice is therefore a light kit against navy or black; gold against white only in bright styles.

Numbers: lightness of the digits against the jersey 79.8 (white), 85.3 (navy), 87.2 (black), 55.3 (gold), 58.2 (lab). They are bigger than in the first
build and the two lines round them thinner (`LAYOUTS.a4.ring`), because at 9 px the old double line closed the gaps of an 8. At 360 px width, from
the tactical camera (14 m, 42 degrees), back numbers are 10.3 to 17.9 px high with a stroke of 2.1 to 3.6 px (before 9.1 to 15.9 px and 1.9 to 3.3 px), front
numbers 6.6 to 11.5 px with 1.6 to 2.8 px (before 5.6 to 9.7 px and 1.2 to 2.0 px). Digits are 16 % wider than Anton draws them; two-digit back numbers
stay inside the cloth between the arm holes (`LAYOUTS.a4.fit`, scale 0.96). So: the back can be read on every player, the front of the far players
cannot; use the floor label there.

## The E2A shoe
Own design (`a4shoe.py` = shape and layout, `textures.py: shoes()` = paint, `a4parts.py` = laces, tongue, collar, sole). One idea: a quarter of a
basketball in gold, with its seams, grows out of the heel; the rest is one quiet knitted upper. `E2A` stands on the tongue label and on the heel, and nowhere else.
- **Nothing may repeat along the side.** The first shoe had three parallel lines there; that is the mark of a real sports brand. No stripes, no tick, no letter N,
  no wave, no star, no jumping figure. `tools/tests/test_gev2_athletes.py` (class `Shoes`) fails as soon as the accent colour turns up between the heel and the toe cap.
- Painted in centimetres on the shoe itself (2048 x 1024), so the ball is round when the shoe is seen from the side. Laces, bow, tongue, padded collar and
  pull tab are mesh in LOD0; the laces are also painted for LOD1.
- The gold part is the overlay of the kit: `kit.shoeAccent` colours it (uniform `uAccent`, in the engine only; the Cycles tier shows the painted colour).
- The right shoe is the mirror image of the left one with its own lettering, so `E2A` reads correctly on both.

## Close shots
What was repaired after five players were looked at in full-size close-ups of real plays (`cinematic3d` and `signatureV2`), cheapest first:

| Was | Now | Where |
|---|---|---|
| shaved head with a swim-cap edge, hairline cut with a knife | ragged, softer hairline; `shaved` has no edge at all | `textures.py` |
| dark smudges at the temple and behind the ear (hair of the source skins) | the tone of the skin around it | `textures.py` |
| arms of the glasses went through the temple | every point is laid on the widest temple of all five faces | `a4parts.py` |
| sock = painted tube, stood on the calf | folds above the shoe, cuff line, contact shadow on the calf | `Athlete.tsx`: `fabricMaterial(piece: 'sock')`, `skinMaterial` |
| arm and knee sleeves without an end | stitched hem | `Athlete.tsx`: `fabricMaterial(piece: 'sleeve')` |
| shoulder skin through the strap: a notch in the piping of almost every player | skin up to 4 cm outside the arm hole follows the cloth and gives way 4 mm | `build_a4.py` (`kj`, `t.shrink`) |
| hem of the shorts broken into steps at every fold (the cloth came through its own trim) | trim cut out of the cloth's own triangles and lifted 2 mm: it follows every fold | `a4parts.py: hem_band()` |
| shorts = painted tube, elastic = hose, hem = sausage (portraits at 2 m) | folds, seams, flat bands, a dark inside, shade on the thigh | see Shorts under Pipeline; `fabricMaterial(leg, piece: 'waist')`, `skinMaterial` |
| light edge between light and shadow on skin too red (clay) | less saturated terminator | `Athlete.tsx`: `skinMaterial` |

Cost: skin and jersey shader unchanged within the noise of the measurement (`glsl_cost.py 5c0d912`: skin 72 and 72 ns per pixel, cloth 72 and 72; from close 66 and 66).

## Loading outside the engine
1. `GLTFLoader` reads the files as they are. The look inside the GLB is the character of the profile + white kit + finish `semi`.
2. Scale = `height_m / 2.10` (the rig keeps H = 2.10 m). Hip, knee and ankle heights equal `e2a-off-v32`, so the feet of the existing baked
   `*.anim.json` stay planted. Bone names, order, parents and rest rotations are the same.
3. Correctives `knee.L elbow.L knee.R elbow.R hip.L hip.R trunk shoulder.L shoulder.R` are driven by `rig.correctives`. `face.*`: the default face is
   baked in, so all weights at 0 is correct; a mix must add up to 1 (what is missing is the default face). Set it on body, eyes and hair.
4. Meshes found by name (`Jersey`, `Shorts`, `Trim`); attributes `_e2a_hem` and `_e2a_ease` are on the garments and their trims.
5. Vertex colours carry baked ambient occlusion (white = open). Eyes carry a lid shadow there.
6. The kit pictures `tex/jersey_*.jpg`, `tex/shorts_*.jpg` and the colours inside the GLBs are only for viewers and Blender. The engine paints its own
   kits from `kits.ts`; colours and number sizes differ a little.
7. Hand-made materials: `texture.flipY = false`; without tangents use `normalScale (s, -s)`, as GLTFLoader does.

**Jersey UV.** Front u = 0.25, back u = 0.75, v = 0 at the top (the old GLB has them swapped). On a 2:1 canvas 1 m of cloth is 1768 px across and
1337 px down, and the drape takes up 11.5 % across.

## Pipeline
```
export E2A_MH_ASSETS=/tmp/gev2/mh/pkg/package/assets
B=/opt/venv-bpy/bin/python ; cd tools/gev2/athletes
../lock.sh $B drape.py                    # 25-50 s: cloth simulation of jersey and shorts on the reference body (alero)
$B build_a4.py --profiles base,pivot      # 10-20 s per profile: LOD0, LOD1, extras, rig JSON
python3 textures.py                       # 2 min: skins, cloth normals / AO, kits, shoes, small maps (`guide` = UV guide)
python3 a4look.py                         # materials.json
$B qa_a4.py                               # skin through cloth in 120 animation frames per profile
python3 engine_shots.py hands|cast|finishes|kits|defects out.jpg --serve <bundle>     # proof sheets in the real engine
python3 engine_shots.py numbers           # kits that can face each other, size of the numbers at phone width
python3 glsl_check.py                     # 5 s, no browser: do all shaders of all characters and finishes, of the stands and of the floor compile?
python3 glsl_cost.py <git revision>       # 10 s, no browser: processor time per pixel of skin and cloth, that revision against this state
python3 -m unittest tools.tests.test_gev2_athletes ; (cd template && node --test scripts/test-gev2-athletes.mjs)      # from the root
publish.sh                                # atomic copy to /tmp/gev2/athletes for the other workers
```
Bundles take the athletes from `/tmp/gev2/athletes` when that folder exists; to see local files use `GEV2_ATHLETES=/nonexistent scripts/gev2-bundle.sh`.
- **Body** (`a4lib.py`): MakeHuman young male + muscle / weight macros + local targets per profile (`PROFILES`), faces (`FACES`). One topology
  and one UV layout for all profiles, so every map is shared.
- **Clothes** (`drape.py`): flat pattern pieces (front, back, shorts tubes with gusset) sewn and dropped on the body with Blender cloth, then
  re-meshed in pattern space. The fine simulation is baked to the normal map against the game mesh. UV = the pattern, in metres. The end of the
  jersey lies behind the elastic (5 mm under its cloth, 8 mm above its lower edge) and moves with the hips, so a raised thigh cannot uncover it.
- **Shorts** (`build_a4.py: shorts_folds()`, `a4parts.py: shorts_trims()`, `textures.py: sewing()`): five uneven soft folds round each leg, about 12 mm deep at the hem,
  in the mesh itself (60 columns per leg; weights and correctives are those of every second column, so the skinning is the old one), a hem that hangs with the folds, a flat
  elastic that spans the gathers; gathers, side panel, rise, inner seam and hem stitches in the normal map (`textures.py shorts`, 8 s); dark up the leg, shade on the thigh.
- **Cloth in motion** (`tools/gev2/motion/cloth.py`, `template/src/gev2/cloth.ts`): last stage of a play. Three tubes per player (legs of the shorts, trunk of the jersey), position based dynamics with small steps,
  gravity, air drag, air in the leg opening, no stretch, the thigh inside; stored as a cosine series, evaluated in the vertex shader, which adds the folds of loose cloth. Tests: `tools/tests/test_gev2_cloth.py`.
- **Skinning** (`build_a4.py`): MakeHuman weights on 27 bones, spread round the joints; jersey hangs from chest and clavicles, shorts from
  hips and thighs. Correctives = delta mush in the key pose + push out of the posed body, carried back with a damped inverse. Skin under
  the kit takes the weights and correctives of the cloth above it. Skin that can never be seen is removed; 9.5 cm round neck and arm holes and
  19 cm above the hem stay, because they are seen along the shoulder blade and into the leg opening.
- **Shoes** (`a4shoe.py`, `a4parts.py`): the upper is a distance field sampled on a grid that is also the texture layout; the sole is a separate part.
- **Accessories** (`a4parts.py`): sleeves and pads are the skin surface itself moved out 3 mm (same weights and correctives, clean cut edges);
  headband, wristbands and the strap of the glasses are tubes fitted to the body.

## Body parameters
Macro and local targets with their weights are in `a4lib.py` (`PROFILES`): muscle rises from `base` (0.35 max-muscle) to `pivot`
(0.72 + 0.16 average-muscle / max-weight), torso width from 0.15 to 0.95, forearm length up to +0.28, head size down with height.

## Measured
Skin that lies more than 2 mm outside the cloth (`qa_a4.py`, 120 frames of baked plays per profile, about 635 skin vertices under the kit):

| Profile | median | 95th percentile | typical worst vertex |
|---|---|---|---|
| `base` | 0 % | 1.57 % | 0 mm |
| `escolta` | 0 % | 1.57 % | 0 mm |
| `alero` | 0 % | 1.91 % | 0 mm |
| `ala-pivot` | 0 % | 2.22 % | 0 mm |
| `pivot` | 0 % | 2.23 % | 0 mm |

(With the flat shorts the 95th percentile was 1.10 to 2.07 %. Before the skin at the strap followed the cloth: median 0.16 to 0.31 %, typical worst vertex 3.1 to 4.1 mm. What is left lies on the inside of
crossed thighs in deep crouches; the worst frames were drawn from four sides in an earlier round, none of it could be seen.)

**Shoulder and strap**, all players of three baked plays, 420 player frames (skin within 3 cm of the arm hole that stands more than 3 mm over the jersey): 59 % of the frames
before, 3 % now; more than 6 mm: 38 % before, 0.2 % now. It was one vertex per shoulder that broke the piping in almost every close shot.

Render cost against the first build (limit: +5 %):

| | First build | Now |
|---|---|---|
| Skin, processor time per shaded pixel (`glsl_cost.py e3ebf24~1`) | 90 ns | 71 ns (-22 %, no second glossy coat) |
| Jersey and shorts, per shaded pixel | 71 ns | 71 ns (+1 %; +1.3 and +2.6 % from close in two runs, with the knit) |
| Triangles per player, LOD0 (all bodies) | 22.6 to 25.5 thousand | 29.0 to 31.8 thousand (1,344 of them are the new shoes, 3,600 the folds, hem and elastic of the shorts) |
| Whole frame, ten players, 1080 x 1920, `PRODUCTION`, tactical view, `"profile": true`, best of 3 frames | 3.2 s | 2.0 and 2.1 s |

The last line was taken with both bundles in turn (now, first, now) while seven jobs shared the machine: read it as "not slower", not as a gain.
`engine_shots.py cost --serve NEW --before OLD` repeats it with processor seconds.

## Proof images
All from the real engine (tier `PRODUCTION`, `engine_shots.py`), in `docs/graphics-engine-v2/athletes/`:
(`02` and `04` show the final state, `06` the state before the last repair of strap and hem, which cannot be seen at that size. `03` and `05` are a little older:
new shoe, but before the repair of hairline, socks, strap and hem. `01` is the oldest: its lower row still has the light palms with an edge at the wrist and a
little more gloss, and it is cut above the old shoes. In `../edit/world_type.jpg` the small shoes are softened, because that sheet is older than the E2A
shoe; `edit_sheets.py world` renders it again.)

- `01_hands_before_now.jpg`: relaxed, dribble, hold, follow-through, defence; first build above, now below, same frames and cameras
- `02_characters.jpg`: c1 to c12, whole body and portrait, front three-quarter
- `03_finishes.jpg`: production player, `stylised`, `semi`, `realistic`; tactical distance and close
- `04_kits_grey_deuteranopia.jpg`: white, navy, black, gold, lab from the front and the back; as seen, in greyscale, simulated deuteranopia
- `05_details.jpg`: shoe, sole, headband, thigh high, waist, arm holes, neck
- `06_phone_360px.jpg`: tactical camera at 360 px width, and the same pixels enlarged four times

## Known limits
- Heads are made for a height of 60 to 250 px. Closer than that the hair volumes show facets at their edge and light tones have no real pores.
- Finger nails are painted, not modelled, and one hand has four shapes and their mixes: no separate finger for a pointing play caller.
- `grip` is fitted to a ball in the hand. Where the baked ball is away from the palm the hand closes on air: at the two-hand hold of
  `gev2-spain` (O5, 4.80 s) the ball touches the left palm and is 8 cm from the right one. That is motion data, not the mesh.
- Shorts and the trunk of the jersey are simulated per play when the animation has the key `drape` (`motion/cloth.py`, CONTRACTS.md 1d; 63 bytes per player and frame); without it they follow the body with correctives and a hem spring. The straps, the elastic and the accessories only follow the body.
- Skin in the leg opening ends 19 cm above the hem. No court camera looks that far in; a camera on the floor straight under a raised thigh would.
- The five bodies share one topology and one jersey pattern; all are adult men. A women's team needs its own macro set and pattern.
- `white` against `lab` and `navy` against `black` are not told apart (see Kits); the engine does not stop a spec from doing it.
- White shorts keep a faint grey mottling when they fill the frame, and the side panel of the shorts has a few bright edge pixels. Not visible at 360 px.
- Closest shots: calves and forearms are smooth (form, no veins or fine muscle lines), on light forearms faint facets show when an arm fills the frame, the
  toe box of the shoe is a little flat and its pull tab shows a slit from the side.
- An arm stretched far back (O2 in `gev2-iso`, 2.4 s) still leaves a small dent in the strap.
- LOD1 looks like LOD0 up to about 350 px body height (compared as shaded drawings without textures). Tier `DEVELOPMENT`, so every `--preset draft`, uses it at
  any size: a draft close-up shows a dark notch in the skin beside the collar and nicked
  strap edges. The full body at the same camera and moment (O2 in `gev2-iso`, 1.15 s) has no notch and a whole elastic. Judge close-ups in `PRODUCTION`.
