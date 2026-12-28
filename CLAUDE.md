# CLAUDE.md — E2A video production (e2a-tiktok-media)

Bootstrap context for any Claude session that opens this repository. Keep it short (< 150 lines).
Details live in `docs/e2a-video-memory/` — **read only the file(s) your task needs** (index below).
Last full memory checkpoint: 2026-11-29 (see `docs/e2a-video-memory/AUDIT.md`).

## 1. What this repo is
- The audiovisual engine of **E2A Basketball / E2A Sports** (bridge Australia ↔ European, mainly Spanish, basketball;
  motto MORE THAN A GAME). Output: original English 9:16 Reels / TikToks / Shorts that teach European-style basketball
  (tactics, reads, rules, Basketball IQ), plus side lines (YouTube comedy, real-footage, football set pieces).
- **This repo is PUBLIC.** Never commit secrets, emails, personal data, third-party footage/frames or player footage.
- Stack: Remotion 4 + three.js (`@remotion/three`) + React; Python tools (ffmpeg, numpy, Pillow); ElevenLabs (voice/music,
  via the claude.ai connector, never an API key in the repo); Metricool (publishing, via connector).

## 2. WHERE THE REAL CODE IS (critical)
- `main` is frozen at b3f0321 (13 Nov). **Almost all current work is on unmerged `claude/*` branches.**
- Most complete engine lineage = **`origin/claude/project-thread-qy77tc`** (2626432, Hidden Layup V4). It contains the
  3D engine, Realism V2→V3.3, Motion Engine V4, visual standard, coverage/telestration, narrator standard, validators.
- Not in that lineage: Veer/Twirl (`y9hcu3`), cover tool `tools/make_cover.py` (`9ybhcw`), Zone V6 (`5436df`), comedy
  (`mpg3sk`), real-footage `liveaction/` (`vuu3q0`), YT-library thumbnails (`79kq0g`), football (`football-*`, `rd9po3`).
- Start new work from the newest relevant branch (`git fetch origin <branch>`), on your own branch. Never merge without the owner.
- Map: `docs/e2a-video-memory/03-architecture-3d.md` and `11-video-index.md`.

## 3. Permanent owner rules (do not break; latest version wins)
1. **Narrator = Nathaniel** (ElevenLabs `9rR45HW0vcBmpCbkc4m9`, `eleven_v4`, 1 take, NO voice settings, inline tags per
   phrase). Since 2026-11-27; replaces Deuce (historic). Override only with an explicit owner order recorded in the episode
   config (`narrator_override` + `override_owner_message`). Tool: `tools/narrator.py params|check|process`.
2. **Never any ball-bounce sound** (synthetic, sampled, baked in music/ambience, from references). Voice + music; other SFX
   only with real editorial value. Listen to the master before delivery.
3. **Every IG Reel gets a modified trial version** (≈3 % zoom, light grade/sharpen, voice EQ, re-encode, SSIM < 0.95) that
   **reuses the same voice take** — never regenerate voice for a trial. A different hook line is fine.
4. **Brand**: 2026 "E2A Sports Academy" logo (`template/public/brand/e2a-logo-2026.png` via `template/src/brand.ts`; never the
   old white logo, never redraw). Palette navy `#0B1C3D`, gold `#C9A24D`, deep gold `#A9842F`, white. Red only for defence
   errors. Fonts: Anton (display) + Inter (body).
5. **Tactical format = Chicago format** (`produccion/tactical/FORMATO-CHICAGO.md`) with the **HORNS V2 look = E2A Basketball
   Visual Standard v1** (`template/tactical/presets/e2a-visual-standard-v1.json`: v33 athletes, env cinema, marker+legend,
   max 2 tactical overlays, one visual idea at a time, no silence > ~2.9 s).
