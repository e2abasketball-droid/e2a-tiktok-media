# E2AL-040 The Triangle-and-Two Defense · V3 = V2 lesson on Graphics Engine V3 (Learn bridge)

Owner 25 Dec 2026 00:48Z: remake E2A Learn 031-060 with the new engine and fix the errors found. Thread "Rehacer Learn 040".

- Branch base: learn bridge claude/project-thread-76rupw 2323892a + ov3 `tether` (from E2AL-042 3b000645).
- Source of the lesson: V2 branch claude/project-thread-x5wp2q d073309f (learn/lib tri2/boxone/validate_tri live there; run
  plays.py / _gen-e2al040.py / validators in a checkout of x5wp2q with this folder's ../E2AL-040 files copied in).
- Voice: the ONE Nathaniel take (ElevenLabs flow BFREWzJaaRIi6oKa0Bat, generation WnO67jJgmF7renNcp9ZW, sha256 44045839...),
  downloaded again from ElevenLabs (0 cr); `_audio.sh` rebuilds mix.final.wav deterministically (358.933 s, same cuts as V2).
- Fixes V3 (plays.py):
  1. corner spot sx 6.70 -> 6.95 (feet stood ON the 3-pt line, 0.10 m margin): ALIGN O4, rot relocation, skip/m-weak R corner.
  2. offswitch / game 2: O1 "fades to the corner" ended at (6.4, 1.6), 0.20 m INSIDE the arc -> (6.95, 1.4).
  3. bscreen / m-comm: O1 stopped after the ball screen at (3.0, 7.6), on the arc for ~5 s -> (3.15, 7.9) (+0.32 m).
  4. m-balance: X3 closeout spot (-6.0, 2.1) -> (-6.2, 2.25) (with the wider corner the lob lane passed 0.52 m from X3).
  Edit cuts, captions, panels and audio identical to V2 (props shots differ only in play-time end values).
- Checks (25 plays): validate_tri 477/480 (the 3 taught mistakes, as V2), validate.py 264/264 (3-sec, apex), test-play 436/436,
  ball_contact 0 CONTACT/INTERCEPT, ballgrip 0, ballhandling 0; open threes 2.4-4.5 m from nearest defender, contested ~1.0 m.
- Render: python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-040-gev2/e2al040.props.json --out /tmp/e40/out
  --mix template/public/e2al040/mix.final.wav ; /tmp/e40/out/run.sh --segment 100 --budget 1500 (10,768 frames).
- DELIVERED 25 Dec ~09:05Z, UNPUBLISHED: e2a-learn-masters PR #41 (claude/project-thread-jpqvbl -> gjv0re), master
  E2AL-040_The-Triangle-and-Two-Defense_16x9_1080p_master_V3_GEV3.mp4, sha256 6427b4f3...5e85f84 (after the layup fix), 10,768 frames, -14.5 LUFS, peak -2.0.
  Render: two queues (run.sh + a second exporter with GEV2_LOCK=/tmp/gev2/render2.lock --range 5400-10767 on the same frames dir),
  ~0.75 frame/s together. The container stops when the thread idles: keep a foreground turn watching a long render.
- Layup travel fix (fix_layup_steps.py, post-pass after plays.py): overload and m-post O5 took 3 plants after a standing post catch; one power dribble after the catch -> 1 plant after the pick-up. Re-baked 2 plays, rendered shots 08-ovl / 11-4a via --range into new dirs, copied in, deleted frames.sha1.json, run.sh --keep = encode only (a plain --keep after the re-bake wiped all frames: keep a cp -al backup).
