# Box Elevator V2: errors report (owner brief 2026-12-06 19:33Z)

| # | Error (V1) | Root cause | Fix (V2) | Measured |
|---|---|---|---|---|
| 01 | O5 hips rotate ~180° over planted feet (14.4–16.5 s) | realism-v3-3 turns the clip heading inside 'stand' segments (face targets, up to 6 rad/s) but only creates footsteps in 'move' segments, so pelvis/chest rotate over locked feet. Generic: 9/10 players in V1. | **Natural Pivot System** (opt-in `play.turnSteps`, library33.ts): standing turn rate capped 3.2 rad/s + automatic one-foot pivot steps (0.2 s) when the heading leaves a planted foot by > 24°; shot window protected | qc-body-twist33: twist/torso/spin frames A 890 → 25, B 795 → 26; max hip-vs-feet 180° → 88° (only short transitional blips) |
| 02 | X3 stuck behind the stagger (9–13 s), 7.25 m behind O3 | X3 path was a static detour, not a chase | lag-follow chase on O3's own track (0.22 → 0.38 → 0.52 s lag at screens 1/2), contact push into each screener, Gaussian smoothing; no independent slow-down | max O3–X3 separation 7.25 → 2.72 m |
| 03 | O4 / defenders static (13.5–18 s) | stand segments with no stance changes | screeners now decelerate softly (acc 3.5 / dec 3.0–3.2), pivot steps make standing players re-orient with their feet, X5 shows and recovers, X2 trails and closes out | partial: idle micro-motion of off-ball players is still limited (see limits) |
| 04 | Screener postures unclear | tall translucent screen panels hid the bodies | flat floor screen indicators (`screen.flat`), Elevator Doors V2 flat; bodies always visible | visual |
| 05 | Cluster/collisions 19–22.5 s | X2/X5 end spots overlapping in option B | moved end spots, X5 recovery on the rim side of O5 | validator 29/29, min body distance 0.57 m (≥ 0.5) |
| Hook | White flash on frame 0 | a `flash` screen item in the V1 hook | removed | frame-0 mean luma 116 (no white) |

Defence: X2 at release A 5.35 → 2.27 m (late contest); B: X4 → O2 1.13 m at the catch (switch-out), X5 → O4 1.69 m (rim help respected; advantage area sized away from X5).
Validators: scripts/test-play.mts 56/56, tools/box_elevator_validate.py 29/29.
Known limits: off-ball idle micro-motion still basic; two transitional twist blips ≤ 88° (O2 set-up step, O4 at 3.9 s); the cut replay uses a low camera where the flat corridor reads as a light panel.
