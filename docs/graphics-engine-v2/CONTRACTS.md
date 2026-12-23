# E2A Graphics Engine V2 · contracts between modules

Status: experimental, opt-in. Nothing here changes an existing composition, play file, default or published master.
Code: `template/src/gev2/` (render), `tools/gev2/` (offline tools). Docs: `docs/graphics-engine-v2/`.

```
play JSON (tactics: tracks, ball events, screens)          unchanged, validated, the only source of basketball truth
   |  tools/gev2/motion  (body engine V2)  or  scripts/gev2-bake-v33.mts (current engine)
   |  tools/gev2/ball    (ball physics, possession state machine)
   v
baked animation  *.anim.json  (e2a.anim/v1)                deterministic, one file per play
   |-> tools/gev2/qc            measures and validates it (same numbers for old and new engines)
   |-> template/src/gev2        renders it with three.js / Remotion  (tiers DEVELOPMENT and PRODUCTION)
   `-> tools/gev2/cycles        renders it with Blender Cycles        (tier CINEMATIC)
```

## 1. Baked animation `e2a.anim/v1`
JSON; arrays are base64 of little-endian typed arrays, frame-major. Reader, writer and forward kinematics: `tools/gev2/anim.py`
(numpy), `template/src/gev2/anim.ts` (render).

| field | meaning |
|---|---|
| `play`, `engine`, `fps`, `n`, `duration`, `bones[27]` | `n = round(duration*fps)+1` frames; bone order as in the V3.2 rig JSON |
| `players[id].team`, `.rig`, `.sc` | `O`/`X`; rig name (`e2a-off-v32`, `e2a-def-v32`, or a path to a rig JSON); uniform scale (rig height is 2.10 m) |
| `.q` int16 `[n,27,4]`/32767 | WORLD rotation of every bone in play space, xyzw. Rest pose = identity change (`q = R_rest`) |
| `.hips` f32 `[n,3]` | world position of the hips bone head |
| `.feet` f32 `[n,2,4]` | L, R foot: ground anchor x, y, z and support 0..1 (1 = planted) |
| `.morphNames`, `.morph` f32 `[m,n]` | corrective morph weights 0..1: `knee.L elbow.L hip.L shoulder.L trunk` ... |
| `.cloth` f32 `[n,2,6]` | jersey, shorts: sway x y z (m), twist (rad), flutter, phase |
| `.tags` | optional run-length list `[[frame, "run"], ...]` with the locomotion state |
| `ball.pos` f32 `[n,3]`, `.holder`, `.flight`, `.state`, `.spin` | centre; run-length lists; optional state machine labels; optional orientation xyzw |

Play space: metres, x across, y from the baseline to half court, z up, hoop at (0, 1.575, 3.05), backboard plane y = 1.2.
three.js position = (x, z, -y); quaternion = (qx, qz, -qy, qw). A rest pose faces -y, left side at +x.

### 1b. Hands (optional, additive)
`players[id].hands` = `{"grip.L": base64 uint8[n], "open.L": ..., "flick.L": ..., "fist.L": ..., "grip.R": ...}`, value / 255 = weight 0..1,
absent = 0. All weights 0 = the relaxed rest hand of the mesh. The names are also the morph target names of the athlete GLB
(`E2A_skin`), so a renderer copies the weights by name and ignores a name it does not know.
| name | hand |
|---|---|
| `grip` | fingers spread and bent as on a ball of 24.2 cm: holding, dribbling, catching, gathering |
| `open` | flat palm, fingers long and a little spread: defence, contest, asking for the ball, passing follow-through |
| `flick` | fingers together pointing down with the wrist: follow-through of a shot |
| `fist` | closed hand: screener, sprint |

Two weights of one hand may be above 0 at the same time (they add up). The hand that dribbles goes through four of them between two touches:
`flick` 0.62 at the end of the push, a loose hand (`grip` 0.20), then `open` 0.42 with `grip` 0.30 while it waits, `grip` 0.75 on the ball.

Writer: `tools/gev2/motion/handpose.py` (runs inside `bodies.py`, works on any `e2a.anim/v1` file with ball states). Reader in Python:
`Anim.load(f).players[id].hands` -> `{"grip.L": float array[n], ...}`; files without the channel give `None`.

### 1c. One command
`python3 tools/gev2/bodies.py <play ids>`: play -> V3.3 bake -> M2 bodies -> physical ball -> judges. `<id>.anim.json` is the file to render.

### 1d. Cloth (optional, additive)
`players[id].drape` = `{"v": 1, "step": 2, "limit": 0.127, "terms": 14, "tubes": base64 int8[ceil(n / 2)][3][14][3]}`: how far the clothes are from where the
skeleton alone puts them, every second frame (linear in between), value / 127 * limit = metres of the rest body, play axes (x, y, z up). Three tubes: left leg,
right leg, trunk (jersey between arm holes and elastic). 14 vectors per tube: `1, cos a, sin a, cos 2a, sin 2a, cos 3a, sin 3a` (a = 2 pi x, x = place round the
tube: leg 0 = inner seam in front, 0.5 = side seam; trunk = u) times `s * s`, then the same seven times `6.75 s s (1 - s)`; s = (v - 0.36) / 0.64 down the pattern of the
shorts. Trunk: `sin(pi s)^2` and `1.5 sin(pi s)^2 cos(pi s)`, s = (v - 0.47) / 0.45. Then the reader keeps the cloth out of the leg and adds the folds of loose
cloth: `cloth.py: offset(), toffset()` = `template/src/gev2/cloth.ts` (a test compares the numbers).
63 bytes per player and frame (+17 % of the file). Writer: `tools/gev2/motion/cloth.py in out`, the LAST stage, because every stage that saves with
`Anim.save` drops keys it does not know. When a player has `drape`, the hem spring of `cloth` is not used for him; without it everything looks as before.

## 2. Athlete meshes
Skinned GLB with the 27 bones above (same names, hierarchy and rest frames as `e2a-off-v32.rig.json`; a profile with other
proportions ships its own rig JSON next to the GLB). Mesh and material names are API: `E2A_skin E2A_jersey E2A_shorts E2A_trim
E2A_sock E2A_shoe E2A_sole E2A_hair E2A_brow E2A_eye E2A_accessory`. Jersey UV: cylinder, front number centred at u = 0.25,
back number at u = 0.75, v grows downwards. New assets live in `template/public/gev2/`.

## 3. Tactical intelligence
`<play>.intel.json` (`tools/gev2/tactics/intel.py`), types in `template/src/gev2/intel.ts`. Effects, cameras, titles and QC read these
events (play seconds, metres). A graphic never states something that is not in the play or in this file.

## 4. Who owns which code
| part | files |
|---|---|
| world of a shot | `World.ts`, `Gev2Scene.tsx`, `anim.ts` |
| look: floor, light, arena, grade | `Court.tsx` `lights.ts` `Arena.tsx` `post.ts` `styles.ts` `kits.ts` `shader.ts` |
| athletes | `Athlete.tsx` `cast.ts`, `tools/gev2/athletes/`, `public/gev2/athletes/` |
| tactical effects | `floorLayer.ts` `fx.ts` `vfx/` |
| editing: titles, transitions, sports graphics, identity, export | `edit/`, `entry.tsx` |
| cameras | `cam/` |
| bodies and ball | `tools/gev2/motion/` `tools/gev2/ball/` `tools/gev2/bodies.py` `tools/gev2/anim.py` |
| quality control | `tools/gev2/qc/` |
| Cycles | `tools/gev2/cycles/` |

## 5. Rules for everybody
- PUBLIC repository: no secrets, personal data, third-party footage or frames, real player likeness. Third-party data only with a
  licence that allows commercial use, written down in `docs/graphics-engine-v2/LICENSES.md`.
- Opt-in only. Do not edit existing plays, engine defaults, brand assets or anything under `media/`.
- Brand: navy `#0B1C3D`, gold `#C9A24D`, deep gold `#A9842F`, white; red only for defensive errors; Anton + Inter; logo
  `template/public/brand/e2a-logo-2026.png` only. On-screen text in English. No ball-bounce sound, ever.
- Basketball first: attackers and defenders keep the authored tactics; a defender reacts to the ball and the attacker, never drifts
  to a preset spot; screens are legal (set, feet on the floor, no moving, no interpenetration).
- Measure before claiming: numbers come from a script in this repo; anything judged by eye says so.
