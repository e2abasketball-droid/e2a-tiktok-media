# E2AL-005 Diamond Press · remake on Graphics Engine V2.1/V3 (thread "Rehacer Learn 005: Diamond Press")

Owner ask 23 Dec 23:38Z: remake E2A LEARN 001-30 with the new graphics (latest version). One thread per video.
Reading: same lesson, same voice take (V5 mix, never regenerate), same tactics and corrections; new picture. Do not publish.

## Source (V5)
- Code: media branch claude/project-thread-pey6ua 2c22d79d; episode folder template/learn/episodes/E2AL-005 (copied here).
- Master V5: e2a-learn-masters e2al-005/E2AL-005_Diamond-Press_16x9_1080p_master_V5.mp4 (sha 5968e3ca…), 503.133 s, 15,094 fr.
- gev2/v5-manifest.json: 62 shots (at/end/play/remap/cameras/overlay types), 10 chapters, learn layer (121 items).

## Engine
- Base: claude/project-thread-ea4muq 15b62b8c (V2.1 + first V3 bits). Bridge Learn -> gev2 comes from the 001 thread
  (branch claude/project-thread-76rupw, tools/gev2/learn/bridge.py <props.json> --mix <mix.wav> --out <dir>).
- FULL COURT (this branch): Arena opt-in `farBasket` (second basket turned round the centre spot, still net, same clock;
  two end boards behind the far endline at y 30.75) + Court.tsx light pool follows players over the whole court (clamp y 0..28).
  Use: overrides {"arena": {"farBasket": true}}. Test still: bodies.py on e2al5-trap1 works on the old play JSON (31 s, final ball errors 0, 4 overlap frames).
- Open for full court: DOF of tacticalV21 blurs the far ends of a 35 m camera (Learn needs focus off / wide range); far end has no photographers/tunnels (near end only).

## Status (24 Dec 00:30Z)
- [x] full-court check + far basket (8366adfa) + full-court floor canvas (65652c44)
- [x] bridge 76rupw dd456010 merged; whole-episode sheet (--step 60, 252 frames) OK: cameras/timing/2D layer match V5
- Bridge run: python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-005/e2al005.props.json --out /tmp/e005 --mix /tmp/e2al5/mix.final.wav
  --no-bodies --anim /tmp/gev2u/anim --overrides '{"again": "E2A Learn V5 lesson: the same play is shown again on purpose (roles, mistakes, game possessions), each with its own badge"}'
  (without `again` the reel replay lint FAILs 35 shots and stops the export)
- Measured 2.5-5 s/frame on this episode (cloud, 4 cores) -> full 15,094 fr ~ 10-15 h.
- Waiting: pins (79)/freeze/rewind in the bridge (001), V3 decision ~05:00Z. Then full render, QC, mux V5 AAC (stream copy), masters PR.
