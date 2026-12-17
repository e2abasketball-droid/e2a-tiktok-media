# E2A Audio Quality Gate — BSTS-V3-MAIN

Overall: **PASS** (human listening PENDING)

| Check | Status | Result |
|---|---|---|
| G1 | PASS | voice sha256 unchanged (b5956b93db29) |
| G2 | PASS | narration validator on mix: 0 INTERRUPT flags (music/SFX under speech can raise false flags; voice stem itself unchanged per G1) |
| G3 | PASS | 6 effects overlap speech; 0 below the voice-band margin |
| G4 | PASS | 6/6 effects on their anchor within 1 frame |
| G5 | PASS | mix -14.0 LUFS, LRA 1.8 LU, TP -2.1 dBTP, clipped samples 0 |
| G5b | PASS | energy pile-up: max rise 0.3 LU; 0 over limit (relative to the pre-master sum) |
| G6 | PASS | 6 effects in 29.3 s (= 7.7 per 37.5 s; guide 5-10, not a quota); strong impacts 1 |
| G7 | PASS | 1 risers; not end-anchored []; events inside riser resolution [] |
| G8 | PASS | every whoosh/transition names the on-screen movement |
| G9 | PASS | 1 clicks; too loud []; on stressed words [] |
| G10 | PASS | tail collisions on the same track: [] |
| G11 | PASS | music has no digital silence inside the program |
| G12 | PASS | no banned sound ids/files (bounce, squeak, crowd, explosion, glitch); music beds must be built with --no-sfx (no bounces) |
| G13 | PASS | last word ends 27.30 s, program 29.30 s; late effects [] |
| G14 | PASS | stems end at program length; events version 'BSTS-V3-MAIN' |
| G15 | INFO | first 5 s: ['0.14 HOOK_IMPACT impact_hook_sub_a', '0.80 TACTICAL_TRANSITION whoosh_quick_a']; last 10 s: ['22.34 MUSICAL_RESOLUTION resolve_hit_a']; momentary max first 5 s -13.3 LUFS, last 10 s -14.4 LUFS |
| G16 | PASS | all used files start/end at zero, no DC |
| H1 | PENDING | Perceptual listening by a person (Claude analyses signal only): first 5 s, last 10 s, every effect over speech. |
