# E2A Audio Quality Gate — BSTS-MAIN-HIDDEN-FINISHER

Overall: **PASS** (human listening PENDING)

| Check | Status | Result |
|---|---|---|
| G1 | PASS | voice sha256 unchanged (e58a24fe8f52) |
| G2 | PASS | narration validator on mix: 0 INTERRUPT flags (music/SFX under speech can raise false flags; voice stem itself unchanged per G1) |
| G3 | PASS | 5 effects overlap speech; 0 below the voice-band margin |
| G4 | PASS | 8/8 effects on their anchor within 1 frame |
| G5 | PASS | mix -14.1 LUFS, LRA 1.6 LU, TP -2.0 dBTP, clipped samples 0 |
| G5b | PASS | energy pile-up: max rise 0.7 LU; 0 over limit (relative to the pre-master sum) |
| G6 | PASS | 8 effects in 32.4 s (= 9.3 per 37.5 s; guide 5-10, not a quota); strong impacts 1 |
| G7 | PASS | 1 risers; not end-anchored []; events inside riser resolution [] |
| G8 | PASS | every whoosh/transition names the on-screen movement |
| G9 | PASS | 2 clicks; too loud []; on stressed words [] |
| G10 | PASS | tail collisions on the same track: [] |
| G11 | PASS | music has no digital silence inside the program |
| G12 | PASS | no banned sound ids/files (bounce, squeak, crowd, explosion, glitch); music beds must be built with --no-sfx (no bounces) |
| G13 | PASS | last word ends 29.76 s, program 32.36 s; late effects [] |
| G14 | PASS | stems end at program length; events version 'BSTS-MAIN-HIDDEN-FINISHER' |
| G15 | INFO | first 5 s: ['0.10 HOOK_IMPACT impact_hook_sub_a', '2.88 TACTICAL_TRANSITION whoosh_deep_a']; last 10 s: ['23.16 PASS_REVEAL riser_short_1s', '26.35 MUSICAL_RESOLUTION resolve_hit_a', '27.54 DECISION_FREEZE shutter_soft_b']; momentary max first 5 s -13.1 LUFS, last 10 s -14.1 LUFS |
| G16 | PASS | all used files start/end at zero, no DC |
| H1 | PENDING | Perceptual listening by a person (Claude analyses signal only): first 5 s, last 10 s, every effect over speech. |
