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
- 24 Dec 00:15Z: bridge dd456010 OK end to end. Full edit built (52/52 shots, 10,675 frames), bodies for all 15 plays in /tmp/e2al29g/full_anim
  (rebuild = rerun the bridge command with --anim). Test sheet ch5–6 OK. NOT mapped yet: shot.screen pin x54 (player labels, essential),
  ov3 respMap x1 → asked the 001 bridge thread. Full render waits for pins (+ V3 freeze ~05:00Z). Measured ~1.6 s/frame film → ~4.7 h.
- 24 Dec 01:45Z: merged bridge 9e5b9d58 (includes FINAL cadee60c: V3 engine frozen, pins, respMap). Bodies re-baked in V3 (/tmp/e2al29g/anim3),
  edit rebuilt (all ov3 mapped, 0 skipped), sheet 24 frames OK, no team colour named in voice/labels. FULL RENDER started 01:47Z:
  /tmp/e2al29g/full/run.sh (frames kept in video.mp4.frames; rerun run.sh to resume), ~1.8 s/frame → ~5.4 h.
- 24 Dec 09:20Z: DONE. Master V3 (gev2) 10,675 fr, 279 MB, −14.4 LUFS, TP −1.6, sha256 e26ad514…1affa, verified by fresh LFS download.
  e2a-learn-masters PR #20 (claude/project-thread-8r06y1 → gjv0re), e2al-029/..._master_V3.mp4. Unpublished, awaiting owner.
