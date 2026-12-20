# E2A Basketball IQ V03 — tactical intelligence trainer (prototype)

Local, offline, mobile-first trainer built from the plays inside the delivered E2A Learn masterclasses. Every situation
is a moment of a real master play (episode + play id + play time + master time + the narration around it are stored in
each item). Answers are **computed from or checked against the play's tracks**, never typed in by hand.
Status: CANDIDATE, `REVIEW_REQUIRED (coach)` on every V03 item. Not published, not owner-approved. No accounts, no
analytics; progress only in `localStorage` (key `e2a_learn_iq_v3`).

## Modes and counts (V03 build, 20 Dec 2026): 110 situations, 101 plays, 43 episodes
| # | Mode | Items | How the answer is decided (validated in `build_scenarios.py`) |
|---|---|---|---|
| 1 | What Would You Do? (`wwyd`) | 20 (15 V02 + 5) | best option = what the play does next (`next_pass` / `next_shot` / `next_layup`); V02 items keep their tell checks |
| 2 | Find the Advantage (`find`) | 18 | tap the court; answer = attacker with the largest nearest-defender distance (ball holder excluded); must beat the 2nd by ≥ 0.9 m (else rejected as ambiguous) and the play must pass to him next; tap tolerance 1.6 m, shown after |
| 3 | Defensive Reaction (`defense`) | 11 | choose the rotation; the chosen defender must really close ≥ d m on the target and finish within e m in the next 1–3 s; wrong rotations must measurably not happen |
| 4 | Read the Pick and Roll (`pnr`) | 11 | coverage (drop / hedge / at the level / switch / blitz / ICE) read from geometry by `iq_lib.classify_coverage`, must equal the play file's coverage; 3 items add a follow-up read |
| 5 | Passing Vision (`pass`) | 16 | tap a teammate; every lane measured: viable = no defender within **1.0 m** of the pass segment (first/last 1.6 m ignored) and receiver's nearest defender ≥ 1.2 m. Best = the play's pass (must be viable); other viable lanes = acceptable (with the condition), closed lanes = wrong; at least one closed lane required |
| 6 | Spacing Challenge (`spacing`) | 9 | drag 1–2 attackers; reference = the play's own spots; score = 60 × position match (full within 1.5 m, 0 beyond 5.5 m) + 40 × min(1, your spacing / reference spacing); spacing = mean nearest-teammate distance; reference must be ≥ 3.4 m and the start ≥ 0.8 m worse |
| 7 | Coach Mode (`coach`) | 12 | mistake plays of the masters (`m-*`, `*-bad`, ...): the teaching point's geometric claims must hold, every distractor's claim must be false in the tracks |
| 8 | Predict the Play (`predict`) | 13 | pause; best = what really happens next (ball events + positions), distractors false |

Difficulty split (L1/L2/L3): wwyd 6/11/3 · find 4/11/3 · defense 2/6/3 · pnr 3/5/3 · pass 3/9/4 · spacing 3/5/1 · coach 5/6/1 · predict 4/6/3.
When basketball allows several answers, options are graded **best / acceptable (with the condition that makes it
preferable) / wrong** (Passing Vision computes this from the lanes; choice items may carry `acceptable` options).

## Features
Home: daily challenge (5 items, one per mode, deterministic from the date: FNV hash + mulberry32 shuffle), adaptive
training (10 items at the current level; the level moves up at ≥ 80 % and down at ≤ 40 % over the last 5 answers),
personal review (spaced repetition: a miss is due now, then 1 / 3 / 7 days after correct answers), the 8 modes, thematic
tests by concept (concepts with ≥ 3 items, up to 8 per test). Stats per concept and per mode, error history, reset.
Wrong pick = 2.2 s overlay on the frozen decision frame labelled "Your pick: hypothetical, not simulated", then the real
play continues. Feedback shows the explanation, the consequence of every option, the measured data and the source.
Touch: tap (find / pass) and drag (spacing) with pointer events; keyboard: Space play, 1–6 answer, Tab/arrows pick a
player, arrows move a dragged player, Enter select/check, R replay, N next.

## Build and checks
```
python3 -I interactive/learn-iq/build_scenarios.py --props-dir /tmp/learnreg/props_cur --selftest   # -> scenarios.json
python3 -I interactive/learn-iq/build_single.py                                                     # -> dist/e2a-learn-iq.html
python3 -I -m unittest discover -s interactive/learn-iq/tests -v                                    # 15 unit tests
NODE_PATH=$(npm root -g) node interactive/learn-iq/tests/ui_test.js [screenshot dir]                # Playwright, 1280 + 390
```
`--props-dir` holds `NNN.json` = current props of each master (`git show origin/<branch>:template/learn/episodes/E2AL-NNN/e2alNNN.props.json`).
The build refuses to write if any item fails. `--selftest` corrupts every built answer (wrong→best, best→wrong, answer
moved to another player, zone shifted 3 m, other coverage, reference spots replaced, lane viability faked, metric
inflated) and requires `verify()` to catch each one. Current result: **434 corruptions, 0 undetected**. Duplicate items
(same mode + play + moment) and duplicate ids are rejected.

Results 20 Dec 2026: build OK 110 situations · unit tests 15/15 · Playwright `UI TEST OK` (every mode at 1280×900 mouse
and 390×844 touch emulation, 0 console errors, touch drag scores 100, daily challenge stable across reloads, review
queue serves a missed item and reschedules it, follow-up PnR read, keyboard answer, no horizontal overflow).
Single offline file ≈ 3.5 MB (plays sampled at 15 fps; limit 5 MB).

## Files
`iq_lib.py` geometry, lanes, openness, spacing metric, predicates, coverage classifier, narration lookup ·
`modes_v03.py` build / verify / corruptions per mode · `situations_v03.py` the V03 specs · `build_scenarios.py` V02
questions + V03 build + selftest · `index.html` player · `build_single.py` · `tests/`.
Platform contract: `scenarios.json` keeps `{"questions":[...],"plays":{...}}`; each question has `scenario_id`, `situation`,
`episode` ("004"), `difficulty` 1–3, `mode`, `concepts`, plus `source` and `status`.

## Known limits / review needed
- 2D top view; ball height simplified. Diagram convention: endline at the top.
- Coach review needed for every V03 prompt and explanation (they paraphrase the narration, which is stored in the item).
- Coverage classifier thresholds were tuned on the E2AL-004 coverage plays (+ 007/009/029 drop plays); mistake variants
  (hedge-over, switch-bad, blitz-split, scram) are not classified and therefore not used in the PnR mode.
- Passing-lane viability is a geometric rule (no lob or bounce-pass model); "acceptable" passes are open lanes the play
  did not use, with a written condition.
- Spacing references are the play's own spots; an equally good alternative spot gets partial credit through the spacing term.

## History
- V01 (7 questions) and V02 (15 questions, levels, ghost overlay): situations IQ-01..IQ-13 from E2AL-004/007/020/038/047/003/001,
  kept unchanged as mode `wwyd` (`validate()` + flip selftest).
