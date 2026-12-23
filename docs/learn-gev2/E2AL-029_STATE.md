# E2AL-029 Screening Against Zone Defense — remake on Graphics Engine (gev2)

Owner ask 23 Dec 2026 23:38Z: remake E2A LEARN 1–30 with the new graphics, latest version. This branch = 029 only.

- Base: bridge branch claude/project-thread-76rupw (dd456010). Episode files copied unchanged from V2 (claude/project-thread-wkn85z @ 4edcca50):
  template/learn/episodes/E2AL-029/ (props, plays, script, words, curve) + template/public/e2al029/{take-raw.mp3,music.mp3}.
- Audio: SAME Nathaniel take, never regenerated. mix.final.wav rebuilt with _voice.py + voice-dynamics (committed music.mp3, not
  regenerated): voice-dynamics report identical to the committed V2 one; −14.3 LUFS. Equals the V1/V2 master chain. Not in git (large).
  Rebuild: from template/: python3 learn/episodes/E2AL-029/_voice.py, then the voice-dynamics + ffmpeg lines of _audio.sh (skip e2a_music.py).
- Duration 355.84 s (10,676 frames @30). Chapters: see e2al029.meta.json cuts.
- Bridge: python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-029/e2al029.props.json --mix template/public/e2al029/mix.final.wav --out /tmp/e2al29g
- Status: (updated below)
