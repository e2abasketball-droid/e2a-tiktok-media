# E2A Learn V005 — independent QA review (TEAM J)

Date: 2026-12-21 · Reviewer: AI review (Claude, agent `review`) · Branch `v005/review` (from 4576c3e) · 0 credits.
Findings with evidence: `findings.json` (36 entries: id, area, where, severity, quote, why, suggested fix, evidence path).
Evidence images (not in this public repo): `/mnt/project-files/E2A_LEARN/V005/REVIEW/` → `lessons/`, `situations/`, `reels/`.

**Nobody listened to anything in this review.** Audio statements are measurements (ebur128, RMS windows), not listening.

## Three kinds of review — do not mix them

| Kind | What it is | Done here? |
|---|---|---|
| Automatic validation | builders/validators/tests/QC scripts (bank validator, sit_validate, pytest, loudness, md5, cut checks) | yes, re-run (results below) |
| AI review | this report: frame-by-frame reading of stills vs narration, numeric checks on play files, basketball/rules judgement by an AI | yes |
| Human / coach review | listening, phone viewing by a person, coach sign-off of teaching claims and grades | **not done** — still required everywhere |

## Summary

| Area | Items reviewed | P0 | P1 | P2 | P3 | Verdict |
|---|---|---|---|---|---|---|
| Pilot lessons | E2AL-N01 V1, E2AL-N02 V1 (≈240 stills, SRT, loudness) | 0 | 1 | 5 | 10 | N01 **READY_FOR_OWNER_REVIEW** (P2 polish) · N02 **NEEDS_FIX** (1 P1) |
| Question bank | 60/240 stratified (seed 20261221) + all 33 FIBA items + full numeric hotspot scan | 0 | 1 (fixed) | 1 (partly fixed) | 5 | VALIDATED_AUTO + AI-reviewed; PENDING_HUMAN_REVIEW (coach) |
| Interactive situations | 9 situations, 26 outcomes, all screenshotted | 0 | 1 | 0 | 3 | FUNCTIONAL_PROTOTYPE; pnr-blitz NEEDS_FIX |
| Academy | placements + prerequisites of 81 lessons; 5 of 21 new scripts (N05, N11, N15, N19, N21) | 0 | 1 | 0 | 2 | READY_FOR_REVIEW; N21 spec NEEDS_FIX before narration |
| A-DROPOUT audio | 3 of 19 (E2AL-004 V8, 052 V5, 060 V5) | 0 | 0 | 0 | 2 | confirmed (PRODUCTION_CANDIDATE, PENDING_HUMAN_REVIEW) |
| Launch reels | 6 reels: 3 phone-size frames each, cut points, CTA | 0 | 0 | 2 | 2 | PRODUCTION_CANDIDATE, PENDING_HUMAN_REVIEW |

## 1. Pilot lessons (E2AL-N01 Give and Go, E2AL-N02 Drive and Kick)

Method: labelled stills every 8 s plus the middle and end of every action sentence (113 + 131 stills), compared with the narration
words in `template/learn/episodes/E2AL-N0x/props.json`; numeric spacing from the play tracks; SRT metrics; ebur128.

| Check | N01 | N02 |
|---|---|---|
| Loudness (re-measured) | −14.5 LUFS, TP −1.6, LRA 8.2 — PASS | −14.4 LUFS, TP −1.9, LRA 6.5 — PASS |
| 10-part structure + standard outro | yes (logo card "E2A Learn. More than a game." at 224 s) | yes |
| Spacing | min offence–offence 3.3 m; corners filled | min 2.72 m (1.65 m only inside the taught lane-cut mistake) |
| Captions | 52 cues, 1.05–5.23 s, ≤42 chars/line, ≤18.5 cps; white, minimal | 69 cues, one 0.45 s cue, ≤41 chars, ≤19.1 cps |
| Overlays ≤ 2, one focus | yes, except the title/subject overlaps below | yes, except the overlaps below |
| Narration vs picture | matches in most moments (pass, help closes lane, front cut, backdoor, mistakes 1–3, quick-check answer) | rise/baseline vs middle-drive reactions match the owner rules; mistakes 1–3 show the same situation |
| Language level | short sentences, L1 vocabulary | same |

N02 **P1**: quick check 259–266 s, the "BASELINE OR MIDDLE?" title covers the weak-side corner player — the subject of the question
("You are the weak-side corner"). Fix: move the title block to the free top-right or shift the camera, re-render only that span
(master_splice), reuse the voice take, 0 credits. N02 P2: Read 3 (86–92.5 s) almost frozen (~7 % speed, no slow-motion badge) while the
rise is narrated; summary card dims the subtitles; read titles over the left corner (62–80 s). N01 P2: "HE STAYS BETWEEN" title covers
the corner fill (121.5–125 s); summary card dims the subtitles. P3 items (timing, openness of finishers, short cue, 34 px subtitles,
12.7 s music-only replay, Scribe not run on the masters) are in `findings.json`.

## 2. Question bank (240 items)

- Sample: 60 items, 20 per level, every type available per level (L2 has no `animation` items), seed **20261221**
  (`bank_sample.py` → `bank_sample_ids.json`, reproducible). Types: mcq 16, decision 13, hotspot 7, error_spot 6, order 6,
  animation 5, diagram 4, multi 3; 50 AUTO_VALIDATED / 10 COACH_REVIEW.
- Plus: all 33 FIBA rules items (articles 2, 8, 12, 14, 16–18, 24–31, 33, 36, 37, 40, 41, 43): answers and article numbers correct to
  my knowledge; rulebook text **not live-verified**. Plus a numeric scan of every hotspot item (distances in the play files): only W002.
