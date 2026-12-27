---
name: e2a-motion-design
description: Coordinator of the E2A Motion Design System (MDS v1). Use for ANY E2A video edit that needs motion graphics, transitions, kinetic type, sports data graphics, photo animation, 3D inserts, tactical overlays, premium subtitles or audio-synced effects, and for "use the motion design system", "add graphics/transitions to this video", "which effects fit this script", "re-skin for a club".
---

# E2A Motion Design System — coordinator

The MDS is a tested library of Remotion components + Python tools in this repo (`e2a-tiktok-media`).
Index: `motion-system/README.md`. Catalog of every component (id, params, duration, use/avoid, cost, status):
`motion-system/CATALOG.md` (machine-readable: `motion-system/catalog/*.json`). Rules: `motion-system/CONVENTIONS.md`.
Code: `template/src/mds/<module>/` (transitions, type, sports, photo, three, subs, tactical, audio, demos, lab).
If the folder is missing on your branch, the MDS lives on branch `claude/project-thread-l3zia9` (not merged to main until the owner says so).

## Procedure (follow in order; CLARITY > EFFECTS)
1. **Format** — what is it? tactical reel, Coaching Lab, Weekly, Stories, Creative Studio, Team Tours, Learn (16:9)…
   Read the matching profile `motion-system/profiles/<profile>.json` (`python3 tools/mds/mds_profiles.py <p>`).
   Profiles set pace, density, allowed component families, transitions/min, subtitle style, SFX budget.
2. **Script / words first** — never touch an approved script or voice take. Get word timings (STT of the real take).
3. **Propose effects** — `python3 tools/mds/mds_select.py --stt words.json --profile <p> --manifest assets.json --out sel.json`
   then `python3 tools/mds/mds_density.py sel.json --profile <p> --out plan.json`. Every proposal carries a reason;
   drop anything that doesn't improve understanding. Data cards need a real `source` before render (no invented data).
   A standalone card/still with no voice skips this step: pick from the profile's `components` list directly.
4. **Pick components** from `CATALOG.md` by id (`tr.*` transitions, `ty.*` type, `sp.*` sports/data/maps, `ph.*` photo,
   `3d.*`, `sb.*` subtitles, `tc.*` tactical, `au.*` audio). Prefer status `candidate`; `experimental` only with a test render.
   Look at the gallery stills in `motion-system/showcase/<module>/` to see them.
5. **Load the specialist skill only if needed**: `remotion:*` plugin skills (Remotion API), `.claude/skills/gsap-*`
   (complex choreography → always through `core/gsap.useGsapValues`, never real-time GSAP), `.claude/skills/threejs-*`
   (3D inserts via `template/src/mds/three`), `.claude/skills/motion-design` (LottieFiles motion principles).
   HyperFrames and Impeccable are reference only (`motion-system/vendor-skills/`, see `skills-registry.json`).
6. **Brand** — tokens only (`template/src/mds/core/tokens.ts`): navy/gold/deep gold/white, red only for defence errors,
   Barlow Condensed / Barlow Semi Condensed / Inter Tight, 2026 logo via `core/primitives` `Logo` (never redraw).
   Client re-skins: pass `palette` (every component accepts it) — fictional brands carry a "CONCEPT" disclaimer.
7. **Placement** — text never covers ball, players, rim, trajectories, faces or the advantage: measure subject boxes on
   stills and use `core/layout.placeAvoiding` / `tools/mds/mds_subject_conflicts.py`. Safe zone 9:16 = top 230,
   bottom 470, left 64, right 150 px. Max 2 tactical overlays, max 3 moving elements, one idea at a time.
   No split-screen during gameplay. No automatic photo zooms (max 1–2 motivated pushes).
8. **Audio plan** — voice first; reuse approved takes (never regenerate for a re-edit); music only E2A-owned
   (`music/e2a_music.py`) or owner-supplied; SFX only from `template/public/sfx/e2a/`; never ball-bounce sounds.
   Sync cues: `tools/mds/mds_audio_sync.py`; mix: `tools/mds/mds_mix.py` → −14 LUFS ±1, TP ≤ −1 dBTP.
9. **Test render** — a new composition goes in the video's own folder with its own `register.tsx` mounted from the
   module/demo register (pattern: `template/src/mds/demos/C/`); for a throwaway test, mount it temporarily and revert. Then: `tools/mds/render.sh <Comp> out.png --frame=N` stills, then `PREVIEW=1 tools/mds/render.sh <Comp> out.mp4`,
   LOOK at the stills, fix, then one final render. `render.sh` serialises renders (flock): never run two at once.
   3D scenes must leave on a hard cut (a designed transition re-mounts the canvas and drops a frame — open bug).
10. **QC** — `python3 tools/mds/mds_qc.py out.mp4 --profile <p> --md QC.md` (+ `mds_art_audit.py` for covers/stills),
    contact sheet, look at it, listen-proxy the audio. Fix FAILs; explain WARNs. Never call something done without a render you looked at.
11. **Record** — append one line to `motion-system/USAGE_LOG.md` (date, video, profile, component ids, result).
    Never set catalog `status: approved` yourself (owner only). Never publish, schedule or merge.

## Examples to copy
Demo compositions in `template/src/mds/demos/` (A showreel, C Weekly, D Team Tours documentary, E club re-skin, F Learn)
and `MdsDemoBTactical` in `template/src/mds/tactical/register.tsx`. Each has a README with commands.
