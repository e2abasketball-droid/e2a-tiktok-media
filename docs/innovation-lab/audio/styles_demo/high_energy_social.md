# Narration direction — High-energy social reel (first second wins: punchy, fast, credible enthusiasm) (`high_energy_social`)

Narrator: Nathaniel - Live Football Commentator (`9rR45HW0vcBmpCbkc4m9`, eleven_v4, 1 take, voice settings not set)
Target 175-205 wpm · 20 words · ~5.9-6.9 s of speech · prompt 179 chars (68 in tags)

## Controls

- intensity: 5
- pace: fast, phrases of 2-6 words, accelerate into the payoff
- emphasis: the payoff word, max 3 CAPS (1 per sentence)
- pauses: short full stops (0.2-0.35 s); no long beats
- tension: 3
- surprise: 5
- mystery: 2
- energy: 5
- emotional_shifts: hype hook -> quick explanation -> energetic payoff
- sentence_endings: hook and payoff may end with '!' (max 2 per script); fragments allowed

Data basis: WPM 177-204; highest F0 median (167-199 Hz) and F0 range (11.4-12.1 st p10-p90); full-stop gap 0.2-0.32 s; 4.5-5.7 words/sentence; shuffle_v2 hook is the only take with '!' in two lines (takes: shuffle_v2, iq02, iq01v3 (APPROVED REFERENCE))

## Prompt for creative_generate_speech (one paragraph, paste as-is)

```
[urgent, explosive, confident] The defense traps the ball! The big rolls free. Most players miss it. [rising intensity, energetic payoff] Watch the LOW man. He decides everything.
```

## Per-phrase sheet

| # | Phase | Int. | Words | Stress | Delivery (carried by text) | Gap after | Tag | Text |
|---|---|---|---|---|---|---|---|---|
| 1 | hook | 4.7 | 5 |  | explosive | full_stop 0.2-0.35 s | urgent, explosive, confident | The defense traps the ball! |
| 2 | setup | 4.0 | 4 |  | fast | full_stop 0.2-0.35 s |  | The big rolls free. |
| 3 | pre-reveal | 4.0 | 4 |  | rising intensity | full_stop 0.2-0.35 s |  | Most players miss it. |
| 4 | reveal | 4.7 | 4 | low | energetic payoff | full_stop 0.2-0.35 s | rising intensity, energetic payoff | Watch the LOW man. |
| 5 | close | 5.0 | 3 |  | punchy | end |  | He decides everything. |

## Rewrite applied

- split (10 words > 8): 'The defense traps the ball, and the big rolls free.' -> ['The defense traps the ball.', 'The big rolls free.']
- comma splice -> full stop (beat before the payoff): 'Watch the low man, he decides everything.' -> ['Watch the low man.', 'He decides everything.']
- hook statement gets '!' (high-energy hook): 'The defense traps the ball!'

## Checks (narrator.py build_prompt + check)

```
{"tags": 2, "tags_ok": true, "tag_words_ok": true, "no_forbidden": true, "caps_ok": true, "narrator_py_match": true, "narrator_check": true, "caps_budget_ok": true, "max_words_ok": true}
```

EXPERIMENT only (fails narrator.py: 5 tags > 2; never generate without an owner decision):

```
[explosive] The defense traps the ball! [fast] The big rolls free. [rising intensity] Most players miss it. [energetic payoff] Watch the LOW man. [punchy] He decides everything.
```

Direction only. Generate ONE take via tools/narrator.py params (owner approval for credits), then e2a_script_integrity.py with real STT and e2a_narration_validator.py. No pauses are inserted afterwards.
