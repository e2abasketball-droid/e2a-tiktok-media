# E2AL-008 "How to Attack a 3-2 Zone" — remake on Graphics Engine (state)

Thread "Rehacer Learn 008: ataque zona 3-2" (23 Dec 2026). Owner ask: remake Learn 001–030 with the new graphics, one thread per video.
Nothing published. The current master (V5) is NOT replaced or deleted: the new master goes to masters repo branch
`claude/project-thread-ecksos` + PR for the owner.

## Source of truth (same lesson, same voice, same tactics)
- Latest version = V5 = V4 picture (media branch `claude/project-thread-kqhmp7` @ 5f612e60, commit 506cb659) + audio-only dropout fix (21 Dec).
- Props (input of the bridge): `template/learn/episodes/E2AL-008/e2al008.props.json` on kqhmp7 — 72 shots, 28 plays embedded, learn[] overlays,
  meta duration 469.707 s, 11 chapters + summary (chapters in /mnt/project-files/E2A_LEARN/E2AL-008_ATTACK_3-2_ZONE/V4/E2AL-008_description_and_chapters_V4.md).
- Mix: decode the V5 master audio (never regenerate voice, 0 credits):
  `ffmpeg -i .../V5/E2AL-008_How-to-Attack-a-3-2-Zone_16x9_1080p_master_V5.mp4 -vn -c:a pcm_s24le -ar 48000 mix.final.wav` (469.717 s).

## Engine
- Bridge Learn 16:9 → gev2 is built by the Learn 001 thread: branch `claude/project-thread-76rupw` (base ea4muq 15b62b8c),
  `python3 tools/gev2/learn/bridge.py <props.json> --mix <mix.wav> --out <dir>`; status in /mnt/project-files/E2A_LEARN/BRIDGE_GEV2.md.
- Graphics Engine V3 (branch b1vo7c) may freeze ~05:00 UTC 24 Dec: full-length render on V3 only if ready and better.

## Log
- 24 Dec 11:10Z: DONE. V6 master (14,092 fr, V5 AAC stream copied bit-identical, sha256 d3b5e017…b8f2) in masters PR #27 (head ecksos -> gjv0re). Contact sheet /mnt/project-files/E2A_LEARN/E2AL-008_ATTACK_3-2_ZONE/V6_GEV3/contact_V6.jpg. Render took 9.5 h at ~2 s/frame (cloud).
- 24 Dec 00:55Z: merged final bridge cadee60c (engine V3 frozen 00:30Z, learnPins, PIVOT LOCK, replay=WARN). Re-baking 28 plays on V3, then full render (~1.9 s/frame, ~7.5 h). Resume: rerun /tmp/e008/run.sh (frames resume); if /tmp lost, rerun bridge.py (command in this file).
- 23 Dec 23:55Z: inputs located and verified; waiting for the bridge commit.
- 24 Dec 00:05Z: V4/V5 episode folder (props, plays.py, words, meta) copied from kqhmp7 into this branch (the engine branch had the OLD V2 props of 008); E2ALearn.tsx SYS-4/SYS-5 caption/diagram fixes (13 Dec) brought over too.
