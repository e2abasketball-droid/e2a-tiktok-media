# E2AL-057 V3 — short corner rotation (owner review 20 Dec 2026)

Owner (thread "Corregir short corner del E2A Learn 057"): at 2:18, on the corner -> short corner pass the CORNER defender
(the ball-side low) left his shooter to play the receiver. The receiver belongs to the defender in the MIDDLE of the zone.

| Item | V2 | V3 |
|---|---|---|
| Rotation (play `e2al57-c5-short`) | X4 (ball-side low) left the corner shooter for the short corner, X5 behind him, O4 lifted open | X5 steps out from the ball-side block and arrives between the receiver and the rim (3.1, 1.25) on the catch; X4 stays with the corner shooter (5.85, 1.6); X3 slides to the ball-side rim (0.45, 1.95); X1 sinks into the middle (0.55, 4.25); X2 holds the pass back (3.05, 5.35). Kick-out: X2 closes out, X4 takes the short corner / block, X5 back to the mid-post |
| Narration line 24 | "Short corner: the low plays the ball, the middle stays behind him, and the rim is never empty." | "Short corner: the middle plays the ball, the low stays in the corner, and the rim is never empty." (ONE Nathaniel patch generation, 62.5 cr, `patch_v3.json`; fitted in the same slot by `_voice_v3.py`) |
| Graphics (shot 05-short) | ring X4, "PLAYS THE BALL" X4, "BEHIND HIM" X5, rim X3+X5 | ring + route X5 "THE MIDDLE PLAYS THE BALL", X4 "STAYS IN THE CORNER", rim X3 |
| Docs | zone212 / plays rules text | updated (R_SHORT in the shared kit kept for the other plays that use it) |

Other scenes: the corner -> short corner pass happens only in ch5 (`c5-short`). Ch11 possession 2 is a corner baseline
drive (the low cuts it off, the middle is home), not a short-corner catch; ch6 baseline cut is a cutter, not this pass.

Edit: every cut, shot start and the duration (359.669 s) are identical to V2; only shot 24 (05-short) changed in the props.
Video: V2 master stream-copied outside 135.0-150.0 s (keyframes), that chunk re-rendered with the same settings.
Audio: full mix rebuilt with the V2 chain (same take, same deterministic music bed); differs from V2 only in 130-150 s.

QC (`learn/qc/E2AL-057-V3/`): validate 331/331, test-play 0 fails, ball_contact 0 CONTACT/INTERCEPT, ballgrip 0,
pass apex max 2.38 m, three_sec 0.
