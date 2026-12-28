# E2A Learn: premium 16:9 masterclass production structure

> **START HERE: [MASTER_PROMPT.md](MASTER_PROMPT.md) (v2.0, 28 Dec 2026)** — permanent rules, mandatory pipeline
> (PHASES 1-7), the rules gate and the error classes. It replaces the checklist below (kept as v1 history).

Created 2026-12-08 for the pilot **E2AL-001 "How to Attack a 2-3 Zone Defense"**. This structure is separate from the
social pipeline (reels, Metricool, daily tasks) and from the website. It changes no engine default: it reuses the
Tactical3D engine as is and adds one composition (`E2ALearn`, registered additively in `src/Root.tsx`).

## Layers

| Layer | Where | What it does |
|---|---|---|
| Plays (basketball) | `learn/lib/playkit.py` | Coach-frame play builder: court spots, 2-3 zone positions per ball spot (rule-based solver), min-jerk / burst motion, passes with realistic flight, dribbles, shots, moving-catch layups, automatic actions (catch ready, face, closeout, contest). Writes `tactical/plays/<id>.json`. |
| Basketball QC | `learn/lib/validate.py` | Speed, acceleration, spacing/overlap, ball chain, pass speed, zone integrity (X5 stays inside, top line never behind the back line), "open" claims. Run with `scripts/test-play.mts` too. |
| Episode plays | `learn/episodes/<ID>/plays.py` | The episode's plays, all from the kit. |
| Voice | `learn/episodes/<ID>/_voice.py` | ONE narrator take. Only edit: silence inserted at line ends, at the quietest point inside a silence measured by ffmpeg in the take itself (never the TTS alignment). Reports every cut's level. |
| Edit | `learn/episodes/<ID>/_gen-<id>.py` | Shots anchored to the narration words: time remaps (real speed, slow motion, freezes), cameras (`scripts/tactical_framing.py` fit), 3D telestration (markers, zone links, pass dashes, routes, open spaces, floor labels, pins), and the Learn graphic items. |
| Graphics | `src/learn/E2ALearn.tsx` | Reusable Learn layer: `intro`, `chapter` (n / total), `tag` (chapter tag), `point` (key-point panel), `caption` (lower third), `badge` (MISTAKE / REPLAY / GAME SPEED...), `summary`, `outro`, `legend`, `progress` (chapter bar), `bug` (brand). Brand from `src/brand.ts`; navy, gold, white, red only for defensive errors / mistakes; Anton + Inter. |
| Audio | `learn/episodes/<ID>/_audio.sh` | Original E2A bed (`music/e2a_music.py --no-sfx --no-duck`), `scripts/voice-dynamics.py --preserve`, mix −14 LUFS, TP ≤ −1 dBTP. No ball-bounce or other SFX. |
| Render | `learn/episodes/<ID>/_render.sh` | Resumable muted 1080p chunks (CRF 16), then concat + the final mix. |
| Tools | `learn/tools/stills.mts`, `learn/tools/srt.py` | Review stills / thumbnail frames; SRT captions from the fitted words. |

## New episode checklist (v1, superseded by MASTER_PROMPT.md v2)

v2: `python3 tools/learn_rules/new_episode.py <ID> "<title>"` → fill `PLAN.md` → plays → `python3 tools/learn_rules/gate.py episode learn/episodes/<ID> --audio --loudness` (blocking) → PHASE 6 checklist → render → gate again.

1. Script (`script.json`, tags per line) → owner OK → ONE narrator take (never regenerate) → Scribe alignment from the TTS node.
2. `plays.py` with the kit → `validate.py` + `test-play.mts` all green (zone checks are not man-to-man checks).
3. `_voice.py` (pauses) → `_gen-*.py` → stills of every chapter → fix.
4. `_audio.sh` → `_render.sh` → concat + mux → QC (loudness, silencedetect, frames, contact sheet) → thumbnail → SRT.
5. Deliver to `/mnt/project-files/E2A_LEARN/<ID>_<SLUG>/`. Never publish without an explicit owner order.

## Calidad (9 dic 2026)
Reglas de balón, táctica y edición con sus auditorías y opciones opt-in: [QUALITY_RULES.md](QUALITY_RULES.md).
