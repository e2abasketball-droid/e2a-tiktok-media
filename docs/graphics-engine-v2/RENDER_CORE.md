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
```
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
- `overrides` is merged into the style (any depth).

## 4. Add things
- **Style**: copy an entry in `styles.ts` and change the data. `STYLES`: `signature` (A), `cinematic` (B), `tacticalStudio` (C),
  `darkElite` (D), `whiteLab` (E), `hybridBroadcast` (F), `nightGlass` and `goldenHour` (originals).
- **Floor**: an entry in `WOODS` (`Court.tsx`): light and dark board colour, tone spread, grain, gaps, roughness, reflection.
- **Light**: an entry in `LIGHTS` (`lights.ts`). Positions are metres from the focus (x, y to half court, z up). `shadow` = tangent of the
  half angle of the source (0.045 crisp arena key, 0.1 soft studio). `body` lifts the ambient light of the players only.
- **Grade**: an entry in `GRADES` (`post.ts`). **Kit**: an entry in `KITS` (`kits.ts`). **Environment**: `ARENAS` (`Arena.tsx`).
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
