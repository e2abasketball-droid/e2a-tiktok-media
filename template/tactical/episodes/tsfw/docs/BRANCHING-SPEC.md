# Branching decision-point specification: Two screens. Four ways to score

All times are owner seconds (`t = 0` at the set). The engine plays the same moment at `t + 4.0` (the play files start
with 4 s of pre-roll). Owner coordinates: origin at the centre of the baseline, x lateral (+ = right as you face the basket),
y toward half court, hoop at (0, 1.575). Source: `template/tactical/specs/_gen-tsfw.py`.

## Structure

```
COMMON_SETUP (0.00–1.95)    2-1-2 set; O2 jogs to X1, O5 cuts up to X2's right shoulder
SCREEN_ACTION (1.95–2.10)   both screens set (stationary), >= 0.1 s before the dribble
BALL_HANDLER_ADVANTAGE      O1 dribbles left wing -> over the top -> right wing (2.10–4.90); X1 / X2 held
DEFENSIVE_DECISION_POINT    t = 4.00: O1 past both screens, X3 and X5 have not committed
  ├─ BRANCH 01 CUT     (REFERENCE)    X3 steps up 4.15 -> O3 cuts 4.45 -> bounce pass 5.55 -> catch 6.05 -> layup -> make 6.95
  ├─ BRANCH 02 THREE   (HYPOTHETICAL) X3 / X5 stay home -> O1 squares up behind the line -> shot 5.15 -> make 6.20
  ├─ BRANCH 03 INSIDE  (HYPOTHETICAL) X5 steps out 4.15 -> O5 dives 4.35 -> lob over X5 5.55 -> catch 6.10 -> make 7.05
  └─ BRANCH 04 EXTRA   (HYPOTHETICAL) branch 01 until the pass, X5 rotates on the pass 5.70 -> O3 bounce pass to O5 6.55
                                      -> catch 6.85 -> layup 7.20 -> make 7.60
```

## Shared state

Each branch is its own play file (`template/tactical/plays/tsfw-{cut,three,inside,extra}.json`). All four use the same
common moves up to the decision point. `episodes/tsfw/_validate.sh` checks this. It samples all ten players and the
ball at t = 4.00 in every branch and compares them. Largest difference: **4.7 cm** (X3's footwork solver; tolerance
6 cm). Verdict PASS (`validation/decision-point-state.json`).

The edit relies on this. Every rewind runs the play just shown backwards, to a moment at or before t = 4.00, and then
cuts to the next branch at that same moment. Before the decision point the branches are identical, so the cut does not
jump.

| Player | Position at the decision point (owner m, approx.) | Role |
|---|---|---|
| O1 | right wing, coming off O5 | ball, outside 6.9 m from the rim |
| O2 | screening X1 (left elbow) | first screener, pops after |
| O5 | screening X2 (right elbow, ball-side shoulder) | second screener, rolls / dives |
| O3 | lifted from the right corner (6.6, 3.6) | baseline cutter |
| O4 | lifted on the weak side (-6.1, 4.0) | spacing |
| X1, X2 | held by the screens | top line |
| X3 | right low block area, not yet moved | decides read 1 / 2 |
| X5 | middle of the lane, slightly ball-side | decides read 3 / 4 |
| X4 | weak-side low, in the lane | helps late in reads 1 / 3 |

## Per-branch truth windows

The validator (`tools/tsfw_validate.py`) writes the time windows in which each on-screen claim is true. The windows
cover `x3_out`, `baseline_open`, `o1_open`, `x3_home`, `middle_open`, `x5_out`, `x5_help`, `o5_open` and others. The
edit generator (`template/tactical/episodes/_gen-tsfw.py`, `gate()`) only shows a label, ring or space graphic inside
the window where its claim is true. If the claim is never true in that shot, the generator fails.

Validation results (per read: checks passed, warnings, failures):
- Cut: 39 passed, 0 warnings, 0 failures.
- Three: 33 passed, 1 warning, 0 failures.
- Inside: 39 passed, 0 warnings, 0 failures.
- Extra: 47 passed, 0 warnings, 0 failures.

Details are in `validation/*.md`.

## X4 / O4 (weak side) and the fifth read

- O4 lifts to the weak wing between 2.30 and 4.25. This keeps X4 honest.
- X4 slides into the lane before the decision point. It arrives late to help on O3 (read 1) and on O5 (read 3).
- In read 4, X4 holds the weak side until the extra pass (6.85) and only then comes over, late. If X4 rotated early to
  O5, the next pass would be the kick-out to O4. That fifth read is **not animated**, to keep the pace. It is the
  pinned-comment question in `SOCIAL-COPY.md`.

## Hypothetical label

Only branch 01 is in the owner's reference. Branches 02–04 are E2A teaching variations, and they are labelled as such:
- the canonical files say `source: HYPOTHETICAL`;
- `SOURCE-ANALYSIS.md` says so;
- in the video they are framed as "what if the defense…".
