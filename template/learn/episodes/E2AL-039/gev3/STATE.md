# E2AL-039 V3 = V2 redrawn on Graphics Engine V3 (Learn bridge) + error fixes

Owner 25 Dec 2026 00:48Z: remake every E2A Learn video not yet on the new engine and fix its errors. Thread "Rehacer Learn 039".

- Base: bridge branch claude/project-thread-76rupw @ 2323892a (frozen engine V3 + learnPins + mux without -shortest)
  + episode files of V2 (claude/project-thread-b520pa @ 18b18ce1, master V2 sha 92472274…).
- Audio: SAME take and mix as V2. Rebuilt in the cloud from the original take
  (/mnt/project-files/E2A_LEARN/E2AL-039_ZONE_OVERLOAD_OFFENSE/source/E2AL-039_nathaniel_take.mp3 -> template/public/e2al039/take-raw.mp3,
  not committed) with `_audio.sh` (gen step replaced by the committed meta): fit words byte-identical, voice-dynamics report identical,
  mix.final.wav -14.3 LUFS, 361.970 s. 0 credits.
- Fixes (gev3/patch_props.py -> gev3/e2al039.gev3.props.json): corners 6.85 -> 6.95; o32 travel + layup under the rim;
  hilo travel + ball into the board; tight pass SNAP. tools/gev2/ball/validate.py: 18/18 plays 0 ERROR (before: hilo, o32, tight).
- Bridge: `python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-039/gev3/e2al039.gev3.props.json --out /tmp/e39b --mix template/public/e2al039/mix.final.wav`
  62/62 shots, all ov3 types mapped (no tether), shot.screen = 75 pins only. 10,859 frames.
- Sheet review (one frame per second, 362 frames): floor labels (respMap) cut off or under players at 0:05, 0:48, 2:52, 3:16, 3:19,
  summary -> patch 5 (gold labels beyond the arc, long labels toward the middle; test stills OK). Corner openSpace marks follow 6.95.
- Full film: `/tmp/e39b/run.sh` (mux without -shortest), started 25 Dec ~01:40Z, frames in /tmp/e39b/video.mp4.frames (resumable).

## Delivered (25 Dec 09:40Z)
- Full film /tmp/e39b (10,859 frames, joins OK, ~1.9 s/frame; survived 2 environment restarts via resume).
- Master sha256 d6e8d420f219899deb0c968fb768bc97b7de17b066b02d62b9f000146e985437, 6:02, −14.3 LUFS, TP −1.6, no black, only the outro card still.
- e2a-learn-masters PR #44 (claude/project-thread-preneo -> claude/project-thread-gjv0re), LFS copy verified. Unpublished, awaiting owner.
- Extra checks from the shared log: no name/freeze/floorText items; 0 same-player pin overlaps; layups o32/hilo/o131/p1 take <= 2 steps after the pick-up.
