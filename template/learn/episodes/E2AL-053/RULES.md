# E2AL-053 — The E2A 2-3 Matchup: documented rules

Lesson: *The 2-3 Matchup Zone Defense* (E2A Learn 053). This is the practical, advanced continuation of E2AL-024
*The Matchup Zone Defense* and uses the **same system family** (code: `learn/lib/matchup.py`, rule-simulated
defenders). The rules below are the ones every play in `plays.py` follows. Matchup zone rules vary between coaches:
this is **one coherent system, not the only valid interpretation** (the narration says so in chapter 2 and at the end).

Numbering: base 2-3 = X1 (left top), X2 (right top), X3 (left back line), X4 (middle back line), X5 (right back line).
Coach frame: the court seen from half court, basket at the bottom.

## R1 — Match the top
| Offensive front | X1 | X2 | X3 |
|---|---|---|---|
| Even (two guards) | left guard | right guard | stays on the back line |
| Odd (one guard) | the point | first wing on the right | **steps up** to the left wing |

## R2 — The back line matches from the inside out
The back-line defender nearest to the post takes the post; the other back-line defenders take the corners / short
corners. Applied to the three alignments taught in chapter 3:

| Alignment | X1 | X2 | X3 | X4 | X5 |
|---|---|---|---|---|---|
| 1-2-2 (024 base set: post on the right block, left corner) | point | right wing | left wing | left corner | post |
| Five-out (no post) | point | right wing | left wing | left corner | right corner |
| Four-out, one-in (two guards, two wings, middle post) | left guard | right guard | left wing | **post** | right wing |
| Three-out, two-in (one guard, two posts) | point | right wing | left wing | left post | right post |
| Overload (4 on the right, 1 on the left) | point (slides over) | right wing | lone left wing (weak side, in the paint) | right corner | post |

Before the first pass: count, call your man ("GOT THREE!", "CORNER!").

## R3 — Ball, gap, sink
- **On the ball:** pressure, about 1 m, between the ball and the rim, keep him in front.
- **One pass away:** on the line (in the gap, ready to help and to close out).
- **Two passes away:** sink into the paint — the zone part. The weak side protects the rim and closes out short on the
  skip, under control; everybody moves while the ball is in the air.

## R4 — Cutters: follow or transfer
| Situation | Rule |
|---|---|
| Perimeter cut through the lane | follow him to the **lane line**, call "YOURS!", the back-line defender answers "GOT HIM!", only then let go; go back to your area and pick up the player who **fills** it |
| Give-and-go (quick cut) | the passer's defender **jumps to the ball** (the cut goes behind him), then the same follow / call / hand-off |
| Baseline runner | the back line owns the baseline: the back-line defender follows him across, the far back-line defender takes him; the first one takes the post (inside out) |
| High-post flash | **no hand-off at the high post**: the flasher's defender goes with him, ball side; the back line holds the rim |

Short form: follow while he stays in your area or cuts toward the ball; hand him off when he enters a teammate's area,
and only after the call.

**Top defenders stay up (V3, owner review 20 Dec 2026):** X1 / X2 / X3 go with a cutter only while he crosses their
area; at the hand-off they come straight back up (never deeper than the top area's floor, about the free-throw-line
extended / elbow level: `matchup.py top_floor`, 4.6 m from the baseline). Deep positions belong to the back line.
**Baseline runner off a screen:** the receiving back-line defender reads the cut early and beats the runner to the
corner (ball side), before the pass.

## R5 — Screens
- **Off-ball screens (pin-down, baseline screen, screen away, stagger):** switch **by area**, called **before** the
  screen arrives: the screener's defender takes the cutter, the screened defender takes the screener. Nobody chases
  through. Consecutive screens: each screen gets its own call and its own switch.
- **Ball screens:** no switch. The guard fights over the top; the screener's defender shows and recovers.

## R6 — Rim and high post are always owned
- High-post catch: his defender is tight, between ball and rim; the guards drop into the passing lanes; the back line
  pinches.
- High-low (V3, owner review 20 Dec 2026): the low post's defender (X4) fights to the **high side** and closes the
  passing line from the high post; the top defender on his side (X3) drops into the gap between his man and the post,
  **ready to hit the catch** and get back out; the weak-side top defender (X2) **stays home** on his shooter. The
  defense protects the high-low without giving up an open three (the V1/V2 "weak side falls behind the post" answer
  is withdrawn: it left the weak-side shooter alone).

## R7 — Talk
Every match, exchange and screen is called (pins in the video: BALL!, YOURS!, GOT HIM!, SWITCH!, FLASH!, HIGH SIDE!,
GOT THE POST!, I GOT THE LOB!).

## Recovery and rebounding
- Penetration: the nearest back-line defender steps up and stops the ball; everyone rotates one spot toward the ball;
  on the kick-out, recover and **re-match** (find the man in your area, call him).
- After long cutting the matchup looks like man-to-man; areas still get filled, the weak side still sinks, the rim is
  still protected.
- Rebound: box out the man you have; one defender per attacker.

## Traditional 2-3 vs the E2A 2-3 matchup (final comparison of the lesson)
| | Traditional 2-3 zone | E2A 2-3 matchup |
|---|---|---|
| Guards | space | a man in your area |
| Shape | fixed 2-3, slides with the ball | copies the offensive set |
| Cutters | pass through areas, nobody follows | followed to the lane line, handed off with a call |
| Off-ball screens | mostly ignored (zone positions) | switch by area, called early |
| Rebounding | find a body | box out your matched man |
