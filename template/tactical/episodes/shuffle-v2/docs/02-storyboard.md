# Shuffle Cut V2: storyboard (as built)

Source of truth: `tactical/episodes/_gen-shuffle-v2.py` (every time below is computed from the narration word times in
`shuffle-v2.words.json`, so moving a line moves its shot). Duration 28.61 s, 1080x1920, 30 fps. Play times are engine
times (owner time + 0.6).

| # | Edit time | Shot | Camera | Play time | Narration | Graphics (progressive reveal) |
|---|---|---|---|---|---|---|
| 1 | 0.00-1.90 | HOOK | A low action, follows X1/O5/O1, pushes in | contact-0.22 -> freeze at the collision (2.82) | "One screen. One cut. And the defense is already late!" (urgent) | one title, one pin on X1, selective depth of field |
| 2 | 1.90-6.50 | COMPLETE ACTION | B broadcast, 15.6 m from the cut side, eases in to 11 m at the finish | 0.6 -> 5.2, real time | "This is the Shuffle Cut." | title THE SHUFFLE CUT + REAL TIME stamp only (no route graphics) |
| 3 | 6.50-11.95 | SETUP | B -> D tactical overhead -> A2 at the screen | rewind, entry pass, screen set, freeze on "defender." | "The ball swings to the wing... and the big sets the back screen, right behind the defender." | ball path O2->O3, then screener ring, THE BACK SCREEN (title + floor label, once), then cutter route, then X1 marker + vision cone |
| 4 | 11.95-16.90 | THE CUT | C cutter follow (follows O1/O5/X1, then O1/X1) | rewind to 1.22, x0.4 on the change of pace, plant 2.07, burst 2.17, shoulder 2.80 | "Now watch the cutter! He changes pace... plants... and explodes off the screener's shoulder!" | DOF on O1, CHANGE OF PACE chip, punch-in, EXPLODE title, trail on the real path, x0.4 stamp |
| 5 | 16.90-20.10 | ADVANTAGE | F replay, complementary angle from the cut side | brush -> contact+0.36 | "His defender is stuck chasing, a full step behind." | X1 ghost trail, separation line (only inside the validated "X1 delayed" window), open space at the catch spot, passing lane O3->catch, PASSING WINDOW chip |
| 6 | 20.10-23.70 | PAYOFF | E finishing: wide pass view -> catch -> glass | release 2.72 -> catch 3.45 -> release 4.1 -> make 4.55 | "The pass hits him in stride, and he's straight to the rim!" (payoff at 22.5 s) | ball path, IN STRIDE pin, DOF on O1, rim glow, LAYUP. chip, honesty caption "VS. THIS COVERAGE: X1 CHASES, NO SWITCH" |
| 7 | 23.70-28.61 | REPLAY + TAKEAWAY | overhead replay (all 10 players), pushes into the hook frame | quick replay screen -> make, rewind to the hook freeze | "Great offense isn't just about speed. It's about perfect timing." | SCREEN / CUT / FINISH titles, PERFECT TIMING. title, small E2A SPORTS stamp; last frame = hook frame (loop), no logo card |

## Openings compared (retention review)

- **Hook A (chosen candidate):** low action camera on the collision X1 -> O5 with O1 already gone, freeze on "late!".
- **Hook B:** starts on the cutter (camera C) as he plants, so the first frame is the cut, not the collision.

The comparison and the choice are recorded in `03-improvement-report.md`. No claim about performance is made: the choice is
based on what the first frame shows, not on data.

## Framing rules

- Basket at the top in every shot (all yaws in [-60, 0]).
- A close vertical camera cannot hold all ten players (O3 and the O4 corner are 12.5 m apart). The broadcast shot keeps 8
  of 10 (the static corner pair O4/X4 is out); the tactical overhead (shot 3) and the takeaway overhead (shot 7) show all ten.
- Framing is checked with `scripts/frame-fit.mts` on every 3rd frame for the players each shot is about.
