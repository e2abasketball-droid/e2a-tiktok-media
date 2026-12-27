# MDS v1 — conventions for every component

Read this before adding or changing anything in the E2A Motion Design System.

## Where things live
| What | Path |
|---|---|
| Remotion components (TypeScript) | `template/src/mds/<module>/` |
| Tokens, motion helpers, fonts, layout safety, GSAP bridge | `template/src/mds/core/` |
| Compositions of a module (galleries, tests) | `template/src/mds/<module>/register.tsx` (only that module's) |
| Catalog entries (one JSON per module) | `motion-system/catalog/<module>.json` |
| Editing profiles | `motion-system/profiles/*.json` |
| Python tools (selector, audio sync, subtitles, QC, art audit, catalog) | `tools/mds/` |
| Showcase stills / contact sheets | `motion-system/showcase/` (small JPGs only; MP4s go to `/mnt/project-files/E2A_MOTION_DESIGN_SYSTEM/`) |
| Docs per category | `motion-system/docs/` |

Modules: `transitions`, `type` (kinetic typography), `sports` (sports graphics + data viz + maps), `photo` (photo animation),
`three` (3D assets), `subs` (premium subtitles), `tactical` (tactical overlays), `audio` (sync visualisers), `demos`, `lab`.

## Hard rules (owner rules + render determinism)
1. **Deterministic**: everything visible is a pure function of `useCurrentFrame()`. No `Date`, no `Math.random()` (use
   `core/motion.rng(seed)`), no CSS animations/transitions, no `requestAnimationFrame`, no real-time GSAP (use
   `core/gsap.useGsapValues`, which seeks a paused timeline).
2. **Tokens only**: colours, fonts, durations, eases and safe zones from `core/tokens.ts`. Red (`C.error`) only for
   defence errors. Navy `#0B1C3D`, gold `#C9A24D`, deep gold `#A9842F`, white. Fonts: Barlow Condensed (display),
   Barlow Semi Condensed (subtitles/labels), Inter Tight (body), Anton/Archivo Black only for impact words.
3. **Hierarchy**: main info > secondary > subtitles > auxiliary. Max 2 tactical overlays at once; max 3 elements moving
   at once (1/3 rule). One visual idea at a time.
4. **Never cover the basketball**: text and graphics must not cover ball, players, rim, trajectories, faces or the
   advantage. Use `core/layout.placeAvoiding` with subject boxes; shrink, move or drop.
5. **No split-screen during gameplay** (owner 15 Dec). Split layouts only for photos/stat cards, never two gameplay views.
6. **No automatic photo zooms** (owner 14 Dec): max 1–2 motivated pushes per video. Photo motion = parallax of
   separated layers, light, mask reveals, depth typography.
7. **No invented data**: sports graphics take data as props with a `source` field; demos use verified facts only.
8. **No third-party identity**: no copied logos/characters/music. Fictional client brands carry a "concept" disclaimer.
9. **Audio**: never ball-bounce sounds; SFX only from `template/public/sfx/e2a/` (owner library); voice first.
10. Entrances decelerate (`EASE.enter`), exits accelerate (`EASE.exit`), exits ≈ 70 % of entrance duration.
    Never linear for spatial movement. Stagger budget ≤ 15 frames total.

## Component contract
Every exported component:
- takes timing as props in **frames relative to its own Sequence** (`from`, `dur`, `inAt`, `outAt`), never absolute;
- has sensible defaults so `<X />` renders something correct;
- accepts `palette?: Palette` (defaults `E2A_PALETTE`) so client re-skins work (Demo E);
- works at 1080×1920 and, when it makes sense, 1920×1080 (read `useVideoConfig()`).

## Catalog entry (motion-system/catalog/<module>.json → array)
```json
{
  "id": "tr.ball-wipe",
  "module": "transitions",
  "name": "Ball wipe",
  "description": "A basketball crosses the frame; its trail opens the next scene.",
  "purpose": "Connect two moments of the same action (pass -> catch, shot -> result).",
  "file": "template/src/mds/transitions/presentations.tsx",
  "export": "ballWipe",
  "preview": {"composition": "MdsTransitionGallery", "frame": 40, "still": "motion-system/showcase/transitions/tr.ball-wipe.jpg"},
  "params": [{"name": "direction", "type": "'left'|'right'", "default": "right", "desc": "travel direction"}],
  "duration": {"default": 16, "min": 10, "max": 24, "unit": "frames@30"},
  "in_out": "Outgoing scene stays still; incoming revealed inside an expanding trail behind the ball.",
  "use_for": ["weekly story change", "hook -> first explanation"],
  "avoid_for": ["mid-play cuts in tactical explanations", "emotional pauses"],
  "profiles": ["weekly", "creative-studio", "team-tours"],
  "render_cost": {"class": "low", "ms_per_frame": null},
  "compat": ["9:16", "16:9", "remotion 4.0.539"],
  "tests": ["tools/mds/tests/test_catalog.py", "gallery render + QC"],
  "status": "experimental"
}
```
Status vocabulary: `experimental` (renders), `candidate` (rendered, automatic QC PASS, visually reviewed by Claude on
stills), `approved` (**owner only**). Never write `approved` yourself.

`python3 tools/mds/mds_catalog.py --check` validates every entry (required fields, files and exports exist).

## Rendering on this machine
- `tools/mds/render.sh <Comp> out.mp4` (serialised with flock: never run two renders at once; 4 cores, 15 GB).
- `PREVIEW=1` for half-size quick checks; stills with `out.png --frame=N`.
- Look at stills (Read the PNG/JPG) before declaring anything done. Compiling is not quality.
