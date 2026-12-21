# E2A Learn Educational Standard (v1, V005)

Status: **PRODUCTION_CANDIDATE** — written from the owner's V005 brief ("new E2A Learn educational standard") and the
permanent owner rules (CLAUDE.md, E2A Narration Standard, Sound Design Standard, V004/20 Dec owner reviews). Machine
rules: `lesson_checklist.json`; linter: `lesson_lint.py` (tests `test_lesson_lint.py`). Owner approval of this document
is pending.

> **Resumen (ES).** Toda lección de pago de E2A Learn sigue 10 secciones fijas (concepto, problema, representación,
> ejecución correcta, detalles clave, reacciones/lecturas alternativas, errores comunes, aplicación en juego, resumen,
> pregunta de comprobación), dura 3:30–5:00, tiene objetivos observables, un guion en inglés con frases cortas y
> términos definidos para su nivel, un storyboard con máximo 2 overlays por escena y jugadas validadas. El linter
> comprueba lo medible; la revisión humana (coach/owner) comprueba que la narración nunca contradiga la imagen y que el
> baloncesto sea correcto.

Positioning: *Develop your Basketball IQ. Understand the game. Make better decisions.*

## 1. What makes a paid lesson different from a free reel

| | Free reel (Instagram/TikTok) | Paid E2A Learn lesson |
|---|---|---|
| Goal | Attention, one idea, share | Understanding that transfers to the game |
| Format | 9:16, 25–60 s, hook first | 16:9, 3:30–5:00 (new lessons) or a 5–6 min masterclass, chapters |
| Structure | Hook → reveal → payoff | The 10 sections below, always in the same order |
| Depth | One read | The read, why it works, the alternatives, the mistakes, a full possession |
| Mistakes | Optional | Mandatory: a real error from the same situation, shown then corrected |
| Vocabulary | Assumed | Defined for the level; jargon above the level is defined or avoided |
| Check | None | Check question + quiz items tied to the objectives |
| Place | Stand-alone | Has a level, module, prerequisites, concepts and an exam (EXAM-L1/L2/L3) |
| Pace | Fast, energetic | Teaching pace (masters: median 132 wpm) with energy at hook and reveal |

A paid lesson must still be engaging, but **clarity beats rhythm** (owner rule: content type → framework; clarity >
framework).

## 2. Structure: the 10 sections

| # | Section | Job | Typical share |
|---|---|---|---|
| 1 | Concept presentation | Name the idea in plain words; why it matters | 6–8 % |
| 2 | The problem | Show what goes wrong without it (real clip) | 8–10 % |
| 3 | Visual representation | Freeze/top-down picture of the concept; where to look | 10 % |
| 4 | Correct execution | The main read(s), step by step, at game speed then slowed | 18–22 % |
| 5 | Key details | 3–4 details that make it work (timing, angle, pace, rule) | 10–12 % |
| 6 | Reactions and alternative reads | What the defense/offense does next and the counter | 12–14 % |
| 7 | Common mistakes | 3–5 real errors from the same situation | 10–12 % |
| 8 | Game application | One full possession at real speed, no freeze | 8–10 % |
| 9 | Learning summary | The rule in 3–5 short lines | 6–8 % |
| 10 | Check question | One decision, pause, answer with the reason | 4–6 % (optional only when not useful, with a reason) |

Masterclasses (5–6 min, 10–13 chapters) follow the same order; their chapters map to sections 1–9.

## 3. Clarity

- **One screen, one focus.** No split screen or picture-in-picture during gameplay. One visual idea at a time.
- **Max 2 tactical overlays per scene** (arrows, labels, rings, zones). Overlay = information, never decoration.
- **Narration never contradicts the picture.** Every phrase is checked against its shot (who, where, when). If the clip
  shows a drop, the narration must not say hedge.
- **Mistake vs correct comparisons** use the same situation, the same camera and a real, specific error.
- **Short sentences.** Average ≤ 13 words, none over 26 (linter). Spoken English, active voice, present tense.
- **Define before use.** A term above the lesson's level is defined in the script and listed in *Terms introduced*,
  unless a prerequisite lesson teaches it (jargon bands in `lesson_checklist.json`).
- Captions: short uppercase key line per scene (≤ 60 chars); subtitles white, minimal, no boxes, no karaoke.

## 4. Depth by level

