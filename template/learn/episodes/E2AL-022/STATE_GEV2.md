# E2AL-022 · remake on Graphics Engine V2.1/V3 (23 Dec 2026)

Owner ask (23 Dec 23:38Z): remake E2A LEARN 001–030 with the new graphics, one thread per video. This branch = 022.

- Source = V2 (branch claude/project-thread-wyw78d 797a2787): same lesson, plays, corrections, voice take. No new voice.
- Audio rebuilt here from the ONE take (`public/e2al022/take-raw.mp3`) with `_audio.sh`: 355.832 s, −14.2 LUFS, LRA 6.2,
  `mix.final.wav` sha256 6b6ddeac…2b49. Pipeline is deterministic: fit words / voice-fit unchanged, props regenerate identical.
  (V2 master itself is only on Surface-Alfred Downloads; not needed.)
- Props for the bridge: `e2al022.props.json` (42 shots, 15 plays, 90 learn segments, 13 chapters, 10,675 frames).
- Bridge (Learn 001 thread): `python3 tools/gev2/learn/bridge.py <props.json> --mix <mix.wav> --out <dir>`, branch
  claude/project-thread-76rupw. Waiting for its commit.
- Deliver: new master to e2a-learn-masters on branch claude/project-thread-1dnphm, PR for the owner. Not published.

## Log
- 23 Dec 23:55Z: audio + props ready, waiting for the bridge.
- 24 Dec 00:50Z: branch reset onto the bridge (claude/project-thread-76rupw dd456010) + E2AL-022 inputs copied from wyw78d.
  Bridge OK on 42/42 shots, 15 plays (bodies 7.5 min). Added: E2ALearn `pin` (ov3 + shot.screen, 68 calls) -> gev2 words in the
  scene (vfx/labels.ts, opt-in `minPx`, 20 px of 1080 = 36 px on 1920). Export needs `--force`: the reel `replay` lint flags the
  Learn teaching repeats (22 FAIL), not a defect of a Learn. Measured 1.7-3.3 s/frame on 4 cores.
  Run: python3 tools/gev2/learn/bridge.py <props> --out /tmp/e022/out --mix <mix.final.wav>; /tmp/e022/out/run.sh --force
- 24 Dec 00:55Z: bridge FINAL cadee60c (engine V3 frozen 00:30Z, pins in layer learnPins, shot.again, series kits whiteGold/navy).
  Branch rebuilt on cadee60c + 022 inputs; my labels/minPx pin port dropped (series must look the same). The V2.1 film started at
  00:23Z was stopped at 853 frames (superseded by V3). No colour words in the voice or on screen ('white' is only a tone value).
- 24 Dec 07:40Z: V3 master DONE (render 01:10-07:35Z, 1.6-1.9 s/frame). run.sh `-shortest` dropped the last video frame: final remux
  without it (10,675 frames). sha256 b8d6fdd9…7c17, -14.3 LUFS, TP -1.9. Masters PR #8 (branch claude/project-thread-1dnphm), fresh-clone sha OK.
