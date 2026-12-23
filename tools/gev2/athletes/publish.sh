#!/bin/bash
# copy the usable set to a folder for the other workers: tools/gev2/athletes/publish.sh [/tmp/gev2/athletes]
S=$(cd "$(dirname "$0")/../../../template/public/gev2/athletes" && pwd); D=${1:-/tmp/gev2/athletes}
mkdir -p "$D/tex" && cp "$S"/*.glb "$S"/*.json "$D"/ && cp "$S"/tex/* "$D"/tex/ && cat > "$D/README.txt" <<'T'
E2A athletes "A4" (Graphics Engine V2). Usable set, refreshed by tools/gev2/athletes/publish.sh.

FILES (profile = base | escolta | alero | ala-pivot | pivot)
  a4_<profile>.glb        full athlete (about 25k triangles), textures by relative path tex/...
  a4_<profile>_lod1.glb   distant player (about 5k triangles), same materials, bones, UVs
  a4_<profile>_extras.glb optional meshes on the same skeleton (when present): headband, wristbands, arm sleeve, knee sleeve
  a4-<profile>.rig.json   ALWAYS use the rig of the same profile (joint positions differ a little). Same structure as e2a-off-v32.rig.json
  materials.json          three.js parameters per material for 3 finishes (semi = recommended), kits, tones, characters, jersey UV recipe
  tex/                    shared textures. Keep the folder next to the GLBs

SKELETON  27 bones, names, order, parents and rest rotations of e2a-off-v32. H stays 2.10 m, so the engine scale is height_m / 2.10
  (base 1.88, escolta 1.96, alero 2.02, ala-pivot 2.07, pivot 2.13 m). Existing baked anim.json files work unchanged.
MORPHS    knee.L elbow.L knee.R elbow.R hip.L hip.R trunk shoulder.L shoulder.R (driven by rig.correctives as today), face.f1 .. face.f5 (default face
  of the profile is baked in, leave them at 0 unless you want another head)
MESHES    names contain Jersey / JerseyTrim / Shorts / ShortsTrim, so SkinnedAthlete's look-up finds them. Attributes _e2a_hem and _e2a_ease are there.
MATERIALS E2A_skin E2A_eye E2A_hair E2A_jersey E2A_shorts E2A_trim E2A_trim_waist E2A_sock E2A_shoe E2A_shoe_tongue E2A_shoe_lace E2A_shoe_lining E2A_sole_mid E2A_sole
JERSEY UV u .25 = FRONT centre, u .75 = BACK centre, v 0 = top (as CONTRACTS.md; the old GLB had front and back swapped). 2:1 canvas: draw text with
  ctx.scale(1, 0.669), otherwise numbers get 50 % too tall (jersey_uv_guide.png). See materials.json > jerseyUV for centres and heights.
SKIN      tex/skin_c1 .. c6.jpg = characters with hairline, brows, beard painted; tex/skin_tone1 .. 6.jpg = clean tones (brows only)
T
du -sh "$D"
