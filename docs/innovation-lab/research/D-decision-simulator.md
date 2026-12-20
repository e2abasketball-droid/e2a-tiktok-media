# D. Rule-based offensive decision simulator

Status: **EXPERIMENT RUN (2026-12-20)**. Verdict: **CONTINUE as a QC / teaching aid** (7/10 coached answers with
transparent rules, every miss explained), **not** as an autonomous play designer.

## Problem
Given a frame of a canonical play, can a transparent rule set say what the ball holder should do (shoot, drive, pass to
whom) and agree with the coached answer? Uses: pre-check of Read-the-Defense questions, "why" captions, catching a play
whose coached answer is not supported by its own geometry.

## Method (`tools/lab/research/decision_sim.py`, stdlib only + node for the play dump)
Python re-implementation of the Visual Intelligence geometry (`template/src/lab/vi/analytics.ts`, same TH names and values):
shot window (nearest defender + closing speed after 0.5 s), passing-lane status (kinematic `reachIn` vs ball time:
available / threatened / interceptable / closed), driving lanes. Options are scored with an expected-points PROXY:
`points x VALUE[zone] x CONTEST[status]` for a shot, the rim value x lane quality x 0.8 per help defender for a drive, and
for a pass the receiver's best option at the projected catch x LANE[status] x 0.96. The value table is a coaching heuristic,
not make probabilities and not live-verified statistics (REVIEW_REQUIRED by a coach).

Model versions (all kept, `--model N`):
- v0: literal port of the VI functions.
- **v1 (default)**: three basketball fixes, each stated before re-running: (1) a defender within 1.5 m of the passer is
  on-ball pressure, not a lane blocker; (2) a drive ends at the rim: lanes go to three finishing spots and defenders within
  2 m of the rim count as help; (3) the ball in the air is defence time: the defender nearest the catch closes out for
  (flight - 0.25 s reaction - 0.15 s read).
- v2: v1 + on-ball CONTAIN rule (defender in front within 1.5 m costs the drive one level). Tested and rejected.

## Test set (coached answers taken from the plays themselves, not invented)
Read the Defense RTD-001..003 (`tools/lab/build_read_the_defense.py`), and the `branch.payoff` plays: decision time = the
release of the deciding pass/shot minus 0.1 s (catch time for the drive case).

| play | t | holder | coached | v0 | v1 | v2 | v1 margin |
|---|---|---|---|---|---|---|---|
| horns-rp-a-help | 7.40 | O1 | pass:O4 | drive MISS | drive MISS | drive MISS | 0.045 |
| horns-rp-b-stay | 7.40 | O1 | pass:O5 | OK | OK | OK | 0.074 |
| spain-d-drop | 2.30 | O1 | shoot | OK | OK | OK | 0.276 |
| chicago-v3-under-three | 2.87 | O2 | shoot | pass:O5 MISS | OK | OK | 0.328 |
| chicago-v3-trail-drive | 3.00 | O2 | drive | OK | OK | pass:O5 MISS | 0.058 |
| obs-b-noswitch | 8.53 | O1 | pass:O3 | OK | OK | OK | 0.281 |
| obs-a-switch | 11.30 | O1 | pass:O4 | drive MISS | OK | OK | 0.281 |
| lab-lm-wrong | 2.87 | O2 | pass:O3 | drive MISS | drive MISS | drive MISS | 0.091 |
| lab-lm-wrong | 4.30 | O3 | shoot | drive MISS | drive MISS | drive MISS | 0.338 |
| lab-lm-right | 4.10 | O3 | not a shot | OK | OK | OK | 0.583 |
| **total** | | | | **5/10** | **7/10** | **6/10** | |

## Why the misses happen (honest reading)
- horns-rp-a-help: pass to the pop scores 1.07, the drive 1.12 (margin 0.045 = a tie). The drive lane to the rim has 1.5 m
  clearance because X4 is tagging the roller **beside** the lane, not in it. The sim has no notion that X4 can rotate back to
  the rim: a "help can recover" term is missing.
- lab-lm-wrong 2.87: every kick-out lane is "closed" by the helper X4 standing 1.5-2 m in front of the driver. Real kick-outs
  go around/over him (overhead, wrap, bounce pass): the sim only models a flat chest pass. Pass types are the next feature.
- lab-lm-wrong 4.30: the play's claim says O3 is open (>= 2.2 m at the shot); at 4.30 the split defender is 3.3 m away but
  closing at 3.5 m/s, so the VI shot window says "tight" and the sim prefers attacking the closeout, which is itself a
  coached answer in many systems. Genuine disagreement between the play's claim and the VI threshold: flag for the coach.

## Verdict / next steps
- CONTINUE (cheap, deterministic, explainable): add pass types (overhead/bounce clear a defender within 2 m of the passer),
  a help-recovery term, then run it over every Read-the-Defense candidate frame as a gate ("does the geometry support the
  coached answer, by what margin?"). Margins < 0.1 = ambiguous frame -> move the question time.
- Do NOT present the values as probabilities. Thresholds remain REVIEW_REQUIRED by a coach.
- Tests: `tools/tests/test_lab_research.py` (unit rules + regression >= 7/10).
