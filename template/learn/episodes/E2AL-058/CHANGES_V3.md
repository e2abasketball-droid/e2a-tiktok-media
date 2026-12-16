# E2AL-058 V3 (16 Dec 2026) — audio-only fix of the misplaced pause at 4:26

Owner audio audit 16 Dec (report `E2A_LEARN/AUDITORIA_AUDIO_PALABRAS_CORTADAS/INFORME_PALABRAS_CORTADAS.md`):
at 4:26.1 the 1.0 s "mistake plays out" pause fell inside "…numbers. Go — only when sure." instead of before "Go".

- Cause: `_voice.py` picks the measured silence closest to the Scribe word boundary; Scribe times run ~0.2–0.3 s late,
  so for MID (48, 'numbers.') it chose the 0.11 s gap AFTER "Go" (take 246.65–246.75).
- Measured in the take (10 ms RMS): "numbers." ends 246.28, silence 246.30–246.43 (−84…−90 dB), "Go" 246.45–246.65.
- Fix: `GAP_WINDOW = {(48, 'numbers.'): (246.25, 246.45)}` — cut searched only inside the measured gap. New cut 246.382
  (−87.8 dB ±40 ms) vs old 246.705. 62/63 cuts unchanged; voice length, all pauses, durations identical.
- `_v3_audio.sh`: same chain as `_audio.sh` but keeps the committed music bed (md5 64f14c8a…; regenerating it from the
  corrected word times would change the bed). voice-dynamics report unchanged (same gains).
- Mix diff vs V2 regen: only 265.84–267.25 s (+ limiter release). Master: V2 video stream-copied (video MD5 identical,
  10,788 frames), new mix through the same `_finish.sh` audio chain, AAC 320k, 359.61 s. −15.0 LUFS, TP −2.3 dBTP, LRA 3.5.
- Result: "…has numbers." [1.0 s] "Go only when sure." Picture unchanged: the cut to 09-m5-good stays at 4:25.87, so that
  clip now starts ~1 s before "Go" (no re-render). 0 ElevenLabs credits, take never regenerated.
