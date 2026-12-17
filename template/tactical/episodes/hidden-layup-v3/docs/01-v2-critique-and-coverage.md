# The Hidden Layup V2: critique and coverage correction (V3 brief steps 1 to 5)

V2 master: `e2a-hidden-layup-blob-v2-master.mp4` (27.99 s), play `tactical/plays/hidden-layup.json`, edit
`tactical/episodes/_gen-hidden-layup.py`. V2 is kept unchanged; V3 lives in new files.

## What the V2 data says (measured, not judged by eye)

The new advantage validator (`tools/screen_advantage.py`) was run on V2's own simulation (120 Hz frames).
Verdict **FAIL** on three of eight measured questions:

| Question | V2 measurement | Why it matters |
|---|---|---|
| Q4 cutter gains advantage | separation 2.02 m at contact, 2.14 m at release, **1.87 m at the catch** (shrinks) | the screen did not create the separation: it already existed before contact |
| Q6 help switch | X5 **0.86 m** from O4 at the pass release | X5 was effectively on O4 when the ball was thrown (V2's validator checked X5 at the layup release instead) |
| Q7 cutter available | X4 1.87 m and **not behind** O4 (closer to the passer) | the lane to the rim was not clearly open |

Root cause: in V2, X4 *showed* on O1's cut (helped from 1.5 to 2.4 owner seconds). O4's separation came from
X4's help on the first cut, not from O5's screen. The video's text even said so ("VS. THIS COVERAGE: X4 HELPS ON THE
FIRST CUT, NO SWITCH"), which contradicts the narration ("his defender runs straight into the second screen").

## Timestamped critique of the V2 master

| V2 time | Problem | Brief item |
|---|---|---|
| 0.00 to 2.84 | Hook is a low follow where O4, O5 and X4 overlap; the viewer cannot tell who is open | A |
| 2.84 to 6.46 | Long formation shot with ten markers and a legend before anything happens | structure |
| 6.46 to 10.87 | First screen narrated as "pulls two defenders": true only because X4 helped, which is the coverage contradiction | coverage |
| 12.42 to 14.09 | Second screen lasts 1.7 s in a close follow; the SCREEN 2 tag appears while bodies overlap, so the screen itself is unclear | A |
| 14.09 to 18.59 | Continuous slow motion for 4.5 s; X4's real route is a ghost trail that is hard to read; no comparison of X4's long path with O4's short path | B, C |
| 18.59 to 21.66 | The pass is shown from the thrower and then cut low at the glass: thrower, corridor, cutter, X4 and X5 are never in one view | D |
| 18.59 to 21.66 | The finish cuts away before the release clearly reads | E |
| 21.66 to 27.99 | Replay shows the whole play (both screens) at length | F |
| 21.0 to 21.66 | Debug text on screen: "VS. THIS COVERAGE: X4 HELPS ON THE FIRST CUT, NO SWITCH" | G |

## Coverage correction (single scenario)

V3 uses the brief's preferred scenario, and only that one:

* man-to-man; X1 follows O1 to the corner (O4's first screen only slows X1, no switch);
* **X4 stays home on O4** for the whole first screen (never more than 1.4 m from O4; never within 1.8 m of O1);
* O5 screens for O4; X4 tries to go over the top, runs into O5 and has to take the long way around;
* X5 stays with O5 (no switch: 1.64 m from O4 at the pass release, measured);
* O3 throws to O4 at the rim; O4 finishes.

The play validator `tools/hidden_layup_validate.py` gained a coverage mode (`coverage.x4_show: false`) that checks
exactly these statements; the V2 behaviour (`x4_show` true, default) is still validated as before.
