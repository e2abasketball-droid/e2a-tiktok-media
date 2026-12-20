# E2A Learn: platform prototype (V01, 20 Dec 2026, overnight V002)

Single offline HTML (`dist/e2a-learn-platform.html`, ~250 KB) that shows how the E2A Learn library could work as a product.
INTERNAL PROTOTYPE: no payments, no accounts, no backend, no production deploy. Masters are private and NOT embedded (the
lesson view shows a clearly marked VIDEO PLACEHOLDER; chapter timecodes are the masters' real ones).

## What it has
- **Catalog** of the 60 masters (registry), search over title / chapter titles / theme, filters by theme (7), level (only lessons
  with a pack carry a level), "with lesson pack"; empty state with "clear filters".
- **Lesson view**: placeholder video, chapters with tick boxes, learning sheet (objectives, prerequisites, principles, reads,
  roles, mistakes, defensive answers, coaching points), review notes marked "debatable", 3 drills with SVG diagrams, 5
  interactive questions with explanation, coach guide. Lessons without a pack show chapters + "Lesson pack not built yet".
- **Learning paths** (5 audiences taken from the lesson files) ordered Beginner → Foundation → Intermediate → Advanced.
- **Basketball IQ** view: the 15 trainer questions, each linked to its source lesson, and a link to the trainer.
- **My progress**: chapters watched + questions answered, saved in `localStorage` (`e2a_learn_platform_v1`), reset button.
- Navy/gold E2A minimal design, responsive (tested 1280 and 390 px), keyboard focus ring, labels, aria-live on result counts.

## Build and test
```
python3 -I interactive/learn-platform/build.py        # validates + writes catalog.json and dist/ (exit 1 on errors)
python3 -I interactive/learn-platform/test_build.py   # 7 validator tests
```
The build checks: unique ids, every lesson in the registry and built from the CURRENT master version, known levels/paths,
3 drills + 5 questions + 3 SVGs per lesson, chapters inside the master duration, IQ episodes exist, no MP4/LFS ids embedded.
UI test (Playwright, run 20 Dec): catalog 60 cards, search "drop" 2, empty state, "Press break" 8, with pack 11, Advanced 3,
lesson 004 = 3 drills / 3 SVG / 5 questions / 10 chapters, progress 20 % after 2 chapters + 1 answer and survives reload,
no-pack lesson and unknown id show their empty states, 5 paths, 15 IQ cards, reset works, no horizontal overflow, 0 console errors.

Data sources: `docs/e2a-learn/E2A_LEARN_REGISTRY.json`, `docs/e2a-learn/pilot-resources/` (lessons, SVGs, chapters.json),
`interactive/learn-iq/scenarios.json`. Status: CANDIDATE, coach and owner review pending.
