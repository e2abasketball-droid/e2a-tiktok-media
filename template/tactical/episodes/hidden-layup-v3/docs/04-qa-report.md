# The Hidden Layup V3: QA report (V3 brief steps 18 to 24)

Only checks that were actually run are listed. Master: `e2a-hidden-layup-blob-v3-master.mp4`, 29.34 s, 1080x1920,
30 fps, H.264 CRF 16 + AAC 256k.

## Automated checks (run)

| Check | Tool | Result |
|---|---|---|
| Play legality (FIBA throw-in, screens, spacing, coverage) | `tools/hidden_layup_validate.py` | PASS 74 / warn 10 / fail 0 |
| Screen advantage Q1 to Q8 | `tools/screen_advantage.py` | PASS (see 02) |
| Claim gating (graphics only inside truth windows) | `gate()` in `_gen-hidden-layup-v3.py` | build passes (it asserts) |
| Video / audio QC (E2A -16 LUFS standard) | `scripts/qc-video.py` with a -16 LUFS config | PASS: -16.0 LUFS, true peak -1.6 dBTP, no warnings |
| Floor / graphics flicker | `scripts/qc-floor-flicker.py` | 0 bad frames, 0 blinks, 0 dips in the frozen spans |
| White / lost-context frames | ffmpeg signalstats over all 881 frames | none (max mean luma 120) |
| Skeleton motion | `tools/motion/motion_validate.py` | 28 short flags (see below) |
| Debug text audit | generator source + contact sheet | no `micro` items; V2's "VS. THIS COVERAGE..." line removed |

## Silent comprehension review (done by me, muted, from a 1 fps contact sheet and stills)

No external viewers were used. Watching without sound:

* 0 to 3 s: the question HOW DID #4 GET OPEN? with O4 (gold) separating from X4 (red): understood.
* 9 to 12 s: NOW WATCH FOUR, then 4 CUTTER / 5 SCREENER / DEFENDER pins: roles readable.
* 12 to 14 s: SECOND SCREEN tag on O5 while O4 sells: readable from the higher camera B.
* 15.8 to 17.8 s: desaturated freeze, red dashed X4 route (his real path around O5) vs gold O4 path, DEFENDER DELAYED: the advantage reads without words.
* 18 to 18.7 s: OPEN AT THE RIM with the separation line, X4 behind.
* 18.7 to 22.4 s: one wide view with the inbounder, the cutter, X4 behind and X5; pass lane only after the release; catch and layup continuous.
* Weak points: the hook and the first-screen shot are still busy (several bodies close together); the replay overhead is small on a phone.

## Motion flags (skeleton validator, provisional thresholds)

28 flags, almost all 1 to 4 frames: 14 "leg overreach" single frames, 7 pelvis pops (X4 during his early shift,
O5 at his walk-up, X2 off camera, O4 2 frames at the catch), 2 foot slides on X4 before the play starts
(before the first shot), 1 "out of bounds" (the thrower, expected). During the decisive part (3.4 to 4.6 s) only
single-frame overreach flags remain. These were not fixed in this pass.

## Character realism audit

* Uniforms: E2A navy/gold kits, numbers readable on the gold side; no missing material patches seen in the stills.
* No Blender scene: Blender is not installed in this environment and nothing was purchased (the brief forbids
  buying tools). All 3D is the existing Remotion + three.js engine (v33 athlete renderer).

## Known limitations

* The narration is longer than the decisive action (about 1.8 s of play), so the edit uses 0.5x slow motion around
  the second screen, a 2.0 s proof freeze and re-angled overlaps (the screen is seen from A, then B, then C).
* The music hit at 17.3 s is weak (26th percentile onset); the hits at the screen contact and the catch are strong.
* Diagnostic A was rendered at half resolution (960x540).
