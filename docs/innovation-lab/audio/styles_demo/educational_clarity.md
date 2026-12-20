# Narration direction — Educational clarity (one idea per sentence, every term defined) (`educational_clarity`)

Narrator: Nathaniel - Live Football Commentator (`9rR45HW0vcBmpCbkc4m9`, eleven_v4, 1 take, voice settings not set)
Target 140-165 wpm · 21 words · ~7.6-9.0 s of speech · prompt 180 chars (65 in tags)

## Controls

- intensity: 2
- pace: even, slowest of the reel styles
- emphasis: the term being defined, max 2 CAPS
- pauses: full stop after each definition (0.35-0.6 s), commas between list items
- tension: 1
- surprise: 1
- mystery: 1
- energy: 2
- emotional_shifts: explaining -> confident summary at the lesson line
- sentence_endings: full stops, falling; questions only as a check for understanding (max 1)

Data basis: WPM 153-169 (median 158); articulation ~= WPM (very few long gaps: pause share 0.03); lowest F0 (133-142 Hz) and lowest F0 std (4.1 st); 6-9 words/sentence. Scribe word ends absorb gaps, so pause medians (0.05-0.12 s) under-read (takes: e2al002, e2al008, e2al012)

## Prompt for creative_generate_speech (one paragraph, paste as-is)

```
[clear teacher, friendly, measured] The defense traps the ball, and the big rolls free. Most players miss it. [slower, confident teaching] Watch the LOW man. He decides everything.
```

## Per-phrase sheet

| # | Phase | Int. | Words | Stress | Delivery (carried by text) | Gap after | Tag | Text |
|---|---|---|---|---|---|---|---|---|
| 1 | hook | 2.7 | 10 |  | clear promise | full_stop 0.35-0.6 s | clear teacher, friendly, measured | The defense traps the ball, and the big rolls free. |
| 2 | setup | 2.0 | 4 |  | friendly, measured | full_stop 0.35-0.6 s |  | Most players miss it. |
| 3 | lesson | 3.0 | 4 | low | confident summary | full_stop 0.35-0.6 s | slower, confident teaching | Watch the LOW man. |
| 4 | close | 3.0 | 3 |  | recap | end |  | He decides everything. |

## Rewrite applied

- comma splice -> full stop (beat before the payoff): 'Watch the low man, he decides everything.' -> ['Watch the low man.', 'He decides everything.']

## Checks (narrator.py build_prompt + check)

```
{"tags": 2, "tags_ok": true, "tag_words_ok": true, "no_forbidden": true, "caps_ok": true, "narrator_py_match": true, "narrator_check": true, "caps_budget_ok": true, "max_words_ok": true}
```

EXPERIMENT only (fails narrator.py: 4 tags > 2; never generate without an owner decision):

```
[clear promise] The defense traps the ball, and the big rolls free. [friendly, measured] Most players miss it. [confident summary] Watch the LOW man. [recap] He decides everything.
```

Direction only. Generate ONE take via tools/narrator.py params (owner approval for credits), then e2a_script_integrity.py with real STT and e2a_narration_validator.py. No pauses are inserted afterwards.
