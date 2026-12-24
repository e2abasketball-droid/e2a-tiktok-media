# E2A Graphics Engine V2 · render core

Status: experimental, opt-in. Separate Remotion entry (`template/src/gev2/entry.tsx`); nothing is registered in the production
`Root.tsx`, no existing composition, default or published master changes. Input = a baked animation (`e2a.anim/v1`, see
`CONTRACTS.md`), the play JSON and one JSON spec. Output = a pure function of the frame: same picture when played, seeked or
rendered in another tab.

## 1. Files (`template/src/gev2/`)
| File | What it does |
|---|---|
| `World.ts` | One shot: builds scene from the spec, `pose(clip s)` + `render()`. Time map, camera, focus, `projector()` for React overlays |
| `Gev2Scene.tsx`, `entry.tsx` | React wrapper (loads, holds the frame, mounts one canvas) and compositions `Gev2Still` (one spec), `Gev2Clip` (list of shots) |
| `anim.ts` | Loader and sampler of the animation file (slerp between baked frames), forward kinematics |
| `Athlete.tsx` | Skinned GLB, materials (skin, fabric, shoes, hair), cloth motion, morphs, kit; `MODELS` = which mesh for which rig |
| `cast.ts` | Who plays: A4 body profile per position, painted character, face and hair per player; `cast: "v32"` in the spec returns to the V3.x meshes |
| `kits.ts` | Kits as data + painter of jersey (numbers front and back) and shorts |
| `Court.tsx` | Floor shader: FIBA lines as signed distances, wood species, paint, logo, lettering, contact shadows, planar reflection, projection layer |
| `floorLayer.ts` | **Floor projection layer**: painter API and built-in painters |
| `fx.ts` | Light effects inside the scene by name (`ballTrail`, `beacon`): additive, occluded by players, mirrored by the floor |
| `lights.ts` | Light presets as data (softbox environment, keys with contact-hardening shadows, rims, light pool, haze, beams) |
| `Arena.tsx` | Six environments, seated crowd, LED ribbon and boards, trusses, far roof lamps, basket with glass, padding, shot clock; ring and net move with the ball (`ball/net.ts`) |
| `post.ts` | Pipeline, three tiers and seven grades as data |
| `styles.ts` | Style presets = court + arena + light + grade + kits + overlay palette + default lens |
| `shader.ts` | Shared shader plumbing (soft shadows are patched per material: global three.js chunks stay untouched) |

Athletes A4 (GLB, rig, maps) come from `tools/gev2/athletes`; assets of the render core (original, procedural, deterministic): `public/gev2/floor/wood-detail.jpg` (`tools/gev2/make_wood.py`),
`public/gev2/athletes/{jersey,shorts}-relief.jpg` (`tools/gev2/make_fabric.py`).

## 2. Render
```bash
cd template
scripts/gev2-bundle.sh /tmp/gev2/bundle/v2                       # 3-8 s; copies ~10 MB instead of the 720 MB public folder
../tools/gev2/lock.sh node scripts/gev2-stills.mjs jobs.json     # stills (one browser, many jobs)
../tools/gev2/lock.sh node scripts/gev2-clip.mjs spec.json out.mp4 [--range 0-29] [--scale 1] [--crf 16]
../tools/gev2/sheets.py styles --cam tactical,hero               # same frame in all styles (also: lights, floors, arenas, grades)
../tools/gev2/blink.py clip.mp4 --map blink.png                  # flicker test for clips with a STILL camera, PASS / FAIL (exit code)
```
`gev2-bundle.sh` builds beside the target and swaps it, but a render that is still running reads the old folder: bundle to a NEW
folder while a queue is working.
`lock.sh` serialises renders between workers and selects the fast rasteriser (Mesa lavapipe). Baked animations are taken from
`/tmp/gev2/anim` (`$GEV2_ANIM`), extra athlete meshes from `/tmp/gev2/athletes` (`$GEV2_ATHLETES`). `"profile": true` in the spec
plus `GEV2_LOG=info` prints milliseconds per stage.

