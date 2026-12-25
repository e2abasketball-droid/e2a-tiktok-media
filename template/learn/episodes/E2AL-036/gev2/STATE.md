# E2AL-036 V3 — Breaking Half-Court Traps on Graphics Engine V3 (Learn bridge)

Owner 25 Dec 2026 00:48Z: remake the Learn videos not yet on the new engine, fixing errors. Thread "Rehacer Learn 036".

- Base: V2 (13 Dec, QA C-036-1..4) episode files from media branch claude/project-thread-5hcidt (e0577738 + dc88fe0f):
  props, plays e2al36-*, hctrap/trap131/manpress libs, audio files. Bridge: claude/project-thread-76rupw 2323892a.
- Audio: SAME Nathaniel take (never regenerate). `python3 learn/episodes/E2AL-036/_voice.py` + voice-dynamics with the
  committed music.mp3 (the e2a_music step of _audio.sh skipped) = report identical to V2: 356.715 s, -14.9 LUFS, TP -1.5.
  Master audio chain = _finish.sh (+0.9 dB, 4x limiter, AAC 320k), muxed by hand, not run.sh's plain mux.
- Props: `python3 learn/episodes/E2AL-036/gev2/fix.py` -> e2al036.gev2.props.json (V2 props + F-1..F-4, see fix.py).
- Engine additions: ov3 `floorLine` (old rules3d sideline/baseline/centre-line highlight, 16 items; the bridge had none);
  floorText plate from 059 (aa90ccef, floorLayer.ts + ov3.ts hunks).
- Run: `python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-036/gev2/e2al036.gev2.props.json --out /tmp/e036
  --mix template/public/e2al036/mix.final.wav` (bodies ~70 s per play, 26 plays) then `/tmp/e036/run.sh` (--step 30 = sheet).
- Checks: lint 0 FAIL (41 replay WARN, approved lesson replays); shots 7.0-8.3 m from the rim; layups 2 steps after the
  pick-up (c8-short, g1-avoid); only attacker parked near the 3-pt line = the trapped ball handler in the deep corner
  (c1-corner, g3-corner, m1-corner: a trap, not a shot); no tether / pressLine / freeze items in this episode.
