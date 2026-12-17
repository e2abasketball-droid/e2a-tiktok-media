# BSTS V2 - reusable systems (11 Dec 2026)

Everything below is **opt-in**: no engine default, no other play and no V1 file changed. V1 (`plays/bsts.json`,
`episodes/bsts/*.py`) is untouched and still renders as delivered.

## 1. E2A HANDOFF SYSTEM V2 (generator pattern + gate)
Where: `template/tactical/specs/_gen-bsts-v2.py` (phase 2) + `tools/bsts_v2_gates.py` (scope `handoff`).
State sequence written into the play (all times measured from the engine dump, not from the spec):

| State | How it is built | Gate |
|---|---|---|
| APPROACH | giver brings the ball with 2 dribbles to a spot that leaves >= 3 m of downhill exit; receiver drifts away (stop, v0 = 0) and comes back at speed | receiver speed at transfer >= 2.4 m/s |
| TRANSFER | hand to hand, receiver `catchReady` 0.1 s before contact, one ball | centre reach 0.6-1.05 m; ball <= 26 m/s every frame (no teleport); `scripts/qc-handoff.mts` fingertip PASS |
| IMMEDIATE DRIBBLE | pocket/rip <= 0.2 s then ball to the floor | rip <= 0.2 s, first floor contact <= 0.45 s after transfer |
| EXPLOSIVE EXIT | `run(v 4.8, acc 5.5, dec 6.5)` on a smooth path split at the hand-off point | 2-4 floor contacts, peak >= 4.2 m/s and >= catch + 1.2 |
| SPORTY STOP | dec 6.5, then live read | stop (< 0.4 m/s) <= 1.1 s after the peak |
| PASS-READY | optional probe + retreat dribble, pick-up = triple threat, legal jab | jab <= 1.3 m/s and <= 0.4 m; no re-dribble after pick-up |

Reuse: copy phase 2 of `_gen-bsts-v2.py` (HO spot, DRIFT, O1_PATH split, ball events) and run
`python3 -I tools/bsts_v2_gates.py --play <play.json> --dump <dump.json> --out <md>`. The gate reads marks from the play's
`marks` block (hoT0, hoT1, o1stop, pickup, jab0, lob); a new play must write the same marks.
Edit rule: the transfer and the exit are shown at 0.9-1.05x (generator asserts the speed band); slowing a decelerating
dribble reads as "walking with the ball" (V1 root cause).

## 2. E2A DEFENSIVE RECOVERY SYSTEM V3
Where: `template/tactical/specs/def_recovery.py` (pure Python, no engine change).
- `recover(man, screener, x0, t0, t1, t_set, t_recog, others, **kw)` -> keyframes, state timeline, report.
  A 120 Hz kinematic agent whose target is recomputed every step from the REAL attacker track (inside shoulder = attacker +
  `gap` toward the rim + `ahead` along his heading), perception delay, contact fight (`delay`, `v_fight`), tangent steering
  round the screener and `others` (never through a body), accel/turn limits, and stance micro-adjustments instead of a hold.
  States: ON_BALL_DEFENCE, HANDOFF_RECOGNITION, SCREEN_NAVIGATION, IMMEDIATE_RECOVERY, HIP_CONTAINMENT, BALL_BASKET_ALIGNMENT,
  DEFENSIVE_STANCE.
- `gap_fn(t)`: time-varying gap (used in BSTS V2 for X1's drop step on the jab: 1.0 -> 1.55 m) so the lob window is real
  without the defender standing still.
- `inside_metrics()`, `static_spans()` (finds frozen defenders), `alive()` (turns frozen spans into stance shuffles).
Measured in BSTS V2: X1 max separation 2.50 m during the screen, recovered in 0.52 s, stabilised 0.99-1.10 m, always on the
rim side (min projection 0.78 m), top speed 4.63 m/s, no idle > 0.5 s.
Gate: `tools/bsts_v2_gates.py` scopes `x1` and `defence` (X1-X5 never frozen >= 0.8 s).
Limits (honest): parameters were tuned for one hand-off geometry; on a new play re-run the gate, do not assume.

## 3. Other reusable pieces from V2
- `tools/bsts_v2_gates.py`: handoff / X1 / defence / post-score-ball gates (23 checks) from a 60 Hz dump.
- Post-score ball fix: scorer lands sideways and walks off; the ball after the make is checked >= 0.4 m from every body.
- `episodes/bsts/v2/_gen-bsts-v2-tests.py`: technical previews without graphics (tactical + lateral + half-speed repeat),
  silent voice, no subtitles. Pattern for "validate the motion in isolation before the edit".
- `episodes/bsts/v2/_hooks-bsts-v2.sh`: hook previews from a separate hooks take; voice cut before the next hook's first word.
