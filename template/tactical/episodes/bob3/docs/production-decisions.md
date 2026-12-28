# Production decisions (bob3, V1)

| # | decision | why | evidence |
|---|---|---|---|
| 1 | The play = one baseline out-of-bounds set with THREE reads (back screen / stagger / screener dives) | that is what the reference board shows (OPCIÓN 1-3) | reference analysis §2, §4 (OBSERVED) |
| 2 | No club name on screen | attribution in the source caption is UNRESOLVED and a third-party brand | analysis §4 #8 |
| 3 | Read 1 "not open" case = X5 helps on the cut | the board does not show why; this is the most common coverage and keeps X5 as the decision maker for reads 2-3 | INFERRED, validator PASS |
| 4 | Reads 2 and 3 are shown with a REWIND to the shared decision frame, never as one continuous possession | each read is a different defensive choice; shared frames identical to <= 1 cm | validator "shared prefix" check |
| 5 | Graphics (CAUGHT, OPEN, HELP, SWITCH, KEEPS GOING, NOBODY AT THE RIM, screen tags) only while the validator says they are true | no false claims on screen | `tools/bob3_validate.py` truth windows, `gate()` in the generator |
| 6 | 5-second rule: last pass at 4.27 s (read 2), thrower never moves > 1 m | FIBA art. 17 | validator PASS |
| 7 | Catch -> layup timing from FBCV V4 method A (catch, gather, take-off +0.41 s, release, make +0.40 s) | owner rejected layups that start before the catch (FBCV V3) | catch->release 0.67 s |
| 8 | Jersey: continuous shoulder straps (FBCV V2 fix) as opt-in `play.garment = 'straps'`, E2A kit colours, no FBCV branding | brief: make the jersey connection reusable | jersey proof |
| 9 | Action never slower than 0.48x; teaching moments use short freezes (hook, X5's switch 1.3 s) instead of slow motion | natural movement | generator report `read*_speeds` |
| 10 | Narrator Nathaniel, one take holding hook A and hook B (and the lesson line reused as hook C preview) | narrator standard, one take per video | 809 cr, never regenerate |
| 11 | Music cine-09 (45 s; the 30 s cine-01..08 are too short for 35.8 s), ducked, bed matched to the Hidden Layup V3 bed level | no new composition, no ball-bounce sounds | music-report_A/B.json |
| 12 | Mix -14.5 LUFS, true peak -1.5 dBTP (voice-dynamics --preserve --mix-lufs -14) | loudness standard -14 +-1, TP <= -1 | audio-report_A/B.json |
| 13 | Trial = hook B edit (different opening, 36.8 s) + scripts/trial-variant.sh (3 % zoom, grade, voice EQ) | owner rule: trial file must differ | SSIM in QA report |
| 14 | Nothing published or scheduled | brief + owner rule | - |
