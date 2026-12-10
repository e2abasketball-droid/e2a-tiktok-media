# E2A Audio Quality Gate — 212-B-IMPOSSIBLE-DECISION

Overall: **WARN** (human listening PENDING)

| Check | Status | Result |
|---|---|---|
| G1 | PASS | voice sha256 unchanged (00416c30e0ac) |
| G2 | PASS | narration validator on mix: 0 INTERRUPT flags (music/SFX under speech can raise false flags; voice stem itself unchanged per G1) |
| G3 | PASS | 6 effects overlap speech; 0 below the voice-band margin |
| G4 | PASS | 8/8 effects on their anchor within 1 frame |
| G5 | PASS | mix -14.0 LUFS, LRA 1.8 LU, TP -2.2 dBTP, clipped samples 0 |
| G5b | PASS | energy pile-up: max rise 0.6 LU; 0 over limit (relative to the pre-master sum) |
| G6 | PASS | 8 effects in 28.5 s (= 10.5 per 37.5 s; guide 5-10, not a quota); strong impacts 1 |
| G7 | PASS | 0 risers; not end-anchored []; events inside riser resolution [] |
| G8 | PASS | every whoosh/transition names the on-screen movement |
| G9 | PASS | 1 clicks; too loud []; on stressed words [] |
| G10 | WARN | tail collisions on the same track: [('way2', 'way1', 0.14)] |
| G11 | PASS | music has no digital silence inside the program |
| G12 | PASS | no banned sound ids/files (bounce, squeak, crowd, explosion, glitch); music beds must be built with --no-sfx (no bounces) |
| G13 | PASS | last word ends 26.92 s, program 28.52 s; late effects [] |
| G14 | PASS | stems end at program length; events version '212-B-IMPOSSIBLE-DECISION' |
| G15 | INFO | first 5 s: ['0.12 HOOK_IMPACT impact_hook_sub_b', '1.47 OPTION_ACCENT accent_option_2', '1.73 OPTION_ACCENT accent_option_1']; last 10 s: ['22.05 MUSICAL_RESOLUTION resolve_hit_d', '24.88 GRAPHIC_MOVE whoosh_quick_b']; momentary max first 5 s -13.6 LUFS, last 10 s -14.0 LUFS |
| G16 | PASS | all used files start/end at zero, no DC |
| H1 | PENDING | Perceptual listening by a person (Claude analyses signal only): first 5 s, last 10 s, every effect over speech. |
