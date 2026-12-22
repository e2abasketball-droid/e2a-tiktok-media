# E2A WEEKLY — automation runbook (v1, 22 Dec 2026)

Operational guide for `weekly/e2aweekly` (Teams E/H/I). Everything runs **locally and offline**: no network, no paid API,
no scheduler, no publishing. Paid generation and publishing stay human actions (CLAUDE.md rules 8 and §4).

## 1. Commands (`cd weekly && python3 -m e2aweekly <cmd>`)
| Command | What it does | Writes |
|---|---|---|
| `status [--base]` | episodes, state, approvals, steps, costs; schedule enabled? | — |
| `ingest --file feed.xml [--source-id]` | parse a saved RSS/Atom/JSON feed (Team D `collect`) | `--out` items JSON |
| `dedup --items` / `verify --items --claims` / `rank --items --claims --n 8` | Team D dedup, factcheck gate, editorial plan | JSON |
| `script --plan plan.json [--format STANDARD]` | script engine (exit 1 if traceability fails) | script JSON |
| `assets --plan [--licenses LICENSES.md]` | visual requirements + search queries + rights gate | JSON |
| `build-src --plan --script [--licenses] [--words words.json]` | `episode.src.json` for `tools/weekly/build_episode.py` | src JSON (+ report on stderr) |
| `qa --master mp4 --props props.json [--plan] [--script] [--licenses] [--out-dir]` | QA report (exit 1 on FAIL) | `QA_REPORT.json/.md` |
| `costs [--script s.json] [--duration] [--elevenlabs-plan "Creator monthly"] [--plan-credits N]` | credit/price table | — |
| `advance --episode epNNN [--approve GATE --approver NAME --timestamp ISO] [--to STATE]` | approval + transition | `episodes/epNNN/state.json` |
| `demo-e2e [--out dir]` | full chain on fixtures, labelled DEMO | demo folder (default: temp dir) |

## 2. Weekly flow (prepared in `data/schedule.json`, `enabled: false`)
| When (Sydney / Madrid) | Step | State | Human gate |
|---|---|---|---|
| Mon–Sat 21:00 / 11:00 | collect + dedup + verify | COLLECTING → DEDUPLICATING → VERIFYING → READY_FOR_EDITORIAL | — |
| Sun 18:00 / 08:00 | owner picks/approves stories | → EDITORIAL_APPROVED | **EDITORIAL_APPROVED** |
| Sun | script + hook + promise check | SCRIPTING → SCRIPT_READY | — |
| Sun 20:00 / 10:00 | ONE voice take (credits) | SCRIPT_READY → ASSET_PREPARATION | **VOICE_GENERATION** |
| Mon 07:00 / Sun 21:00 | assets, build-src, render, mix, QA | → READY_FOR_RENDER → RENDERING → QA → AWAITING_APPROVAL | — |
| Mon by 12:00 / 02:00 | owner review (QA human items) | → APPROVED → ARCHIVED | **APPROVED** |
Madrid offsets assume AEDT (UTC+11) vs CET (UTC+1); recompute at DST changes. Publishing is a separate owner order.

## 3. Step by step (one episode)
1. `plan.json` = schema `episode_plan` (stories with CONFIRMED claims, period, format). Claims may carry `spoken` text.
2. `python3 -m e2aweekly script --plan plan.json --out episodes/epNNN/script.json` → check `traceability.ok`, `warnings`,
   `est_duration_sec` within the format range, hook promise (`hooks.check_promise`).
3. Voice (human, credits): approval `advance --approve VOICE_GENERATION ...`, then use `voice.tts_payload(paragraph)`
   with the ElevenLabs connector (`estimate_only: true` first). One take; Scribe connected to the TTS node → `words.json`.
4. `voice.continuity(segments, words)` must be PASS (no gap > 2.9 s, no restart, no missing segment); STT the last 10 s.
5. `build-src --words words.json` → `python3 tools/weekly/build_episode.py episode.src.json --words words.json --out props.json`.
6. Render + `tools/weekly/mix_episode.py` (−14 LUFS ±1, TP ≤ −1) → `qa --master ... --out-dir episodes/epNNN/`.
7. Fix every FAIL; WARNs need a human note. Human items (J7, R5, A6, V6, P1) are always PENDING for the owner.
8. Trial version reuses the same voice take (`scripts/trial-variant.sh`); A/B openings: `hooks.ab_variants` (first 3 s only).

## 4. Idempotency, retries, logs
- Step key = `episode + step + sha256(inputs)`; a re-run with the same inputs returns the cached result (no duplicate
  episode, no re-spent credits). Changed inputs → new key → runs again (review why inputs changed).
- Non-credit steps: max 2 retries, backoff 1 s, 2 s. Credit steps (`voice`, `music`, `avatar`): **never auto-retried**
  (a retry would charge again) and require the matching approval record; each success writes a `cost_record`.
- Job log: `weekly/var/jobs.jsonl` (JSON lines; gitignored). State: `weekly/episodes/epNNN/state.json`.

## 5. Failure handling
| Symptom | Action |
|---|---|
| `GateError … requires an approval record` | ask the owner; record `advance --approve GATE --approver --timestamp` |
| script `traceability` violations | rewrite the claim `spoken` text or drop the line; never edit numbers by hand in the narration |
| `anchor not found` in build_episode | words.json differs from script (pronunciation respelling, restart) → re-run `voice.align_segments`; fix src |
| QA A1/A2 FAIL | re-mix (fixed gain + limiter), never re-generate voice |
| QA R1 FAIL | replace the asset (see ASSET_RIGHTS_POLICY.md) |
| QA V2 WARN (static hold) | add internal animation/cut unless intended (end card) |
| Team D module missing | CLI prints `[skip]`; scripting/QA still work with plain-dict plans |

## 6. What is simulated / not automated
No feed fetching in tests (fixtures), no ElevenLabs/Metricool calls (payload dicts and importers only), no scheduler,
no render orchestration (commands documented above), DEMO data never enters analytics conclusions.
