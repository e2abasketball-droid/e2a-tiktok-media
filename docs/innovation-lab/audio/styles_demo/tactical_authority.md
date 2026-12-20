# Narration direction — Tactical authority (coach on the whiteboard: certain, precise, never hyped) (`tactical_authority`)

Narrator: Nathaniel - Live Football Commentator (`9rR45HW0vcBmpCbkc4m9`, eleven_v4, 1 take, voice settings not set)
Target 160-180 wpm · 21 words · ~7.0-7.9 s of speech · prompt 169 chars (54 in tags)

## Controls

- intensity: 3
- pace: steady, slightly faster in the setup, slower on the key read
- emphasis: the read / the role word, max 2 CAPS per script
- pauses: full stop between actions (0.3-0.45 s), comma inside a two-step action
- tension: 2
- surprise: 1
- mystery: 1
- energy: 3
- emotional_shifts: one: measured -> confident payoff at the reveal
- sentence_endings: statements end with a full stop (falling, certain); at most one question (the dilemma)

Data basis: WPM 162-178 (median 168); artic. 176-216; full-stop gap median 0.33 s; F0 median 144-199 Hz (median 162); F0 std 4.2-4.5 st; 4.8-8.6 words/sentence (takes: z23v2, hidden_layup_v4, tsz2, bhbs, shuffle_v2, lastman_v2)

## Prompt for creative_generate_speech (one paragraph, paste as-is)

```
[confident coach, clear and precise] The defense traps the ball, and the big rolls free. Most players miss it. [firm, decisive] Watch the LOW man. He decides everything.
```

## Per-phrase sheet

| # | Phase | Int. | Words | Stress | Delivery (carried by text) | Gap after | Tag | Text |
|---|---|---|---|---|---|---|---|---|
| 1 | hook | 3.6 | 10 |  | firm statement | full_stop 0.3-0.45 s | confident coach, clear and precise | The defense traps the ball, and the big rolls free. |
| 2 | explanation | 3.0 | 4 |  | measured, precise | full_stop 0.3-0.45 s |  | Most players miss it. |
| 3 | reveal | 3.9 | 4 | low | decisive | full_stop 0.3-0.45 s | firm, decisive | Watch the LOW man. |
| 4 | close | 3.2 | 3 |  | certain, falling | end |  | He decides everything. |

## Rewrite applied

- comma splice -> full stop (beat before the payoff): 'Watch the low man, he decides everything.' -> ['Watch the low man.', 'He decides everything.']

## Checks (narrator.py build_prompt + check)

```
{"tags": 2, "tags_ok": true, "tag_words_ok": true, "no_forbidden": true, "caps_ok": true, "narrator_py_match": true, "narrator_check": true, "caps_budget_ok": true, "max_words_ok": true}
```

EXPERIMENT only (fails narrator.py: 4 tags > 2; never generate without an owner decision):

```
[firm statement] The defense traps the ball, and the big rolls free. [measured, precise] Most players miss it. [decisive] Watch the LOW man. [certain, falling] He decides everything.
```

Direction only. Generate ONE take via tools/narrator.py params (owner approval for credits), then e2a_script_integrity.py with real STT and e2a_narration_validator.py. No pauses are inserted afterwards.
