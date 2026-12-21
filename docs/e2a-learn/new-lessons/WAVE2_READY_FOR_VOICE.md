# E2AL-N03 / N05 / N06 — READY FOR VOICE (V005 wave 2, 21 Dec 2026)

Branch `v005/lessons2` (worktree `/home/user/wt/lessons2`). Everything that does not need an ElevenLabs credit is done.
**Lesson status: BLOCKED (voice credits).** The owner approved credits only for the two pilots (N01, N02). 0 credits were
spent here (one `estimate_only` call for N03; nothing generated).

| Lesson | Final script | Plays | Edit + placeholder timing | Animatic | Lesson |
|---|---|---|---|---|---|
| E2AL-N03 Reading the Game: Space, Time and Advantage | `N03_FINAL.md` READY_FOR_REVIEW (lint PASS, 568 words) | 11 plays VALIDATED_AUTO + PENDING_HUMAN_REVIEW (coach) | `E2AL-N03/_gen.py` → 22 shots, 300 s (placeholder) | EXPERIMENT, 11 stills + contact sheet | BLOCKED (voice credits) |
| E2AL-N05 Triple Threat and the Catch | `N05_FINAL.md` READY_FOR_REVIEW (lint PASS, 554 words) | 9 plays VALIDATED_AUTO + PENDING_HUMAN_REVIEW (coach) | `E2AL-N05/_gen.py` → 23 shots, 294 s (placeholder) | EXPERIMENT, 11 stills + contact sheet | BLOCKED (voice credits) |
| E2AL-N06 Guarding the Ball | `N06_FINAL.md` READY_FOR_REVIEW (lint PASS, 596 words) | 9 plays VALIDATED_AUTO + PENDING_HUMAN_REVIEW (coach) | `E2AL-N06/_gen.py` → 21 shots, 315 s (placeholder) | EXPERIMENT, 11 stills + contact sheet | BLOCKED (voice credits) |

Why these three (N03, N05, N06 as asked): all three could be built from 5 v 5 plays that pass the generic validator. N04
(court language) is a graphics lesson whose rules demos (rules4-*, 1-2 players) fail the 5 v 5 validator and need a
diagram layer, not plays; N07-N09 were not needed.

## Voice cost (no generation made)
| Lesson | Prompt chars (`tools/narrator.py params`) | Credits | Source |
|---|---|---|---|
| N03 | 3,154 | **1,577** | ElevenLabs `estimate_only` (real call, nothing charged, flow `ZGxTB3MiJzSMjSbb4HI1`) |
| N05 | 2,986 | **≈1,493** | same rate (0.5 cr/char with the MCP speech discount; N02 pilot: 3,369 chars → 1,684.5 cr charged 1,685) |
| N06 | 3,214 | **≈1,607** | same rate |
| **Total** | | **≈4,677** | + Scribe from the TTS node in the same flow = 0 cr |

## What changed from the academy specs (narration must never contradict the picture)
- N03: the scan is shown with rings on what he looks at (the rig cannot turn the head reliably); mistake 1 = driving into a
  set defender (`e2al20-m-into`), mistake 2 = planned **shot** (the reused play shows a shot, not a pass); game + check
  question use the new `learn-n03-game` (corner defender drifted into the paint → swing, catch-and-pass to the corner).
- N05: the poor catch is the new `learn-n05-poor` (upright, turned to the passer, the defender steps up and reaches);
  "knees bent / ball high" wording removed (not verifiable on the athlete); answer 3 = "balanced at an arm's length → move
  the ball"; "looking at the floor" mistake dropped (no picture). Travel = `learn-n05-travel` (FIBA Art. 25 footwork in a
  5 v 5 picture).
- N06: problem/mistake 1 = the new `learn-n06-reach`; "crossing your feet" stays an instruction only (the rig cannot show
  crossed feet); mistake 2 = arriving too fast and too close (`e2al16-m-overrun`); game = the new `learn-n06-game`.
- Every dm1-* / onemore / rules4-* drill clip of the specs was replaced (1-on-1 or 2-player drills fail the 5 v 5 validator,
  three dm1 clips also exceed the 22 m/s² jerk limit).

## Plays (all generated from code in this branch)
| Play | Kind | Generic validator | Notes |
|---|---|---|---|
| learn-n03-game | new (helpkit) | 20/20 | claims: corner open ≥ 1.8 m at the shot; X5 ≥ 3.8 m from the corner at the pass |
| learn-n03-predet-v005 | -v005 copy of e2al20-m-predet | 15/15 (was 14/15) | ball 18.4 m/s at the rebound hand-off → rebound flight 1.48 s, chin pose moved |
| learn-n03-force-v005 | -v005 copy of e2al17-drv-force | 10/10 (was 9/10) | taught forced shot marked `contested` + claim "contested" |
| learn-n05-poor | new (helpkit) | 16/16 | upright (`relax`), faces the passer; X2 reaches at 0.9 m |
| learn-n05-travel | 5 v 5 copy of rules4-travel | 12/12 (was 11/12) | footwork keys unchanged; ball-handling audit TRAVEL = the taught violation |
| learn-n05-fake-v005 | -v005 copy of e2al20-fake | 14/14 (was 12/14) | ball 28.3 m/s → shooter faces the rim from 5.40 s; pull-up 1.63 m → open |
| learn-n05-ex3-v005 | -v005 copy of e2al20-ex3 | 14/14 (was 13/14) | nearest defender 0.15 m further at the pull-up |
| learn-n06-reach | new (helpkit) | 17/17 | X1 0.75 m + reach; beaten; X2 helps; kick-out open three |
| learn-n06-game | new (helpkit + closeout.contain) | 14/14 | arm's length, middle closed; slide, drop-step on the crossover, slide; pick-up; pass out |
Originals (`e2al20-m-predet`, `e2al20-fake`, `e2al20-ex3`, `e2al17-drv-force`, `rules4-travel`) are untouched.
Gate per lesson: `python3 learn/episodes/E2AL-N03/validate.py learn/episodes/E2AL-N0x --props <props>` (test-play,
validate_man, ball-handling audit, spacing audit, lesson lint, learn_qa) → `E2AL-N0x/validation.json`. Expected findings
are listed with their reason in `validate.py` (taught errors only).

