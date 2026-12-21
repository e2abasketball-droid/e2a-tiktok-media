# E2A Basketball IQ Interactive — decision situations (V005)

Status: **FUNCTIONAL_PROTOTYPE** (app) · plays **VALIDATED_AUTO** · grades **REVIEW_REQUIRED (coach)**.
Automated QC passing is not coach approval.

The player watches a play from an E2A Learn masterclass, it stops at the decision moment, they choose,
and the chosen outcome plays as a real animated branch play (not text), with the why, lesson links
(E2AL-NNN @ m:ss + exact quote) and a compare-all view.

## Contents
- `situations.json` — schema `e2a.learn.situation/v1`, 9 situations, 26 outcome plays.
- `exam_items.json` — `e2a.learn.qbank/v1`, 9 items (`type: animation`, media `{kind: situation}`), review COACH_REVIEW.
- `dist/e2a-learn-situations.html` — offline single-file player (about 0.55 MB, brand logo inlined).
- `src/index.html` — app source. `build.py` — validate + sample frames + inline → dist.
- `VALIDATION.json` — last validator report. `LAB_BALL_REPORT.md` — informational lab ball-control second opinion.
- Plays: `template/tactical/plays/learn-sit-<situation>-<choice>.json`. Authoring: `tools/learn_situations/`.

## Situations
| id | lesson(s) | pause | choices |
|---|---|---|---|
| pnr-drop | E2AL-044, 004, 003 | 2.6 s | pull-up best · floater good · forced roll pass poor · pop poor |
| pnr-blitz | E2AL-044, 004 | 2.5 s (V005 polish: trap visible, X5 holds it until the pass) | pass over the top best · pocket pass poor · split poor |
| low-man | E2AL-044 | 1.6 s | on-time low man best · late poor |
| weakside-help | E2AL-009 (V6) | 1.0 s | stunt + low man best · no recover poor · late poor |
| attack-closeout | E2AL-020 | 2.95 s | drive best · contested shot poor · hold poor |
| x-out | E2AL-009 (V6) | 2.6 s | X-out best · double poor · both poor |
| three-on-two | E2AL-026 | 7.4 s | attack best · slow down poor · early pass poor |
| stagger-read | E2AL-030 | 4.0 s | fade best · straight to wing poor · curl into lane poor |
| low-man-closeout | E2AL-044 | 3.3 s | master vs fly (two master variants) |

## Commands
```
python3 tools/learn_situations/author.py                 # regenerate plays + situations.json
python3 tools/learn_situations/sit_validate.py --report interactive/learn-situations/VALIDATION.json
python3 interactive/learn-situations/build.py            # validates, then builds dist + exam_items.json
python3 -m pytest -q tools/learn_situations/tests        # 29 tests
NODE_PATH=$(npm root -g) node interactive/learn-situations/tests/ui_test.js /tmp/shots   # Playwright
python3 tools/learn_situations/lab_ball_report.py interactive/learn-situations/LAB_BALL_REPORT.md
```
The validator checks the contract, the grounding (every quote starts at its timestamp ±0.3 s in the lesson narration words),
identical positions before the pause and divergence after it, defender reaction, ball possession and travel, the FIBA 3-second rule,
the playbook round trip (`e2a.playbook/v1`) and the engine `test-play.mts`.

Lesson narration and master plays come from the local props cache (`/tmp/learnreg/props_latest`, newest version per
episode; E2AL-009 is V6). A rebuild needs that cache.

## Limits / coach review
- Every grade and why is REVIEW_REQUIRED (coach). Where several options are reasonable, the why text says so (for example, the floater is graded `good`).
- Authored outcomes (not in any lesson play): drop b/c/d, blitz b/c, closeout b, 3v2 b/c, stagger b/c. Steals and strips are modelled as intercepted passes.
- 2D top-down only. No 3D clips rendered in V005.
- The lab ball report shows lower-body/orientation flags, most of them inherited from the master plays.
