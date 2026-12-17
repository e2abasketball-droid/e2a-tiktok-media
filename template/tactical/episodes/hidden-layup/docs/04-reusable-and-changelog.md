# The Hidden Layup: reusable assets and change log (deliverables N and O)

## Reusable assets (new in this production)

| Asset | Path | Reuse |
|---|---|---|
| Canonical play generator | `tactical/specs/_gen-hidden-layup.py` | Single source of truth: brief anchors, designed spots, timeline, tracks, ball, screens, coverage, corrections log, lesson metadata. Writes the engine play and the canonical JSON |
| Canonical play data | `tactical/hidden-layup/e2a_hidden_layup.json` | All ten trajectories (owner coordinates, X lateral, Y from the baseline), ball states, keyframes K0 to K7, Film Room lesson block |
| BLOB / screen-the-screener validator | `../tools/hidden_layup_validate.py` | FIBA throw-in checks (5 s, thrower out of bounds, steps in after release), legal-screen checks (stationary, space, contact, defender moves into screener), screen-the-screener order, cut quality, coverage honesty, truth windows that gate on-screen claims. Adaptable to any BLOB set |
| BLOB diagnostic cameras | `../tools/motion/diag_episode.py` (`blob`, `blobscreen`) | Fixed half-court camera that keeps an out-of-bounds thrower in frame |
| Edit generator | `tactical/episodes/_gen-hidden-layup.py` | 8-shot cinematic edit with word-locked remaps and gated graphics |
| Voice fit | `tactical/episodes/hidden-layup/_voice-hidden-layup.py` | Fits one take to the play by inserting silences only; filters multi-word inline tags |

## Change log (during production, 2026-11-28)

1. First pass built from the brief's coordinates before the reference arrived (Class B/C only).
2. Reference arrived: four movements rebuilt to match the diagram (O1 to the corner, O2 to the top right, screen 2 on the right of the lane, O4 over the top of O5). The brief's anchors were kept.
3. Motion: bursts of 25 to 32 m/s² removed by re-timing (+0.6 s) and smoothing X1/X4; dead stops removed.
4. Validator tightened: X5 no-switch rule, X1 trailing window after O1's brush, X3 range, screen-the-screener measured from O4's burst onset.
5. Voice: new take; a multi-word tag broke word alignment and was filtered.
6. Edit: frame-fit pass widened the screen-2 and replay cameras (O5 and O1 left the frame); hook camera raised for a clearer read of the curl; formation chip moved off the title.
