# V3 permanent improvements (only what exists in code)

1. **Script Integrity Validator** `tools/e2a_script_integrity.py` (repo root tools/). Inputs: script JSON, audio, REAL STT words
   (Scribe on an uploaded file), optional SRT. Gates: prompt sanitisation (only VOICEOVER text + <= 2 short tags; narrator guard),
   word diff (missing/extra), repeated 4-grams, ending (last spoken phrase), words/s 2.2-3.4, audio self-similarity (>= 0.70 =
   repeated passage), SRT text = spoken text. Writes a manifest (audio sha256, prompt sha256). Always records perceptual listening
   as PENDING. Regression: on V2 B it FAILS prompt/words/repeats/ending/selfsim (catches every V2 error); on V3 B all PASS.
2. **Rule**: the TTS alignment returned with a generation is NOT proof of what was spoken. Use real STT before cutting a take.
3. **V3 edit generator** `ti/v3/_gen-tiv3-b.py`: three camera families with mcam (ACTION / FORMATION basket-up with a wide->tight
   move after the defenders are set / COMPARISON identical camera for the recap), `sub_groups3` (no single-word subtitle cards),
   hook A|B switch, freeze 0.42 s on the question.
4. Reused (already existed): `v2_lib` count_ov / cells merge / driveWindow / corner_zone, `zonev2.tsx`, narration validator,
   `tactical_framing.check`.
5. `ti/v3/_render-tiv3.sh` (400-frame chunks, hook preview mode, NOSUBS), `_srt-tiv3.py`, `_cover-tiv3.py`, `_voice-tiv3.py`
   (take used as is: lead 0.15 s, tail 0.9 s, no inserted silence, no speed change), `_audio-tiv3.sh`.
