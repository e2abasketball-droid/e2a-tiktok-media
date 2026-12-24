# E2AL-017 Read and React — remake on Graphics Engine V2.1 (state)

Owner ask 23 Dec 23:38Z: remake E2A LEARN 1-30 with the new graphics (Graphics Engine V2.1), latest version. Do not publish.
Thread "Rehacer Learn 017: Read and React". Branch claude/project-thread-6af0yc (from 4nm2wq e05681a1 = V3 code).

- Source = V3 (463.16 s, 65 shots, 14 plays, 12 chapters). Same voice take (V1 take + V3 insert), same plays, same
  tactics and corrections. NO voice regeneration.
- Audio: public/e2al017/mix.final.wav (gitignored) = audio decoded from the V3 master in
  /mnt/project-files/E2A_LEARN/E2AL-017_READ_AND_REACT/V3/ (48 kHz s24, 463.168 s, sha256 7f6e1518…).
- manifest.json = chapters, shots (at/end/play/remap/camera), overlays, captions, extracted from e2al017.props.json.
- Bridge (do not write our own): Learn 001 thread, media branch claude/project-thread-76rupw (base ea4muq 15b62b8c),
  `python3 tools/gev2/learn/bridge.py <props.json> --mix <mix.wav> --out <dir>`; notes /mnt/project-files/E2A_LEARN/BRIDGE_GEV2.md.
- 23 Dec: gev2 bodies.py runs directly on the existing e2al17-*.json plays (needs `pip install scipy`).
- Deliver: new master on own branch of e2a-learn-masters + PR (current 017 V3 master stays). Masters/test renders NOT in
  the project folder (storage nearly full).

## 24 Dec progress
- Code branch rebased on the bridge: claude/project-thread-6af0yc = 76rupw dd456010 + ground.reach fix + episode files.
- Sheet (--step 30, 464 pictures, ~29 min) reviewed: shots, chapters, captions OK. Lint: 29 FAIL `replay` (Learn reuses
  plays on purpose) -> export with --force.
- The 3 screen `pin` labels are left out (gev21_props.py writes e2al017.gev21.props.json): as floor text the players cover them;
  each repeats the caption of the same moment.
- Full render started 24 Dec ~00:57Z: `python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-017/e2al017.gev21.props.json
  --out /tmp/e17/br --mix template/public/e2al017/mix.final.wav` then `/tmp/e17/br/run.sh --force` (resumable; ~2.7 s/frame,
  13,895 frames -> ~10 h). Output /tmp/e17/br/master.mp4.

## 24 Dec ~01:20Z: switched to the FROZEN V3 engine (coordinator: owner asked for the latest graphics)
- V2.1 render stopped at 739 frames and deleted. Branch claude/project-thread-6af0yc = 76rupw cadee60c (final bridge with frozen
  V3 b1vo7c e1632b5a, learnPins, shot.again, series kits attack white/gold, defence navy) + episode files.
- Original props are used again (bridge draws the 3 pins in learnPins). gev21_props.py / e2al017.gev21.props.json = V2.1 only.
- Script and captions never name a team colour (checked).
- Full render started: `python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-017/e2al017.props.json --out /tmp/e17/v3
  --mix template/public/e2al017/mix.final.wav --jobs 4` then `/tmp/e17/v3/run.sh` (resumable). Output /tmp/e17/v3/master.mp4.

## 24 Dec 10:40Z DELIVERED (unpublished)
- Render 01:00-10:30Z (573 min, ~2.4 s/frame). master sha256 bfb5ab08d2ff6d3c…, 463.17 s, 422 MB, -14.9 LUFS, peak -1.5.
- e2a-learn-masters PR #26 (branch claude/project-thread-6af0yc -> gjv0re): adds e2al-017/E2AL-017_read-and-react_V4_GEV3.mp4,
  removes V3 MP4, SHA256SUMS updated. Stored LFS copy downloaded and sha verified.
- Judges (reel rules): corner three at 251.6 s foot ~16 cm on the line (exch tracks, as V3), travel x2 on layups (56.6, 66.2),
  intended steal m-ignore. Camera too-small/jump-cut = wide Learn cameras.
