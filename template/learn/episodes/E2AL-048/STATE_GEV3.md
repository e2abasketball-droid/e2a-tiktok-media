# E2AL-048 V3 — remake on Graphics Engine V3 (Learn bridge), 25 Dec 2026

Owner 25 Dec 00:48Z: remake Learn 031-060 on the new engine and fix errors. Base = V2 (branch claude/project-thread-0gsrk5 fbbd1ab8).

- Audio: rebuilt with `_audio.sh` from the ONE Nathaniel take (ElevenLabs generation G2NVDgVxelHiVrV7QFgZ, downloaded, 0 cr) in a
  worktree of 0gsrk5: every tracked file came out identical (fit words, curve, voice-dynamics report), 357.322 s, -14.5 LUFS.
  mix.final.wav is not committed (public/ is gitignored).
- FIX (tactical, V1/V2 error): attackers stood with their feet ON the three-point line in 13 of 17 plays: the left corner
  LC (-6.6, 1.55) = exactly on the corner line (6.6), stagger O3 (-6.55, 1.6), backdoor clear-out corner (6.55, 1.75), and the
  stagger reset / game-2 late contested THREE from (-4.5, 6.75) (d 6.86 m, feet on the arc). Now LC/corners (∓6.95, 1.4/1.45),
  reset (-4.75, 7.0). Foul play: the held V-cut stops 0.2 m inside the arc instead of on it.
  Audit script: line_audit (players standing < 0.2 m from the line), result only tl-pd/tl-nohelp O1 dribbling 0.16 m behind
  the arc at the top (E2AL-022 geometry, left as is).
- plays.py regenerated in the 0gsrk5 worktree (it imports learn/lib/denial.py and E2AL-022/plays.py from that branch), then
  `_gen-e2al048.py --voice e2al048/voice.wav --music e2al048/music.mp3`: duration 357.322 s, every cut and `at` identical,
  learn[] identical, one remap changed (g2 shot 59: +0.04 s). validate_man 206/208 (2 = taught mistakes, as V2),
  three_sec 0 streaks > 3 s, test-play 223/223. Reports learn/qc/E2AL-048-V3/.
- Bridge gap fixed here: ov3 types lane (4), openLane (8), vision (5) were silently dropped; now ported in
  template/src/gev2/learn/ov3.ts (same args as rules3d.tsx / telestration3d-bp.tsx).
- Run: `python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-048/e2al048.props.json --out /tmp/e48/run --mix <mix.final.wav>`
  then `/tmp/e48/run/run.sh --segment 600 --budget 1500` (sheet first with --step 30).

## Delivered 25 Dec 09:30Z (UNPUBLISHED)
- Render 01:30-09:20Z (cloud, ~2 s/frame, 470 min), 10,720 frames, joins OK, 0 black.
- GOTCHA: run.sh muxes the MONO mix as mono AAC: ffmpeg's aac encoder overshoots to +1.5 dBFS sample / +3.2 dBTP on this mix.
  Remuxed by hand with `-ac 2 -c:a aac -b:a 320k`: -14.5 LUFS, TP -4.3 dBTP (dual mono keeps the loudness).
- Master sha256 958f3806337297eeb0844e3941fcc34e54a24265577dcc12b73d5b7e91257ba9 (429 MB), e2a-learn-masters PR #43
  (branch claude/project-thread-i76yrc -> claude/project-thread-gjv0re), fresh LFS download verified.
