# Narration direction — Curiosity and suspense (the viewer must answer before the reveal) (`curiosity_suspense`)

Narrator: Nathaniel - Live Football Commentator (`9rR45HW0vcBmpCbkc4m9`, eleven_v4, 1 take, voice settings not set)
Target 165-205 wpm · 20 words · ~5.9-7.3 s of speech · prompt 170 chars (59 in tags)

## Controls

- intensity: 4
- pace: fast short phrases, a held beat after the question, fast answer
- emphasis: the cue the viewer should have seen, max 2 CAPS
- pauses: question mark before the answer (0.35-0.55 s); full stops 0.3-0.45 s
- tension: 4
- surprise: 4
- mystery: 4
- energy: 4
- emotional_shifts: teasing question -> excited reveal
- sentence_endings: the hook or setup ends on a question (rising); the reveal ends with a full stop

Data basis: WPM 163-204 (median 177); artic. 206-252 (fastest articulation: short phrases, real gaps); full-stop gap 0.29-0.44 s, question gap 0.32-0.52 s; 4.5-7.2 words/sentence; pause share 0.19-0.24 (takes: iq01v3 (APPROVED REFERENCE), iq02, lastman_v2 (OWNER-CHOSEN))

## Prompt for creative_generate_speech (one paragraph, paste as-is)

```
[intriguing, confident, quick] The defense traps the ball. The big rolls free. Most players miss it. [excited, energetic reveal] Watch the LOW man. He decides everything.
```

## Per-phrase sheet

| # | Phase | Int. | Words | Stress | Delivery (carried by text) | Gap after | Tag | Text |
|---|---|---|---|---|---|---|---|---|
| 1 | hook | 4.3 | 5 |  | teasing, intriguing | full_stop 0.3-0.45 s | intriguing, confident, quick | The defense traps the ball. |
| 2 | setup | 3.1 | 4 |  | quick, direct | full_stop 0.3-0.45 s |  | The big rolls free. |
| 3 | reveal | 4.5 | 4 |  | excited reveal | full_stop 0.3-0.45 s |  | Most players miss it. |
| 4 | explanation | 4.0 | 4 | low | confident | full_stop 0.3-0.45 s | excited, energetic reveal | Watch the LOW man. |
| 5 | close | 3.8 | 3 |  | punchy | end |  | He decides everything. |

## Rewrite applied

- split (10 words > 9): 'The defense traps the ball, and the big rolls free.' -> ['The defense traps the ball.', 'The big rolls free.']
- comma splice -> full stop (beat before the payoff): 'Watch the low man, he decides everything.' -> ['Watch the low man.', 'He decides everything.']

## Checks (narrator.py build_prompt + check)

```
{"tags": 2, "tags_ok": true, "tag_words_ok": true, "no_forbidden": true, "caps_ok": true, "narrator_py_match": true, "narrator_check": true, "caps_budget_ok": true, "max_words_ok": true}
```

EXPERIMENT only (fails narrator.py: 5 tags > 2; never generate without an owner decision):

```
[teasing, intriguing] The defense traps the ball. [quick, direct] The big rolls free. [excited reveal] Most players miss it. [confident] Watch the LOW man. [punchy] He decides everything.
```

Direction only. Generate ONE take via tools/narrator.py params (owner approval for credits), then e2a_script_integrity.py with real STT and e2a_narration_validator.py. No pauses are inserted afterwards.
