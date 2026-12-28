# E2A LEARN · MASTER PROMPT v2.0 — permanent production rules & automatic quality control

**Read this before producing or correcting ANY E2A Learn video** (any concept, length, chapter or format).
Version 2.0 · 28 Dec 2026 · owner brief "MASTER PROMPT UPDATE — E2A LEARN" (after reviewing many Learn videos).
Replaces v1 = `README.md` "New episode checklist" + `QUALITY_RULES.md` (8–20 Dec 2026; backup in
`docs/e2a-learn/backups/2026-12-28-master-prompt-v1/`). `QUALITY_RULES.md` stays valid as the engine annex
(detector → prevention per error); where it disagrees with this file, this file wins.

**Final objective:** every E2A Learn video is tactically accurate, physically believable, visually consistent,
pedagogically clear and technically verified before approval. Every correction must prevent the same mistake tomorrow.

## How it is wired (so nobody has to paste these rules again)

| Where | What it does |
|---|---|
| `CLAUDE.md` §3b (repo root) | every Claude session in this repo is sent here before any Learn work |
| project memory `e2a-learn-master-prompt` | every new thread of the E2A project reads it at start (listed in MEMORY.md) |
| `python3 tools/learn_rules/new_episode.py <ID> "<title>"` | starts a new video: `PLAN.md` (PHASES 1–7, §02 questions, spoken chapter intros) + `rules_context.json` |
| `python3 tools/learn_rules/gate.py episode <dir> --audio --loudness` | PHASE 5: runs every automatic rule below **plus the existing scanner `learn_qa.py`**, report with master timestamps, verdict BLOCKED / AUTO-PASS |
| `python3 tools/learn_rules/gate.py checklist` | PHASE 6: the mandatory manual review list |
| `python3 tools/hand_rule.py apply\|audit` | §04 dribbling hand (shared with the 007/015 threads: one rule, one file) |
| `learn/tools/nlesson_render.sh`, `nlesson_finish.sh` (branch line yavgx0; not on main yet) | run the gate before the render and in the delivery QC |
| `tools/learn_rules/tests/` | regression tests (one bad + one good case per rule) |

Status words in this file: **[CODE]** implemented and tested (rule id in brackets) · **[CHECK]** in the mandatory PHASE 6
checklist (not reliably measurable) · **[DOC]** written rule only.

## 01 · System update rules
- Rules live HERE (one file), are enforced by the gate, and every new episode starts from `new_episode.py`. [CODE]
- Never delete earlier tests; never lower a threshold or disable a check to make a video pass (§22). [DOC]
- Back up a rules file before changing it (`docs/e2a-learn/backups/<date>-…`). [DOC]

## 02 · Basketball intelligence first
Before any play, answer in `PLAN.md`: pedagogical goal, offensive system, defensive system, each player's
responsibility, advantage sought, defender who decides, expected defensive reaction, attacker's read, why the
pass/shot/drive exists, how the action ends. Every movement has a tactical reason; never move players to fill the
picture; never create an advantage by making defenders vanish, stop or leave their job. A taught mistake keeps that
ONE mistake and everything else correct. [CODE: PLAN.md template] [CHECK]

## 03 · Continuous player movement (fundamental)
After each pass, drive, cut, reversal or progression, all ten players re-evaluate. Nobody freezes because his path
ended. Attackers: cut, replace, fill/lift from the corner, space, screen, offer a line, balance, run, reorganise.
Defenders: contain, recover, rotate, help, become low man, protect a lane, adjust help, protect the rim, switch,
recover in transition, find the new threat. Holding a spot is allowed with a tactical reason and an active posture
(body orientation, eyes on the ball, small natural moves) — constant movement ≠ useless displacement.
[CODE: FROZEN (corner spot already right exempt), DEF_NO_REACT] [CHECK]

