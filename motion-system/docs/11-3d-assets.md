# 11 · 3D assets (`template/src/mds/three/`)

Stylised, deterministic 3D for explainers, stories and commercial pieces, built on `@remotion/three` (three 0.180,
@react-three/fiber 9.8). **All motion comes from `useCurrentFrame()`** — no `useFrame` clocks drive anything (the only
`useFrame` is the bloom composer, which renders the frame Remotion is already showing).

## 1 · Stage
```tsx
import {Stage3D, Trophy3D, Globe3D} from '../mds/three';
<Sequence durationInFrames={75}>
  <Stage3D camera={{type: 'orbit', fromDeg: -32, toDeg: 22, radius: 4.4, height: 1.55, target: [0, 0.78, 0], dur: 75}}>
    <Trophy3D />
  </Stage3D>
</Sequence>
```
`Stage3D` = navy cyclorama (floor curving into the wall, no horizon), warm-gold key (soft PCF shadows), cool-white rim,
low gold kicker, hemisphere fill, PMREM `RoomEnvironment` reflections, blob `ContactShadow`, optional bloom
(three `UnrealBloomPass` via `EffectComposer`; works with `--gl=swangle`; default 0.15, threshold 0.95; use ≤ 0.08 for
white logos / text). Props: `camera`, `bloom`, `envIntensity`, `contact`, `showCyclorama`, `preload`.

Camera presets (`cameraAt(preset, frame)`, eased with `core/tokens EASE`): `static`, `dolly` (fromDist → toDist along a
direction), `orbit` (azimuth fromDeg → toDeg), `crane` (fromY → toY). 9:16 note: the horizontal FOV is narrow
(≈ 18.5° at fov 32), so an object W units wide needs a distance ≥ W / 0.33.

**Loading rule (important):** @remotion/three redraws the canvas only when the frame changes, so async assets that
arrive via React state *inside* the canvas are never drawn. `Stage3D` preloads canvas fonts, the TTF font and textures
(`LOGO` + `preload` prop) *outside* the canvas with `delayRender`, and mounts the canvas only when ready; inside, hooks
read synchronous caches. A custom `Phone3D screen` image must be listed in `Stage3D preload`.

## 2 · Assets
| Export | Notes | Status |
|---|---|---|
| `Basketball3D` | procedural equirect maps (2048 px): 8-panel seams, pebbled bump, roughness map; spin/tilt from frame; hover (never a bounce) | candidate |
| `Trophy3D` | lathe profile, gold physical material + clearcoat, torus handles, navy plinth with gold plate | candidate |
| `Medal3D` | gold disc, rim torus, extruded star, navy/gold/white ribbon (texture), damped pendulum swing | candidate |
| `Jersey3D` | subdivided plane bent like fabric, alpha cut by the jersey outline, number/name/colours from props, back layer | candidate |
| `MiniCourt3D` | FIBA half court (0.1 u/m), procedural hardwood, painted key, 3-pt arc, hoop 3.05 m, backboard, net | candidate |
| `Scoreboard3D` | rounded body, seven-segment emissive digits (no font), score tick + flash; **`source` prop required** | candidate |
| `Phone3D` | rounded body, screen texture slot (`screen` path) or default minimal E2A card | candidate |
| `Logo3D` | official 2026 PNG from `brand.ts` as 14 stacked alpha planes (thickness) + shader light sweep; aspect = `LOGO_ASPECT`, never redrawn | candidate |
| `ExtrudedText3D` | per-letter TextGeometry rise (stagger ≤ 15 f) from local OFL **Barlow Condensed 800** (TTF converted from the repo woff2 with fonttools → `public/mds/three/fonts/`, parsed by three's `TTFLoader` + its bundled opentype.js; no new dependency) | candidate |
| `Globe3D` / `TravelArc3D` | lat/long dot lattice, great-circle arc with lift, globe turns to follow the head; `SYDNEY`, `BARCELONA` presets | candidate |

## 3 · Decision matrix — which 3D tool for which job
| Job | Use | Why |
|---|---|---|
| **Plays, tactics, player realism** | existing Tactical / gev2 3D engines (`template/src/t3d`, realism V3.3) | validated basketball, athletes, cameras; MDS three never replaces them |
| **Stylised explainers** (a trophy, a scoreboard, a court, a jersey in a reel) | MDS three | fast, deterministic, data-driven via props, renders in the cloud with the reel |
| **Cinematic storytelling** (stories intros, chapter objects, Sydney → Barcelona) | MDS three for objects / maps; Unreal for hero environments | three.js covers objects on a stage; full environments need Unreal |
| **Commercial assets** (Creative Studio, client re-skins) | MDS three with `palette` / colour props | re-skinnable from data, same pipeline as the rest |
| **Hero cinematics, photoreal environments, heavy GI lighting, crowds** | **Unreal (owner's Windows PC, not this container)** | path tracing / Lumen, photoreal materials, scale; not feasible on CPU swangle |

Unreal beats three.js when the shot must look photographic (arena interiors, volumetrics, realistic humans, long hero
camera moves). three.js / Remotion beat Unreal when the asset must be fast to iterate, frame-exact with narration,
driven by data (scores, names, cities), rendered automatically in the cloud, and versioned in git. Nothing has been
migrated from Unreal; MDS three does not import Unreal content.

## 4 · Cost (swangle = CPU rendering in this container)
`Mds3DGallery` (9:16, 845 f = 28 s): preview (scale 0.5, CONC=2) 366 s wall = **433 ms/frame**; final full size (CONC=3) 389 s wall = **461 ms/frame**
(≈ 1.4 s per frame per tab, peak RSS 0.8 GB). Cost scales with pixel count (shadows + bloom + MSAA). Keep 3D shots short (2–3 s),
CONC=1–3, one 3D render at a time; turn bloom off (`bloom={0}`) and `shadows={false}` for drafts.

## 5 · Limitations
- Globe has no country shapes (no map data bundled); dots are a lat/long lattice.
- Basketball seams are a stylised analytic approximation (not a specific manufacturer's panel layout — on purpose).
- Medal ribbon is flat planes (no cloth sim); jersey is a bent surface (no physics).
- Bloom picks up any surface above threshold (white text/logo): lower `bloom` per scene.
- Each scene's PMREM + 2048 ball texture is rebuilt on mount (~0.3 s), fine for short shots.
