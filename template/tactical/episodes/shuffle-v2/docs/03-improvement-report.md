# Shuffle Cut V1 -> V2: improvement report

| Area | V1 | V2 | How it was checked |
|---|---|---|---|
| Duration | 36.75 s | 28.61 s (chosen from the narration: the brief's 30-32 s would have needed slower lines or held frames) | ffprobe |
| Hook | 4.3 s, four overlapping bodies, three graphics at once | 1.9 s, starts on the cutter as he plants (Hook B), one title + one pin, freeze on "late!" | contact sheets of both hooks |
| First full view of the play | 4.3 s, fixed camera 20 m away, players ~5 % of frame height | 1.9 s, broadcast camera 15.6 m from the cut side, players about twice as large, 8 of 10 in frame | frame-fit, contact sheet |
| Repetition | the screen shown three times, three labels saying BACK SCREEN at once | setup once (one label), cut once, one replay that adds new information (pursuit, open space, passing window) | storyboard |
| Payoff ("rim!") | 26.30 s | 22.49 s (3.8 s earlier). As a share of the video it is 79 % because the whole video is shorter | word times |
| Ending | 9.3 s with a 2.5 s frozen frame and a logo card | 4.9 s overhead replay SCREEN / CUT / FINISH + statement, ends on the hook frame (loop), no logo card | qc-floor-flicker spans, contact sheet |
| Narration | explained the screen three times | 10 lines, one take of the approved narrator (Nathaniel), tags per phrase, arc urgent -> curious -> rising -> payoff -> calm close | `script.json`, Scribe word times |
| Cameras | 7 orbit rigs, wide | 6 named rigs (A low action, B broadcast, C cutter follow, D tactical overhead, E finishing, F replay), tuned with frame-fit sweeps | frame-fit per shot |
| Graphics | several at once | progressive reveal: screener ring -> cutter route -> defender (marker, vision) -> open space -> passing window; claims clipped to validated truth windows | generator `gate()` |
| Depth / look | none | subtle selective depth of field on the key player in the hook, cut and payoff (new opt-in `dof` screen item). No glow or flash added. The arena lighting was not changed (it already has contact shadows and a soft overhead key) | stills |

## Opening comparison

Both hooks end on the same freeze. Hook A (low camera on the collision) starts with four bodies overlapping. Hook B
starts on the cutter as he plants, with the screen in front of him, and reaches the same freeze. B was chosen because its
first frame shows a clearer subject and motion. This is a judgement from the frames, not performance data; nothing here
claims a view or retention result.

## Animation (engine, before any edit)

| Defect (motion validator) | V1 | V2 |
|---|---|---|
| Leg overreach | 6 moments, up to 2 frames | 6 moments, 1 frame each (ground-phase leg cap `motionTune.capLeg 0.93`) |
| Layup landing | O1 stopped dead on the landing spot | two decelerating steps to a spot clear of the ball's fall line |
| Palm gap at release | 5.5 cm, 1 frame | 5.5 cm, 1 frame (not fixed) |
| Pelvis pop at landing | 67 m/s^2, 1 frame | 70.6 m/s^2, 1 frame (slightly worse; not fixed) |
| Foot slide / body intersections / ball in body | within tolerance / none / none | within tolerance / none / none |
| Tactical validator | PASS 65 / 3 warn / 0 fail | PASS 65 / 3 warn / 0 fail |

Two engine experiments were reverted because they made things worse: a "behind the defender" path tweak in the motion
library (created a foot slide for X3) and a support-weight cap (`capSupport 0.2`, worsened the landing pop).

Fixed-camera diagnostics (no graphics, no narration, no cuts, real time then x0.5): `renderA-half2` (all ten players)
and `renderA-screen` (close fixed view of the screen). Reviewed with contact sheets: the screen is set and held, X1 runs
into it, O1 bursts off the screener's shoulder, the pass and the layup read, nobody passes through anybody.
