# E2A Learn Coaches & Teams: private prototype (V004 WS11, 20 Dec 2026)

Single offline HTML (`dist/e2a-learn-coaches.html`, ~300 KB, no network, no backend, no accounts, no payments).
**All clubs, teams, players, groups and results are fictional DEMO DATA**, labelled "DEMO DATA" in a global banner, on
every page heading and in every export. Lessons, drills and quiz items are the real E2A Learn lesson packs
(`docs/e2a-learn/pilot-resources/out/lessons.json`, status REVIEW_REQUIRED (coach)). Masters are private and not embedded.

## What it has
- **Coach dashboard**: players, groups, assigned lessons/videos, assessments taken, concept results mastered vs pending,
  team progress by concept (stacked SVG bars, `role="img"` + `<title>/<desc>` + a data-table alternative), donut, biggest
  gaps, player × concept matrix (symbols ✓ • – plus % so colour is never the only cue).
- **Players & groups**: roster, position groups + development group, player page with per-concept status and next resource.
- **Assign**: any of the 60 masterclasses (11 with lesson pack) to the team or a group, with due week; add/remove.
- **Assessments**: item bank = every lesson quiz (+ `docs/e2a-learn/content/assessments.json` when present); builder
  (pick ≥ 3 items, pass mark); results are SIMULATED for fictional players (deterministic) and reviewable by question/player.
- **Recommendations** (rule-based, each one states its rule): concept is a gap when < 75 % of players master it (high
  priority < 50 %) → prerequisite lesson first if that concept is also < 75 % → re-watch lesson → drill at the stage that
  matches the average score (< 50 % Introductory, < 70 % Decision making, else Competitive) → re-assess → linked Basketball IQ
  questions. Players developing on ≥ 2 concepts → individual follow-up list.
- **Training session**: drill library (33 real drills, filter by lesson/stage), time budget with over-budget warning,
  reorder/remove/custom blocks, "suggest drills from gaps", exports: print view (print CSS), standalone `.html` (with drill
  diagrams) and `.md`.
- **Season plan**: concepts week by week (assigned first, then by level, never before prerequisite lessons; Advanced = 2
  weeks; every 4th week review + re-assessment; optional skip of concepts ≥ 80 % mastered), reorder, CSV export.
- **Club customisation (white-label)**: E2A default + 3 invented demo clubs with original SVG crests (`clubs/`):
  Quillmoor Kestrels BC (dark green/amber), Brindlewood Foxes (aubergine/orange), Saltmere Harbour Academy (light theme,
  harbour blue). The theme switcher re-skins the whole app (CSS tokens derived from the brand file), app name, crest,
  palette, home/away kit previews and a WCAG contrast report. Brand files use the `BrandConfig` shape of
  `template/src/lab/brandkit.ts` (branch `claude/project-thread-r27ykq`) + `app_name`, `tagline`, `crest`, `kit`.
- Progress/edits are stored only in this browser (`localStorage` key `e2a_learn_coaches_v1`, per club).

## Build and test
```
python3 -I interactive/learn-coaches/build.py          # validates + writes dist/ (exit 1 on errors)
python3 -I interactive/learn-coaches/test_build.py     # 12 validator tests
NODE_PATH=$(npm root -g) node interactive/learn-coaches/tests/ui_test.js [screenshot_dir]   # Playwright, 3 viewports
```
Build checks: lessons in registry, 3 drills + 5 quiz items with parseable minutes, optional content files (schema, ids,
references), clubs (required fields, hex colours, demo-only, no third-party logo, crest self-contained SVG with aria-label,
6 contrast checks ≥ 4.5), demo data (fictional flag, references, no e-mail/phone/MP4 patterns). With the content files
missing each lesson becomes one derived concept; when `docs/e2a-learn/content/concepts.json` / `assessments.json` arrive,
rebuild and they are used automatically (concepts covering a lesson replace its derived concept).

## Not done / limits
- No 3D white-label stills: the LabBrand3D composition lives only on `claude/project-thread-r27ykq` and needs Root
  registration (`template/src/Root.tsx`) that is outside this workstream.
- Demo results are generated, not measured. Recommendation thresholds (75 % / 50 % / 80 %) are proposals for coach review.
