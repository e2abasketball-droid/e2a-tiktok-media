# B V2 narration error report (audit for V3)

Method: REAL speech-to-text (ElevenLabs Scribe on the uploaded raw take, session w4GpS3wqXEKn8zvPXQZe, 237 cr),
NOT the TTS alignment returned with the generation (that alignment describes the input text spread over the file).
Copy: `tiv2b-take.scribe-words.json`. Master time = raw time − 5.565 s (head trim 5.815 s + lead 0.25 s).
Processed stage = raw cut + gain/EQ (no word changes), so processed = master voice (master = mix, SNR 34.6 dB, V2 QC).

## Stage comparison (V2 B, 30.00–40.27 s of the master, plus the other errors found)

| Master time | Expected (script) | Detected (Scribe) | Difference | First file with error | Probable cause | Verified cause | Fix (V3) |
|---|---|---|---|---|---|---|---|
| raw 0.0–7.5 (cut) | "They keep scoring. What would you change?" ×1 | hook said 3× | 2 extra hooks | raw take | long tag (28 words) confuses eleven_v4 | yes, Scribe | short tag (8 words), integrity validator (repeats/selfsim) |
| 0.19 | "They keep scoring." | "...scoring," (3rd hook, head cut at raw 5.815) | master starts mid-hook | processed (head trim) | trim chosen from TTS alignment | yes | trims only from real STT |
| ~10–14 | "...less room for the attack to drive." | "...less room for the attack." | "to drive" dropped | raw take | model omission | yes, Scribe | word diff gate before edit |
| 28.43–29.23 | "Which one would you use?" | "Which one would you use?" | OK | – | – | – | – |
| **29.89–37.1** | (nothing: video should end) | "They keep scoring. What would you change? In a zone, your five defenders protect spaces together. If the other team keeps attacking" | **script RESTARTS after the last line** | raw take (35.46–43.02 s) | long tag + whole script read again | yes, Scribe | ending gate ("use?" must be the last word), final-10-s test |
| 37.1–40.27 | silence/music | take ends mid-sentence ("attacking") | cut-off restart | raw take | same | yes | same |

Why V2 QC missed it: the V2 validators measured pauses and master=mix, which were correct; nobody compared
WHAT was spoken against the script. A and C V2 takes: words/s 2.78 / 2.77 (B 2.04) and audio self-similarity
0.61 / 0.60 (B 0.77) suggest no repeat, but they were NOT transcribed (heuristic only).

## V3 result (new take, 278 cr, one generation)
Scribe (168 cr, session MqoRP5ssDwcrwHGpocBc): 92/92 words, 0 missing, 0 extra, 0 repeated 4-grams, last word
"use?" ends at 30.30 s raw (31.35 s file incl. 0.15 s lead + 0.9 s tail). Self-similarity max 0.56. Rate in range.
`integrity-b3-raw.json`, `integrity-b3-processed.json` (processed check uses the raw-take STT words shifted by the lead,
not a second transcription).
