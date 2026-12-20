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
- v1c (named "v2" in the first run; renamed when the Wave C v2 was added): v1 + on-ball CONTAIN rule (defender in front
  within 1.5 m costs the drive one level). Tested and rejected. `--model v1c`.

## Test set (coached answers taken from the plays themselves, not invented)
Read the Defense RTD-001..003 (`tools/lab/build_read_the_defense.py`), and the `branch.payoff` plays: decision time = the
release of the deciding pass/shot minus 0.1 s (catch time for the drive case).

| play | t | holder | coached | v0 | v1 | v1c | v1 margin |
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

---

# v2 (Wave C, 2026-12-20): pass types, help recovery, explain-why, held-out test, RTD check

Status: **IMPLEMENTED, NOT DEFAULT.** v2 is not strictly better than v1 on the original 10 cases (6/10 vs 7/10), so by
the rule set for this wave **v1 stays the default** (`--model v1`). v2 is available with `--model v2`.

## What v2 adds (`tools/lab/research/decision_sim.py`, MODEL 3, `options_v2`)
Written down before the held-out set was scored (1-3), plus one structural fix found while reading misses (4):
1. **Pass types** chest (8.5 m/s), bounce (6.5), overhead (7.5), skip (7.0, any pass >= 9 m). Bounce / overhead are only
   considered when a defender is within 2 m of the passer and of the passing line; a bounce beats a defender up to 1.5 m
   along the line, an overhead one 0.8-2.2 m along it; nobody beats a defender standing ON the line (< 0.3 m). Slower
   types = longer flight = more recovery time. The chosen type and the alternatives are reported per pass.
2. **Help recovery** during the flight: every defender runs at the catch point after reaction 0.25 s + read 0.15 s, with
   acceleration / top speed capped at `min(VI TH, tools/lab/qc/limits.py acc_warn / speed_warn)` = 6.0 m/s^2 / 6.5 m/s;
   the defender who ends CLOSEST contests (not merely the nearest at the release). For a drive, any defender who can reach
   the finishing spot (minus 0.9 m reach) before the driver (5 m/s + 0.25 s gather) counts as help.
3. **Inbounder**: a holder out of bounds can only pass.
4. **Lead pass** (shared v1 bug): the lane and flight time go to the catch point (receiver + velocity x flight, clamped
   0.3 m inside the court), not to where a roller / cutter stands at the release. `v2a` = v2 without this step.
- **Explain-why**: every v2 option carries a one-line `explain` (`--play <id> --t <s> --explain`).

## Results (same protocol: decision time = the play's deciding mark - 0.1 s)
Held-out set: 12 cases from 12 plays not in the original set (`HELDOUT` in the script), coached answer quoted from each
play file's title / notes (source string per case). `python3 tools/lab/research/decision_sim.py --compare`:

| model | original 10 | held-out 12 | total |
|---|---|---|---|
| v1 (default) | **7/10** | 4/12 | 11/22 |
| v2a (1-3) | 6/10 | 5/12 | 11/22 |
| v2 (1-4) | 6/10 | **6/12** | 12/22 |
| v2 with the v1 1.5 m on-ball skip removed for chest passes (tested variant, rejected) | 5/10 | 6/12 | 11/22 |

Per case: `docs/innovation-lab/research/decision_v2/compare.json`; sheet:
`/mnt/project-files/E2A_INNOVATION_LAB/SHOWROOM/research/decision_v2/decision_v2_cases.png`.

What v2 fixes: horns-rp-a-help (X4 can now rotate to the rim: the drive loses to the pop), lab-lm-wrong 4.30, ddrag-a-pop,
blob-a-rim (inbounder + lead pass to the roller). What it breaks: chicago-v3-trail-drive (three helpers can reach the rim
before the driver: the help model punishes drives with no "drive-and-kick" credit), obs-a-switch (the recovering X3 keeps
his closing speed at the catch: the post feed reads contested), lab-lm-right (tie, margin 0.019).
Still missed by both: blindpig-b-kick (the helper is 2.2 m from the passer, just outside the 2 m bounce/overhead trigger;
NOT re-tuned to avoid fitting the held-out case), ddtr-a-roll / ddtr-b-skip (at the decision frame the two branches are
almost identical and the sim prefers the open pop; the X3 tag starts later), chicago-b-backdoor (the backdoor cutter is
judged at the catch against two recovering defenders), chicago-v2-a-trail (a trailing defender behind the shooter still
"contests" the pull-up: the shot window has no notion of a defender on the shooter's back).
Honest note: with the v1 on-ball skip kept for chest passes, a bounce pass never beats a chest pass (both skip 1.5 m);
only the overhead adds options. The value table (rim 0.62 / three 0.36 ...) is unchanged and still drives many misses
(an "open drive, no help" = 1.116 beats an open three 1.037).

## Read the Defense check (`tools/lab/research/rtd_check.py`)
Runs v1 and v2 on every RTD question frame, maps the quiz options to sim options and flags DISAGREE, CLOSE (top two quiz
options within 0.1), CLOSE_ALL (top two of all sim options within 0.1) and UNSTABLE (the best quiz option changes within
+-0.2 s while the holder still has the ball). Output: `docs/innovation-lab/research/rtd_check/rtd_check.{json,md}`.
RTD answers were NOT changed. For coach review:
- **RTD-001 (horns, X4 helps)**: v1 disagrees (keep/drive 1.116 vs pop 1.071, a tie); v2 agrees (pop by 0.266) but at
  t-0.2 s it prefers the roll: the read depends on the exact question time. Suggest checking that X4's tag is clearly
  visible at 7.4 s.
- **RTD-002**: v1 sees the drive close to the roll pass (0.074); v2 clear. **RTD-003**: clear in both.

## Next steps
- Drive-and-kick credit (a helper who commits leaves a man: value the kick-out) before re-weighing v2 against v1.
- "Defender on the shooter's back" term for trail / pull-up reads.
- More held-out cases (the e2al* lesson plays have dozens of coached reads) so that thresholds are not judged on 22 cases.
- Tests: `tools/tests/test_lab_decision_v2.py` (pass types, recovery, determinism, RTD mapping, regression floors).
