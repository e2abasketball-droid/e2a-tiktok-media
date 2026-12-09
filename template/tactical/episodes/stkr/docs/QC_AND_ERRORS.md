# QC and error report — Stack Pick-and-Roll Remastered (master 9 Dec 2026)

Master: 1080x1920, 30 fps, 30.20 s (906 frames), H.264 + AAC 48 kHz. Camera B (higher tactical).

## Passed
- Tactical validator 55/55 (tools/stkr_validate.py): 3 v 3, stack, legal screen, simultaneous roll + lift, identical decision state,
  both reads with real distances, physically real bounce pass.
- Framing validator (scripts/tactical_framing.py): every required player, the rim and the ball inside the safe box, 0 failures.
- Audio: −14.0 LUFS integrated, true peak −1.5 dBTP; one continuous take, no internal cut, no inserted digital silence
  (audio-gap-audit: only natural pauses, 0.16–0.32 s); continuous E2A bed with a natural fade under the logo; no ball-bounce SFX.
- Voice starts on frame 1, no logo or fade at the start. Logo close 1.2 s.
- +3 / +2 appear only after the visible make with the rim in frame.
- Floor-graphics flicker (qc-floor-flicker): all play shots within normal values; the only flagged frames (878–905) are the logo reveal.
- No ceiling-light disc in any frame (camera stays far from the ceiling discs).

## Errors found during production and fixed
1. Read B differed from read A before the decision (X5 timing) → X5's recovery starts at the common decision state.
2. Ball schedule differed before the decision → O1's dribble split at the decision (same ball in both reads).
3. Screener jerk when slowing the roll → roll continues at its real speed.
4. TTS word timings drifted 0.1–0.3 s → local realignment on natural pauses (no extra credits).
5. Floor glow under the rim after the make looked like a light blob → removed.
6. CTA chip sat over the players → moved to the subtitle area (subtitles are hidden at the end).
7. Cut roll → "Now watch": camera jump + threat rings blinked → camera settles on the master frame before the cut and the rings
   continue across the cut (re-rendered frames 300–599).

## Known limits (not fixed)
- X5 hip twist: 1–2 frames (48–53°, threshold 45°) at play 4.93–5.03 s while he shows on the ball; seen in slow motion (~0.3 s).
- Slow motion is needed in the roll/dilemma shots (0.1–0.2x) because the common action lasts 5.5 s and the narration ~12 s.
- "If he stays home" starts ~0.2 s while +3 is still on screen (end of read A).
- Perceptual listening on a phone: PENDING (no listening possible in this environment; technical audio checks passed).
- Silent-comprehension test: checked by reading the frames without audio (titles + labels tell both reads); not tested with real viewers.
- test-play 5v5 checks do not apply (the owner asked for exactly 3 v 3).
