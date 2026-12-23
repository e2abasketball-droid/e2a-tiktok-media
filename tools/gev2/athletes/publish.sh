#!/bin/bash
# copy the usable set to a folder for the other workers: tools/gev2/athletes/publish.sh [/tmp/gev2/athletes]
# every file is copied beside its place and moved over it (atomic), so a bundle that starts meanwhile never reads half a file
set -e
S=$(cd "$(dirname "$0")/../../../template/public/gev2/athletes" && pwd); D=${1:-/tmp/gev2/athletes}
mkdir -p "$D/tex"
put() { cp "$1" "$2.new-$$" && mv -f "$2.new-$$" "$2"; }
for f in "$S"/tex/*; do put "$f" "$D/tex/$(basename "$f")"; done            # textures first: a mesh never points at one that is not there yet
for f in "$S"/*.json "$S"/*.glb; do put "$f" "$D/$(basename "$f")"; done
cat > "$D/README.txt.new-$$" <<'T'
E2A athletes "A4" (Graphics Engine V2). Usable set, refreshed by tools/gev2/athletes/publish.sh. Details: docs/graphics-engine-v2/ATHLETES_V2.md

FILES (profile = base | escolta | alero | ala-pivot | pivot)
  a4_<profile>.glb        full athlete (about 26k triangles, 1100 per hand), textures by relative path tex/...
  a4_<profile>_lod1.glb   distant player (about 7k triangles, 500 per hand), same materials, bones, UVs, morphs
  a4_<profile>_extras.glb optional meshes on the same skeleton: Headband, Glasses + GlassesLens, Wristband_L/R, ArmSleeve_L/R, KneeSleeve_L/R,
                          KneePad_L/R, HairAlt_twists | curls | afro | crop | hightop | bun
  a4-<profile>.rig.json   ALWAYS use the rig of the same profile (joint positions differ a little). Same structure as e2a-off-v32.rig.json
  materials.json          three.js parameters per material for 3 finishes (semi = recommended), kits, tones, characters, jersey UV recipe
  tex/                    shared textures. Keep the folder next to the GLBs

SKELETON  27 bones, names, order, parents and rest rotations of e2a-off-v32. H stays 2.10 m, so the engine scale is height_m / 2.10
  (base 1.88, escolta 1.96, alero 2.02, ala-pivot 2.07, pivot 2.13 m). Existing baked anim.json files work unchanged.
  The finger bones (fingers1, fingers2, thumb) move no vertex any more: hands are morph targets.
MORPHS    grip.L open.L flick.L fist.L and .R on E2A_Body (0 = relaxed; CONTRACTS.md 1b); knee.L elbow.L knee.R elbow.R hip.L hip.R trunk
  shoulder.L shoulder.R (driven by rig.correctives); face.f1 .. face.f5 (default face of the profile is baked in, mixes allowed, sum = 1);
  band on every hair mesh (1 = pressed flat under the Headband)
MATERIALS E2A_skin E2A_eye E2A_hair E2A_jersey E2A_shorts E2A_trim E2A_trim_waist E2A_sock E2A_shoe E2A_shoe_tongue E2A_shoe_lace E2A_shoe_lining
  E2A_sole_mid E2A_sole E2A_accessory E2A_frame E2A_lens (transparent, no shadow)
JERSEY UV u .25 = FRONT centre, u .75 = BACK centre, v 0 = top. 2:1 canvas: draw text with ctx.scale(1, 0.669). See materials.json > jerseyUV.
SKIN      tex/skin_c1 .. c12.jpg = characters with hairline, brows, beard painted; tex/skin_tone1 .. 6.jpg = clean tones (brows only)
T
mv -f "$D/README.txt.new-$$" "$D/README.txt"
du -sh "$D"