## READY_FOR_VOICE checklist (per lesson; `K` = n03 / n05 / n06, `EP` = learn/episodes/E2AL-N03 / N05 / N06; from `template/`)
Done now (no credits): final script · plays + validator gate · edit generator · placeholder timing · animatic stills · cost quote.

Remaining after the owner approves the credits for THAT lesson:
1. **Take (paid, ONE call, never retry):** `python3 ../tools/narrator.py params $EP/script.json` → pass exactly that JSON to
   `mcp__ElevenLabs__creative_generate_speech` (voice `9rR45HW0vcBmpCbkc4m9`, `eleven_v4`, `generations_count: 1`, no voice
   settings). `python3 ../tools/narrator.py check --voice-id 9rR45HW0vcBmpCbkc4m9 --model-id eleven_v4`.
2. **Scribe words (0 cr):** `creative_transcribe_audio` connected from the TTS node in the SAME flow, after the TTS finished.
   Save the take to `<public>/v005-lessons/K/take-raw.mp3` and the word JSON to `<public>/v005-lessons/K/scribe-words.json`
   (paths in `$EP/voice-cfg.json`). Run `tools/e2a_script_integrity.py` on the Scribe words (real STT).
3. **Voice fit + mix:** review the draft teaching pauses in `$EP/voice-cfg.json`, then `bash learn/tools/nlesson_audio.sh $EP K`
   (voice fit with the standard E2AL-001 outro `v005-lessons/e2a-learn-outro-ref.wav`, never regenerated; music bed without
   SFX; −14 LUFS, TP ≤ −1 dBTP). `fit.words.json` replaces the placeholder automatically.
4. **Edit on the real words:** `python3 $EP/_gen.py --voice v005-lessons/K/mix.final.wav --out $EP/props.json --meta $EP/meta.json`
   (check `placeholder` = false in the output) and re-run the gate `python3 learn/episodes/E2AL-N03/validate.py $EP --props $EP/props.json`.
5. **Legs flag (own plays only):** `python3 learn/tools/nlesson_v33legs.py $EP/plays-index.json` (only the learn-n0x plays are
   in the index: reused plays of other masters are never modified).
6. **Stills at the key scenes, then render:** `bash learn/tools/nlesson_render.sh $EP K` (chunked, `flock /tmp/e2a_render.lock`).
7. **QC + delivery:** `bash learn/tools/nlesson_finish.sh $EP K <outdir> E2AL-N0x_V1` (loudness, black/freeze/silence, contact
   sheet, flicker, learn_qa, voice-tail identity, SRT, sha256), human listening, coach review → ENTREGA_V1.md.

## Placeholder timing (read before judging the animatic)
`$EP/est.words.json` = 132 wpm estimate (`learn/episodes/E2AL-N03/est_words.py`), every word flagged `placeholder`, plus the
draft pauses of `voice-cfg.json`. The real Nathaniel take is usually faster (N02: 607 words in 279 s including pauses), so
the placeholder durations (294–315 s) overstate the final length; N06 should land under 5:00 with the real take, otherwise
trim pauses first. Props built on placeholder words carry `episode.timingPlaceholder = true` and a silent placeholder voice
(`v005-lessons2/placeholder-silence.wav`, untracked): never a master.

## Animatic (EXPERIMENT, silent, placeholder timing)
11 stills per lesson at the key scenes (`learn/tools/stills_multi.mts`, one bundle, under `flock /tmp/e2a_render.lock`,
scale 0.5) + a contact sheet per lesson: `/mnt/project-files/E2A_LEARN/V005/NEW_LESSONS/N03-N05/N0x/` (with the final spec,
the placeholder props and `validation.json`). Seen on the stills, to fix in the real edit:
- N05 06-crowd (`e2al19-c10-pivot`, full-court backcourt trap): the name card covers part of the far court; the framing of a
  backcourt play from the half-court camera family looks odd → give it its own camera or a shorter card.
- N03 03-scan: the gold "open space" glow is faint at the top-down freeze → larger radius or `openSpace` instead of `glow`.
- learn_qa: only info findings (explanatory freezes: question, summary, top-down line), 0 error/high in all three.
- lane3s audit: `e2al17-game` (reused, E2AL-017 master play, N03 opening) has an attacker 2.8 s in the lane in game time
  (FIBA 3 s not exceeded but at the margin) → coach to confirm, or open N03 with another clip.
