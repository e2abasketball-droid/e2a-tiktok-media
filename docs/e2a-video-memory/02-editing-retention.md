# 02 — Editing philosophy and audience retention

**Fundamental rule: dynamic editing must improve tactical understanding, not obscure it. CLARITY > FRAMEWORK.** [OWNER]
Many effects across the video, but **one main visual idea at a time** (max 1 title + subtitles + 1 tactical label). Every
graphic has entry, hold and exit. [OWNER 2026-11-19, `template/TACTICAL3D.md`]

## 1. Choose the framework from the content type (permanent, 2026-11-19)
| Type | Framework |
|---|---|
| Tactical explainer (play with reads) | HOOK → MECHANISM → DECISION → PAYOFF → REHOOK (only with a 2nd read; ideally visual: freeze + rewind + "SAME ACTION. DIFFERENT READ.") → SECOND PAYOFF → TAKEAWAY → CTA |
| Technique / mistake-fix / drill | PROBLEM → WHY → CORRECT MOVEMENT → PROOF → TAKEAWAY → CTA |
| Story / psychology | TENSION → PROGRESSION → TURN → PAYOFF → CTA |
| Breakdown / concept / comparison | closest of the above, justified in one line in ENTREGA |
Don't reuse the same hook or structure every time.

## 2. The Chicago format (all tactical videos since 2026-11-14) [OWNER]
Spec `produccion/tactical/FORMATO-CHICAGO.md`. 1080×1920, 30 fps, ~28–40 s (original 32–36), English.
1. Hook 0–4.5 s: moving medium-high shot on the defender's mistake, 2-line result title, **cut before the rim**.
2. Overhead (pitch 0–8°, basket up) with concept title; key route drawn while moving; defender marked first.
3. Case A: 3/4 oblique from the same side of the axis, crossing the passer–receiver line.
4. Case B: the **same** overhead and start; defender's step slowed, freeze with a short label at the read.
5. Lateral finish following the ball; late help marked. 6–7. Quick A/B repeat. 8. CTA: 3-option question over the
   moving play + short logo.
Evolutions since: PCD opening sheet (20 Nov), HORNS V2 look (23 Nov), rewind for read 2 (Hidden Layup V4), loop endings.

## 3. Hooks — PCD method (since 2026-11-20) [CODE `tools/pcd.py`, OWNER]
- Sheet `produccion/tactical/pcd/<id>.md` (template `PLANTILLA-PCD.md`): Promise, Curiosity, Disruption + 11 fields
  (audience, visible start, first evidence, first payoff, rehook, second payoff, A/B variant, final question…), ≥ 2
  candidate hooks. Script line 1 = `PCD: <path>`; gate `tools/tactical_studio.py script_check`; `pcd.py check --stage render`.
- Hook in the image: shot, phrase and first movement tell the same problem; subject legible at 360 px width; motion cue in
  0–0.4 s; one visual signal; result hidden until payoff. Hook title/ring with negative `from` so frame 0 already reads
  (feed thumbnail).
- Evidence (hub `docs/content-intelligence/`, snapshot 2026-11-28, n=72 reels): 3-s view % is the best early signal
  (median 60.6 %). Best: relatable / challenge / common-mistake / useful-list hooks ("4 rules every basketball player needs
  to understand." 75 %; "Stop calling yourself elite if you can't read this." 73 %, 87.6 k vs 27.8 k for the descriptive
  main). Worst: generic claims ("Europe is taking over the NBA" 26 %), context-free questions ("Who would you guard: A or B?"
  43 %), vague teasers ("It started here."). Confidence: medium/low — hypotheses, not laws. [OUTPUT]
- Aggressive hooks ("YOU'RE NEVER GOING PRO IF…", "STOP CALLING YOURSELF ELITE…") are owner-approved for **trial** tests;
  use them when the content backs the claim. [OWNER Zero Cut]