- **1 clear error** (P1, ambiguity): `Q-LAB-LL-W002-ddtr-b-skip` — two defenders were far from their men; a distractor quoted a larger
  distance than the key. **Fixed at source** (`tools/learn_assess/sources.py` LAB_FIXES), rebuilt, validated.
- Error-rate estimate: 1/60 clear errors = **1.7 %** (Wilson 95 % CI ≈ 0.3–8.9 %); small sample, AI judgement — a coach review
  can find more. About 15 further P3 quality items (level fit, non-teaching distractor whys, stems without a question, template wording).
- P2 reproducibility bug found and partly fixed: `lib.ACADEMY` pointed to a deleted worktree; a rebuild silently changed 69 levels.
  Now the repo path is used first; `SITUATIONS_INTERACT` and `PROPS_DIRS` (/tmp/learnreg) are still machine-local.
- `interactive/learn-certify` and `interactive/learn-site` embed the bank: their owners must rebuild them to pick up the W002 fix.

## 3. Interactive situations (9)

Playwright (desktop 1280×900) on `dist/e2a-learn-situations.html`: decision frame + every outcome (26) + compare view per situation,
0 page errors. Numeric check of every outcome play (nearest defender at each catch/shot). Grades are defensible and the outcome
plays show what the explanations say, with one exception:

- **P1 pnr-blitz**: at the decision frame (2.2 s) the cue in the prompt is not on screen — X5 is 1.9 m from the ball (no trap yet),
  X2 is 0.82 m from the popper O2 (who has not popped) and 1.62 m from the roller. The learner cannot see that "the popper is free".
  The picture matches the prompt from ~2.5 s. Fix in `tools/learn_situations/author.py` (T ≈ 2.5, re-author branches b/c, tighter trap);
  not changed by review because it re-authors outcome plays.
- P3: low-man "scores before you arrive" (he arrives, late); pnr-drop pull-up taken with the trailing X1 0.70 m away (text already says
  contested); three-on-two "early pass = poor" is a coaching choice (already REVIEW_REQUIRED).

## 4. Academy

`academy.json`: 81 lessons (60 MASTER, 19 PLANNED, 2 CANDIDATE), 0 missing prerequisites, 0 cycles, no prerequisite above the
lesson's level. P3: E2AL-006 Breaking a Diamond Press (L2) comes a level before E2AL-005 Diamond Press (L3); Horns Offense at L3.
Five new scripts read in full (N05, N11, N15, N19, N21): clear, L-appropriate, 10-part structure, correct basketball.
**P1 in N21 §8**: "takes the throw-in in the frontcourt. The shot clock is off, because the game clock is shorter" — under FIBA
Art. 29.2.2 a frontcourt throw-in after a time-out in the last 2:00 resets the shot clock to 14 s, so with 22 s left the clock is on and
starting the action at 8 s is a violation (rule from memory, not live-verified). Fix the spec before narration.

## 5. A-DROPOUT candidates (3 of 19)

| Video | video-stream md5 before = after | LUFS / TP before → after | dips in narration (my detector, < −55 dBFS ≥ 40 ms, first 20 s) |
|---|---|---|---|
| E2AL-004 V7 → V8 | yes (`24cd1e90…`) | −14.9/−1.7 → −14.9/−1.6 | 3 (8.51, 8.59, 10.05 s) → 0 |
| E2AL-052 V4 → V5 | yes (`ab77ab15…`) | −14.5/−2.3 → −14.5/−2.3 | 6 → 0 |
| E2AL-060 V4 → V5 | yes (`6662f2a6…`) | −14.2/−2.3 → −14.2/−2.3 | 4 (4.92, 12.56, 13.80, 15.10 s) → 0 |

Matches AUDIO_FIXES.md. P3: dips remain before the narration starts (intro, outside the audit span); the stored `.sha256` of all
6 joined/downloaded files differs from the files (C2PA box, as the fixes report warns), so a decoded-stream md5 should be recorded too.

## 6. Launch reels (6)

Phone-size frames (360×640: start, middle, end card) in `REVIEW/reels/*-phone.png`. Independent cut check against the props words:
no cut mid-word, the fade ends before the next word in all 6 (smallest margin 130 ms, F08). Title and white subtitles are legible;
the master panel (whole frame 1080×608 in 5 of 6) is too small on a phone for players and master labels (P2, the kit says so).
CTA ("Develop your basketball IQ. Go deeper with E2A Learn." / "Free sample · full lesson in E2A Learn") is calm and on-brand but
implies the platform exists — owner must confirm before any use (P2). F09 changes panel size and depends on the 052 V5 candidate (P3).

## Commands run (real results)

- `python3 -m tools.learn_assess.build_bank` → 240 questions, 0 errors, 3 warnings; `validate_bank` → PASS; `pytest tools/learn_assess/tests` → 46 passed.
- `python3 tools/learn_situations/sit_validate.py` → 9 situations, 49 quotes checked, 26 plays, 412 play checks passed, 0 failed, PASS; `pytest tools/learn_situations/tests` → 29 passed.
- Playwright screenshot script (26 outcomes, 0 page errors); ffmpeg ebur128 / `-map 0:v -c copy -f md5` on 6 masters.

## Still needed (human)

Owner listening + phone viewing of N01/N02, the 19 audio candidates and the 6 reels; coach review of the bank (COACH_REVIEW items and
level fit), of the 9 situation grades and of N21's rules content against the FIBA 2024 rulebook text.
