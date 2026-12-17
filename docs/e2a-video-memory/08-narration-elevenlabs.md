# 08 — Narration and ElevenLabs

Full standard: `produccion/E2A_NARRATION_STANDARD.md` (+ `config/e2a-narrator-default.json`, `tools/narrator.py`,
`tools/tests/test_narrator.py`, `assets/audio/narrator-reference-v3.mp3`). Branch `7z7nri`/`qy77tc` (not on main).

## 1. Current narrator (permanent since 2026-11-27 21:38 UTC) [OWNER] [CODE]
- **Nathaniel – Live Football Commentator**, voice id `9rR45HW0vcBmpCbkc4m9`, model **`eleven_v4`**,
  `generations_count: 1`, **voice settings NOT set** (connector defaults; stability 0.5 per schema).
- Method: short phrases; an inline tag only when delivery changes. Arc: hook `[urgent]`/`[intriguing, confident]` →
  setup `[fast]` → suspense `[building suspense]` → explanation `[measured, confident]` → pre-reveal
  `[building intensity]` → reveal `[excited]`/`[energetic reveal]` → payoff `[fast]` → lesson `[calm, authoritative]` →
  close `[punchy]`. At most one `[low …]` tag per script (low-heavy takes sit 2–4 semitones lower). Ellipses = suspense;
  CAPS on ≤ 1 word per line. Honest silences are inserted in the edit, not in the take.
- Applies to every E2A Sports video (tactics, IQ, defence, psychology, Film Room, Reels/TikTok/Shorts).
  **Exceptions:** comedy characters use their own voices (AND1 `nNXPmxHfg9PtGzFxr9Zd`, ACE `7Nn6g4wKiuh6PdenI9wx`,
  BUCKETS `95etAma035P6Ys5iv7Oo`; never Deuce/Liam/Nathaniel); football used Deuce for V09 (before the rule — re-check
  with the owner for the next football voice). [ASSUME]
- Override only with `narrator_override: true` + `override_owner_message` in that episode's config; `narrator.py check`
  fails without both.

## 1b. Continuous prompt — AUDIO SYSTEM V2 (2026-12-10) [CODE]
The legacy prompt (one paragraph + one direction tag per sentence) restarts the delivery at every line. `tools/narrator.py` now builds
ONE paragraph with only the first tag (`"flow": "lines"` keeps legacy). Guards: ≤ 2 tags, ≤ 12 words per tag (a 23–30-word tag was
partly READ ALOUD in Triple Impact V2 take B and had to be trimmed), no `[pause]`, no `...`, no line breaks. Never insert pauses
afterwards (see 07 §AUDIO SYSTEM V2). Validator: `tools/e2a_narration_validator.py`.

## 2. History [HISTORIC]
- **Deuce** (`DaueUomjhh8LFuAV8aGj`): narrator from 11 Nov to 26 Nov; eleven_v4 with tone tags, later eleven_v3 tagged
  takes ("much more animated" for Arrow Press V3), one 2-take run for the Chicago pilot. Many delivered reels and their
  raw takes use Deuce — reuse those takes for re-edits of those videos; do not use Deuce for new videos.
- **Liam** (`VCgLBmBjldJmfphyB8sZ`, eleven_v3): one-off "different narrator" for the 4 Rules trial (owner card).
- Runner-up in the 27 Nov casting: Liam; Ra McQueen also tested.

## 3. Workflow (one take, zero waste)
1. Script `{"lines": [[phase, text], ...]}` → `python3 tools/narrator.py params script.json` → exact
   `creative_generate_speech` args. Quote first with `estimate_only` (v3/v4 tags count as characters, ~+38 % cost;
   estimate over-reports ~1.8× for music).
2. Generate ONE take (never call generation again to "retry" — it charges again). Poll the flow status.
3. `python3 tools/narrator.py check --voice-id … --model-id …` → OK.
4. **Scribe** word timings: connect from the TTS node in the same flow → 0 credits, **only after the speech finished**
   (Pistol was charged 165 cr when started early). Filter `[` tag words Scribe may transcribe; Scribe can run
   0.03–0.24 s late → snap splits to silences (Zone V6 voice script).
5. Voice fit: `_voice-<id>.py` inserts silences / reorders whole phrases (`tactical-voice-edit.py`, 0 cr), alt hook can
   be recorded as the last line of the same take.
6. `voice-dynamics.py --preserve --mix-lufs -14` (official −14 LUFS ±1 LU, TP ≤ −1 dBTP, see `07` §3; EQ, 1.6:1 comp, per-line +0…+1 dB curve, never lowers a line;
   `voice-emphasis.py` for word gain). Save the raw take in the episode folder **and** the project folder.
7. Subtitles from Scribe words (`make-srt.py`, `subtitleGroups` by sentence, 2–4 word bursts).

## 4. Credit rules [OWNER]
- No paid generation (voice, music, Scribe beyond free) without the owner's approval for that video (decision card or
  explicit message). Some briefs give a blanket OK for one reel; it does not carry over.
- Re-edits, trial variants, A/B hooks: reuse the take (splice). New take only for a new video or when the owner asks for
  a different performance.
- Typical costs: Nathaniel take 476–731 cr per reel; Scribe 0 (same flow) or 94–187 cr; eleven_v3 tagged Deuce takes
  572–841 cr; comedy episode ~530–1,065 cr; ElevenLabs Music ~450 cr / 30 s.
- Downloads from `elevenlabsusercontent.com` work in the env; `elevenlabs.io` API host is blocked (connector only).
  `account_get_usage` needed re-auth several times: balance is often unverifiable — say so.

## Script Integrity Validator (2026-12-10, Triple Impact B V3) [CODE][OUTPUT]
- The alignment returned with a TTS generation describes the INPUT text spread over the file, not what was spoken. B V2 take
  repeated the hook 3x, dropped words and restarted the script after the last line; nothing caught it until Scribe.
- Required for every new take: upload (commit + raw URL -> `creative_attach_reference_file`) -> `creative_transcribe_audio`
  (audio node only; a video node fails) -> `tools/e2a_script_integrity.py --script --audio --stt [--srt]` (prompt, words,
  repeats, ending, rate 2.2-3.4 w/s, self-similarity < 0.70). Final master: STT of the last 10 s, last phrase must match.
- Scribe real cost is ~10-15x the estimate (237 cr vs 16 for 43 s; 55 cr vs 3.7 for 10 s). Keep direction tags short (<= 12 words).
