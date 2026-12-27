# 04 — Effect selector + density budget (E2A MDS v1)

Two small Python tools turn what the narrator **says** into a restrained motion-graphics plan:

1. `tools/mds/mds_select.py` — detects triggers in a script or word-timed STT and proposes candidates
   `{t_start, t_end, trigger, component_id, reason, priority, kind, data}`.
2. `tools/mds/mds_density.py` — applies the profile budget, keeps / drops / merges with a readable reason, adds motion hints.

They propose; the editor decides. Nothing here renders, generates voice or invents data.

```bash
# real STT (ElevenLabs Scribe words JSON) + tactical profile, budget applied
python3 tools/mds/mds_select.py --stt template/tactical/episodes/twirl/voice/stt-words-raw.json --profile tactical --budget --out plan.json
# script text (timing estimated at 2.6 words/s), assets manifest + names
python3 tools/mds/mds_select.py --text script.txt --profile weekly --manifest assets.json --names "Player A,Club B" --out sel.json
python3 tools/mds/mds_density.py sel.json --out plan.json     # exit 1 if the result still violates the profile
```

## 1. Triggers
| Trigger | Detection | Proposal (if the profile has the module) | Prio |
|---|---|---|---|
| hook | words in the first `pacing.hook_s` (≈3 s), extended to the end of the phrase | `ty.impact-title` | 5 |
| money | `€ $ A$ £` + number, `1.2 million euros`, `500k` | `sp.money-magnitude` (else `ty.count-up-number`), `needs_source` | 4 |
| percent | `62%`, `40 percent` | `sp.stat-bars`, `needs_source` | 4 |
| score | `88-79`, `88:79`, `88 to 79` | `sp.result-card`, `needs_source` | 4 |
| date | years, `March 3`, `3rd of March`, `2025-26` | `sp.timeline` | 2 |
| record | record, all-time, career-high, historic, streak… | `sp.record-badge`, `needs_source` | 3 |
| place | gazetteer `motion-system/data/places.json` (163 places: Spain + Australia cities, EuroLeague cities, major countries, lat/lon, aliases). Ambiguous names (Perth, Newcastle, Georgia, Jordan…) need *in/at/from/to*; demonyms (*Spanish*) never pin | `sp.location-card`; place change → `tr.map-to-place` | 3–4 |
| name | manifest `subject`s + `--names` | **authorised** photo/cut-out asset → `ph.parallax` (no auto zoom); otherwise `ty.lockup` with the reason (no asset / rights unknown / photos not allowed) | 3 |
| comparison | vs, versus, compared to/with; *than/more/less/twice…* only with ≥ 2 numbers nearby | `sp.player-compare` (numbers) / `sp.player-compare` | 2 |
| tactical | screen, stagger, switch, help, rotation, zone, open, separation, closeout, drive, cut, curl, roll, kick, skip, 2v1, defender… | `tc.screen-advantage`, `tc.defensive-positions`, `tc.open-space`, `tc.drive-lane`, `tc.passing-lane`, `tc.reaction-pulse`, `tc.numbers-advantage` (only if the profile has a tactical budget) | 3–4 |
| structure | "real NBA game" → `tr.tactical-to-real`; "from above / one more time" → `tr.camera-3d`; *Next / Meanwhile / Now / But…* → profile default transition | transition if allowed, else logged in `rejected` | 3 |
| segments | **emotional** (lexicon ≥ 2 hits, or 1 hit + speech 20 % slower than median, or hits in consecutive sentences); **complex** (tactical terms + numbers + conditionals ≥ 0.45/s) | used by the density pass | — |

Authorised rights: `owned`, `licensed`, `club-provided`, `consented`, `e2a` (or `"authorised": true`). A logo asset never
becomes a photo. Manifest example: `tools/mds/tests/fixtures/weekly_manifest.json` (fictional).

## 2. Budget rules (`mds_density.py`)
Candidates are taken by priority, then time. Each one must pass, in order:
1. **merge** — same component re-triggered within 1.2 s of an accepted one → the first is held longer (not re-animated).
2. **repeat** — the same subject/place/value already shown within `repeat_window_s` (20 s) → voice only.
3. **per 10 s** — at most `max_elements_per_10s` graphics in any 10 s window (hook excluded).
4. **simultaneous** — at most `max_simultaneous_animated` on screen; `max_elements_complex` inside complex segments.
5. **tactical** — at most `max_tactical_overlays` (owner: 2).
6. **titles** — at most `max_titles_on_screen` `ty.*` at once (one visual idea).
7. **min gap** — entrances ≥ `min_gap_s` apart (× `emotional_gap_scale` in emotional segments).
8. **transitions** — not forbidden; ≥ `0.5 × 60 / per_minute_max` s apart; ≤ `per_minute_max` per rolling minute; pro-rata cap for short videos.
Kept items get `motion = {ease_enter, ease_exit, dur, dur_scale}` from the profile (emotional → `calm`, longest DUR, ×1.2).
`check()` re-verifies the final timeline independently and lists `violations` (must be empty).

## 3. Fixture results (tests in `tools/mds/tests/test_select.py`)
| Fixture | Profile | Candidates → kept / dropped / merged | Notes |
|---|---|---|---|
| Twirl STT (real, 36 s) | tactical | 18 → 10 / 2 / 6 | hook title; screen tags merged; `tr.tactical-to-real` at "real NBA game", `tr.camera-3d` at "from above"; max 2 overlays respected |
| Weekly paragraph (**fictional**: Player A, Club B…) | weekly | 25 → 11 / 13 / 1 | money 1.2 million euros, score 88-79, 62 %, record, dates, Madrid→Melbourne→Valencia map-to-place; Player A photo only because the asset is `club-provided`; Club C (rights unknown) → name card |
| Stories paragraph | stories | 5 → 3 | two emotional passages (home/mother; alone/cried/believed); "More than a game" is not a comparison |

## 4. Limits
- Heuristic English detection (regex + lexicon), not NLU: it can miss paraphrases ("doubled their wins") and needs the
  editor's eye. Numbers spelled out in words ("fourteen") are not parsed.
- Text-only timing is an estimate; use real Scribe words for anything final (owner rule 8).
- Component ids outside `tr.*` are names to reconcile with the catalog; the selector does not check the catalog yet.
- Sources are never filled automatically: every `needs_source` item must get a verified `source` or be dropped.
