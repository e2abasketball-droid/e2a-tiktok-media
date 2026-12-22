# E2A WEEKLY — system (`weekly/`)

The world of basketball, in minutes. This folder is the production system behind the weekly news reel: from sources to a
verified, ordered, scripted episode file for the Remotion template, plus QA, orchestration, analytics and learning.
Video templates live in `template/src/weekly/` (V001 `E2AWeekly`, V002 `E2AWeeklyV2`, motion library `lib/`).

| Start here | |
|---|---|
| What works today, what doesn't | `STATUS.md` |
| How the pieces fit | `ARCHITECTURE.md` |
| Run a week | `docs/AUTOMATION_RUNBOOK.md` |
| Rules | `docs/EDITORIAL_POLICY.md`, `FACT_CHECKING_POLICY.md`, `SOURCE_POLICY.md`, `ASSET_RIGHTS_POLICY.md`, `VOICE_GUIDELINES.md`, `PRESENTER_GUIDELINES.md` |
| Research | `research/` (audience, competitors, presenter tools, tools catalogue, monetisation) |
| Next work | `BACKLOG.md` · experiments `EXPERIMENT_LOG.md` · costs `docs/COST_TRACKER.md` |

```bash
cd weekly
python3 -m pytest -q                                   # 221 tests
python3 scripts/run_radar.py --since 2026-12-15         # live feeds → var/radar/RADAR.md (UNVERIFIED leads)
python3 -m e2aweekly demo-e2e                           # full chain on EP001 fixtures (DEMO)
python3 -m e2aweekly qa --master X.mp4 --props P.json --plan plan.json --licenses LICENSES.md
python3 dashboard/build_control_center.py --out /tmp/cc/index.html --images <dir>   # private Control Center page
```
Auto-edit for V2: `e2aweekly/episode_v2.py` (`build(plan, words)`) turns stories + script segments + the real STT words into
an `episode.src.json` (`"v2": true`) whose anchors always resolve; then `tools/weekly/build_episode.py` → props → render.

Hard gates (code never bypasses them): CONFIRMED claims only; free/owned/approved assets only (no internet photos);
voice/music/avatar credits need owner approval; publishing and recurring tasks need an owner order.