## 3. Spec
```json
{
  "anim": "gev2/anim/spain-a-roll-ss.v33.anim.json", "play": "{...play JSON or public path...}",
  "style": "signature", "tier": "PRODUCTION", "fps": 30, "duration": 5,
  "time": [[0, 0.3], [1.6, 1.7], [2.6, 2.35], [5, 4.3]],
  "camera": [{"at": 0, "rig": {"type": "orbit", "target": [0, 4.6, 1.0], "dist": 14.5, "pitch": 60, "yaw": 16, "fov": 40}},
             {"at": 4.6, "ease": "inOut", "rig": {"type": "orbit", "target": {"follow": "O5", "z": 1.5}, "dist": 7.2, "pitch": 72, "yaw": -14, "fov": 40}}],
  "focus": [{"at": 0, "on": "O5", "aperture": 0.11, "range": 6}],
  "floor": [{"painter": "ring", "args": {"ids": ["O5"]}, "t0": "roll"},
            {"painter": "route", "args": {"id": "O5", "from": "roll", "to": "catch"}, "t0": "roll", "t1": 3.3}],
  "fx": [{"fx": "ballTrail", "args": {"seconds": 0.4}}, {"fx": "beacon", "args": {"on": "O5"}, "t0": "catch"}],
  "players": {"O5": {"num": "15"}}, "cast": "a4", "shotClock": 14,
  "overrides": {"court": {"wood": "darkWalnut"}, "light": "theatre", "kits": {"X": "ice"}}
}
```
- `time`: clip seconds to play seconds, monotone cubic between keys (speed ramps without a jerk, never backwards).
- `camera`: the same keys as `src/t3d/camera3d.ts` (`at` in clip seconds; pitch from straight down: 9 = overhead, 52 = tactical, 80 = court level; yaw 0 = behind half court).
- `floor[].t0 / t1`: play seconds or the name of a mark of the play; `in` / `out` = fades (0.25 s).
- `focus`: `on` = `target`, `ball`, a player or a point; `aperture` in metres (0 = all sharp); `range` = metres around the focus that stay sharp. Without keys the style's lens is used; `false` switches it off.
- `house`: house lights over the shot, `at` in clip seconds: `[{"at": 0, "key": 0, "rim": 0, "hall": 0.05}, {"at": 0.75, "key": 0, "rim": 1.1, "hall": 0.05}, {"at": 1.6, "key": 0, "rim": 1.1, "hall": 0.08},
  {"at": 1.72, "key": 1, "rim": 1, "hall": 0.3}, {"at": 2.6, "key": 1, "rim": 1, "hall": 1}]`. `key` = lights with shadow, `rim` = edge lights, `hall` = ambient light, stands and roof. The LED boards stay on:
  first the boards in the black floor, then two outlines, then the hall. Strongest in `cinematic3d` with a camera at court level.
  More fields of a key, for shots lit one by one as on a film set: `rim` as a list (one share per rim light: the gold outline first, then the cold one), `body` = ambient light of the players only,
  `ball` = own light of the ball (0.15 keeps it orange on its dark side), `eyes` = a soft point on the cornea and a little light in the iris, as from a small lamp low beside the lens (1 for a face in close-up, default 0), `flag` = a black flag beside the lens: players nearer than this many metres go dark, so the shoulder of an over-the-shoulder shot frames the face (default 0 = off), `ev` = exposure in stops (`ev` 0.9 when the lights go on, 0 two beats later: an iris that was open for the dark),
  `keyFrom` / `rimFrom` = place of the lamps for this shot, in metres from the focus. `film(camera, ...)` in `tools/gev2/pieces/cinematic.py` places them seen from the camera: gold edge behind the attacker, cold edge on the other side.
- `boards`: seconds added to the clock of the LED boards = which words stand behind the players (the text runs 0.022 of its loop per second).
- `overrides` is merged into the style (any depth).
- Several shots with hard cuts: `{"fps": 30, "shots": [spec, spec, ...]}` in the same clip script; every spec has its own `duration`,
  camera, style and play. `--range 120-239` renders a part, so long pieces can be made in segments and joined.
- 2D titles and labels: a React component over `<Gev2Scene spec={spec} />`; `projector(spec, play, clipSeconds, W, H)` returns a function
  from court metres `[x, y, z]` to the pixel of the same camera (`{x, y, visible}`).

## 4. Add things
- **Which look**: the three final directions `signatureV2`, `cinematic3d`, `tacticalPro`, the light matrix and the legibility tests are in `LOOK.md`.
- **Style**: copy an entry in `styles.ts` and change the data. `STYLES`: `signature` (A), `cinematic` (B), `tacticalStudio` (C),
  `darkElite` (D), `whiteLab` (E), `hybridBroadcast` (F), `nightGlass` and `goldenHour` (originals).
- **Floor**: an entry in `WOODS` (`Court.tsx`): light and dark board colour, tone spread, grain, gaps, roughness, reflection.
- **Light**: an entry in `LIGHTS` (`lights.ts`). Positions are metres from the focus (x, y to half court, z up). `shadow` = tangent of the
  half angle of the source (0.045 crisp arena key, 0.1 soft studio). `body` lifts the ambient light of the players only.
- **Soft stands**: `stands` in the style (radius in screen widths, default 0.0045 in arenas with a crowd) blurs what lies outside the court,
  whatever the focus; players, basket and boards stay sharp. 0 switches it off.
