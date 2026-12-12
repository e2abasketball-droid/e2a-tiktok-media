# E2A Audio Quality Gate — TSFW-V01

Overall: **WARN** (human listening PENDING)

| Check | Status | Result |
|---|---|---|
| G1 | PASS | voice sha256 unchanged (2ea8de900011) |
| G2 | PASS | narration validator on mix: 0 INTERRUPT flags (music/SFX under speech can raise false flags; voice stem itself unchanged per G1) |
| G3 | PASS | 8 effects overlap speech; 0 below the voice-band margin |
| G4 | PASS | 8/8 effects on their anchor within 1 frame |
| G5 | PASS | mix -14.1 LUFS, LRA 2.0 LU, TP -2.0 dBTP, clipped samples 0 |
| G5b | PASS | energy pile-up: max rise 0.4 LU; 0 over limit (relative to the pre-master sum) |
| G6 | WARN | 8 effects in 26.7 s (= 11.3 per 37.5 s; guide 5-10, not a quota); strong impacts 1 |
| G7 | PASS | 0 risers; not end-anchored []; events inside riser resolution [] |
| G8 | PASS | every whoosh/transition names the on-screen movement |
| G9 | PASS | 1 clicks; too loud []; on stressed words [] |
| G10 | PASS | tail collisions on the same track: [] |
| G11 | PASS | music has no digital silence inside the program |
| G12 | PASS | no banned sound ids/files (bounce, squeak, crowd, explosion, glitch); music beds must be built with --no-sfx (no bounces) |
| G13 | PASS | last word ends 25.36 s, program 26.66 s; late effects [] |
| G14 | PASS | stems end at program length; events version 'TSFW-V01' |
| G15 | INFO | first 5 s: ['0.00 HOOK_IMPACT impact_hook_sub_a', '1.00 GRAPHIC_MOVE whoosh_quick_a']; last 10 s: ['18.29 OPTION_ACCENT accent_option_2', '22.90 FINAL_REVEAL resolve_hit_d']; momentary max first 5 s -14.3 LUFS, last 10 s -13.7 LUFS |
| G16 | PASS | all used files start/end at zero, no DC |
| H1 | PENDING | Perceptual listening by a person (Claude analyses signal only): first 5 s, last 10 s, every effect over speech. |
