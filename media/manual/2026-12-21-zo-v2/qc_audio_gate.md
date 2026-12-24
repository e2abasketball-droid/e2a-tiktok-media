# E2A Audio Quality Gate — V002

Overall: **PASS** (human listening PENDING)

| Check | Status | Result |
|---|---|---|
| G1 | PASS | voice sha256 unchanged (aa27d9b42803) |
| G2 | PASS | narration validator on mix: 0 INTERRUPT flags (music/SFX under speech can raise false flags; voice stem itself unchanged per G1) |
| G3 | PASS | 6 effects overlap speech; 0 below the voice-band margin |
| G4 | PASS | 8/8 effects on their anchor within 1 frame |
| G5 | PASS | mix -14.1 LUFS, LRA 3.4 LU, TP -2.1 dBTP, clipped samples 0 |
| G5b | PASS | energy pile-up: max rise 0.1 LU; 0 over limit (relative to the pre-master sum) |
| G6 | PASS | 8 effects in 38.6 s (= 7.8 per 37.5 s; guide 5-10, not a quota); strong impacts 1 |
| G7 | PASS | 0 risers; not end-anchored []; events inside riser resolution [] |
| G8 | PASS | every whoosh/transition names the on-screen movement |
| G9 | PASS | 0 clicks; too loud []; on stressed words [] |
| G10 | PASS | tail collisions on the same track: [] |
| G11 | PASS | music has no digital silence inside the program |
| G12 | PASS | no banned sound ids/files (bounce, squeak, crowd, explosion, glitch); music beds must be built with --no-sfx (no bounces) |
| G13 | PASS | last word ends 37.20 s, program 38.60 s; late effects [] |
| G14 | PASS | stems end at program length; events version 'V002' |
| G15 | INFO | first 5 s: ['0.95 HOOK_IMPACT impact_hook_sub_a']; last 10 s: ['33.77 MUSICAL_RESOLUTION resolve_hit_a']; momentary max first 5 s -13.6 LUFS, last 10 s -13.5 LUFS |
| G16 | PASS | all used files start/end at zero, no DC |
| H1 | PENDING | Perceptual listening by a person (Claude analyses signal only): first 5 s, last 10 s, every effect over speech. |
