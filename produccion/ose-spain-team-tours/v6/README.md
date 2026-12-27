# OSE Spain Team Tours — V006 Signature Campaign (code only)

Delivered 27 Dec 2026, **unpublished**. Master, stems, Marcos comparison, tests, project and report live in the private project folder
(`E2A_X_OSE_SPAIN_TEAM_TOURS/V006/`), never in this public repo (no media, frames, audio or personal data here).

- 35.0 s, 1080×1920, 30 fps; −14.0 LUFS, TP −1.3 dBTP; audio gate PASS (G1–G16).
- Base = V005 + best V004 decisions; same script, real founder voices, owner-supplied music only.
- Marcos breath cut "E2A ‖ Spain": 455 → 125 ms (330 ms of inhale removed, no syllables, no stretch), covered by the overhead shot.
- SPAIN TEAM TOURS: 4 tests (A behind Marcos, B gym wall + floor [chosen], C footage inside letters, D editorial still).

## Pipeline
`v6chain.py` (voice chains) → `voice_edl6.py` (narration EDL) → `tl6.py` (timeline) → `build6.py` (graded shots) →
`fx_board6.py` (whiteboard privacy) → `fx6.py` (effects; library `v6fx.py` = `tools/e2a_premium/e2a_premium_fx.py`) →
`tests6.py` (SPAIN A–D) → `pic6.sh` (base picture) → `cues6.py` (titles/subtitles for Remotion `V6`) → `mix6.py` (mix + stems)
→ `stt_master6.py` (STT QC). `audit_lib.py` = voice audit helpers (Parakeet + Whisper).

`remotion_src/` = composition `V6` (MainV6, Title6, Caption6, End6, theme6 with Barlow) to drop into the OSE Remotion project
(`src/v6/` + Root.tsx registration). `config/` = SFX events, cues, timeline, voice EDL, mix settings, floor quads.

Reusable techniques and rules: `tools/e2a_premium/README.md`.