6. **Content type → framework; CLARITY > FRAMEWORK.** Dynamic editing must improve tactical understanding, never obscure it.
7. **Validate the basketball first**: canonical play file → generator → validator PASS → preview → edit → render.
8. **AUDIO SYSTEM V2 (2026-12-10): one CONTINUOUS take (one paragraph, short tags), never insert silence to reach a length, validate with
   `tools/e2a_narration_validator.py` (raw / processed / render). **Then `tools/e2a_script_integrity.py` with REAL STT (Scribe on an uploaded
   file): the TTS alignment is NOT proof of what was spoken (B V2 restarted its script unnoticed). Always STT the master's last 10 s.** VISUAL SYSTEM V2: basket-up formations, Mobile-First camera (`v2_lib.mcam`).**
   **One voice take per new video; re-edits reuse it.** Ask before any paid generation unless the owner already approved
   credits for that video. Quote with `estimate_only` first (v3/v4 tags add cost).
9. Videos in **English**; talk to the owner in **Spanish**. No AI labels unless required (owner).
10. **Loudness = −14 LUFS integrated ±1 LU, true peak ≤ −1 dBTP** (owner, 2026-11-29). Keep dynamics: fixed gain + limiter,
    never overcompress; electronic vs slow-motion contrast and narration clarity must survive. Approved −16 videos are NOT
    re-rendered. Branch docs/config still saying −16 are superseded (see `07-music-audio.md` §3).
11. Football and comedy are separate lines: do not touch basketball pipelines from them (and vice versa).
12. **SOUND DESIGN SYSTEM v1 (owner, 2026-12-10)**: SFX only from the E2A Sound Design Library (`template/public/sfx/e2a/`),
    placed with `tools/audio/e2a_sound_events.py` (separate SFX stems; the continuous voice is never cut, padded or moved),
    5–10 purposeful events per ~35–40 s, then `tools/audio/e2a_audio_gate.py` PASS + human listening. Standard:
    `produccion/E2A_SOUND_DESIGN_STANDARD.md`. Legacy `public/sfx/*.mp3` are not for new reels.
13. **E2A MINIMAL WHITE SUBTITLES (owner, 2026-12-11)** = default: white only, no box/plate, no coloured or karaoke words, 1–2 line
    phrase groups synced to the real voice; editorial titles only for key moments (`produccion/E2A_SUBTITLE_STANDARD.md`).
    Legacy look only via `episode.subtitleStyle:'legacy'` for old re-renders.

## 3b. E2A LEARN (16:9 masterclasses): MASTER PROMPT v2 — read before ANY Learn work
- **`template/learn/MASTER_PROMPT.md`** (v2.0, owner 2026-12-28) = the permanent rules of every E2A Learn video: basketball
  intelligence first, all ten players keep re-evaluating (no frozen players), E2A dribbling hand (`tools/hand_rule.py`),
  realism, spacing/corners, passes, defence/low man/X-out, presses, numbers labels, mistakes shown with their solution in
  video, spoken chapter introductions, E2AL-001 outro reference, event-based sync, error classes.
- New video: `python3 tools/learn_rules/new_episode.py <ID> "<title>"` (PLAN.md PHASES 1-7 + rules_context.json).
- PHASE 5 gate (blocking): `python3 tools/learn_rules/gate.py episode template/learn/episodes/<ID> --audio --loudness`
  (all rules + the old `learn_qa.py`; verdict BLOCKED / AUTO-PASS · PENDING HUMAN REVIEW). PHASE 6: `gate.py checklist`.
- Exceptions only per scene, rule, player/window and reason (`rules_context.json`); never lower thresholds or drop tests.
- Never call a master approved (only the owner approves); never overwrite approved masters while changing the system.

## 4. Publishing & safety (hard gates)
- **Never publish, schedule, edit or delete Metricool posts without an explicit owner order in the current thread.**
  A request in an old conversation is not evidence of publication: verify with `getScheduledPosts` (brand `7681319`,
  tz Australia/Sydney; it also returns published posts) before writing "published".
- Media for Metricool: commit the MP4 under `media/manual/` on the video's branch and use the
  `raw.githubusercontent.com/.../<commit>/...` URL (jsDelivr 403s: repo > 50 MB). Verify the stored copy's sha.
- One `createScheduledPost` at a time; check ±12 h for an existing TRIAL_REEL before creating one (no duplicates).
- As of 2026-11-29 **every video scheduled task is DISABLED** (Tactical Studio, Check, Trial Reels +2h, Video References).
  Only "E2A weekly Instagram run" is enabled (Mondays, report/drafts only). The 14–20 Nov delegation has **expired**.
  Never create/enable/edit scheduled tasks without the owner.