## 04 · Dribbling hand and ball protection
Drive left → left hand, drive right → right hand; with a defender at the side, the hand away from him; body between
defender and ball. Left/right from the PLAYER's real orientation, never the camera. Exceptions with a clear reason and
a real animation: crossover, inside hand, in-and-out, hesitation, change of direction, protection, technical finish
(`"handRule": false` on that hold + the move named). The ball never goes through the body, never changes hands
instantly (visible crossover path), stays in sync with its hand, bounce height fits speed/pressure, the gather fits
the next pass/shot/finish. Also in mistakes, solutions, full possessions and replays.
[CODE: DRIBBLE_HAND via `tools/hand_rule.py`, HAND_SNAP, BALL_ORPHAN; QUALITY_RULES 1–4, 11 (ball_rules)] [CHECK: render close-ups]

## 05 · Footwork and physical realism
Forbidden: foot sliding, feet walking while still, instant direction changes, impossible accelerations, artificial
circles, teleports, players through players, ball through players, stops without deceleration, runs without a start,
artificial pause before the rim, illegal steps after the dribble. Stopping with the ball: balanced, legal pivot foot,
ball protected (torso may turn). Layup = one continuous chain: drive, last bounce, gather, legal steps, take-off,
finish, landing, balance — no stop in between unless the lesson teaches a stop / change of pace.
[CODE: TELEPORT, SPEED, ACCEL, COLLISION, CIRCLE, PAUSE_BEFORE_FINISH, DEAD_BALL_TRAVEL, PASS_THROUGH] [CHECK: feet on the rendered bodies — gev2 `bench_v3.py` drift/slides]

## 06 · Offensive spacing and relocation
Spacing updates all play long; every player creates space, a threat or a passing line. Corner cut → the 45 fills the
corner; 45 drops → coordinate the corner player; never two players into the same space; short corner taken → no second
cut there; open lanes; no crowd in the paint; width; active weak side. Corners matter in drives, drive-and-kick, zone
attack: never empty by accident; empty-corner actions keep it empty on purpose (`"corners": "empty"` in the scene).
Owner 20 Dec details (baseline vs middle drive) stay in force: project memory `e2a-offball-spacing-rules`.
[CODE: PAINT_CROWD, SAME_SPOT, CORNER_EMPTY; spacing_audit.py] [CHECK]

## 07 · Passing logic and ball movement
Check passer, receiver, orientation, distance, defenders in between, lane, speed, receiver's future spot, release.
Nobody catches before the ball arrives; no pass through a defender; receivers can control and continue; leads for
runners; no floating ball; long passes with believable flight. Reversals: ready catches, crisp passes, quick decisions,
simultaneous off-ball movement, no artificial waits. Show the extra pass: "Turn a good shot into a great shot."
[CODE: CATCH_EARLY, PASS_FROM_NONHOLDER, PASS_THROUGH, PASS_SPEED; ball_contact_audit.mts] [CHECK: reversal speed, extra pass]

## 08 · Defensive intelligence
Defenders react to real threats (ball, rim, attackers, teammates, responsibility, lanes, help, recovery distance,
drive and shot threat) and never guard an empty coordinate while a threat sits in their area. Man: own man, distance by
ball and threat, help, recover, switch, rim. Zone: shape to the offence, real lanes, overloads, high post, low post,
corners, re-organise after each reversal — never an automatic return to the starting shape. Owner rule 21 Dec: the help
steps FORWARD at the ball between ball and basket, decelerates, contains at ~1 m (memory `e2a-offball-spacing-rules`).
[CODE: DEF_NO_REACT, DEF_EMPTY_SPACE] [CHECK]

## 09 · Help defence, low man and X-out
Help updates after every drive and pass. Low man computed dynamically (ball to the left corner → the right-corner
defender is the new low man, and symmetric). X-out: the beaten defender recognises his new job at once, recovers to the
open shooter, no two defenders to one attacker, corner and 45 catches both considered; direction from the pass path,
angles and system. Recoveries start when the threat appears (faster reaction, not faster legs); closeouts end
controlled; a too-deep help cannot recover an impossible distance — the defence pays for its decisions.
[CODE: NO_LOW_MAN, SPEED/ACCEL on recoveries] [CHECK: X-out direction, double recovery]

