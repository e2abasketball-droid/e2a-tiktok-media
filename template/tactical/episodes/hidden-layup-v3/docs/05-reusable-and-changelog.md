# Reusable components and changelog (V3 brief step 25)

The brief listed nine component names. They were integrated into existing tools instead of creating duplicates:

| Brief name | Where it lives now | Status |
|---|---|---|
| E2A_ScreenAdvantageValidator | `tools/screen_advantage.py` (Q1 to Q8, CLI, JSON + Markdown) | new, reusable for any screen (config names cutter, screener, defender, help, passer, times) |
| DefenderRecoveryTracker | `tools/screen_advantage.py` (Q5: shortest path around the bodies at the defender's observed top speed) | new |
| CutterSeparationOverlay | existing `separation` ov3 overlay, fed by real positions; gated with `gate()` | reused |
| ScreenContactMarker | existing `screenTag` + `ripple` overlays at the validator's contact time | reused |
| ScreenTheScreenerMotion | `tactical/specs/_gen-hidden-layup-v3.py` (validated tracks) | play-specific |
| BaselinePassingWindow | `passLane` (from the release only) + `ballPath`, camera C framing; Q8 checks the lane | reused |
| BlobCinematicCamera | `tools/motion/diag_episode.py` cams `blobscreen2`, `blobpass` (+ V2 `blob`, `blobscreen`); edit cams A/B/C1/C in the edit generator | extended |
| AdvantageReplay | replay shot pattern (rewind, SCREEN / SEPARATION / FINISH, real routes) in the edit generator | play-specific pattern |
| TacticalClarityQA | `tools/hidden_layup_validate.py` coverage mode (`coverage.x4_show`), `gate()` claim gating, existing qc-video / qc-floor-flicker / motion_validate | extended |

## Changelog

* 2026-11-29: V3 play: X4 stays home, the second screen alone frees O4 (V2 kept as is).
* 2026-11-29: `tools/screen_advantage.py` added; V2 audited (FAIL Q4, Q6, Q7), V3 PASS.
* 2026-11-29: `tools/hidden_layup_validate.py`: coverage mode for "X4 stays home" and an X5-no-switch check at the pass release.
* 2026-11-29: `diag_episode.py`: cameras `blobscreen2` and `blobpass`.
* 2026-11-29: new script (three hooks), one Nathaniel take (561 credits), edit generator V3, master 29.34 s.
