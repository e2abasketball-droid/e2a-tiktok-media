# E2A Motion Design System (MDS v1)

A permanent, tested library for every future E2A video: 119 catalogued components + Python tools + 7 editing profiles.
Status: built 27 Dec 2026 on branch `claude/project-thread-l3zia9`, **not merged** and **not owner-approved** yet.
Coordinator skill: `.claude/skills/e2a-motion-design/SKILL.md` (start there for any edit that needs motion graphics).

## Start here
| Need | Read / run |
|---|---|
| Rules every component follows | `CONVENTIONS.md` |
| All components (id, params, duration, use/avoid, cost, status) | `CATALOG.md` · `catalog/*.json` · `python3 tools/mds/mds_catalog.py --check` |
| Which effects for this script | `tools/mds/mds_select.py` → `tools/mds/mds_density.py` (docs/04) |
| Editing profiles (Tactical, Coaching Lab, Weekly, Stories, Creative Studio, Team Tours, Learn) | `profiles/*.json` · docs/03 |
| Render (one at a time) / QC | `tools/mds/render.sh` · `tools/mds/mds_qc.py` · `tools/mds/mds_art_audit.py` · docs/16 |
| Skills installed and why | `skills-registry.json` |
| Usage history | `USAGE_LOG.md` |

## Modules (code in `template/src/mds/<module>/`, gallery composition in its `register.tsx`)
| Module | Ids | Gallery | Doc |
|---|---|---|---|
| core (tokens, motion, layout, fonts, GSAP bridge, primitives) | — | `MdsSmoke` | 01, 02 |
| transitions (30) | `tr.*` | `MdsTransitionGallery` | 06 |
| kinetic typography (13) | `ty.*` | `MdsTypeGallery`, `MdsTypeHierarchy` | 07 |
| sports graphics, data viz, maps (22) | `sp.*` | `MdsSportsGallery`, `MdsSportsGallery16x9` | 08, 09 |
| photo animation (11) + `tools/mds/photo_layers.py` | `ph.*` | `MdsPhotoGallery` | 10 |
| 3D assets (12, three.js) | `3d.*` | `Mds3DGallery` | 11 |
| subtitles (10 styles + conflict detector) + `tools/mds/mds_subs.py`, `mds_subject_conflicts.py` | `sb.*` | `MdsSubtitleStyles`, `MdsSubtitleConflict` | 12 |
| audio sync + mix (`mds_audio_sync.py`, `mds_mix.py`) | `au.*` | `MdsSyncMapDemo` | 13 |
| art direction audit | — | — | 14 |
| tactical overlays (16) | `tc.*` | `MdsTacticalGallery`, `MdsDemoBTactical` | 15 |
| lab: Remotion vs GSAP vs HyperFrames | `lab.*` | `MdsLabS*` | 17 · `benchmarks/RESULTS.md` |
| demos A–F | — | `MdsDemoAShowreel`, `MdsDemoBTactical`, `MdsDemoCWeekly`, `MdsDemoDOse`, `MdsDemoEClub*`, `MdsDemoFLearn` | `template/src/mds/demos/README.md` |

Rendered galleries and demos (MP4, not in git): `/mnt/project-files/E2A_MOTION_DESIGN_SYSTEM/`.

## Known limitations (27 Dec)
- A 3D scene that exits through a designed transition drops one frame (`transitions/lib.tsx` `present()` re-mounts the
  canvas): leave 3D scenes on a hard cut until fixed.
- 7 transitions and all 13 type components are still `experimental`; nothing is `approved` (owner only).
- swangle shears text inside 3D-tilted planes: draw text flat.
- `@remotion/three` redraws only on frame change: preload textures/fonts before the canvas mounts.
- `render.sh` re-bundles on every call (bundle once and reuse is ~2× faster for many stills).
- Renders before 27 Dec evening came out `yuvj420p`; `render.sh` now outputs yuv420p tv-range bt709.
- No human has listened to the demo mixes yet (measured only).
- `.claude/skills/e2a-motion-design` is picked up by sessions started after it exists (a session started earlier must read the file).
- `mds_art_audit.py` flags '01/02 chapter numbers' as template-looking, while Weekly uses them by design: treat that WARN as advisory for Weekly.
- Fresh-session test (27 Dec): a context-free agent found the system via CLAUDE.md rule 14 → README → skill and rendered a correct Weekly money card (art audit 98/100) in ~90 s.
