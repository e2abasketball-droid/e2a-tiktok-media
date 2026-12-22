# E2A WEEKLY — Voice Guidelines (research v1, 2026-12-21)

Status: **[PROPOSAL] experimental styles; no audio generated.** Machine-readable files:
- `weekly/data/voice_styles.json` (house rules, 5 styles, intent map);
- `weekly/data/glossary/pronunciation.json` (83 entries, all "to verify by ear").

Sources: ElevenLabs official docs and blog (Eleven v4 model page, audio tags list, best practices, pronunciation dictionary
guide, models page, changelog of 23 Nov 2026), found by web search. Direct page fetch is blocked in this container, so
re-check before relying on edge cases.

## 1. Fixed narrator (owner rules — do not change)
- Voice: **Nathaniel** `9rR45HW0vcBmpCbkc4m9`, model **`eleven_v4`**, `generations_count: 1`.
- **No voice settings** passed: no stability, similarity, style or speaker boost. The connector defaults apply.
- One continuous take per episode: one paragraph, no line breaks. Re-edits and trial versions reuse the same take.
- Guards in `tools/narrator.py`:
  - ≤ 2 audio tags per take;
  - ≤ 12 words per tag (longer tags were partly read aloud in Triple Impact V2);
  - **no `[pause]`, no `...`, no line breaks**;
  - never insert silence afterwards to reach a length.
- Validation:
  - `tools/e2a_narration_validator.py` (raw/processed/render);
  - then `tools/e2a_script_integrity.py` with **real Scribe STT**, always including the master's last 10 s;
  - loudness −14 LUFS ±1, true peak ≤ −1 dBTP.

## 2. The real controls available (eleven_v3 / eleven_v4)
| Control | Facts (docs) | How E2A WEEKLY uses it |
|---|---|---|
| Audio tags `[...]` | Free-form natural language. A tag holds until the next tag. v4 follows tags more reliably than earlier models; not guaranteed. Examples: emotions `[excited]` `[playful]` `[curious]` `[peaceful]` `[anxious]`; reactions `[laughs]` `[laughs harder]` `[sighs]` `[gasps]` `[clears throat]` `[exhales]`; combos `[tense, cautious]`. | Opening tag sets the whole style. At most 1 more tag for a climax, joke or close. |
| Punctuation | Full stop = reset; comma = flow; `?` = rise; `!` = energy. SSML `<break>` **not supported** on v3/v4. | Main pacing tool. Max 2 `!` per script. |
| Sentence length / word order | Short sentences are punchier and faster. | Each style defines word ranges. |
| CAPS | Adds stress. | ≤ 1 word per sentence (E2A standard). |
| Pronunciation dictionaries | Supported on v4 per docs/blog: **alias and phoneme rules**, uploaded as TXT/.PLS. Inline IPA between slashes reportedly works on v4 (**unverified**). | See §5. |
| Stability / Similarity | Exist on v4 (Stability + Similarity only). | **Not used for Nathaniel (owner rule).** |
| Character limit | eleven_v4: 100,000 chars per request (changelog 23 Nov 2026). Tags count as characters. | A full episode fits in one take. |

## 3. Five experimental styles (one per test episode; never mixed inside a take)
| ID | Style | Opening tag (≤12 words) | Optional 2nd tag | Text technique |
|---|---|---|---|---|
| S1 | High-energy sports news | `[excited, fast-paced sports news]` | `[calm, authoritative]` on the last line | 5–10-word sentences, verbs first, numbers spoken |
| S2 | Funny basketball analyst | `[playful, dry humour]` | `[laughs]` once, at the punchline | setup + 3–5-word punchline; never mock a player |
| S3 | Professional young journalist | `[confident, clear news delivery]` | none | attribution ("the club said"), no `!` |
| S4 | Curious storyteller | `[curious, intriguing]` | `[warm]` for the conclusion | open with a question, longer comma-led sentences, reveal last |
| S5 | Fast international recap | `[fast, punchy]` | none | "In Belgrade, … In Málaga, …", rhythm of three |

Sample lines are in `voice_styles.json`. They are illustrative and contain no real results.
Test plan (needs approval, credits are spent):
- One take per style, on the same ~60 s test script.
- Quote with `estimate_only` first; tags add about 38 % to cost, per E2A history.
- Rough history: a Nathaniel reel take costs 476–731 credits, so 5 styles cost about 3,000–4,500 credits (ESTIMATE).
- Owner chooses by ear.

## 4. Sentence intent → delivery (within the 2-tag budget)
| Intent | Tag | Text pattern |
|---|---|---|
| HOOK | the opening tag of the style | Surprising fact first, ≤ 10 words, ≤ 1 CAPS word. |
| RECORD | inherit, or the optional 2nd tag if it is the episode climax | Two short build sentences, number last: "Nobody had done it. Until now. Forty-one points." |
| STATISTIC | none | Number written as spoken, unit right after, one context sentence. Choose digits vs words consistently with STT. |
| TRANSITION | none | Place/time lead-in ("Meanwhile in Athens,"). A full stop gives the breath; never `[pause]`. |
| HUMOR | `[laughs]` only if budget remains | Setup + short punchline. Humour comes from wording. |
| IMPORTANT_NEWS | none, or `[serious]` as the 2nd tag for injuries or sensitive news | Plain verbs, attribution, no `!`, no jokes nearby. |
| CONCLUSION | optional 2nd tag `[calm, authoritative]` / `[warm]` | One-line takeaway + CTA, falling full stop. |

Rule of thumb: if two intents both "want" a tag, the **climax** gets it and everything else is done with words.

## 5. Pronunciation
1. Preferred: an ElevenLabs **pronunciation dictionary** with **alias rules** (e.g. `Jokić → YOH-kich`), attached at
   generation. **VERIFY** that the claude.ai connector (`creative_generate_speech`) exposes a dictionary locator.
   If it does not, the dictionary only works through the API or Studio.
2. Fallback: respell in the TTS text only, using the `tts_respelling` from the glossary. **Subtitles and the
   script-integrity reference keep the canonical spelling.** Map respellings back through the glossary before the STT
   comparison, so `e2a_script_integrity.py` does not flag them.
3. Native vs English broadcast forms (e.g. Hugo González, Zaragoza, ACB): the owner picks one per entry. Store the
   choice in the glossary (`status: "approved by ear"`).
4. Every new name goes through these steps:
   - add it to the glossary;
   - listen to the first take;
   - mark it approved;
   - never "fix" a name by regenerating the take. Fix it in the next episode's take.
5. Docs note: applying dictionaries can expand input to at most 50× its length + 10,000 chars (changelog).

## 6. Continuity rules
- No voice changes, no model changes and no second take inside an episode.
- No inserted silence or padding. If the take is short, the edit adapts or the script grows next time.
- Tags are short and lowercase-natural; a tag is never a sentence.
- A presenter (if approved) lip-syncs to the same Nathaniel take. The avatar never brings its own voice.
- Comedy characters and football voices are separate lines (rule 11) and never appear in E2A WEEKLY.
