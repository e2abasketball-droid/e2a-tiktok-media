# E2AL-053 V3 · The 2-3 Matchup Zone Defense · owner review (20 Dec 2026)

Branch claude/project-thread-a30p93 from the V2 branch claude/project-thread-6updpf (6483a0b8) + the opt-in leg engine
(cherry-picks ff5f5396 v33faceUp, 26a74734 v33legs) + learn/tools/splice_edge_audit.py.

| Owner item | Fix | Check |
|---|---|---|
| 1 · 2:51 legs (left back-line defender = X4, pin-down) | v33legs flag on all 32 plays | leg audit X4 pin-good: V2 FALL + SINK + 2 TWIST + 2 CROSS -> V3 0 |
| 2 · 2:56 legs + read (right back-line defender = X5, baseline screen) | v33legs; bline(): X5 is assigned the runner as soon as he starts, goes low along the baseline AHEAD of him and is on the ball side of the corner ~2 s before the pass (was: reacting when the ball arrived); line 24 re-recorded ("reads the cut early ... beats the runner to the corner") | X5 at (5.1, 1.8) when O4 is still at x 2.3; leg audit X5: 2 FALL / 2 SINK / 2 TWIST / 2 KNEEIN -> 0 |
| 3 · 3:30 high-low | hilo(): X2 stays home on O2 (no fall-behind); X4 high side closes the line; X3 drops into the gap O3-O4 ready to hit the catch; line 29 re-recorded; pins / rings per defender; RULES.md R6 rewritten | tracks: X2 (3.9, 6.0) on O2, X4 (-2.1, 3.4) above O4, X3 (-3.7, 4.6) |
| 4 · 4:40 mistake #1 no voice | the 7 mistakes now all have a spoken fix (new lines 54-60) under THE RIGHT WAY | 926/926 words placed |
| 5 · 4:55 mistake #3 | bad = post seals X4 + X3 stays out -> easy pass inside (line 42 re-recorded); fix = the new high-low (line 56) | rings X4 / X3 / X2 |
| 6 · 5:28 rebounder legs (O4 in mistake #7) | v33legs | O4 FALL + SINK -> 0 |
| 7 · chapter 10 cutting | matchup.py opt-in top_floor: X1-X3 never below y 4.6 off the ball (follow while he crosses the area, hand off, back up), on every correct play with cuts/rotations; line 48 re-recorded ("the top defender goes straight back up") | top-defender depth: g1 X3 1.64 -> 4.36 m, X2 3.23 -> >= 4.6; g2 / pin-good X3 2.19 -> 4.27; stag-good 2.54 -> 3.74 |
| 8 · 5:58 X4 legs (possession 2) | v33legs | X4 g2: FALL / SINK / 4 TWIST -> 0 (2 short CROSS, 1 SINK 0.21) |

Voice: ONE new Nathaniel take for the 11 new/replaced lines (patch_v3.json, eleven_v4, flow=lines, 561 cr, flow
6IJzLOR2iohhOHNQaBCR node eQsK3OZrbQO0TTehEEnT gen mYTOGHLnyuHaJDPOxAkX), never regenerate. _voice_v3.py cuts every line
inside measured silences (gate <= -50 dBFS: 0 loud cuts), V2 joins reused, V2 drop kept. splice_edge_audit: 0 remnants.
Voice 442.27 s (V2 414.2). Mix -14.4 LUFS.

Leg audit (shown play time, leg_audit33): V2 520 runs (15 FALL, 56 SINK, 137 TWIST, 307 CROSS, 5 KNEEIN) -> V3 303
(0 FALL, 6 SINK, 2 TWIST, 251 CROSS = short crossover steps, 44 SLIDE 1-frame). validate.py 328/328, ball contact
0 CONTACT/INTERCEPT.

Build: python3 learn/episodes/E2AL-053/plays.py && bash learn/episodes/E2AL-053/_audio.sh &&
python3 learn/episodes/E2AL-053/_gen-e2al053.py --voice e2al053/mix.final.wav --out learn/episodes/E2AL-053/e2al053.props.json --meta learn/episodes/E2AL-053/e2al053.meta.json
Render: W=/tmp/e2al53v3/chunks CONC=4 bash learn/episodes/E2AL-053/_render.sh, then _final.sh.
