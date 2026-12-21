# learn-site integration check against the other V005 agents (21 Dec 2026, ~15:20Z)

Command (reads each agent's committed HEAD; bank media from the assess worktree):
```
python3 -I interactive/learn-site/build.py --check --academy <academy>/docs/e2a-learn/academy/academy.json \
  --catalog <academy>/docs/e2a-learn/academy/catalog.json --concepts <academy>/docs/e2a-learn/content/concepts.json \
  --bank <assess>/docs/e2a-learn/assessments/bank.json --exams <assess>/docs/e2a-learn/assessments/exams.json \
  --situations <interact>/interactive/learn-situations/situations.json --inventory <inventory>/docs/e2a-learn/inventory/inventory.json
```
Heads checked: academy faabcdf2 · assess 64488200 · interact 1d5f697e · inventory 9027bb05.

| Source | Result |
|---|---|
| academy.json + catalog.json + concepts.json (`academy_concepts` merged) | **PASS** (81 lessons: 60 masters + 21 planned) |
| inventory.json | **PASS** |
| bank.json (240 q) + exams.json (EXAM-L1/L2/L3) | **PASS** with 34 warnings: questions use 5 `proposed_concepts` (`rules-*`) not yet in concepts.json → the academy agent should add them (or the bank should map to existing ids) |
| situations.json (9) | **FAIL: 12 broken concept links** (`decision-making`, `help-defense` ×4, `transition`, `numerical-advantage`, `press-break`, `off-ball-screens`, `stagger`, `reading-the-defense`) and 11 glossary ids used as concepts (warning). Contract 4 expects concept ids from concepts.json → interact agent fix (e.g. `help-defense` → `help-rotation`, `stagger` → `stagger-screen`, `press-break` → `press-break-principles`, `off-ball-screens` → `off-ball-screens-offense`) |
| bank → situations | the bank's 145 situation media are external (`IQV03:`, `LAB:`) with their own SVG renderings: accepted; none reference interact's situations.json yet |

With situations.json left out, the integrated build is OK (1.86 MB) and passes the whole UI suite (journey on mobile + desktop on
real data): `/mnt/project-files/E2A_LEARN/V005/PLATFORM/e2a-learn-site_INTEGRATED_PREVIEW.html` (FUNCTIONAL_PROTOTYPE).
Contract notes for the coordinator: exams.json uses `items`/`levels_from`/`pass.overall_pct`/`prerequisite` (exam id) and
situations use `lessons: [{lesson,t,quote}]`; the site supports both (tests in `interactive/learn-site/tests/test_build.py`).
