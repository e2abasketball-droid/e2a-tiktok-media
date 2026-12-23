# E2AL-003 The Spain Pick and Roll: V3 (2026-12-13)

Audit fixes on V2 (owner brief "E2AL-003 · prompts de corrección", audited master V2 sha 5be0f4b9…). Same voice take and
the same mix as V2 (the V2 master's AAC is stream-copied: 0 ElevenLabs credits). Media branch `claude/project-thread-6nsu1v`.

| # | Finding | Fix | Check |
|---|---|---|---|
| C-003-1 P1 | S-3SEC: O2 4.23 s in the lane in 05-drop | O2 waits on the weak block OUTSIDE the lane line, enters at t≈0.65, screen 1.70–3.2 (contact 1.95), out by ~3.9; X2 follows | `learn/tools/three_sec_audit.py`: c5-drop 2.67 s (≤ 2.8 target) before O5's catch/layup; all 20 plays 0 FAIL (g1 2.97 s WARN, < 3.0) |
| C-003-2 P2 | V-CAPTION-COVER hedge | caption `pos='top'`; pins placed in the real 16:9 width (`pinWide`), HEDGES HIGH now above X5, off the O1–X5 line | still f6094: ball, O1 and X5 visible |
| C-003-3 P3 | S-HIGHPASS g3 corner pass | `fl=0.85` (was 1.27 s flight) | test-play 283/285 (same 2 intended mistakes) |
| C-003-4 P4 | OVERLAP / LABEL-COVER | OR POP vs PULL-UP clear with pinWide; switch caption top; SHORT ROLL dy −62; STOPS EARLY under the feet (slot 3) | stills |
| | S-READ | recap panel 28→15 words, 04-start 13→10, 02-spots duplicate pin removed, 06-wide sub shortened, 03-pop caption = voice ("TWO RELOCATES, ONE READS") | |
| | S-CONTRAST | red caption sub in #FF7F73 (6.8:1 on navy; was 4.3:1), opt-in `subLight` | |
| | S-SRT | `srt.py`: every cue wraps into 2 × 42 and long cues end at a comma | 96 cues, 0 lines > 42 |
| | last frame | `_final.sh` without `-shortest` | 10452 frames |

Master: `e2a-learn-masters` branch `claude/project-thread-6nsu1v`, `e2al-003/E2AL-003_The-Spain-Pick-and-Roll_16x9_1080p_master_V3.mp4`,
sha256 11fa4cf1817c082e83df2924c3547068400b3f3c1378764156aad11b1c10664f (fresh-clone verified), 343.7 MB, 10452 frames, 348.40 s,
1920x1080 30 fps, −14.8 LUFS, true peak −1.5 dBTP, LRA 3.9, no black / freeze, audio bit-identical to V2.

Not done: S-PANEL (SYS-4): the shared rule text (00_SISTEMICOS.md) never reached this thread.
No action (per brief): S-FACING, S-ACCEL, S-AUDIO-PERC (listen at 02:44.1).

Shared code (all opt-in / backward compatible): `learn/tools/three_sec_audit.py` (new), `learn/tools/srt.py`,
`src/t3d/pinPlace.ts` (frameW), `src/t3d/Tactical3D.tsx` (ep.pinWide, pin.slot), `src/learn/E2ALearn.tsx` (caption pos, subLight).

## Re-cut 13 Dec (owner's 00_SISTEMICOS.md, coordinator: caption bottom 112, sub 700 in original red)
Master sha256 ba4664d16ee6984078aa8fe01d425e1ecc353bb60aadf05789bbb8ccc360536c (masters PR #53, 12dc493), 10452 frames,
-14.8 LUFS, TP -1.5, same voice take/mix. Supersedes the first V3 file (11fa4cf1...).
| SYS | Before | After |
|---|---|---|
| SYS-1 three seconds | 11 plays > 2.8 s (max m-norelocate 5.4 s) | 20/20 <= 2.8 s (max 2.74 s); validate.py check + baseline learn/qc/three_seconds_baseline_e2al3.json. m-predetermine passes via the turnover rule (count stops at the interception), no play change |
| SYS-2 pass apex | c5-switch / g2 3.36 m, g3 3.14 m (arc 3.0), c6-help chest 2.63 m | all <= cap (3.0 / 2.4 m); playkit pass_cap + 'pass apex' check |
| SYS-3 caption over ball/handler | 13 captions | 0 (learn/tools/caption_cover.py, build fails if unresolved) |
| SYS-4/5 | caption bottom 92, sub 600 / subLight | bottom 112, sub 700 22px original red |
| SYS-6/7/10/11 | - | SRT 1-7 s (96 cues), reading-time pass, US spelling grep 0, no citations by number |
Not done: playkit HIGH_POST / ELBOW data change (003 does not use them; zone episodes). Known: top captions sit over the backboard.
