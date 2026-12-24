# E2AL-018 The Run and Jump Press · remake on Graphics Engine V2.1/V3 (state)

Thread "Rehacer Learn 018: Run and Jump" (23 Dec 2026). Nothing published. Current master (V4) is not replaced or deleted.

## Sources (do not regenerate the voice)
- Lesson = V4: picture of V2 (media branch claude/project-thread-0wirph 568453cb) + audio of V3 outro fix + V4 dropout fill.
- Props for the bridge: `template/learn/episodes/E2AL-018/e2al018.props.json` on 0wirph (12 plays e2al18-*, 58 shots, 83 learn overlays, 335.2 s).
  Plays: `python3 template/learn/episodes/E2AL-018/plays.py` -> template/tactical/plays/e2al18-*.json (already committed on 0wirph).
- Final mix: decoded from the V4 master (AAC 48 k mono), -14.8 LUFS, TP -1.2. Copy:
  /mnt/project-files/E2A_LEARN/E2AL-018_RUN_AND_JUMP_PRESS/V5_GEV2/E2AL-018_mix_V4.flac (16-bit, sha256 0d2f5dd3...3980).

## Full court
- Play frame: offence attacks the rim at (0, 1.575); inbounds from behind y = 28 (y up to ~28.9 out of bounds). Plays carry `farBasket`.
- Camera targets y 3.9 .. 24.5, orbit distance 10.4 .. 39 m (wide sideline shots of the whole court).
- gev2: floor shader and arena bowl already cover 28 x 15 m; only ONE basket (near). Second basket = opt-in by the 005 thread, absorbed by the
  Learn bridge (thread 001, branch claude/project-thread-76rupw, `tools/gev2/learn/bridge.py <props> --mix <wav> --out <dir>`).

## Next
1. Wait for the bridge commit; draft render of a few shots (hook 00, 05-jump, 09-long, 13-end) and compare with V2 stills.
2. Full render in the cloud (on V3 if frozen and better), QC: white subtitles, -14 LUFS, no ball-bounce sound, outro = 001 standard (already in the mix).
3. Master to e2a-learn-masters on branch claude/project-thread-acp622 + PR (never touch the current 018 V4 there).

## 24 Dec 00:55Z
- Bridge head used: claude/project-thread-76rupw ddd9a4f8 (pins, again, full-court floor from 011, pivot lock). My floor commit 6e5994c3 is superseded by 011's setFloorWindow.
- Bodies of the 12 plays baked with pivot lock: all clean except e2al18-recover (X1/X2 feet touch 9 cm at play t 4.2 s, 4 frames).
- Whole-episode sheet (1 fps) and a 2:04-2:41 test piece checked against V4: chapters, captions, pins, overlays, second basket OK.
- Command: python3 tools/gev2/learn/bridge.py <0wirph props> --out /home/user/e018/out2 --mix <mix wav> --jobs 4; out2/run.sh (film) -> master.mp4.
- Next: full render on V3 if frozen and merged with the bridge, else V2.1.

## 24 Dec 10:20Z DELIVERED (unpublished, awaiting owner)
- Full render on bridge cadee60c (V3 frozen), /home/user/e018/out3, 410 min of render across 3 container restarts (resumable frames).
- Master V5: e2a-learn-masters branch claude/project-thread-acp622, e2al-018/E2AL-018_The-Run-and-Jump-Press_16x9_1080p_master_V5_GEV3.mp4,
  sha256 1c9b425b593bb802a39b3cb4004e7f397a054dd1cae24048922cf0d713c3767b (fresh-clone verified). PR #25 into gjv0re. V4 kept.
- QC: -14.8 LUFS / TP -1.2, flash PASS, 0 isolated broken frames, 10056 frames. Mux without -shortest (run.sh's -shortest dropped 3 frames).