- **Lines on a light floor**: a light line colour turns navy by itself where the boards are light (floor `whiteLab`), and stays light on paint.
- **Grade**: an entry in `GRADES` (`post.ts`). **Kit**: an entry in `KITS` (`kits.ts`). **Environment**: `ARENAS` (`Arena.tsx`).
- **Dark stands**: `crowd` is the light on the people, `crowdRim: [colour, k]` the edge light of the LED ribbon on hair and shoulders.
- **Light on bodies**: `body` (ambient) and `bounce` (share of the key light that the floor sends back, coloured by the boards; default 0.5).
- **Graphics on a light floor**: `court.proj.ink` 0..1 turns the projection from light into paint (style `whiteLab` uses 0.92).
- **Scene effect**: `registerFx('name', (args, palette) => ({object, update: (c) => {...}}))` in `fx.ts`; `c.ball(-0.1)`, `c.player('O5')`, `c.k` (fade).
- **Athlete mesh**: put `<name>.glb` + `<name>.rig.json` in `public/gev2/athletes/` and use the rig path in the animation, or
  `"players": {"O5": {"model": {"glb": "gev2/athletes/<name>.glb", "rig": "gev2/athletes/<name>.rig.json"}}}`. Material names are the API.
- **Floor painter**:
```ts
import {path, registerPainter, ring} from './floorLayer';
registerPainter('myCut', (g, c, a) => {            // g: 2D canvas in COURT METRES (y up); c: play time, players, marks, palette
  const [x, y] = c.player(a.id);                    // position of the DRAWN body, c.player(id, 0.2) = 0.2 s later
  ring(g, x, y, 0.5, {color: c.pal.attack, fill: 0.4});
  path(g, [[x, y], a.to], a.progress ?? 1, {color: c.pal.attack, ribbon: true});
});
```
  Helpers: `ring`, `path` (progress, arrow, ribbon, dash), `zone` (fill, hatch), `corridor`, `pulse`, `label` (lies on the floor, turned to
  the camera), `strokeGlow`, `route`, `cutPath`. Built-in painters: `ring`, `pulse`, `route`, `pass`, `corridor`, `zone`, `screen`, `label`.
  The canvas is composited in the floor shader (the wood darkens under it, then its light is added), so it cannot flicker or z-fight, the
  players occlude it, and it needs no depth tricks. Colours: gold attack, ice / white defence and space, red only for a defensive error.

## 5. Tiers
| Tier | For | What it does |
|---|---|---|
| `DEVELOPMENT` | motion, cameras, timing | 0.6 of the size, light athlete meshes (5k triangles), no ambient occlusion, no lens blur |
| `PRODUCTION` | every reel | MSAA 4, 2048 shadow maps with contact hardening, half-size ambient occlusion and mirror, lens blur, bloom |
| `CINEMATIC_GL` | hero shots, covers | 12 sub-frames per frame: true motion blur of the shutter and sub-pixel antialiasing, 3072 shadow maps; same lens blur. Spec field `shutter` = open part of a frame, 0 to 1 (default: that of the tier); `"shutter": 0` = sharp cover, still antialiased |

## 6. Measured times (1080x1920, 23 Dec 2026, 4 CPU cores WITHOUT a GPU, Mesa lavapipe, other workers rendering at the same time)
| What | Time |
|---|---|
| Bundle | 2.5-7 s |
| Building the world of a shot | 0.2-0.45 s; first frame 4.7-9.6 s (shader compilation) |
| `PRODUCTION`, V3.x meshes | 0.77 s/frame without lens blur, 1.1-1.45 with it; 150-frame moving clip: 1.74 s/frame everything included (load 5-7) |
| `PRODUCTION`, A4 athletes | 180-frame moving clip (tactical view to layup), everything included: 1.08 s/frame with the machine almost free (load 3), 2.38 at load 9-12 |
| `DEVELOPMENT`, A4 athletes (light meshes) | 0.37 s/frame, 0.65 with start and first frame (30 frames, load 3) |
| `CINEMATIC_GL` | 7.2-7.8 s/frame (V3.x meshes), 15.1 (A4 athletes, 4 moving frames, load 3); one A4 still 27-77 s including loading and compilation (load 9-12) |

One A4 frame splits roughly into shadows and mirror 350-450 ms, beauty pass 400-500, ambient occlusion 140, lens and finishing 300. The machine was
shared, so read these as upper bounds, not as a benchmark.

Flicker test (still camera, 24 frames, PRODUCTION): `signature` PASS, 0.32 % of pixels blink on average (moving players and their
shadow), 0.0006 % blink all the time; `cinematic` PASS, 0.43 % and 0.0004 %. A clip with synthetic flicker fails, as it should.

## 7. Known weaknesses
- The A4 athletes are looked for in `public/gev2/athletes`; until that branch is merged the bundle script copies them from
  `/tmp/gev2/athletes`. Without them the spec needs `"cast": "v32"`.
- People in the stands are simple bodies: good behind the play, not for a close-up of the crowd.
- Low cameras in `darkArena` look into an almost black roof; use the hero or tactical angles there, or `proArena`.
- `rules: 'nba'` changes the lines only (three-point line, dashed circle); the court stays 28 x 15 m and the key FIBA.
- Lens blur is a screen-space effect: a very large aperture (over 0.2 m) softens the silhouette of the players in focus.
- `"profile": true` prints harmless `readPixels` warnings in the `CINEMATIC_GL` tier.
- Nothing here approves a video: basketball, legibility and final cut need the owner's eye.
