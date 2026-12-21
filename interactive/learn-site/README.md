# E2A Learn SITE (V005, 21 Dec 2026) — 2-section commercial prototype

Status: **FUNCTIONAL_PROTOTYPE** (owner/coach review pending; content REVIEW_REQUIRED (coach); nothing published).

One offline HTML file (`dist/e2a-learn-site.html`, ~0.8 MB, limit 4 MB) with exactly two sections:
**LEARN** (the library) and **CERTIFICATIONS** (evaluations + DEMO certificates). No forums, communities, chats, tutoring
or social features. Modern, sporty, minimal, mobile-first; navy/gold/white; Anton + Inter with system fallbacks (no
font download: the file makes zero network requests). It is the 2-section commercial version of
`interactive/learn-platform/` (V2), whose loaders/validator helpers it imports (`build.py` → `LP.*`); the certification
form logic is adapted from the Innovation Lab `interactive/learnlab-cert/` (seeded draw, difficulty balance, option
shuffle, anti-guessing, retake rules, DEMO stamp).

## User journey (all routes are hash routes)
| Step | Route |
|---|---|
| Enter | `#/` hero + the two sections + levels + free demo lessons |
| Choose level / category, find lessons | `#/learn?level=L2&cat=C&q=zone&access=free`, `#/level/L1` (modules, competencies, final assessment) |
| Watch | `#/lesson/<ID>` (tab Video): labelled **"Private master: not hosted yet"** player placeholder (or **"Not rendered yet"** for planned lessons), real duration (ffprobe of the current master when measured) and chapter marks; clicking a chapter = simulated watched progress |
| Resources | `?tab=resources`: summary, court diagrams (SVG), drills, glossary + concept links, prerequisites |
| Check | `?tab=check`: the lesson pack's 5 quick reads (answers shown; not a certification) |
| Assess | `#/certifications` (3 levels, pass rules, attempts left), `#/practice/<id>`, `#/exam/<id>` |
| Result | `#/result/<attempt>`: score, pass mark, flags, by-concept table, review with links back to lessons |
| Certificate | `#/certificate/<attempt>`: only if passed; stamped **DEMO – NOT VALID**, fictitious name, internal-evaluation disclaimer |
| Progress / account | `#/progress`, `#/account` (DEMO plans with price **TBD**, entitlement table, data-source table, reset) |

## Data (contracts of `/tmp/v005/CONTRACTS.md`; every path is an argument; missing file = labelled empty state)
| Arg | Default | Used for |
|---|---|---|
| `--catalog` | `docs/e2a-learn/academy/catalog.json` | titles, descriptions, level, category, access (FREE_DEMO/MEMBERS), order, related, questions |
| `--academy` | `docs/e2a-learn/academy/academy.json` | levels, modules, competencies, lessons, prerequisites, status |
| `--inventory` | `docs/e2a-learn/inventory/inventory.json` | current version, duration, known issues |
| `--bank` / `--exams` | `docs/e2a-learn/assessments/{bank,exams}.json` | certification questions / blueprints (exams accept `questions`, `pool`, `sections[].questions` or `pool_levels`; pass as `pass_pct`, `pass_mark` (0–1) or `pass.overall`) |
| `--situations` | `interactive/learn-situations/situations.json` | question media `{"kind":"situation"}` |
| `--lessons`, `--chapters`, `--content`, `--concepts` | V004 pilot packs / chapter cards / glossary, concepts (+`academy_concepts`), practice assessments | resources, checks, practice |
| `--media-probe` | `docs/e2a-learn/platform/media_probe.json` | real durations/versions of masters in the project folder |

Fallbacks (all labelled in the UI): no academy → levels from lesson-pack levels and categories from registry themes
("provisional"); no catalog → first lesson pack of each level is the free demo; no exams → blueprints from the lab rules
(L1 8 q / 80 %, L2 10 q / 75 %, L3 10 q / 70 %); no bank → "Question bank not loaded" empty state.
Field provenance is kept per lesson (`provenance`) and shown where it matters (duration source).

`build.py` **fails (exit 1)** on any broken link: lesson ids (format, modules, prerequisites incl. self, related, glossary
episodes, concept lessons, bank lessons, situation lessons), concept ids, question ids (catalog, exams), situation ids,
SVG media, exam pool too small, missing pass criteria, final_assessment not an exam, wrong schema, invalid
level/category/access/status/type, questions without a correct option; plus output > 4 MB or any `.mp4`/HLS/DASH URL.

## Commands
```
python3 -I interactive/learn-site/build.py                    # validate + dist/e2a-learn-site.html + site.json (gitignored)
python3 -I interactive/learn-site/build.py --check
python3 -I interactive/learn-site/tests/test_build.py         # 23 validator/build tests (fixtures)
python3 -I interactive/learn-site/tests/test_entitlements.py  # 9 entitlement-model tests
python3 -I interactive/learn-site/tests/test_srt_to_vtt.py    # 8 caption tests (+ every real SRT if the project folder is mounted)
python3 -I interactive/learn-site/tests/make_fixtures.py      # regenerate tests/fixtures ([FIXTURE] data)
F=interactive/learn-site/tests/fixtures; python3 -I interactive/learn-site/build.py --academy $F/academy.json \
  --catalog $F/catalog.json --bank $F/bank.json --exams $F/exams.json --situations $F/situations.json \
  --inventory $F/inventory.json --out /tmp/v005_site_fx/fixture.html --site-json -
NODE_PATH=$(npm root -g) node interactive/learn-site/tests/ui.test.js [--real FILE] [--fixture FILE] [--shots DIR]
```
Tools: `tools/srt_to_vtt.py` (captions), `tools/catalog_fields.py` (owner 9.1 field check), `tools/entitlements.py`
(server reference of the entitlement model). Docs: `docs/e2a-learn/platform/`.

## Porting to the real website
Keep `site.json` as the content API shape; replace localStorage with a backend that owns entitlements, attempts, question
selection and grading (a browser-only exam can be inspected: UX prototype only); replace the player placeholder with a
signed-URL HLS player (see `MEDIA_PREPARATION_9_2.md`); keep the certificate disclaimer and the "never sells a pass" rules.
