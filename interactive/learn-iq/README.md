# E2A Learn · Basketball IQ Trainer (prototype V01, Master Prompt phase 6)

Local, offline interactive trainer: a play from a delivered E2A Learn masterclass runs on a court diagram, pauses at the
decision, the viewer picks one of three reads, and the CORRECT read plays out (the real play). Wrong options are
explained in text, never animated. Fork of the Innovation Lab "Read the Defense" player (branch `claude/project-thread-r27ykq`).
Status: CANDIDATE, coach review pending. Not published. No accounts, no analytics; progress only in localStorage.

## Situations (7 questions, the 5 asked for + 2 follow-ups)
| ID | Situation | Source play (current master) | Correct read |
|---|---|---|---|
| IQ-01 | PnR vs drop | E2AL-004 `drop-pullup` | Pull up in front of the big |
| IQ-02 | PnR vs aggressive defense (blitz) | E2AL-004 `blitz-short` | Short roll (4 v 3) |
| IQ-02b | Blitz, step two | E2AL-004 `blitz-short` | Low man steps up → weak-side corner |
| IQ-03 | Weak-side help read A | E2AL-007 `mid-x5` | Big's defender helps → drop-off |
| IQ-03b | Weak-side help read B | E2AL-007 `mid-x2` | Wing's defender helps → kick-out |
| IQ-04 | Attacking a closeout | E2AL-020 `ex2` | Flying closeout → drive past his shoulder |
| IQ-05 | 3 v 2 (defending) | E2AL-038 `c5-tandem` | Bottom takes the ball, top drops |

Every feedback line paraphrases the narration of that master (field `source_line`).

## Build and checks
```
# props = git show origin/<branch>:template/learn/episodes/E2AL-NNN/e2alNNN.props.json  > DIR/NNN.json
python3 -I interactive/learn-iq/build_scenarios.py --props-dir DIR --selftest   # writes scenarios.json
python3 -I interactive/learn-iq/build_single.py                                  # dist/e2a-learn-iq.html (offline)
```
`validate()` refuses to write unless, for every question: the correct option is what the play actually does after the
pause (same passer/receiver, or shot vs drive by the holder), and the tell is visible at the pause (drop: X5 ≥ 2 m deeper
than the ball; blitz: X1 and X5 within 2.2 m of O1; step two: X3 > 3 m from O3; help: the helper is the closer one and
left his man more; closeout: X3 ≥ 3 m/s at the pause; 3 v 2: X2 is the bottom man and takes O2, X1 drops ≥ 1 m).
`--selftest` flips every answer and requires validate() to catch each flip (current: all caught).
Source branches: 004 `cwbw97`, 007 `41dscu`, 020 `vquqju`, 038 `3wfnbj` (branch of the last merged masters PR).

## Known limits
- 2D top view, ball height simplified (arc on passes and shots). Ball in hand drawn 0.4 m in front of the holder.
- Same diagram convention as Read the Defense (endline at the top); prompts avoid "left/right".
- IQ-05 is a transition play: X3 and X4 are still running back (the master shows the same).
