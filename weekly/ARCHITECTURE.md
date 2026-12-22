# E2A WEEKLY — system architecture (v1, 22 Dec 2026)

Goal: turn a week of international basketball news into a verified, well-ordered, on-brand 9:16 episode
with as little manual work as possible, then learn from its results. Human approval gates stay mandatory.

```
 sources.json ─► collect (RSS/Atom/JSON, manual intake, WebSearch notes) ─► NewsItem[] ─► SQLite store (weekly.db)
      │                                                                               │
      ▼                                                                               ▼
 SOURCE_POLICY (A–F)                          dedup (deterministic + token-similarity) ─► duplicate_group
                                                                                      │
                     taxonomy (26 categories, multi-label) ◄─────────────────────────┘
                                                                                      │
 factcheck: NewsItem → Claim[] (atomic) → Evidence[] → status CONFIRMED/PENDING/…  (HARD GATE)
                                                                                      │
 editorial: score 0–100 (weights.json) × verification gate → diversity balance → narrative order
                                                                                      │
 hooks bank (60+) + script engine (formulas A–H, FAST/STANDARD/EXTENDED/DEEP) → script.json (+ voice direction)
                                                                                      │
 assets: per story → required visuals + search terms + rights register (AssetLicense)  │
                                                                                      ▼
 episode builder → episode.src.json (anchored to phrases)  ──►  tools/weekly/build_episode.py (words.json) ──► props.json
                                                                                      │
 Remotion template/src/weekly (E2AWeekly + motion library) ─► render ─► mix (tools/weekly/mix_episode.py) ─► QA ─► HUMAN APPROVAL
                                                                                      │
 analytics snapshots (1h/6h/24h/72h/7d/30d) ─► experiments ─► learning log (classified) ─► weights/rules updates
```

## Technology choices (simple, cheap, maintainable)
| Data | Store | Why |
|---|---|---|
| Sources, taxonomy, weights, hooks, humour, glossary, policies | versioned JSON in `weekly/data/` (git) | human-editable, diffable, reviewed by PR |
| News items, claims, evidence, episodes, runs, analytics, experiments, learning, costs | SQLite `weekly/var/weekly.db` (gitignored) + JSON exports per episode in `weekly/episodes/epNNN/` (git) | zero infra, one file, portable; exports keep history in git |
| Media (photos, renders, stems) | `/mnt/project-files/E2A_WEEKLY/` or Drive — never the public repo | rights + size (repo is PUBLIC) |
| Remotion props | `template/weekly/episodes/epNNN/` | existing EP001 pipeline |
No Postgres/Neon until there are multiple writers or a hosted dashboard (decision logged in BACKLOG).

## Python package `weekly/e2aweekly/` (stdlib + jsonschema only)
| Module | Responsibility | Main API |
|---|---|---|
| `models.py` | schema loading + validation, id helpers, dates | `validate(kind, obj)`, `new_id(prefix, *parts)` |
| `store.py` | SQLite schema v1 + migrations, upsert, export/import JSON | `Store(path)`, `.upsert(kind, obj)`, `.query(kind, **f)` |
| `collect.py` | RSS 2.0/Atom/JSON-feed parser, manual intake (CSV/JSON/MD), source registry | `parse_feed(bytes, source)`, `collect(sources, fetch=…)` |
| `dedup.py` | normalise headlines, entity keys, similarity, grouping | `group(items) -> groups` |
| `taxonomy.py` | 26 categories + competition/region tags, rule classifier | `classify(item) -> [cat]` |
| `factcheck.py` | claim splitting, evidence linking, status rules, sensitive-topic rules | `claims_for(item)`, `gate(item)` |
| `editorial.py` | scoring, verification gate, diversity, emotion mix, narrative ordering | `rank(items, cfg)`, `select(…)`, `order(…)` |
| `hooks.py` | hook bank, rendering with episode facts, heuristic scores, promise check | `candidates(episode)`, `check_promise(hook, stories)` |
| `script.py` | per-story formulas A–H, formats FAST/STANDARD/EXTENDED/DEEP, word budgets, voice direction | `write(episode, fmt) -> Script` |
| `assets.py` | visual requirements + search terms + rights register checks | `requirements(story)`, `rights_gate(assets)` |
| `episode.py` | Script + stories + assets → `episode.src.json` for the Remotion template | `build_src(plan) -> dict` |
| `qa.py` | journalism, rights, audio (ffmpeg loudness/silence), visual (black frames), technical (ffprobe) | `run(episode_dir) -> report` |
| `orchestrator.py` | state machine IDLE→…→ARCHIVED/BLOCKED, idempotent steps, limited retries, job log | `advance(ep)` |
| `analytics.py` | snapshots, normalised metrics per 1k views, relative-to-account | `normalise(snapshot)` |
| `experiments.py` / `learning.py` | experiment registry, learning entries with evidence class | |
| `costs.py` | credits/€ estimator (voice, music, avatar, images) | `estimate(plan)` |
| `cli.py` | `python3 -m e2aweekly <cmd>` | |

## Contracts
JSON Schemas (draft 2020-12) in `weekly/schemas/`: `source`, `news_item`, `claim`, `episode_plan`, `script`,
`asset`, `analytics_snapshot`, `experiment`, `learning_entry`, `cost_record`. Every object carries `schema_version`.

## Gates (never bypassed by code)
1. A story is selectable only if every claim used on screen/voice is CONFIRMED (rumours only if labelled RUMOR on screen and
   from category A–D sources; injuries/legal: CONFIRMED + official source only).
2. An asset is publishable only if its licence is free/owned/licensed and attribution is recorded.
3. Voice/music/avatar generation = paid credits → needs owner approval per episode (rule 8 of CLAUDE.md).
4. Publishing/scheduling = owner order in thread only. Recurring tasks are prepared, never enabled by code.
