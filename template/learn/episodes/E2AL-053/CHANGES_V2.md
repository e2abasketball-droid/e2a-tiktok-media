# E2AL-053 V2 · The 2-3 Matchup Zone Defense · corrections (13 Dec 2026)

Owner audit prompts C-053-1..4 (V1 master sha256 bf8dab5f…, 12,493 frames). Branch claude/project-thread-6updpf from
claude/project-thread-mgxks2 ea4fd0a2 (E2AL-017 V2 shared SYS pieces: playkit pass cap, validate.py 3-sec + apex,
caption_cover, E2ALearn caption bottom 112), which already contains the E2AL-053 episode (c787544).

| Prompt | Fix | Check |
|---|---|---|
| C-053-1 three seconds (P1) | THREE_TWO posts on the outside blocks (±2.75, 2.0); FOUR_ONE post (-2.75, 2.6); twog / hp-good as local copies of the E2AL-024 functions (024 file untouched) with the post outside the lane and the flash ending on the FT line (y 6.1); flash / hilo flashes end at y 6.1-6.3; hilo seal on the block (-2.72, 2.7); bline screen nearer the lane line (1.45) and faster re-post; g2 roller clears the lane | validate.py 3-sec: 9 FAIL → 0 (max streak 2.78 s, bline O5); three_sec_audit 0 streaks > 3.0 s; validate 328/328 |
| C-053-2 high passes (P2) | SYS-2 playkit pass cap (already in the base) applied by regenerating the plays | rendered apex (pass_apex.mts, V3.3 ballV33) V1 max 5.43 m (5 above 3.4) → V2 max 2.78 m |
| C-053-3 cross-reference (P3, SYS-11) | "Lesson twenty-four built the idea." cut from the SAME take (_voice.py DROP: from the line-0 pause cut to the quietest point of the measured silence before "This"; 2.223 s). On screen: THE MATCHUP ZONE DEFENSE while "This is the playbook…" plays; chapter 1 card sub no longer names lesson 24 | duration 416.44 → 414.22 s; voice cut at measured silences (−50 dB check) |
| C-053-4 framing / captions (P4) | CAM_PAINT and CAM_BASE regions reach the top (y 9.3), steeper pitch, bottom safe 0.16 (legend); SYS-7 reading time + SYS-3 caption_cover blocks in the generator (as 017); 2 texts shortened | learn/tools/frame_fit_learn.mts (new, 16:9): V1 438 flagged samples in 10 shots (O1/X1 cut at the bottom, O3 under the legend) → 0 |

Audio: no new voice, 0 ElevenLabs credits. Because a phrase is removed the V1 AAC cannot be stream-copied: the same
chain as V1 (_audio.sh) was re-run on the edited voice (same take, same music generator, voice-dynamics --preserve,
−14 LUFS); curve.json line 1 text updated to match.

Other checks: test-play 571/583 (same as V1; remaining fails are the legacy ball-speed / taught-contested cases), ball contact
0 CONTACT/INTERCEPT, ballgrip 0, ballhandling 0. hilo-bad lob ball-speed 18.4 → 19.5 m/s (same legacy check, already
failing in V1). A-DROPOUT items deferred by the owner.

Render: `W=/tmp/e2al53v2/chunks CONC=4 bash learn/episodes/E2AL-053/_render.sh` then
`W=/tmp/e2al53v2/chunks M=/tmp/e2al53v2/<name>.mp4 O=<delivery>/V2 bash learn/episodes/E2AL-053/_final.sh`.
