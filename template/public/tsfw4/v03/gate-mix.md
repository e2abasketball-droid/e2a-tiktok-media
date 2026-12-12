# E2A Audio Quality Gate — TSFW-V03

Overall: **WARN** (human listening PENDING)

| Check | Status | Result |
|---|---|---|
| G1 | PASS | voice sha256 unchanged (9c5cd892069a) |
| G2 | PASS | narration validator on mix: 0 INTERRUPT flags (music/SFX under speech can raise false flags; voice stem itself unchanged per G1) |
| G3 | PASS | 5 effects overlap speech; 0 below the voice-band margin |
| G4 | PASS | 7/7 effects on their anchor within 1 frame |
| G5 | PASS | mix -14.1 LUFS, LRA 1.9 LU, TP -2.1 dBTP, clipped samples 0 |
| G5b | WARN | pile-up check skipped: zero-size array to reduction operation maximum which has no identity |
| G6 | PASS | 7 effects in 27.1 s (= 9.7 per 37.5 s; guide 5-10, not a quota); strong impacts 0 |
| G7 | PASS | 0 risers; not end-anchored []; events inside riser resolution [] |
| G8 | PASS | every whoosh/transition names the on-screen movement |
| G9 | PASS | 0 clicks; too loud []; on stressed words [] |
| G10 | PASS | tail collisions on the same track: [] |
| G11 | PASS | music has no digital silence inside the program |
| G12 | PASS | no banned sound ids/files (bounce, squeak, crowd, explosion, glitch); music beds must be built with --no-sfx (no bounces) |
| G13 | PASS | last word ends 25.68 s, program 27.08 s; late effects [] |
| G14 | PASS | stems end at program length; events version 'TSFW-V03' |
| G15 | INFO | first 5 s: ['0.00 SPACE_REVEAL whoosh_deep_b']; last 10 s: ['19.30 OPTION_ACCENT accent_threat', '19.53 FINAL_REVEAL reveal_bloom']; momentary max first 5 s -14.1 LUFS, last 10 s -13.7 LUFS |
| G16 | PASS | all used files start/end at zero, no DC |
| H1 | PENDING | Perceptual listening by a person (Claude analyses signal only): first 5 s, last 10 s, every effect over speech. |
