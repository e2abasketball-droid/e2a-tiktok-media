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

---

# v3 (Wave F, 2026-12-20): drive-and-kick + behind-the-shooter, held-out set 2

Status: **IMPLEMENTED, DEFAULT** (`MODEL = 5`, `--model v3`). Rule fixed before scoring: v3 becomes the default only if it
is >= v1 on every case set. It is (7 vs 7, 6 vs 4, 7 vs 6). All previous models stay selectable
(`v0 v1 v1c v2 v2a v3 v3dk v3bh`).

## Protocol against overfitting
1. **Held-out set 2 frozen first** (`HELDOUT2`, commit `23d39c7a`, before any v3 code existed). Selection rule written
   in the code: every half-court E2A Learn "read N" family in `template/tactical/plays/e2al*.json` whose reads end in a
   ball-holder decision: E2AL-001 ch4 r1-r3, E2AL-003 r1-r3, E2AL-008 ch4 r1-r3 + ch7 r1-r3, E2AL-034 r1-r3. Excluded by
   the rule: `e2al34-r4` (a reset) and the full-court press families. 16 cases / 15 plays (e2al8-c4-r1 names two
   decisions). Coached answer quoted from each play title (a test checks the quote is in the title). Same timing
   protocol (deciding mark - 0.1 s). New answer type `keep` (shoot or drive) for "attack the space".
2. v3 constants fixed before v3 was scored and not changed afterwards: `DK_COST 0.92`, `DK_STOP_M 1.5`, `BEHIND_GAIN 1.0`.
   The 2 m bounce/overhead trigger (blindpig-b-kick at 2.2 m) was NOT retuned.

## What v3 adds (`decision_sim.py`, v3 block)
- **(a) Drive-and-kick credit.** Drive = max(finish, kick). The first helper to arrive (v2 help model) leaves his man (play
  `guards`, else the team-mate he is nearest defender to). Kick = v2 pass value from the kick point (where the driver is
  when the helper arrives, >= 1.5 m before the finishing spot; helper placed in front of the driver at reach) to that
  man, x 0.92. One level only (a receiver's drive is v2, no recursion). Explain line names helper, target and both values.
- **(b) Behind the shooter.** A defender's distance counts as d x (1 + 1.0 x w), w = max(0, -cos theta), theta between
  shooter->rim and shooter->defender (0 = level or in front, 1 = directly behind). The contesting defender is the one with
  the smallest effective distance.

## Results (`python3 tools/lab/research/decision_sim.py --compare`, per case in `decision_v3/compare.json`)

| model | original 10 | held-out 12 (Wave C) | held-out set 2 16 (Wave F) |
|---|---|---|---|
| v1 | 7/10 | 4/12 | 6/16 |
| v2 | 6/10 | 6/12 | 7/16 |
| v3dk (v2 + a) | 6/10 | 6/12 | 7/16 |
| v3bh (v2 + b) | 7/10 | 6/12 | 7/16 |
| **v3 (default)** | **7/10** | **6/12** | **7/16** |

Sheet: `/mnt/project-files/E2A_INNOVATION_LAB/SHOWROOM/research/decision_v3/decision_v3_cases.png`.

Honest reading:
- (b) fixes obs-a-switch (the post feed no longer reads contested; cause not traced beyond the case result). On chicago-v2-a-trail it works as
  intended (the pull-up goes from tight to **open**, 0.80) but the open three to O5 (1.037) still wins: the residual cause
  is the value table (open mid 2 x 0.40 < open three 3 x 0.36 x 0.96), not the contest.
- (a) fixes lab-lm-right and e2al8-c4-r1 (drive), but breaks lab-lm-wrong 4.30 (attacking the closeout and kicking now
  beats the shot) and e2al8-c4-r1 at the pass (O3 is already driving: "keep driving and kick later" beats "kick now" by
  0.5 = the credit has no notion that the drive is already used up). chicago-v3-trail-drive is still a miss but the gap
  shrank from 0.17 to 0.039 (kick to O3 0.707 vs direct pass to O5 0.746).
- v3 is not strictly better than v2 on held-out sets (6 = 6, 7 = 7): the case count changes are swaps, not gains. The
  gain over v1 on the held-out sets is real (+2, +1), the original set is a tie.
- Set 2 exposes a new structural limit: in the zone reads (e2al8-c7, e2al-c4-r3) every perimeter player is "open three"
  = 1.037 and ties are broken by id (margin 0.0). The value table saturates; the sim cannot tell which open man the read
  frees. Next: a "who did the defence just leave" term (change of nearest defender over the last 0.5 s) instead of
  static openness, and a coach-reviewed value table.

## Read the Defense check
`rtd_check.py` now runs v1, v2, v3. v3 agrees with all 3 RTD answers; RTD-001 is CLOSE (0.083) and UNSTABLE (roll at
-0.2 s) under v3, RTD-002 / RTD-003 OK. No RTD answer was changed.

Tests: `tools/tests/test_lab_decision_v3.py` (behind geometry, kick target, guards preference, no recursion, determinism,
all models selectable, frozen set 2 quotes, regression floors + default rule).