- Do not change production code defaults (e.g. `athleteRenderer` default stays `legacy`) without owner approval.

## 5. Standard pipeline (tactical / IQ reel)
1. Check the published PLAYBOOK (YouTube library sheet tab) so the concept is not a repeat.
2. Content type → framework → PCD sheet (`tools/pcd.py`) → script (English, short phrases, tags).
3. Play: `template/tactical/specs/_gen-<id>.py` → `template/tactical/plays/*.json` → validator
   (`tools/*_validate.py` / `tools/iq_play_validate.py`, `node scripts/test-play.mts`, `test-branches.mts`).
4. Voice: `python3 tools/narrator.py params script.json` → one ElevenLabs take → `check` → Scribe words (connect from the
   TTS node in the same flow = 0 cr; wait for TTS to finish) → `voice-dynamics.py --preserve --mix-lufs -14`.
5. Edit generator `template/tactical/episodes/_gen-<id>.py` (shots anchored to unique multi-word phrases) → props.
6. QC before final render: `qc-tactical3d.mts`, `qc-bounds.mts` (0), `frame-fit.mts` (0), `qc-realism-v33.mts` (ball-body 0),
   stills at phone size. Render: `cd template && npx remotion render ... --gl=swangle --browser-executable=<headless shell>
   --concurrency=1..4 --timeout=240000` (one render at a time; full-court/V4 → concurrency 1).
7. Sound design (rule 12): events file → `e2a_sound_events.py render` → add `sfx_sum.wav` to the mix → `e2a_audio_gate.py`.
8. After render: `scripts/qc-video.py`, `scripts/qc-floor-flicker.py` (0 blinks), loudness, contact sheet, trial variant
   (`scripts/trial-variant.sh`), cover, SRT, `ENTREGA.md`. Deliver to `/mnt/project-files/tactical-studio/<slug>/`.
Details: `docs/e2a-video-memory/09-production-automation.md`.

## 6. Environment gotchas (cloud container)
- Remotion: `--gl=swangle` + `/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
  Never parallel renders (OOM → white/tiled frames). Long renders: run in background with a tracked command (> 30 min).
- Drive connector ≈ 3 MB upload / 10 MB download per call. No Blender binary (pip `bpy==5.3.0` in a venv works headless).
- Many coaching/rules sites are DNS-blocked: mark tactics sources "not live-verified" instead of inventing.

## 7. Memory index — open only what you need
| Task | Read |
|---|---|
| Any task, first | `docs/e2a-video-memory/CURRENT_PRODUCTION_STATE.md` |
| Brand / tone / what to claim | `01-creative-identity.md` |
| Script, hook, structure, retention | `02-editing-retention.md` |
| Engine code, commands, branches | `03-architecture-3d.md` |
| Player motion, realism, Blender/mocap | `04-character-animation.md` |
| Overlays, floor graphics, coverage | `05-tactical-graphics.md` |
| Camera choice and QC | `06-cameras.md` |
| Music, mix, SFX | `07-music-audio.md` |
| Narration, ElevenLabs, credits | `08-narration-elevenlabs.md` |
| Pipeline, QC, Metricool, tasks | `09-production-automation.md` |
| Course / learning platform reuse | `10-course-reuse.md` |
| **E2A Learn video (any)** | **`template/learn/MASTER_PROMPT.md`** (v2 rules + gate) |
| Previous videos (paths, versions, status) | `11-video-index.md` |
| What failed and why / proven fixes | `12-lessons-rejected.md` |
| Keeping sessions small | `13-context-optimization.md` |
Also: `template/TACTICAL3D.md` (engine changelog, Spanish), `produccion/E2A_NARRATION_STANDARD.md`, project memory notes
`[[e2a-*]]` (one per video/topic) and the Knowledge Hub repo (`e2a-ai-knowledge-hub`, docs/content-intelligence on branch
`claude/project-thread-5436df`).

## 8. Status vocabulary used in the memory docs
`[CODE]` verified in source/config · `[OUTPUT]` verified in a delivered file or Metricool · `[OWNER]` explicitly approved by
the owner · `[PROPOSAL]` not implemented · `[ASSUME]` needs verification · `[HISTORIC]` superseded / no longer active.
