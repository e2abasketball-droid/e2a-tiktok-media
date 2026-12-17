# The Hidden Layup V4: QA report

Only checks that were run are listed. Master `e2a-hidden-layup-blob-v4-master.mp4`: 28.33 s, 1080x1920, 30 fps.

| Check | Result |
|---|---|
| Read 1 play validator | PASS 74 / warn 10 / fail 0 |
| Read 2 play validator (new help-and-roll checks) | PASS 80 / warn 10 / fail 0 |
| Shared action before the decision | identical frame by frame (max 0.0002 m before owner 3.07 s) |
| Claim gating | every READ label gated by its play's truth windows (the build asserts) |
| qc-video (-16 LUFS config) | PASS: -16.0 LUFS, true peak -1.7 dBTP, no warnings |
| Floor flicker | 0 blinks in the frozen spans; 2 flagged frames at 22.10 s (O5's gold ring ends with the make, a hard end, not a flicker) |
| White / lost-context frames | none (max mean luma 117) |
| Skeleton motion (read 2 play) | 30 short flags (1 to 4 frames), same family as V3 (leg overreach, pelvis pops, the thrower out of bounds by design) |
| Debug text | none (no micro items) |

Silent review (done by me from a 1 fps contact sheet; no external reviewers): the hook names two finishes with O4/O5
in gold and X5 in red; the decision card READ 1 / READ 2 is on the frozen decision frame; READ 1 shows X5 STAYS, X4's
red route and 4 IS OPEN before the pass; READ 2 starts with a visible REWIND to the same frame, shows X5's red help
route, a frozen X5 HELPS frame with 5 ROLLS, then OPEN AT THE RIM and O5's layup; the recap uses one overhead for both.
Weak points: the recap overhead is small on a phone; the second-screen frames are still busy (four bodies close).