## 10 · Press defence and press break
Define for THIS press: ball containment, trap, middle, weak diagonal, back pass, rim, first recovery — never copy
D1–D5 roles between presses. On a reversal: no accidental free middle, responsibilities transfer, second line on real
threats, safety coherent with the deepest attackers, depth adjusts. Traps only where the system makes them mandatory
or as a named option; otherwise contain and protect space. Press break: active inbounder with a safety line, the
middle catch triggers a read, quick reversals, outside players keep progressing, recognise advantage vs organise.
[CHECK] [DOC: per-press kits in `learn/lib/` (1-2-1-1, 2-2-1, 1-2-2, 1-3-1, run and jump)]

## 11 · Transition and numbers
A numbers label (2v1, 3v2, 4v3…) must match the players who can really intervene; never turn a 5v5 into a 2v1.
Offence: ball pushed with intent, separate lanes, runners keep running, trailers join, catches on the move, force
decisions. 2v1: attack the defender, commit him, pass or finish. 3v2: width, three threats, attack the first, commit
the second, find the free man, solve before the recovery. Defence: deepest protects the rim, nearest stops the ball,
others recover on efficient paths, then back to the system. No advantage → slow down and organise; a possession need
not end in a basket once the teaching goal is met. [CODE: NUMBERS_LABEL] [CHECK]

## 12 · Screens and pick and roll
Legal, set before contact, used at the right angle, the defender reacts, the screen changes the defender's path,
continuation on time, spacing kept; no defender through the screener, no user too far to use it. Decide before
animating: coverage, screener's defender, ball defender, low man, weak-side help, roller and popper options, outside
threats. Triangulation (direct entry closed → third player → new angle → post keeps working → entry) shown complete.
[CODE: SCREEN_NO_EFFECT, COLLISION excused only inside screen/contact actions] [CHECK]

## 13 · Attacking zones
Design for THIS zone: gaps, defenders guarding two threats, overloads, high/low post, corners, short corner, cuts,
skips, screens on zone defenders. Two bigs: high-low coordination, when one catches the other cuts/relocates, never the
same space, outside threats kept, reverse when the zone closes. 3-2: corners and the low defenders' jobs, strong-side
overload, screens on the low man, high-low, corner occupation, high post entry, skip to the opposite 45, re-build the
overload after the reversal. [CODE: SAME_SPOT, CORNER_EMPTY] [CHECK]

## 14 · Mistakes and solutions
ERROR: present it, show the whole action, identify the wrong behaviour, show its real consequence. SOLUTION: reset
clearly, show the correction executed in video (never text/arrow/still only), complete movement, the other players'
reaction, the gained advantage, the resolution. Lengthen the scene / allow silence if needed. A taught error excuses
only that error (scene exception, §22); no absurd moves to exaggerate it (a player with no lane protects the ball,
stops legally or pays a realistic price — no circles). [CODE: MISTAKE_NO_SOLUTION, CIRCLE, context.py] [CHECK]

## 15 · Complete possessions
Coherent start, development, defensive reaction, offensive read, advantage or resolution, understandable end; time
continuity; never cut before the viewer understands; no advantage that earlier moves did not create; a good decision
can be keep, reset, reverse, organise, exploit, extra pass. [CHECK]

## 16 · Visual indicators and player identity
Numbers, O/X identities, D1–D5, ball handler, free man, helper, low man, screener, receiver, narrated player: always on
the right player, following him (ov3 `player` anchors, never fixed coordinates for a moving player). Labels never on
the wrong player; arrows = real paths; pass lines = the next action. Avoid overlapping texts, labels over the ball,
arrows over key info, clutter, premature highlights, highlights left on after their explanation. Keep the E2A Learn
look (navy/gold/white, red for mistakes, Anton + Inter; titles never cover players/ball/rim). Engine lint: max 2
graphics at once. [CODE: OV_UNKNOWN_PLAYER, OV_OUTSIDE_SHOT, OV_PREMATURE, TEXT_OVERLOAD] [CHECK]

## 17 · Voiceover ↔ tactics
Narration and picture show the same action: ball, receiver, free man, helper, side, drive direction, numbers, movement,
indicator. If a tactical change alters the meaning, the line changes too — **never keep a wrong sentence to avoid new
audio**: a patch take for that line only (one Nathaniel take, short, credits asked unless already approved; precedent
E2AL-012 V7, 21 cr). Natural, professional coach English, no filler, varied wording; never "FIXED" on every solution:
The correction · The right rotation · A better solution · Correct positioning · The right approach · What should
happen · How to recover · Here's the adjustment. Pedagogical silences are allowed in Learn.
[CODE: FIXED_WORD, DUP_WORD] [CHECK: picture vs words]

