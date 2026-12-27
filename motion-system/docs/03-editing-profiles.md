# 03 — Editing profiles (E2A MDS v1)

A profile is the editorial contract of a content line: rhythm, motion personality, how many things may move, which
transitions are allowed, subtitle style, sound density and the never-do list. Source of truth:
`motion-system/profiles/<id>.json` (schema `mds-profile/1`). Tools read them; nothing hard-codes a rhythm.

```bash
python3 tools/mds/mds_profiles.py            # validate all 7 + one-line summary
python3 tools/mds/mds_profiles.py weekly     # full summary of one
python3 tools/mds/mds_profiles.py --check    # exit 1 on errors (owner limits are enforced: silence <= 2.9 s,
                                             # <= 2 tactical overlays, <= 3 animated elements, SFX <= 10 / 40 s, e2a library)
```

## 1. Summary
| id | aspects | shot length | personality (ease, DUR×) | max anim / tactical / per 10 s | transitions/min | subtitles | type | SFX / 40 s |
|---|---|---|---|---|---|---|---|---|
| `tactical` | 9:16 | 2.2–4.5 s | standard (`enter`, ×1.0) | 3 / 2 / 3 | 4 | sports-minimal | low | 5–10 |
| `coaching-lab` | 9:16, 16:9 | 2.8–5.5 s | calm (`calm`, ×1.15) | 2 / 2 / 2 | 3 | educational | low | 3–7 |
| `weekly` | 9:16 | 1.5–3.0 s | punch (`punch`, ×0.85) | 3 / 1 / 3 | 10 | weekly-report | high | 6–10 |
| `stories` | 9:16, 16:9 | 3.0–6.0 s | calm (`calm`, ×1.3) | 2 / 1 / 1 | 4 | documentary-cinematic | medium | 2–6 |
| `creative-studio` | 9:16, 16:9, 1:1 | 1.8–3.5 s | standard (×1.0) | 3 / 1 / 3 | 8 | commercial-premium | medium | 5–10 |
| `team-tours` | 9:16, 16:9 | 1.8–3.8 s | standard (×1.05) | 3 / 1 / 2 | 7 | emotional-storytelling | medium | 4–8 |
| `learn` | 16:9 | 4.0–9.0 s | calm (×1.2) | 2 / 2 / 2 | 2 | educational | low | 1–4 |
All profiles: max silence 2.9 s · −14 LUFS ±1, TP ≤ −1 · Nathaniel continuous take · SFX only from `template/public/sfx/e2a/`.

## 2. Transitions per profile (the 30 `tr.*` ids)
Each of the 30 transitions is **allowed**, **forbidden**, or **discouraged** (= needs a written reason in the edit plan).
| id | allowed | forbidden |
|---|---|---|
| tactical | court-lines, freeze-frame, camera-3d, perspective-3d, real-to-3d, tactical-to-real, ball-match-cut, speed-ramp, whip-pan, type-match-cut, loop-circle | split-reveal, texture-wipe, light-sweep, scoreboard-flip, silhouette, map-to-place, photo-to-video, logo-reveal, team-color, shape-morph |
| coaching-lab | freeze-frame, camera-3d, real-to-3d, tactical-to-real, speed-ramp, court-lines, type-match-cut, seamless-zoom | whip-pan, texture-wipe, light-sweep, scoreboard-flip, logo-reveal, team-color, split-reveal, shape-morph, ball-wipe, map-to-place |
| weekly | ball-wipe, ball-match-cut, type-wipe, scoreboard-flip, map-to-place, team-color, whip-pan, object-wipe, layer-slide, split-reveal (stat cards only), type-match-cut, light-reveal, court-lines, logo-reveal | texture-wipe, silhouette, loop-circle, perspective-3d, real-to-3d |
| stories | animated-mask, light-reveal, silhouette, photo-to-video, parallax, map-to-place, type-match-cut, seamless-zoom, texture-wipe, light-sweep, freeze-frame, loop-circle | whip-pan, scoreboard-flip, ball-wipe, speed-ramp, team-color, split-reveal, shape-morph, object-wipe |
| creative-studio | shape-morph, animated-mask, type-wipe, logo-reveal, light-sweep, layer-slide, parallax, object-wipe, split-reveal, seamless-zoom, perspective-3d, camera-3d, team-color, light-reveal, type-match-cut, ball-wipe | texture-wipe, whip-pan, scoreboard-flip |
| team-tours | map-to-place, photo-to-video, ball-wipe, ball-match-cut, object-wipe, layer-slide, parallax, light-reveal, animated-mask, through-player, type-match-cut, logo-reveal, team-color, whip-pan | scoreboard-flip, texture-wipe, real-to-3d, perspective-3d, split-reveal |
| learn | court-lines, camera-3d, perspective-3d, real-to-3d, tactical-to-real, freeze-frame, type-match-cut, layer-slide, seamless-zoom | whip-pan, texture-wipe, light-sweep, scoreboard-flip, ball-wipe, silhouette, team-color, shape-morph, split-reveal |

