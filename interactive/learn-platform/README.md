# E2A Learn: learning platform (V004, 20 Dec 2026)

One offline HTML file (`dist/e2a-learn-platform.html`, about 400 KB, limit 3 MB) with the whole E2A Learn library as a
product: navy/gold E2A look, sidebar + search on desktop, drawer + bottom tab bar on phones.
INTERNAL PROTOTYPE: no accounts, no payments, no backend, no network calls (everything inline; the only external link is
the Basketball IQ trainer, opened in a new tab on click). Masters are private and **not** embedded: every lesson shows a
labelled **VIDEO PLACEHOLDER**. Chapter timecodes are the masters' real ones. All content is
`REVIEW_REQUIRED (coach)`; no masterclass is published or owner-approved.

## Views (hash routes)
| Route | What it does |
|---|---|
| `#/home` | hero + stats, continue learning, recommended (with reason), featured paths, IQ teaser, themes |
| `#/catalog` | 60 masterclasses; filters theme / level / position / age / lesson pack / duration; sort; empty state |
| `#/search?q=` + header box | ranked search over titles, chapter titles, lesson text, concepts, glossary, drills, assessments, paths, IQ; type filter; highlights; `/` or Ctrl+K, arrows, Enter |
| `#/lesson/<ID>` | video placeholder, chapters (tick = watched), prerequisites (linked), objectives; tabs Learning sheet / Drills (SVG) / Quiz / Coach guide / Related (concepts, glossary, assessments, IQ, same theme). `?tab=` `?ch=` deep links |
| `#/drills`, `#/drill/<ID>/<k>` | drill library: filters stage / players / space (groups derived from drill text, labelled approximate) |
| `#/paths`, `#/path/<id>` | `paths.json`; **fallback** = one auto path per lesson audience, ordered by level (labelled "Auto path") |
| `#/assessments`, `#/assessment/<id>` | take one question at a time, score vs pass mark, review mistakes (why + source lesson), attempts history |
| `#/concepts`, `#/concept/<id>` | concept library by category, mastery %, linked lessons / glossary / assessments / IQ |
| `#/glossary[/<id>]` | A–Z tactical glossary, filter, related terms, episodes |
| `#/iq` | IQ scenarios from `interactive/learn-iq/scenarios.json`, filters mode / concept / level, link to the trainer |
| `#/progress` | KPIs (lessons, chapters, quiz accuracy, assessments, streak), 28-day activity, by theme, concept mastery, in progress, recommendations + the rules |
| `#/favourites`, `#/history`, `#/settings` | hearts on lessons/drills/concepts/terms/paths; visit history; export / import / reset; data-source table |

Recommendations are rule-based, each with its reason: continue started lessons, prerequisites of lessons in progress,
concept gaps (< 60 %), next step of a started path, assessments after finished lessons, same theme, easiest full packs.

State: `localStorage["e2a_learn_platform_v2"]` = `{v:2, chapters, quiz, assess, fav, history, days, created}`; the V01 key
`e2a_learn_platform_v1` is migrated automatically; corrupt storage starts fresh.

Accessibility: landmarks, skip link, one h1 per view (focused on navigation), visible focus ring, ARIA tabs with arrow keys,
search combobox, aria-live counts and announcements, labelled controls, AA contrast (tested), `prefers-reduced-motion`.

## Data (all optional except the registry; missing files = labelled empty states)
Registry `docs/e2a-learn/E2A_LEARN_REGISTRY.json` · chapters `docs/e2a-learn/pilot-resources/chapters.json` · lessons
`docs/e2a-learn/pilot-resources/out/lessons.json` + `<ID>_drill<k>.svg` · `docs/e2a-learn/content/{glossary,concepts,
assessments,paths}.json` (contracts in the V004 brief) · `interactive/learn-iq/scenarios.json` (optional `mode`, `concepts`).
Optional lesson fields used: `age`, `positions`, `concepts`.

`build.py` validates everything and **refuses to build on any error**: schemas, ids (format, duplicates, duplicate glossary
terms), every cross-reference (lesson ↔ registry/version, prerequisites `E2AL-NNN`, concepts, glossary related/episodes,
assessment concepts/sources/answers/pass marks, path steps/audience/position, IQ episodes/difficulty/concepts), chapters
inside the master and in order, 3 drills + 5 questions + 3 SVGs per lesson, output < 3 MB, no MP4/LFS reference.
Warnings (not fatal): missing optional files, references that can only be checked once another file exists.

## Build and test
```
python3 -I interactive/learn-platform/build.py            # validate + catalog.json + dist/ (exit 1 on errors)
python3 -I interactive/learn-platform/build.py --check    # validate only
python3 -I interactive/learn-platform/test_build.py       # 34 validator/build tests
python3 -I interactive/learn-platform/tests/make_fixture_build.py /tmp/e2a_platform_fixture   # FIXTURE build for UI tests
NODE_PATH=$(npm root -g) node interactive/learn-platform/tests/ui.test.js [--shots DIR]   # Playwright suite
```
The UI suite opens 26 routes at 390 / 820 / 1280 px on the real build and on the fixture build and checks 0 console errors,
0 network requests, no horizontal overflow, one h1, landmarks and labelled controls; then runs the flows (filters, search
ranking + keyboard, lesson tabs/quiz/chapters/persistence, favourites, history, assessment fail → review → pass, progress,
recommendations, paths, drills, concepts, glossary, IQ filters + trainer link, export/import/reset, V1 migration, corrupt
storage, reduced motion, focus ring). `tests/fixtures/content/` is fictional test data (every item `[FIXTURE]`), never
used by the real build.

Sources layout: `index.html` (template) + `src/app.css` + `src/app.js` → inlined by `build.py`. Logo: the 2026 E2A logo
file (downscaled, never redrawn) when available, otherwise text wordmark. Status: CANDIDATE, coach and owner review pending.
