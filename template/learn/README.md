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
| Graphics | `src/learn/E2ALearn.tsx` | Reusable Learn layer: `intro`, `chapter` (n / total), `tag` (chapter tag), `point` (key-point panel), `caption` (lower third), `badge` (MISTAKE / REPLAY / GAME SPEED...), `summary`, `outro`, `legend`, `progress` (chapter bar), `bug` (brand), `verdict` (big MISTAKE #N / THE RIGHT WAY stamp that shrinks to a badge). Brand from `src/brand.ts`; navy, gold, white, red only for defensive errors / mistakes; Anton + Inter. |
| Audio | `learn/episodes/<ID>/_audio.sh` | Original E2A bed (`music/e2a_music.py --no-sfx --no-duck`), `scripts/voice-dynamics.py --preserve`, mix −14 LUFS, TP ≤ −1 dBTP. No ball-bounce or other SFX. |
| Render | `learn/episodes/<ID>/_render.sh` | Resumable muted 1080p chunks (CRF 16), then concat + the final mix. |
| Tools | `learn/tools/stills.mts`, `learn/tools/srt.py` | Review stills / thumbnail frames; SRT captions from the fitted words. |
| Ball QC | `learn/tools/ball_contact_audit.mts`, `learn/tools/ballhandling_audit.py`, `learn/tools/closeup.mts` | Ball vs all 10 players on every pass/shot (CONTACT / INTERCEPT / NEAR); travels, dribble hand, pocket; close-up stills of one player or the ball. Prevention: `play.dribbleGuard`, `auto_hands()`, `dribble(hand=±1)`, overhead outlet passes. Origin: owner review 9 Dec, see `episodes/E2AL-002/V2_REVIEW.md`. |

## New episode checklist (v1, superseded by MASTER_PROMPT.md v2)

v2: `python3 tools/learn_rules/new_episode.py <ID> "<title>"` → fill `PLAN.md` → plays → `python3 tools/learn_rules/gate.py episode learn/episodes/<ID> --audio --loudness` (blocking) → PHASE 6 checklist → render → gate again.

1. Script (`script.json`, tags per line) → owner OK → ONE narrator take (never regenerate) → Scribe alignment from the TTS node.
2. `plays.py` with the kit → `validate.py` + `test-play.mts` all green (zone checks are not man-to-man checks).
3. `_voice.py` (pauses) → `_gen-*.py` → stills of every chapter → ball audits (contact + ball-handling) → close-ups of every pass/dribble the owner flagged → fix.
4. `_audio.sh` → `_render.sh` → concat + mux → QC (loudness, silencedetect, frames, contact sheet) → thumbnail → SRT.
5. Deliver to `/mnt/project-files/E2A_LEARN/<ID>_<SLUG>/`. Never publish without an explicit owner order.

## Calidad (9 dic 2026)
Reglas de balón, táctica y edición con sus auditorías y opciones opt-in: [QUALITY_RULES.md](QUALITY_RULES.md).
## Ball-handling rules (2026-12-09, owner review of E2AL-001)
- **Protecting hand**: `Play.write()` runs `auto_hands()`. Every dribble without an explicit `hand` gets the hand away from the nearest defender (relative to the travel direction, defenders within 4 m). An explicit `hand` is never overridden.
- **Live dribble owns the arms**: `Play.write()` sets `dribbleGuard: true` (opt-in in `src/t3d/realism-v3-3/library33.ts`). Without it, a catch's 'pocket' arm key (+0.42 s) or a pass's 'pocket' key (−0.3 s) that lands inside a dribble keeps the ball in the chest pocket while the handler moves. In the render that reads as travelling without a bounce.
- **QC before render**: `python3 learn/tools/ballhandling_audit.py tactical/plays/<ep>-*.json` must report 0 issues (TRAVEL / HAND / SHORT / LAYUP / POCKET).
- **QC after render**: `npx tsx learn/tools/closeup.mts <props> <out> <shotId> <player> <t0> <t1> 0.0667` renders tracking close-ups of the ball handler, frame by frame. Check every drive.

## Teaching overlay presets (20 Dec 2026, visual lab v1)
`learn/lib/teach_overlays.py`: drop / blitz / help / closeout / transition presets that compute ov3 overlays (defSep,
openSpace, ring, passLane, covLink, closeout, shotWindow, groupBand) from the play's tracks and ball events at the read,
in shot time, plus a validator (unknown players, windows outside the shot or < 0.6 s, anchors off the court). Writes a props
COPY; never edits a master's props. Tests: `python3 learn/tools/tests/test_teach_overlays.py`. Stills from several props
with one bundle: `npx tsx learn/tools/stills_multi.mts jobs.json`. Status: lab, not used in any master.
