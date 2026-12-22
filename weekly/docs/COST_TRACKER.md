# E2A WEEKLY — cost tracker (v1, 22 Dec 2026)

Source of truth for credits: `e2aweekly.costs` (calibrated on EP001) + `cost_record`s written by the orchestrator when an
approved credit step runs. Every number is labelled **measured**, **estimate** or **unknown**. No paid call is ever made by code.

## 1. Measured (EP001, 14–20 Dec 2026)
| Item | Quantity | Basis | Evidence |
|---|---|---|---|
| Voice (Nathaniel, eleven_v4, 1 take) | 606 credits for ~1,211–1,214 chars incl. tag → ≈ 0.50 cr/char | measured | `template/weekly/episodes/ep001/LICENSES.md`, `script.json` |
| Music (eleven_music_v2_5, 77 s bed) | 615 credits → ≈ 8.0 cr/s | measured | LICENSES.md |
| STT (Scribe) | 55 credits for 77.5 s | measured | brief; 0 cr when connected to the TTS node (CLAUDE.md §5.4) |
| Speaking rate | 182 words / 75.68 s = 2.405 words/s | measured | EP001 `words.json` |
Note: `data/pricing.json` lists eleven_v4 at 1 credit/char (public docs). EP001 was billed ≈ 0.5 cr/char; the measured rate
is used for estimates and the public figure is shown next to it. Re-check after the next real take.

## 2. Estimate per episode (STANDARD ~75 s, defaults)
`python3 -m e2aweekly costs --duration 77.5` →
| Item | Value | Basis |
|---|---|---|
| voice | ≈ 607 cr | estimate |
| music (new bed each week) | ≈ 619 cr (0 if the bed is reused) | estimate |
| STT | ≤ 55 cr | estimate (upper bound) |
| trial hook (only if new hook line) | ≈ 0.5 cr/char | estimate |
| total | ≈ 1,281 cr | estimate |
| avatar | not used (series rule: no AI avatar; presenter = owner's own recording) | — |
| images | 0 (free-licence photos) | estimate |
4 episodes/month ≈ 5,124 cr; year ≈ 61,488 cr (estimate).

## 3. Plan capacity
Monthly credit budget is a user input (`--plan-credits N`) or taken from `data/pricing.json` with `--elevenlabs-plan
"Creator monthly"` (121,000 cr/month, $22 — price list checked 2026-12-21 by Team F; owner to confirm the real plan).
Unknown plan → capacity "unknown". Other ElevenLabs usage (tactical reels, references) shares the same budget: subtract it.

## 4. Approval rule (CLAUDE.md rule 8)
Ask before any paid generation unless the owner already approved credits for that video. Quote with `estimate_only` first.
In code: steps `voice`, `music`, `avatar` need an approval record (`VOICE_GENERATION`, `MUSIC_GENERATION`,
`AVATAR_GENERATION`) and are never auto-retried; each success stores a `cost_record` with `approval_ref`.

## 5. Log (append one line per real generation)
| Date | Episode | Item | Credits | Basis | Approval | Generation id |
|---|---|---|---|---|---|---|
| 2026-12-21 | ep001 | voice | 606 | measured | owner (EP001 brief) | LNd4NvxWGTDI2WoDzFXN |
| 2026-12-21 | ep001 | music | 615 | measured | owner (EP001 brief) | INVqBcIHOIuWMBp9gDH5 |
| 2026-12-21 | ep001 | stt | 55 | measured | owner (EP001 brief) | — |