## 18 · Chapter introductions
EVERY chapter (Introduction, Individual responsibilities, Rotations, Reads, Scenarios, Common mistakes, Solutions,
Complete possessions, Key principles, Summary, any other) has a visual card AND a spoken introduction that says its
title, unless an editorial exception is documented in `rules_context.json`. Track present, title = words, clean start,
enough length, no overlap, no cut phrase, coherent level, natural transition. Hold ≈ 0.8–1.2 s after the card before
the first play/explanation. (Before 28 Dec chapter titles were cards only: E2AL-012 owner note.)
[CODE: CHAPTER_NO_VOICE, CHAPTER_HOLD] [CHECK: listen]

## 19 · Audio quality and E2A Learn outro
Official voice and treatment (Nathaniel `9rR45HW0vcBmpCbkc4m9`, `eleven_v4`, one take; −14 LUFS ±1, TP ≤ −1 dBTP;
no ball-bounce sound). Check pronunciation, energy, naturalness, continuity, volume, clarity, pauses, sync, consistency
between fragments. Detect and fix clicks, cut words, duplicated syllables, incomplete phrases, generation artefacts,
volume jumps, missing tracks, overlaps, accidental silences, audio before its picture. A wrong word → replace the whole
phrase when it keeps continuity better. **Outro**: the approved E2AL-001 closing is the ONE resource
(`template/public/learn/outro/e2a-learn-outro-ref.wav`, sha256 06ba7998…, tool `learn/tools/outro_standard.py`, copy
`/mnt/project-files/E2A_LEARN/OUTRO_ESTANDAR/`): never regenerated, original quality, logo synced, the voice never
starts before the logo, enough time to finish.
[CODE: AUDIO_FILE, AUDIO_LOUDNESS, OUTRO_REF, OUTRO_EARLY, OUTRO_MISSING, VOICE_GAP, DUP_WORD; splice_edge_audit.py] [CHECK: full listen]

## 20 · Event-based synchronisation
Sync every element to scene events (ids, timestamps), not to word coincidences (the "recover" of principle 4 must not
light principle 7). Each element: unique id, start event, end event, player/concept, activation time, duration. When a
line's length changes, dependent events move automatically when possible; check later chapters stay in sync.
[CODE: TRIGGER_DUP (highlight while the voice says something else)] [CHECK] [DOC: generators anchor on unique
multi-word phrases, CLAUDE.md pipeline step 5]

## 21 · Automatic QC system
The gate implements every rule above that the current data (play JSON + props + audio) can measure, keeps the old
scanner (`learn_qa.py` → LEGACY_QA) and labels each rule **deterministic** (data proves it) or **heuristic** (strong
signal, can be wrong, a person confirms). A heuristic pass is never a guarantee. Not measurable here → PHASE 6
checklist. Catalogue: `tools/learn_rules/rules.py`. Limits: see "Technical limits" below.

## 22 · Context-aware validation
Scene classes: correct · intentional_mistake · corrected · alternative · optional · possession · slowmo · freeze ·
intro · summary. Exceptions in `rules_context.json`, per scene: rule + player and/or window + written reason (e.g.
"teaching the static player: O3 may stand", "safety too high: X5 misplaced on purpose", "late recovery taught",
"empty-corner PnR: corner stays empty" → `flags.corners = "empty"`). An exception touches only that rule; vague ones
are rejected (CONTEXT_INVALID). Never disable checks globally, lower thresholds or remove tests to hide errors. [CODE]

## 23 · Mandatory pipeline
1 Tactical planning (PLAN.md §02) → 2 Script (terminology, every chapter introduced, actions = words) → 3 Animation
(kit + `ball_rules` + `hand_rule.py apply`, responsibilities, paths, collective continuity) → 4 Audio & graphics
(reuse/generate lines, sync, indicators, chapters, outro) → 5 Automated QA (all tests + gate, errors with timestamps
and severity, fix, re-run) → 6 Visual & tactical review (whole plays, key frames, motion, ten-player logic, catches,
finishes, recoveries, checklist) → 7 Final render (export, decode, duration, final audio, start and end, no new error).
Never call a video fully verified if a needed check could not run. [CODE: PLAN.md, gate, nlesson scripts]

