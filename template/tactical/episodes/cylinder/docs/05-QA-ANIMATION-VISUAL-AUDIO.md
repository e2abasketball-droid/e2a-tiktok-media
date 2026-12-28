# 05 · QA report — animation, visual, audio, export (checked on the real MP4s)

## Animation (source plays, `scripts/qc-choreo` + `scripts/qc-cylinder.mts`)
- Foot slide, foot/floor penetration, knee limits, reach, step count: **PASS** on cyl-legal / cyl-illegal / cyl-stance. (Spacing / hand-proximity checks fail by design: these are contact scenes.)
- Defender: backward shuffle steps (no overlapping feet), sets and holds both feet down 1.64 s; vertical jump with loading, ballistic pelvis, 0 cm horizontal drift to the contact, hands inside the cylinder; balanced landing.
- Attacker: eurostep-based approach (real strides), gather 1.46 s, two-step take-off, ball held in the hands gather→release (0 frames with palm-ball gap > 6 cm), compact follow-through; reaction AFTER the measured contact (legal: lands short and sits down; illegal: balance step, palms up). No ragdoll, no flying.
- Illegal reach: lean 0.34→0.46 rad through the hips, arm solved onto the forearm (shoulder–elbow–wrist chain, 96 % arm length), right-foot step-in after.
- Contacts: penetration ≤ 1.7 cm (bodies) / 3.6–7.4 cm (hand on forearm, within the 8 cm limb tolerance). Contact markers sit on the measured points and appear on the measured frames (diagnostic F).
- Known, not fixed in V1: the V3.3 mesh kit look (shirt/shorts colour mix, cloth edge on O1's shirt in some angles) is the existing engine look; the diagnostic C close-up shows the contact marker large because the camera is very close.

## Visual (contact sheets + stills of the exported master)
- Hierarchy: players > cylinder (thin lines, low-opacity side band) > labels > subtitles. Subtitles never cover the contact point (subtitle band below the action).
- Colour never alone: gold = LEGAL VERTICALITY label, red = REACHING IN / ILLEGAL CONTACT / DEFENSIVE FOUL label.
- Silent viewing (muted): NO FOUL?! → THE CYLINDER → FRONT/BACK/SIDES/ABOVE → FACING ✓ BOTH FEET DOWN ✓ → STRAIGHT UP / LEGAL VERTICALITY → ATTACKER LEFT HIS SPACE / NO DEFENSIVE FOUL → SAME DRIVE / REACHING IN → ILLEGAL CONTACT / DEFENSIVE FOUL (referee fist) → CONTACT ≠ AUTOMATIC FOUL. The six ideas in the brief are readable without sound.
- `qc-video.py` master: **PASS** (no warnings). Trial: **PASS**.
- `qc-floor-flicker.py` master: gold jitter p99 ≤ 0.06 in all action shots (replay 0.43 = the cylinder reveal itself, end = animated CTA). 128 "dark" frames flagged, all in the end card (45.9–48.2 s) = the intentional 58 % scrim behind the title; checked visually, not a render failure. No tiled frames.

## Audio (final exports)
- Narrator: Nathaniel (9rR45HW0vcBmpCbkc4m9), eleven_v4, ONE take for all hooks; transcribed word by word (Scribe) and the edit generator asserts every word matches the script (no missing words).
- Music: E2A ElevenLabs Music library track (cine-10), extended, ducked under the voice; no ball-bounce or cartoon SFX.
- Master: **−14.8 LUFS, true peak −1.9 dBTP, LRA 3.0** (standard −14 ±1 / ≤ −1 dBTP). Trial: **−14.6 LUFS, −1.7 dBTP**.

## Export
- Master: 1080×1920, 30 fps constant, 1,524 frames, 50.80 s, H.264 + AAC 48 kHz, audio/video durations equal; CTA burn verified (same frames before the CTA, PSNR 45 dB, audio identical, CTA 2.9 s).
- Trial: 1080×1920, 30 fps, 1,478 frames, 49.27 s; hook B; ~3 % zoom + grade + voice EQ; SSIM vs its source 0.66 (< 0.95).
