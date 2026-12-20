# Narration direction — Documentary storytelling (observational narrator, images before claims) (`documentary_storytelling`)

Narrator: Nathaniel - Live Football Commentator (`9rR45HW0vcBmpCbkc4m9`, eleven_v4, 1 take, voice settings not set)
Target 125-155 wpm · 21 words · ~8.1-10.1 s of speech · prompt 160 chars (45 in tags)

## Controls

- intensity: 2
- pace: unhurried, longer sentences allowed
- emphasis: one theme word for the whole script
- pauses: full stop after each image (0.45-0.75 s), commas in lists of images
- tension: 2
- surprise: 2
- mystery: 3
- energy: 2
- emotional_shifts: observational -> quietly moved at the reveal
- sentence_endings: full stops only, no exclamation; questions only rhetorical (max 1)

Data basis: WPM 124-176 (median 153; Point Guard 124 = slowest take); word level contrast up to 18 dB (Point Guard); no true documentary take exists yet: targets partly EXTRAPOLATED (slower than tactical by ~15 %) (takes: pointguard_v2, bhbs, e2al012)

## Prompt for creative_generate_speech (one paragraph, paste as-is)

```
[cinematic documentary narrator, calm, warm] The defense traps the ball, and the big rolls free. Most players miss it. Watch the LOW man, he decides everything.
```

## Per-phrase sheet

| # | Phase | Int. | Words | Stress | Delivery (carried by text) | Gap after | Tag | Text |
|---|---|---|---|---|---|---|---|---|
| 1 | hook | 2.8 | 10 |  | observational image | full_stop 0.45-0.75 s | cinematic documentary narrator, calm, warm | The defense traps the ball, and the big rolls free. |
| 2 | suspense | 2.7 | 4 |  | low, patient | full_stop 0.45-0.75 s |  | Most players miss it. |
| 3 | close | 2.5 | 7 | low | quiet resolution | end |  | Watch the LOW man, he decides everything. |

## Rewrite applied

- none

## Checks (narrator.py build_prompt + check)

```
{"tags": 1, "tags_ok": true, "tag_words_ok": true, "no_forbidden": true, "caps_ok": true, "narrator_py_match": true, "narrator_check": true, "caps_budget_ok": true, "max_words_ok": true}
```

## Warnings

- no sentence in phase 'reveal' for the turn tag; only the opening tag is used

EXPERIMENT only (fails narrator.py: 3 tags > 2; never generate without an owner decision):

```
[observational image] The defense traps the ball, and the big rolls free. [low, patient] Most players miss it. [quiet resolution] Watch the LOW man, he decides everything.
```

Direction only. Generate ONE take via tools/narrator.py params (owner approval for credits), then e2a_script_integrity.py with real STT and e2a_narration_validator.py. No pauses are inserted afterwards.
