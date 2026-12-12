# E2A BASKETBALL ACTION CONTRACTS v1 (owner brief BSTS V3, 2026-12-11)

Every action in a play file must satisfy its contract. **Pre** = what must be true before, **Exec** = how it is animated,
**Post** = what must be true after, **Check** = the automatic flag (a PASS still needs a visual / sports review).
Ball possession states: `HELD` (one owner: hold / pocket / gather / present), `DRIBBLE`, `IN_FLIGHT` (pass / shot / layup),
`FREE_AFTER_MAKE` (only after a scoring event). Exactly one state per frame; one ball.

| action | Pre | Exec | Post | Check |
|---|---|---|---|---|
| PASS | passer HELD, ball gathered to the pocket ≥ 0.4 s before; body (upper AND hips/feet) turning to the target | step into the pass, release from the chest (chest/bounce) or above the head (overhead/lob), target = the catch point (moving receiver) | IN_FLIGHT from the passer's hands; passer follows the pass (no lateral drift) | `e2a_ball_control.py` PASS_ORIENTATION, PASS_LOWER_BODY, PASS_FLIGHT |
| CATCH | receiver ready (catchReady 0.45 s before), hands to the ball, facing it | catch on the spot or on a 2-count stop | HELD by the receiver; ≤ 1.0 m travel after a moving catch | BALL_SINGLE_STATE, BALL_CONTINUITY, NO_TRAVEL |
| DRIBBLE | HELD, legal start (ball leaves the hand before the pivot foot lifts) | floor contact ≤ 0.75 s apart while moving | ends with a gather (pick-up) | DRIBBLE_CONTACT, gates DRIBBLE_INITIATION / CONTROLLED_DRIBBLE |
| PIVOT / JAB | HELD after a pick-up | one pivot foot fixed; jab ≤ 0.4 m | no re-dribble after the pick-up | gates TRIPLE_THREAT_OR_PASS_READY, no illegal re-dribble |
| HANDOFF | giver = **STATIONARY_HANDOFF_HOLDER** (caught, feet set, active stance, waiting; never walks or dribbles to the spot); receiver approaches WITHOUT the ball ≥ 2.4 m/s | ball presented at hand height, **HANDOFF_TRANSFER_FRAME** with one owner, chests ≤ 1.0 m | receiver dribbles ≤ 0.2 s later (legal, explosive), giver clears only AFTER the transfer | STATIONARY_HOLDER (auto), gates HANDOFF_CONTACT / POSSESSION_TRANSFER / APPROACH, `qc-handoff` |
| STOP | dribbler at speed | decelerate < 0.4 m/s within 1.1 s of the peak | pass-ready / triple threat, no re-dribble | gates DECELERATION |
| SCREEN | screener stationary at contact, legal distance (blind screen ≥ 1 step) | defender meets the body (≤ 0.75 m, never through) | screener rolls / pops / clears; defender recovers compactly | validator "screen" rows |
| CUT | off-ball ready stance, timing after the screen is set (≥ 0.25 s) | explosive (≥ 5 m/s), direct path (≤ 1.25 × straight) | receives at the rim or clears | validator "cut + lob + finish" |
| DEFENSIVE RECOVERY | defender beaten / screened | compact chase, rim side, no idle, no passing through bodies | back to ≤ 1.3 m within 0.9 s | gates X1, "defence alive" rows |
| SHOT / LAYUP | HELD, gather, legal steps | release then make (make > release) | FREE_AFTER_MAKE through the net, nobody under it; play continues (no reset, no duplicate ball) | validator finish rows, gates "after the score" |

Tools: `tools/e2a_ball_control.py` (generic), `tools/e2a_regression_suite.py` (stable TEST ids), play gates/validators,
`scripts/qc-realism-v33.mts`, `scripts/qc-handoff.mts`. First play written against these contracts: `plays/bsts-v3.json`.
