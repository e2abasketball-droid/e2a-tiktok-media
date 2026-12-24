# E2A Lab ball state machine - findings on the 23 catalogue plays (2026-12-20)

Run: `python3 -I tools/lab/ball/run_ball_v2.py catalog --out /tmp/lab/ball/cat --feet` on lab/ball (engine dumps at 60 Hz
from `scripts/dump-play-frames.mts`; V3.3 feet at 30 Hz from `dump_feet33.mts --compile`). Fixtures: 23/23 checks behave.
States seen over the 23 plays (frames): DRIBBLE 3334, HELD 1423, SCORED 1399, SHOT_FLIGHT 776, PASS_FLIGHT 767, CATCH 258,
PASS_RELEASE 142, SHOT_RELEASE 112. No REBOUND / LOOSE in the catalogue (no misses): those states are only exercised by the
fixtures. 40 held-ball segments checked with feet: 37 LEGAL, 1 WARN, 2 N/A (throw-ins in the 1-2-1-1 press plays).

## Table
| play | FAIL (dump, CoM) | WARN (dump, CoM) | FAIL (V3.3 feet) | WARN (V3.3 feet) | pass orientation (base / --pocket) |
|---|---|---|---|---|---|
| spain-a-roll | - | - | - | - | O1->O5 chest 55.0deg -> pocket ok |
| spain-b-pop | - | - | - | - | O1->O2 chest 12.0deg -> pocket FAIL |
| spain-d-drop | - | - | - | - | - |
| spain-e-switch | - | - | - | - | O1->O5 bounce 0.0deg -> pocket ok |
| hammer-a-skip | - | - | - | - | - |
| hammer-b-rim | - | - | - | - | - |
| elevator-a-chase | - | - | - | - | - |
| elevator-b-switch | - | - | - | - | - |
| horns-rp-a-help | - | - | - | - | - |
| horns-rp-b-stay | TRAVEL | - | - | - | O1->O5 chest 2.6deg -> pocket ok |
| chicago-v3-trail-drive | - | - | - | - | - |
| chicago-v3-under-three | - | - | - | - | - |
| floppy-a-curl | - | - | - | - | - |
| floppy-b-fade | - | - | - | - | - |
| pistol-a-under | - | - | - | - | - |
| pistol-b-over | - | - | - | - | O2->O5 bounce 0.2deg -> pocket ok |
| slip-a-dive | - | - | - | - | - |
| slip-b-pullup | - | - | - | - | - |
| zone23-a-nail | - | - | - | - | - |
| zone23-b-skip | - | - | - | - | O1->O2 chest 0.1deg -> chest FAIL |
| zone23-c-slow | - | - | - | - | O1->O2 chest 0.1deg -> chest FAIL |
| e2al5-deny-good | - | - | - | TRAVEL | - |
| e2al5-broken-good | - | - | - | - | O1->O3 overhead 3.0deg -> overhead FAIL; O3->O5 chest 12.9deg -> chest FAIL |

### Error detail

| play | t | code | level | basis | who | info |
|---|---|---|---|---|---|---|
| horns-rp-b-stay | 8.02 | TRAVEL | FAIL | heuristic | O5 | runs 0.32 s at > 1.3 m/s while holding after the stop/catch |
| e2al5-deny-good | 2.80 | TRAVEL | WARN | feet | O1 | 3 steps after the gather (feet), 3rd at 3.4 s by the pivot foot, 0.17 m (25.2.2) - small shuffle, check visually |

## Reading the findings
- **21/23 plays: no state-machine FAIL** with either evidence mode (no double dribble, teleport, floating ball, dribble
  without floor, pass through a body, catch miss, phantom score).
- **horns-rp-b-stay O5 (8.02-8.87 s)**: the centre-of-mass heuristic flags a TRAVEL (standing catch, then 0.32 s at
  > 1.3 m/s, 0.7 m, then the layup). The V3.3 feet (this play IS `v33: compile`, so they are the rendered feet) say LEGAL:
  a free-foot step and a take-off. Most likely a heuristic false positive; worth one visual look, not a fix.
- **e2al5-deny-good O1 (2.80 s)**: feet WARN. O1's centre is still (0 m/s) but the V3.3 solver re-plants the feet while
  he holds the ball (3 landings, the 3rd by the pivot foot, 0.17 m). Below the 0.25 m FAIL threshold: a stance
  "shuffle" visible in close-ups. Suggestion for the motion team: idle-with-ball should keep one foot locked.
- **Pass orientation** (base rule vs opt-in pocket): spain-b-pop O1->O2 fails both ways - the body is 12 deg at the
  release but 141 deg 0.2 s before (a last-frame snap, not a pocket question). zone23-b-skip / zone23-c-slow O1->O2:
  upper body squared but the lower-body facing is 65 deg off at t0 (inbound/first pass at 0.33 s: no preparation time).
  e2al5-broken-good: overhead O1->O3 and chest O3->O5 have the same "snap" pattern (prep 74 / 131 deg). These are the
  base validator's rules; the pocket flag does not (and must not) change them.

## The pocket-pass question (spain-a-roll O1->O5)
Measured: body heading vs the receiver = **55.0 deg at release, 49.9 deg at t0-0.2, lower body 55.3 deg**; authored as
`chest` (limit 35) -> FAIL in `tools/e2a_ball_control.py`.

**Proposal (not imposed):** a `pocket` class, limit **60 deg at release / 75 deg at t0-0.2 / 70 deg lower body**, applied
only with `pocket_pass.py --pocket` and only to passes that are explicitly `style: "pocket"` or meet ALL of: passer
dribbling until <= 0.30 s before the release, receiver set a `screen` action that started before and ended <= 3.0 s before
the release, pass <= 6.5 m, style chest/bounce.
**Justification** (basketball reasoning; coaching sources not live-verified from this container): the pocket pass is a
one-hand push / bounce pass off the dribble, released from the dribbling-hand side into the gap between the two
screen defenders. The handler keeps shoulders and hips downhill to keep the drive threat and freeze the help, so the arm,
not the chest, aims the pass: 45-60 deg between the body and the roller is the normal look, not "passing without squaring
up". Beyond ~60 deg the ball goes behind the hip (wrap-around), a different skill that should stay flagged.
With the flag: spain-a-roll O1->O5 -> pocket, OK; spain-e-switch / pistol-b-over / horns-rp-b-stay pocket candidates were
already OK; spain-b-pop stays FAIL (its problem is the 141 deg snap). Without the flag every verdict equals the base rule
(tested: `test_flag_does_not_touch_other_passes`).
**Better authoring alternative**: mark the pass `style: "bounce"` (the engine then draws the floor bounce that a pocket
pass usually has) - the limit would be 40, still below 55, so the owner decision is whether to accept a `pocket` style
(60) in the base LIM table. Nothing was changed in the base validator or in any play.
