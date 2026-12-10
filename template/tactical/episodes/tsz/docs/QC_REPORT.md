# QC report — Triple Screen Zone Overload (8 Dec 2026)

## Technical
- Master 1080x1920 h264, 30 fps, 1005 frames, 33.50 s, AAC 48 kHz. qc-render-tech: format/black/frozen/audio/missing-texture all PASS (frozen stretches = planned freezes: 2.3 s hook pause, comparison, outro).
- Loudness: master −14.1 LUFS, TP −1.4 dBFS (rule −14 ±1, TP ≤ −1) PASS. Trial −14.5 LUFS, TP −1.2 PASS. No ball-bounce SFX (music --no-sfx).
- Audio-gap audit on the master: 0 digital silences, 0 abrupt dips. Remaining A = music fade after the last word.
- **PENDING: perceptual listening.** I cannot listen; a human must check voice naturalness, music balance and the trial splice at 3.6 s.

## Tactical (tools/tsz_validate.py) 73/73 PASS; generic scripts/test-play.mts 80/80 PASS
Formation vs reference, O5 dunker, pass 1→3, 2/4 exchange, X1 out + ≥3 defenders shift, 3 legal screens (stationary, set ≥0.3 s before contact, 0.5–0.95 m), screen 3 blind, O3 uses both in order with the ball, path L→top→R, all defenders alive (never frozen), X3 nearest to both threats, identical plays before the decision, no pass through a defender, bodies ≥0.5 m, speeds ≤7.5 m/s, in bounds.

## Animation
- qc-body-twist33 (hips vs feet, the Box Elevator bug): O5 and all attackers PASS; X5 PASS. Residuals: X2 9 frames (play 5.9–6.4 s, max 68°) during screen-2 contact; X3 6 frames (kick) / 1 frame (cut), max 65°. Minor (Box Elevator V2 accepted 25 frames / 88°); noted for the next engine pass.
- Floor flicker: no blinks in the play spans; luma changes in the comparison/outro are the planned graphics and scrim.

## Camera / graphics
- Tactical Master Camera (tmc, projected-body framing) on every moving shot; master overview holds all 10 players; O2 in frame in the corner on reads 1/2; rim in frame on every finish (rim margin raised on reads 1–2 after the review pass).
- Max one main effect per moment: text density peak 4 informative regions at 0.3 s (hook pins 1/2/3 + title), no chip overlaps (checked by script).
- Colour code: offence yellow continuous, defence red dashed, passes white dashed. Score only after a visible make: +2 / +3 / +2 (each visible ~0.45–0.5 s).

## Silent-comprehension test (no sound, subtitles off; my own check from frames, to be confirmed by a person)
1 How many screens? 3 (pins 1/2/3, SCREEN 1/2/3 labels) ✓ · 2 Who sets them? O1, O4, O5 ✓ · 3 Who uses them? O3 (yellow trail) ✓ · 4 Which is blind? Screen 3 (BLIND SCREEN) ✓ · 5 Zone? 2-1-2 (connected red structure) ✓ · 6 Which defender is overloaded? X3 (red pulse ring) ✓ · 7 Two threats? O3 + O2 (2v1 area, dilemma lines, 2 VS 1) ✓ · 8 Read 1? stays → SHOOT ✓ · 9 Read 2? steps up → KICK ✓ · 10 Read 3? baseline → CUT ✓ · 11 Final question? HOW WOULD YOU GUARD IT? ✓
Weak points: reads 2/3 scores are short; the 2v1 hull is light on a phone.

## No-regression
Only new files (plays tsz-*, generator, tsz/ episode, tools/tsz_validate.py, tools/reference/overhead2d_v.py). No engine/code default changed, no earlier episode touched; E2A Learn branches untouched.

## Known limits
- Duration 33.5 s (target 38–42): the owner's script read naturally lasts 32.0 s and the audio-first rule forbids inserted silence or slowing the voice. Reaching 38 s would need ~5 more seconds of script (one more take line) or a longer outro.
- Comparison is one decision frame with three drawn options (not a 3-way split screen).
- Content-services CTA / signature outro not added (they live on other branches).
