# QC — How the 2-3 Zone Really Works V2 (7 Dec 2026)

Master `E2A_How_The_2_3_Zone_Really_Works_V2_9x16_master.mp4`: 1080x1920, 30 fps, 33.28 s, AAC stereo 48 kHz. V1 untouched.

## Audio (Tests A/B/C)
| Test | Result |
|---|---|
| A. Voice only | ONE continuous generation (Nathaniel, eleven_v4, 568 cr), used as one file: no cuts, no inserted silence, no stretch. Scribe transcript = script word for word; no direction tag spoken. Pauses all natural: sentence ends 0.25-0.41 s, commas 0.06-0.24 s. Audit: D 0 / E 0. Remaining model choices: "Watch \| all" 0.24 s emphasis, "Five defenders. \| One" 0.46 s (full stop in script, kept on purpose for the takeaway). |
| B. Final mix | -14.0 LUFS, TP -1.5 dBFS, LRA modest; limiter touches only 10 x 10 ms blocks (max 1.9 dB). Music bed continuous (never digital silence; `silenceBeforePayoff` 0), ducks under the voice and lifts only in pauses >= 0.45 s. Voice/music in the speech band while talking: 24.4 dB. No bounce, no SFX. |
| C. Mobile | Mix filtered 300 Hz-7 kHz mono (`mobile-sim`): voice fully intelligible, music recedes further. |
| Sync | Subtitles regenerated from Scribe timings of the final take; 27 natural sense units (no group split inside a grammatical unit), plate behind text, below the half-court line. |

## Visual
| Check | Result |
|---|---|
| Tactical validator `tools/z23_validate.py` | 48/48 (plays unchanged from V1) |
| test-play | 41/42 (the man-to-man "every defender guards an attacker" check does not apply to a zone) |
| Biomechanics `qc-body-twist33` | Hook plays: 0 frames. Main play: 22 transient frames (1-3 fr, 45-57 deg, one 73 deg) vs 44 in V1, thanks to the new opt-in `turnStepsAccel` (capped hip turn during the first steps of a move) + `turnStepsThr` 0.3. Offence 0. |
| Ball `qc-catch` | Ball never inside a trunk (0 cm), every catch in front of the body, phase machine in order. Max per-1/120 s step 12 cm = flight speed on long skips (no teleport). Two-hand contact check marginal on some catches (unchanged from V1). |
| `qc-render-tech` | format, black, freeze, audio, bounce SFX, textures: PASS |
| `qc-floor-flicker` | 0 bad frames |
| Framing (`tactical_framing.py check`) | All 10 players + ball + rim in frame in every shot; corners O4/O5 marked EDGE (inside), players SMALL by the tool's size rule |
| No-audio test (sec. 34) | 1 organisation: 2/3 bands + numbers on their own line. 2 wing: gold ring on X1. 3 other four: previous-position rings + short arrows. 4 corner: ring transfers X1 -> X3 with label. 5 structure: elastic gold lines (+ light hull during the reversal). 6 spaces: middle disc + rim ring. 7 other side: same graphics on X2/X4, "SAME RULES. OTHER SIDE." 8 why together: WRONG (red space) vs MOVE AS ONE with the same camera. |

## Camera tests
A (current, tilt 40/FOV 50), B (tilt 28/FOV 46), C (tilt 10/FOV 40). **B chosen**: fewer stands than A, bodies still readable (C turns players into heads/shoulders), all 10 + corners + rim visible. Honest limit: in 9:16 the frame width must hold both corners (15 m), so players cannot get much bigger without cutting a corner; B uses the vertical space better (title above, subtitles below the court) rather than enlarging players. Same master camera for the whole reel, including WRONG/RIGHT.

## Known limits
- Duration 33.3 s (target 35-40): the natural continuous take is 32 s and no silence was inserted (owner rule, audio first).
- Defender/paint separation: key paint changed to translucent navy (rgba 11,28,61,0.45), identity kept.
- Scribe transcription cost 236 cr (V1 audit) + 177 cr (V2 timings); voice 568 cr.
