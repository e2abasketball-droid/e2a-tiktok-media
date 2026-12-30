# E2AL-007 European Spacing Principles — remake on Graphics Engine V2.1/V3 (thread "Rehacer Learn 007: spacing europeo")

Owner ask 23 Dec 23:38Z: remake E2A LEARN 1-30 with the new graphics, latest version. 007 latest = V4 (16 Dec, media d86e379).
Same lesson, same voice take, same plays/corrections; new picture only. NOT published. Voice NEVER regenerated.

## Source (this branch = 41dscu 3f12334 + this file)
- Props for the bridge: `template/learn/episodes/E2AL-007/e2al007.props.json` (V4, 66 shots, 482.87 s, 10 chapters; cuts in e2al007.meta.json).
- Mix (lossless, rebuilt 23 Dec from the two takes, NOT regenerated): from template/
  1. takes downloaded from ElevenLabs (orig gen ccZ2mbpIM8U1mM5IlInt flow aTR7yiTAHTv89P7iGuAd; patch gen pNz3NbvMORbNNjEfkbby flow vxVGrWGpuGfkjEHwK30J)
     -> public/e2al007/take-raw.mp3 (482.90 s file) and patch-v4.mp3
  2. `python3 learn/episodes/E2AL-007/_voice_v4.py` (950/950 words, splice remnants 0)
  3. voice-dynamics with the committed public/e2al007/music.mp3 (do NOT regenerate music) + alimiter -2 dB -> public/e2al007/mix.final.wav
  Result: -14.8 LUFS, sha256 c5d94bde…4c5d; correlation with committed V4 mix.final.m4a 0.99997 at lag 0 (= V4 audio).
- Bridge (Learn 001 thread): `python3 tools/gev2/learn/bridge.py <props.json> --mix <mix.wav> --out <dir>`, branch claude/project-thread-76rupw (pending commit).

## State
- 23 Dec 23:55Z: source + mix ready; waiting for bridge commit. V3 engine freeze planned ~01:15-05:00Z.
- 24 Dec 00:10Z: bridge dd456010 (branch 76rupw) on e2al007.props.json -> /tmp/e007 (66/66 shots, all 11 ov3 types mapped; shot.screen `pin` x4 not drawn yet). Bodies 35 plays: overlaps in crowd 13 fr, m-cutlane 6, mid-extra 15, mid-x5 12.
- Export needs NODE_OPTIONS=--max-old-space-size=10240 (node heap OOM otherwise) and --force (reel lint FAILs "replay without a mark" x18 = Learn re-shows by design).
- 00:45Z sheet (step 30, 483 pics, ~3 s/pic) reviewed OK. 00:50Z full film launched on V2.1 (`NODE_OPTIONS=... bash /tmp/e007/run.sh --force`, resumable: re-run the same command; frames in /tmp/e007/video.mp4.frames). V3 frozen 3c45fd8 at 00:30Z = candidate, bridge not on V3.
- 01:10Z RESTART on V3 frozen (e1632b5) via final bridge (76rupw cadee60c; local checkout 900e1c7): pins drawn, shot.again set (no --force), NODE_OPTIONS in run.sh. Overlap frames all plays 46 -> 10 (g1 1, m-cutlane 7, mid-extra 2). Film: `bash /tmp/e007/run.sh` (resumable), ~2 s/frame, ETA ~09:00Z. V2.1 film stopped at 726 frames (discarded); V2.1 sheet kept /tmp/e007-v21/sheet_step30.mp4.
- 24 Dec 11:25Z DONE: V5 master (V3 engine) 482.87 s, 14,486 fr, sha256 86212cff…1690, -14.9 LUFS / TP -1.5, audio corr 0.99998 vs V4 mix. e2a-learn-masters branch claude/project-thread-bm13zt, PR #28 -> gjv0re (fresh-download sha verified). Not published.

## V6 (28 Dec 2026): the owner's deep revision of 12 points, DELIVERED
- Plays: plays.py V6 + tools/hand_rule.py apply + `react()` / REACT_AUTO (off-ball defenders react to passes, rules gate §08). Voice: `_voice_v6.py` (patch take v6: 13 lines, real STT exact). Audio: `_audio_v6.sh`. Gate exceptions: `rules_context.json`.
- Render: bridge 900e1c7 → /tmp/e007v6b (full film in the cloud, 10 h; Surface tail inputs on masters branch surface/e2al007-v6-inputs, the tail itself never arrived).
- Master V6 sha256 76ad951a…ca07a01, 556.07 s, −14.8 LUFS, TP −1.6 dBTP (AAC with -aac_tns 0). e2a-learn-masters PR #80 MERGED into gjv0re (V5 MP4 removed). Not published.

## V7 (owner revision 29 Dec 13:28Z) — delivered 30 Dec 01:35Z
- Changes: SLOT_BL O3 (5.8, 6.45) (wider ball-side 45; bl-empty: O3 drifts up as the corner lifts); new pr variant `short` → `e2al7-pr-short` (O5 short roll, X4 helps, bounce drop-off to O4, layup) used by 08-dunker with line 79; line 78 = mistakes chapter intro (cut ch9 = CH(78)); g2 `great` = corner catch and shoot (line 76 out of `order_v7`); g3 on `HIGH_L7` (PnR +1.2 m in x).
- plays.py defines `baseline()` TWICE: the second definition is the live one; keep both in sync.
- Voice: take v7 (public/e2al007/patch-v7.mp3, gen xBXv0nqTdO3vUHnWkhkK, flow 75hd1UqYT5T4xxuioKvG, 122 cr), `_voice_v7.py`, `_audio_v7.sh`, `curve_v7.json`.
- Render /tmp/e007v7 (bridge, 16,964 frames, ~11 h incl. previews); mux without -shortest, `-aac_tns 0`. Master sha 0700796c…9c006544, 565.48 s, −14.8 LUFS, TP −1.6. STT clip media/qc/e2al007-v7-stt.mp3 exact (147 cr).
- e2a-learn-masters PR #85 merged into gjv0re (V6 MP4 removed).
