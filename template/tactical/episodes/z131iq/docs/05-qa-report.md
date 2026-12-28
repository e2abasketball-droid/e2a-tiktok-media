# 05 · QA report and acceptance tests (2026-11-30)

Every line below was run on the delivered files; nothing is reported as passed without the command output.

## Automated checks
| Check | Result |
|---|---|
| `tools/z131iq_validate.py` (tactical, both branches) | **PASS 72 / 2 warn / 0 fail**; warnings = peak acceleration 13.4 / 13.6 m/s² (X2, limit 14) |
| `scripts/test-play.mts` | corner 18/18, inside 17/17 |
| `scripts/test-branches.mts` (same setup, different outcomes) | all branch checks passed (identical to the decision frame, three behind the line, layup ≤ 1.5 m, end states 6.4 m apart) |
| `tools/motion/motion_validate.py` (Motion Engine V4 skeletons) | corner 12 defects, inside 11 (overreach frames, 1-frame pelvis pops, 1 palm gap); **no pelvis_low / no fall** after the read B fix (was 27 with O5 on the floor) |
| `scripts/frame-fit.mts` per shot, key players | 0 flagged frames on the players each shot is about; only camera-move transition frames and the weak side in the tight decision camera leave the frame |
| Remap speed guard (`check_speed`) | no shot plays faster than 1.05x real time |
| `scripts/qc-video.py` master | **PASS, 0 warnings**: 1080×1920, 30 fps, h264/aac, 35.25 s, -15.0 LUFS, true peak -1.4 dBTP |
| `scripts/qc-video.py` short | **PASS, 0 warnings**: 1080×1920, 30 fps, 25.99 s, -15.0 LUFS, true peak -1.4 dBTP |
| `scripts/qc-floor-flicker.py` | master 1057 frames, short 779: 0 blinks in every frozen span; the 50 "dark" frames per file are all inside the navy end card (33.2-34.9 s / 24.0-25.6 s), dark by design; luma dips = planned title/chip changes |
| Splice check (recap / close re-rendered after a light-blob fix) | mean abs pixel diff 0.2-0.4 against the source renders at test frames (frame-exact); one trailing end-card frame dropped |

## Loudness (owner rule −14 LUFS ±1 LU, TP ≤ −1 dBTP)
Fixed gain + true-peak limiter (`voice-dynamics.py --preserve`), no loudnorm, no bus compression. Asking for −14 and
then −13.8 both landed at −14.9 / −15.0: the limiter was already taking about 1 dB off the voice peaks, so more gain
would only mean more limiting. Following the rule ("if −14 needs audible limiting, stop at −15 and report"), the files
stay at **−15.0 LUFS (on the edge of the tolerance) / −1.4 dBTP**. Owner's ear decides; a −14 version is possible if
the voice stem peaks are tamed first.

## Acceptance tests from the brief
| Requirement | Status |
|---|---|
| 5v5, roles O1-O5 / X1-X5, one coherent coverage | ✓ (`1-3-1b`, causes audited per defender) |
| No frozen defenders, no teleports | ✓ validator (speed, accel, ball continuity), motion validator |
| Three is genuinely outside the line | ✓ O2 ≥ 0.20 m beyond the corner line (validator + branch test) |
| No arrow through a defender | ✓ pass lanes OPEN (reach envelopes); lanes drawn only on open passes |
| Both reads from one identical decision frame | ✓ (≤ 0.015 m), rewind "SAME ACTION. DIFFERENT READ." |
| Diagnostics A / B / C | ✓ A overhead real time 6 s; B corner real + x0.5 18 s; C inside real + x0.5 17.7 s |
| Master 35-40 s / short 25-30 s with own structure | ✓ 35.25 s / 25.99 s |
| ≥ 5 hooks evaluated | ✓ 6 (doc 02) |
| Nathaniel narration, no regeneration | ✓ one take, 726 credits |
| Licensed / E2A music, no bounce SFX, no excess whooshes | ✓ E2A library cine-10 (ElevenLabs Music, E2A account), `autoSfx` off |
| Mobile-first 1080×1920 | ✓ |
| Measurements computed, not invented | ✓ all numbers come from the validator JSON |
| Not published | ✓ nothing scheduled or posted |

## Known flaws (honest)
- Read B help (X2) is late but close: 1.23 m at the release.
- Arrow glyph in the recap chips falls back to a system font.
- First master frame: title still revealing.
- Remaining motion defects similar to earlier published episodes (see doc 08).
- No coach and no real viewer has reviewed the video.