## 4. Retention devices — when they help / when they hurt
| Device | Helps when | Becomes distracting when | Implementation |
|---|---|---|---|
| Open loop | Hook asks a question the payoff answers on screen | Payoff never visibly closes it | PCD sheet; CTA question |
| Pattern interrupt | Marks a change of read (whip, punch-in, flash) | Used as decoration; >1 per 10 s | screen `punch`/`whip`/`flash` (screen3d.tsx) |
| Progressive reveal | Formation shown attack→defence (~0.17 s steps), then one responsibility at a time | Everything shown at once | `marker` reveal, coverage `reveal`, `only` |
| Freeze frame | At the decision moment, with a short label/question; 0.8–1.4 s | Long holds without info (> ~2.9 s dead air) | remap freeze + `freeze` (gold corners) |
| Slow motion | 0.4–0.8× on the one step/foot that decides the read | Whole sequences slowed; payoff ~0.5× felt slow (HORNS) | play-time remaps in Tactical3D.tsx |
| Rewind / replay | 2nd read from the **same decision frame** ("SAME ACTION. DIFFERENT READ."), replay ≤ 5 s | Replays without new info | `rewind`; Hidden Layup V4 |
| Speed ramp | Into the decisive action, synced with music state change | Ramp hides contact or ball | remaps + music states (darktech_states.py) |
| Split screen | Comparing two outcomes (LATE vs ON TIME; NBA vs EuroLeague) | Players too small at 9:16 | `shot.split`, seam `brand` |
| Animated typography | 2–5 word titles, kinetic block reveal, gold emphasis | Titles overlap pins/subtitles; masked half-glyph defects | KineticTitle `reveal:'block'`, `hold/noOut` |
| World-space graphics | Routes, rings, coverage tied to real positions | Abutting overlays flicker; > 2 at once | overlays3d / coverage3d / telestration3d |
| Screen-space captions | **E2A Minimal White Subtitles (owner 2026-12-11, default)**: white, no box, no coloured/karaoke words, phrase groups of 1–2 lines (`produccion/E2A_SUBTITLE_STANDARD.md`). Gold keywords = legacy only | Covering feet/action; 2-line bursts below y 1360 | `subtitleGroups`, `subtitleY`, `subtitleYAt`, `subtitleStyle` |
| Countdown / decision window | Honest bar = inserted silence (IQ series) | Fake timers or fake stats (forbidden) | screen `countdown` |
| Loop ending | Last frame flows into frame 0 (rewatch) | Lands on a different framing (2-3 Zone V1 issue) | IQ01 V3, Shuffle V2 |
| CTA | Real question with 3 options / "which read do you see?" | Generic "follow for more" only | CTA shot over moving play |

## 5. Rhythm and length
- No silence > ~2.9 s; long beats only over a real payoff with an on-screen chip (THREE./LAYUP.). [OWNER visual std]
- Duration: owner briefs 28–48 s; data: 30–40 s best watch ratio (0.425), > 55 s 0.26. Aim 28–40 s for tactics. [OUTPUT I-01]
- Protect every shot's result: cut after the ball is through the net, not at the rim arrival. [CODE lesson Double Drag]
- Captions: real word timings (Scribe), `subtitleY` ≈ 1350–1420, ≤ 1360 when 2 lines (safe bottom 1500), lift with
  `subtitleYAt` when the key player is low. Titles y ≥ 252. Safe frame x 60–1020, y 230–1560.

## 6. Reviews before final render (mandatory)
3 fragments (first 3 s, action of A, step+cut of B), stills at phone size (360 px), muted viewing of the first 1–2 s,
0.4× review for contacts, full-video phone-size review. The owner's own viewing is the final gate; QC numbers are not taste.

## 7. Trial-reel editorial variants
Allowed differences for the trial: different hook line/title, mirrored cameras, different opening order, alt hook take
already inside the same voice take. Never a new voice generation just for the trial unless the owner asks
("substantially different, fresh voice" was explicitly ordered for IQ01 trial B and the 4 Rules trial with Liam).
