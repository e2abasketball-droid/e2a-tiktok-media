# E2A × OSE BARCELONA — Video 02 "CAN YOUR TEAM HANDLE EUROPE?" (27 Dec 2026)

Code only (public repo): no footage, frames, voices, music or player data. Deliverables live in the project's private folder
`E2A_X_OSE_VIDEO02_CAN_YOUR_TEAM_HANDLE_EUROPE/`. Work dir `/tmp/ose6` is ephemeral.

- `scripts/vclean.py`: founder voice restoration (declip, HPF, onset-protected late-reverb suppression soft/medium/advanced,
  EQ, de-ess, gentle comp, -20 LUFS reference). Medium used in both versions.
- `scripts/tl.py`: shot lists. A = Cinematic Documentary 38.0 s (20 shots, whole narrator take continuous at reel 7.35);
  B = High Retention 31.0 s (18 shots, narrator cut only in natural silences, split screen b05 via `split_b05.py`).
- `scripts/build.py A|B`: graded 1080x1920/30p shots (full->limited range, gentle S-curve, warm parquet, restrained saturation).
- `scripts/mix.py A|B voice|final`: voice bus + words, downbeat music re-edit of the original ElevenLabs score, real court
  ambience from the action shots, ducking 13 dB under the narrator / 18 dB under the founders + voice-band carve,
  E2A SFX library events (`config/events_*.json` -> `tools/audio/e2a_sound_events.py`, gate `e2a_audio_gate.py`),
  master -14 LUFS / TP -1.6 dBTP (4x oversampled limiter).
- `scripts/gfx.py A|B [nosubs] [nomusic]`: titles (Anton), subtitles (Inter ExtraBold, white + gold key words, phrase groups
  timed on the real voice), E2A × OSE lockup (official logos, unmodified), end card, composited over the picture.
- Narrator: Nathaniel (eleven_v4), ONE take, flow zyUdlOhaigMLDcurbnOJ gen H1gFOsVVujtnZiKpHiDx. Never regenerate.