| Level | The lesson may assume | It must teach |
|---|---|---|
| L1 Foundation | Basic rules and everyday basketball words | Principles everyone uses: space, time, advantage, spacing, cuts, simple decisions, on-ball and help basics, roles, communication |
| L2 Intermediate | L1 principles and vocabulary | Actions and reads built on them: screens, pick and roll, handoffs, off-ball screens, help and rotations, transition, base zones and presses |
| L3 Advanced | L2 actions and structures | Systems, advanced coverages, special defenses, complex rotations, multiple reads, manipulation, adaptation, situations |

A lesson's level is set by the **knowledge it requires**, not by how complex it looks (see `academy/academy_src.py`).
Every read shown must be grounded in a master, a validated play or an official rule; otherwise it is labelled
`REVIEW_REQUIRED (coach)`. Rule statements cite the FIBA Official Basketball Rules 2024 article (NBA differences noted).

## 5. Animation quality (basketball first)

- Canonical play file → generator → **validator PASS** → preview → edit → render. A good-looking animation that teaches
  something tactically wrong is a failure.
- Players dribble when they move with the ball; passes have coherent trajectories and timing; defenders react to the
  action (help, closeout, rotation) at a believable moment; screens create credible advantages.
- Off-ball spacing: corners stay occupied (or are refilled at once); off-ball players adjust on drives; cuts never take
  the driver's path; baseline and middle drives look different.
- Cameras: basket-up, mobile-first framing; top-down for the concept picture, broadcast/3/4 for execution, real speed for
  the game application. Slow motion only to show a read, then back to real speed.
- E2A Basketball Visual Standard v1 look; brand palette navy `#0B1C3D`, gold `#C9A24D`, deep gold `#A9842F`, white;
  red only for errors; Anton + Inter; 2026 logo file only.

## 6. Narration

- Narrator **Nathaniel** (ElevenLabs `9rR45HW0vcBmpCbkc4m9`, `eleven_v4`), one continuous take per new lesson, no voice
  settings, short inline tags only where the delivery changes; never regenerate a take that is in an edit.
- Teaching pace 120–160 wpm overall (spec target 130–150); energy at the concept and the reveal, calm authority in the
  explanation and summary. Pauses for the check question are added in the edit, never as silence in the take.
- Validate with `tools/e2a_narration_validator.py` and real STT (`tools/e2a_script_integrity.py`); STT the last 10 s.
- Standard Learn outro (E2AL-001 reference "E2A Learn. More than a game."), never a new outro generation.
- English videos; no AI labels unless required.

## 7. Music and sound

- Voice first; music clearly under the voice; never a ball-bounce or sneaker sound; other SFX only from the E2A Sound
  Design Library with real editorial value (5–10 purposeful events per ~35–40 s in reels; fewer in lessons).
- Loudness −14 LUFS integrated ±1 LU, true peak ≤ −1 dBTP; keep dynamics (fixed gain + limiter).

## 8. Assessment

- 3–6 observable objectives (Explain, Read, Recognise, Choose…).
- ≥ 3 quiz items per lesson tied to the objectives (mcq, decision, error_spot, order, diagram, hotspot), each with the
  reason for the right answer; the check question in section 10 is one of them.
- Certifications (EXAM-L1/L2/L3) are internal E2A evaluations, never official titles; paying never guarantees a
  certificate.

## 9. Definition of done for a lesson spec and a lesson video

| Stage | Gate | Status label |
|---|---|---|
| Spec written | `lesson_lint.py` PASS | VALIDATED_AUTO (spec) |
| Spec reviewed | coach checks reads, rules, mistakes | READY_FOR_REVIEW → PRODUCTION_CANDIDATE |
| Plays | play validator PASS + preview | VALIDATED_AUTO (plays) |
| Narration | one take, validator + STT PASS | VALIDATED_AUTO (audio) |
| Edit / render | Learn QA (learn_qa_v3) 0 errors, loudness, captions | PENDING_HUMAN_REVIEW |
| Release | owner approval | only then publication can be discussed |

Human review items that no linter can check are listed in `lesson_checklist.json` → `human_review_items`.

## 10. Spec template

Copy `docs/e2a-learn/academy/lessons/N01.md`. Required parts: title line `# E2AL-Nxx — Title`; meta (Level, Category,
Module, Prerequisites, Concepts, Target duration, Status, Review); Learning objectives; Overlap check; Narration script
(### 1.–10.); Storyboard table (Scene | Section | Camera | Players / play | Overlays (max 2) | Caption; overlays separated
by `;`); Plays needed (Existing: ids; New: precise coordinates and timing); Quiz; Common mistakes; Terms introduced
(`term: definition`, `a / b:` for synonyms).

Run: `python3 docs/e2a-learn/standard/lesson_lint.py docs/e2a-learn/academy/lessons/N*.md`.
