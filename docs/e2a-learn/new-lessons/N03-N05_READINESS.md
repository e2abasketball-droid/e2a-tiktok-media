# E2AL-N03 / N04 / N05 — production readiness (V005, 21 Dec 2026)

Status: **PENDING_VOICE** (no ElevenLabs credits spent; the owner approved only the 2 pilot lessons N01 + N02).
Specs, scripts and storyboards: academy agent, branch `v005/academy` (commit `6184f14b`),
`docs/e2a-learn/academy/lessons/N03.md`, `N04.md`, `N05.md` — adopted as they are (they already follow the 10-part
standard and reuse existing plays; no new play is required by N03/N05, N04 needs graphics only).
Tactical content: **REVIEW_REQUIRED (coach)**.

## Reused plays — generic validator (`node --experimental-strip-types scripts/test-play.mts <play>`), this branch
| Play | Lesson | Result | Reading |
|---|---|---|---|
| e2al17-game | N03 | 25/25 PASS | ok |
| e2al17-drv-kick | N03 | 16/16 PASS | ok |
| e2al17-m-ignore | N03 | 12/12 PASS | ok |
| e2al17-drv-force | N03 | 9/10 — "O1 open" 1.07 m | expected: it is the taught forced-shot mistake |
| e2al20-base | N03, N05 | 12/12 PASS | ok |
| e2al20-m-predet | N03 | 14/15 — ball speed 18.4 m/s | **fix before use** (pass too fast; slow the flight) |
| dm1-t4-angle | N03 | 7/9 — 1 O / 2 X drill | drill play (not 5v5) — structural, ok for a close-up |
| e2al38-c4-commit | N03 | 14/14 PASS | ok |
| onemore-b-commit | N03 | 18/19 — 2 O / 1 X | drill (2-on-1 / 3-on-2 picture) — structural, ok |
| ti-m2m | N03 | 11/11 PASS | ok |
| e2al15-lane | N04 | 9/9 PASS | ok |
| e2al-c1-shift | N04 | 26/27 — defenders without an assigned attacker | shell/zone-style shift — check the legend says so |
| rules4-three | N04 | 11/12 — 1 O / 0 X | rules demo — structural, ok |
| rules4p2-eight | N04 | 7/9 — 1 O / 1 X, partial tracks | rules demo — **check tracks** before use |
| e2al15-vcut | N04 | 13/13 PASS | ok |
| e2al16-triple | N05 | 15/15 PASS | ok |
| e2al19-m1-pickup | N05 | 15/15 PASS | ok |
| e2al19-c10-pivot | N05 | 18/18 PASS | ok |
| e2al20-ex1 / ex2 / ex4 | N05 | 16/16, 15/15, 19/19 PASS | ok |
| e2al20-ex3 | N05 | 13/14 — "O3 open" 1.74 m (limit 1.8) | marginal; fine for "pass" read, or nudge X3 0.1 m |
| e2al20-fake | N05 | 12/14 — ball 28.3 m/s, O3 open 1.63 m | **fix before use** (the fake reads as a ball jump) |
| e2al16-driver | N05 | 15/15 PASS | ok |
| rules4-travel | N05 | 11/12 — 2 O / 0 X | rules demo — structural, ok |

Raw output: `/tmp/v005les/n03-05_testplay.txt` (session-local).

## What is left per lesson (no credits needed until step 3)
1. Fix `e2al20-m-predet` and `e2al20-fake` ball speed (≤ 15 m/s) in copies named `learn-n03-*` / `learn-n05-*`
   (never edit the originals used by published lessons), check `rules4p2-eight` tracks.
2. Copy the N01/N02 edit generator pattern (`template/learn/episodes/E2AL-N02/_gen.py`): chapters from the spec,
   storyboard rows → `clip()` calls, SYS-7 reading-time check, learn_qa + lane3s.
3. Voice: `estimate_only` first (≈ 2.6–3 cr/char with v4 tags: ~1,500–1,800 cr per lesson), then ONE take per lesson,
   Scribe from the TTS node (0 cr), `learn/tools/nlesson_voice.py` + `nlesson_audio.sh`, render with `nlesson_render.sh`.
   **Requires a new owner credit approval.**
4. Silent animatic stills were not produced in V005: the shared render lock was reserved for the N01/N02 masters.
