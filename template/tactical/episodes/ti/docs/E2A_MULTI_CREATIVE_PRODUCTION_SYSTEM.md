# E2A MULTI-CREATIVE PRODUCTION SYSTEM (as implemented, 2026-12-10)

Only what exists in the repo is listed. Branch `claude/project-thread-hhxwyf` (e2a-tiktok-media).

## 1. One basketball truth, many edits
| Layer | File | What it does |
|---|---|---|
| Shared plays | `template/tactical/specs/_gen-ti.py` | E2A_ZONE_COMPARISON_MASTER: 10 plays on one shared offence (form23, form32, morph, reorg23, m2m, m2m2, drive23, drive32, wing23, wing32) + states file |
| States | `template/tactical/episodes/ti/states/TI_STATES.json` | States A–I + M2M: positions, responsibilities, outcomes |
| Validator | `tools/ti_validate.py` (+ `scripts/test-play.mts`) | 116/116 and 117/117: human speed/accel, spacing, lines 2+3 / 3+2, rim/wing counts, help, closeouts |
| Edit library | `template/tactical/episodes/ti/ti_lib.py` | plays, words, camera fitting, visual grammar, shot builder with human-speed remap checks, episode assembly |
| Versions | `_gen-ti-a.py`, `_gen-ti-b.py`, `_gen-ti-c.py` | three independent edit generators (cameras, shots, overlays, typography, rhythm) |
| Voice fit | `ti/_voice-ti.py` | one take per version, pauses only at sentence ends, room-floor padding, word times in reel time |
| Audio | `ti/_audio-ti.sh a|b|c` | voice polish + one E2A bed per version (same mix rules) + −14 LUFS, true peak ≤ −1 dBTP |
| Render | `ti/_render-ti.sh a|b|c` | 400-frame chunks, one render at a time, concat filter, mux |

## 2. New reusable components (opt-in, other videos unchanged)
- `src/t3d/tripleimpact.tsx` (screen items, wired in `Tactical3D.tsx`):
  - `choice`: E2A Tactical Decision Challenge cards (2-3 / 3-2…), optional pick with gold fill at `pickAt`.
  - `blueprint`: E2A Tactical Blueprint Mode look (navy tint, grid, corner ticks, label). It changes the look only.
  - `labTable`: E2A Comparison Lab table, two columns, rows of values computed by the generator.
- Built from existing engine parts (no new engine code): **E2A Live Zone Morphing** = real morph play + `formation` live
  line bands with 2 / 3 numbers (cross-faded 2-3 → 3-2) + `prevMarks` + ring on the moving defender; **Comparison Lab
  views** = `split` (stacked, brand seam) with the same offence at the same clock.

## 3. Visual grammar (owner brief)
cyan = defensive responsibility · gold = protagonist, numbers, structures · green = offensive opportunity · red = threat
or pressure · dashed white = passes · solid yellow = offensive moves. At most two tactical overlays at a time.

## 4. Rules the system enforces
- Every number on screen comes from the play coordinates (`facts()` in `_gen-ti-c.py` asserts them).
- Playback speed per shot is checked (0.25–1.0 real speed, freezes allowed, rewinds only where marked REWIND).
- One take per version, never regenerated; re-edits reuse the take (0 credits).

## 5. How to make another multi-version concept
1. Write the shared plays + validator first (one offence, the variable is the defence or the read).
2. Copy `ti_lib.py` patterns; write one generator per version with its own camera set and signature effect.
3. One take per version → `_voice-ti.py`-style fit → audio script with a different bed per version.
4. QC (framing check, qc-video, flicker, loudness), render sequentially, then the tracking table.
