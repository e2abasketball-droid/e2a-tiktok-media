# E2A Audio Quality Gate — 212-C-HIDDEN-WEAKNESS

Overall: **PASS** (human listening PENDING)

| Check | Status | Result |
|---|---|---|
| G1 | PASS | voice sha256 unchanged (306890bb452b) |
| G2 | PASS | narration validator on mix: 0 INTERRUPT flags (music/SFX under speech can raise false flags; voice stem itself unchanged per G1) |
| G3 | PASS | 6 effects overlap speech; 0 below the voice-band margin |
| G4 | PASS | 6/6 effects on their anchor within 1 frame |
| G5 | PASS | mix -14.0 LUFS, LRA 1.7 LU, TP -2.1 dBTP, clipped samples 0 |
| G5b | PASS | energy pile-up: max rise 0.4 LU; 0 over limit (relative to the pre-master sum) |
| G6 | PASS | 6 effects in 28.7 s (= 7.8 per 37.5 s; guide 5-10, not a quota); strong impacts 0 |
| G7 | PASS | 1 risers; not end-anchored []; events inside riser resolution [] |
| G8 | PASS | every whoosh/transition names the on-screen movement |
| G9 | PASS | 2 clicks; too loud []; on stressed words [] |
| G10 | PASS | tail collisions on the same track: [] |
| G11 | PASS | music has no digital silence inside the program |
| G12 | PASS | no banned sound ids/files (bounce, squeak, crowd, explosion, glitch); music beds must be built with --no-sfx (no bounces) |
| G13 | PASS | last word ends 27.08 s, program 28.68 s; late effects [] |
| G14 | PASS | stems end at program length; events version '212-C-HIDDEN-WEAKNESS' |
| G15 | INFO | first 5 s: ['1.48 SPACE_REVEAL whoosh_deep_b']; last 10 s: ['20.17 OPTION_ACCENT accent_inside_clean', '26.05 FINAL_REVEAL reveal_bloom']; momentary max first 5 s -13.9 LUFS, last 10 s -14.6 LUFS |
| G16 | PASS | all used files start/end at zero, no DC |
| H1 | PENDING | Perceptual listening by a person (Claude analyses signal only): first 5 s, last 10 s, every effect over speech. |