## 3. What each profile is for (and its never-list highlights)
- **tactical** — Chicago format, HORNS V2 look. The 3D play is the hero; graphics explain (defender marked first), max 2
  overlays, transitions only to mark a change of read (A→B, rewind). Never a transition mid-read, never digital zoom on 3D
  plates, never photos.
- **coaching-lab** — technique / mistake-fix / drill. Stillness: freeze + slow motion over transitions; one body cue
  (`legLoad`, `pivotArc`) at a time, derived from pose data.
- **weekly** — news round-up. Energetic but every number carries a source line; photos only from an authorised manifest
  entry, otherwise a typographic card; one transition per story change, one family per episode.
- **stories** — cinematic documentary (Elite Standard). Static photo compositions with masks, depth type, separated-layer
  parallax; max 1–2 pushes with `push.why`; swells only at 2–4 structural moments; no whip pans, no glitch.
- **creative-studio** — B2B concept pieces. Client palette through `palette`; fictional brands carry "concept"; pick one
  transition family per piece.
- **team-tours** — Australia ↔ Spain tours. `map-to-place` on every city change; minors' faces only with recorded consent.
- **learn** — 16:9 masterclass. Chapter cards between sections, camera moves inside a chapter, very low music under explanation.

## 4. Field reference (`mds-profile/1`)
`aspects`, `duration_s`, `framework`, `pacing{avg_shot_s, max_silence_s, hook_s, freeze_s, slowmo_rate}`,
`motion{personality, ease{enter,exit,move,(numbers)}, dur_scale, durations[3], overshoot}` (ease / DUR names = tokens.ts keys),
`density{max_simultaneous_animated, max_tactical_overlays, min_gap_s, max_elements_complex, emotional_gap_scale,
max_titles_on_screen, max_elements_per_10s, repeat_window_s}`, `transitions{allowed, forbidden, discouraged, per_minute_max,
pattern_interrupt_max_per_10s, notes}`, `subtitles{style, position_y, max_lines, fallback}`, `typography{intensity,
title_words, editorial_titles_per_30s, title_zone_y, impact_font}`, `photo{allowed, rules}`, `three_d{usage, rules}`,
`music{policy, ducking_db, voice_margin_db, swells_max, ending}`, `sfx{events_per_40s, strong_impacts_max, risers_max, library}`,
`colour{…}`, `components{tr, ty, sp, ph, 3d, sb, au, tc}` (recommended catalog ids; non-`tr` ids are names to reconcile with
`motion-system/catalog/index.json` — `mds_profiles.py` warns about ids not yet in the catalog), `never[]`, `audio`, `sources[]`.

## 5. Changing a profile
Edit the JSON, run `mds_profiles.py --check` and `python3 -m pytest -q tools/mds/tests/test_profiles.py`. Owner limits
cannot be relaxed by a profile (the validator rejects it). A new owner rule goes into **every** profile's `never` list.