## 24 · Error classes
CRITICAL: wrong concept, narration teaching the wrong action, wrong defensive responsibility, impossible play, chapter
without audio, lesson not understandable, broken render. MAJOR: wrong dribble hand, incoherent recoveries, impossible
passes, unjustified frozen players, wrong spacing, label on the wrong player, travels / foot sliding, missing line,
solution not shown complete. MINOR: fluidity, small sync, legibility, repeated wording, small discontinuities.
Open CRITICAL/MAJOR = **BLOCKED**: no "MASTER APPROVED" (and only the owner ever approves a master). MINOR: fix when
possible, otherwise listed in the report. [CODE: severities in rules.py, verdict in gate.py]

## 25 · Permanent learning
For every owner correction: identify the error, its real cause, whether it can repeat, fix the scene, update the rule
here if general, add a regression test when feasible, update docs, check nothing earlier breaks. Classify it as scene
preference / system responsibility / general basketball rule / engine rule / editorial rule — a single correction is
not automatically universal. Cumulative register: `docs/e2a-learn/knowledge/` (error library + tests, `tools/learn_knowledge`
`add-error`) and the table "Owner corrections → rules" below.

## 26 · Delivery of system changes
Say what is implemented, what was checked and what is only documented. Never claim a rule is implemented because it is
written here. Never overwrite approved masters or regenerate the library while changing the system.

## Precedence and contradictions resolved (v2)
| Earlier rule | v2 decision |
|---|---|
| `QUALITY_RULES` 4: hand away from the nearest defender (`auto_hands`/`auto_cross`) | §04 first: drive side = hand; protection when not driving sideways (`tools/hand_rule.py`, 28 Dec) |
| Chapter titles as cards only (Learn 001–060) | §18: card + spoken intro that says the title |
| "One voice take, never regenerate" | still the default; §17 exception: a patch take for a wrong line, never keep a wrong sentence |
| Reels: no silence > ~2.9 s (CLAUDE.md rule 5) | Learn allows pedagogical silences (§17, §14); accidental gaps > 6 s are flagged |
| "MISTAKE #N / THE RIGHT WAY" stamps | kept; "FIXED" banned as the solution stamp (§17) |
| Outro variants per video | one resource: E2AL-001 reference (§19, owner 20 Dec) |
| Approval vocabulary | gate says BLOCKED or AUTO-PASS · PENDING HUMAN REVIEW, never MASTER APPROVED |

## Owner corrections → rules (cumulative)
| Date | Video | Correction | Rule |
|---|---|---|---|
| 9 Dec | 001–003 | catches, travels, protecting hand, passes through bodies | QUALITY_RULES 1–11 |
| 20 Dec | 015 | corners occupied, cuts never take the driver's lane, baseline vs middle drive | §06, memory `e2a-offball-spacing-rules` |
| 20 Dec | 012 | outro clipped → E2AL-001 reference | §19 |
| 21 Dec | Zone Overload | help steps forward at the ball, no artificial slides | §08 |
| 28 Dec | 005–015 | frozen players, dribble hand, press rotations, chapter intros not spoken, X-out, low man | §03, §04, §09, §10, §18 |

## Technical limits (what the gate cannot see)
- Feet, hands and ball in the RENDERED bodies (foot sliding, ball through the torso, grip): the gate reads play
  tracks; use gev2 `bench_v3.py`, `ballgrip_audit.mts`, `leg_audit33.mts` and close-ups.
- Tactical correctness of a system (right rotation of THIS press, right read): heuristics only flag symptoms; coach review.
- Narration ↔ picture meaning (who the voice names): only chapter titles, numbers labels and highlight words are matched.
- Audio artefacts (clicks, duplicated syllables inside a word): words-level only; use `splice_edge_audit.py` + listening + STT.
- Episodes rendered with the Graphics Engine V3 bridge: the gate runs on the same props/plays the bridge reads; bridge
  re-bakes (pivot lock, refit) are checked by the bridge's own lint.
