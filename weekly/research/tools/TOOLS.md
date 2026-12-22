# E2A WEEKLY — Tools & data research (Team J + H support)

Date: 2026-12-21 · Full catalogue (38 entries): `tools_catalog.json` (same folder).
Repo is PUBLIC: no keys, no signups, nobody contacted.

## How this was checked (read this first)
- **Vendor pages could not be opened directly.** The session network allowlist blocked them (balldontlie.io, api-sports.io,
  newsapi.org, thesportsdb.com all failed DNS). Prices were read from **official pages as they appear in web-search result
  snippets** on 2026-12-21. Each one is marked `cost_source` in the JSON. **Check the price again on the vendor page before
  paying anything.**
- Open-source licences marked "not re-fetched" are the known upstream licence. Confirm the `LICENSE` file before installing.
- "not public" = no published price. Nothing was invented. Where sources disagree, both figures are given.

## Top recommendations
| # | Need | Use | Why |
|---|---|---|---|
| 1 | Analytics | **Metricool connector** (existing, read-only) | Already connected (brand 7681319). Covers IG, TikTok and YT, so no API token is needed. |
| 2 | Voice timing + script integrity | **ElevenLabs Scribe** (existing) | Owner rule 8. API listing shows ~$0.20/h, so it costs very little. |
| 3 | Dedup quality | **RapidFuzz** (MIT) | Small C++ wheel that runs on CPU. Fixes most headline and player-name near-duplicates. |
| 4 | Feed parsing robustness | **feedparser** (BSD-2) | Handles broken feeds. Keep it behind `collect.parse_feed` with the stdlib parser as fallback. |
| 5 | Free photos with licence data | **Wikimedia Commons API**, then **Openverse** | Each file comes with its licence, so the attribution can go straight into the rights register. |
| 6 | Shot/QA analysis | **ffmpeg** (installed) + **PySceneDetect** (BSD-3) when needed | ffmpeg's scene filter is the fallback that needs no install. |
| 7 | International results (optional) | **API-Basketball free tier** (100 req/day) | Covers the leagues E2A cares about (EuroLeague, ACB, NBL per reviewers). Needs owner OK for signup + allowlist. |
| 8 | NBA structured data (optional) | **BALLDONTLIE free tier** (5 req/min) | Simple and cheap. Paid tiers are $9.99 or $39.99/mo **per league**. |
| 9 | Rumours / fake quotes | **Google Fact Check Tools API** (manual first) | Official and free to try. Fact-checkers rarely cover sport, so expect few hits. |
| 10 | Viral clips / photos | **InVID-WeVerify** + reverse image search (human desktop step) | Journalist-standard checks. Cannot run in the cloud container. |

## Install now (free, CPU-only, reviewed). Use a venv and keep each one optional in code
```
python3 -m venv weekly/.venv && . weekly/.venv/bin/activate
pip install rapidfuzz feedparser            # dedup + feed parsing
pip install "scenedetect[opencv-headless]"  # only when reference/QA analysis is scheduled
```
- Already present: `jsonschema`, `numpy`, `Pillow`, `ffmpeg/ffprobe`.
- Rule: `e2aweekly` stays **stdlib + jsonschema** at import time. Optional backends are loaded with `try: import` and fall
  back to the stdlib path, so tests run without them.
- Pin versions in a `requirements-optional.txt` after the first install. Check each package's LICENSE file at that point.

## Evaluate later (only when a real bottleneck is measured)
| Tool | Trigger to adopt | Cost / weight |
|---|---|---|
| spaCy + `en_core_web_sm` | The glossary rules keep missing entities (European names) | Tens of MB. The model download host must be on the allowlist |
| sentence-transformers `all-MiniLM-L6-v2` | Paraphrase duplicates that RapidFuzz misses are measured more than once per episode | Needs PyTorch on CPU (hundreds of MB) |
| faster-whisper (MIT) | Scribe or the connector is unavailable | Small int8 models on CPU. Pick this **or** whisper.cpp, not both |
| rembg (MIT code, u2net Apache-2.0) | Cut-outs of **owned or licensed** photos | Other bundled models have their own licences, some non-commercial. Removing a background never clears copyright |
| GDELT DOC 2.0 | Weekly "did we miss a big story?" check | Free, no key. Terms/citation rules not retrieved yet, so check them first |
| YouTube Analytics API | Need Shorts retention curves (audienceWatchRatio) | Free, OAuth. Data API default is 10,000 units/day |
| IG Graph Media Insights | Metricool lacks a needed field | Free. Use `views`: `plays`/`impressions` were deprecated from 2025-04-21 |
| Google Trends API (alpha) | Want automated AU vs ES interest comparisons | Applications only, approved a few at a time since 2025. Use the website by hand meanwhile |

## Avoid (and why)
| Tool | Reason |
|---|---|
| **Scraping stats.nba.com** | Endpoints are undocumented. Community reports say cloud and datacenter IPs are blocked behind Akamai bot protection. Terms for reuse are unclear. A human may read it to verify facts. |
| **Automating the EuroLeague live API** | No public licence found. Community wrappers say they are "not affiliated". EuroLeague TV T&C ban automated access to that service. Read euroleaguebasketball.net pages by hand (class-A evidence) until there is **written permission**. |
| **RSSHub** | AGPL-3.0. Many routes scrape X, Instagram or TikTok against those platforms' terms. Public instances are unreliable. |
| **NewsAPI.org** | The free plan is development-only (no staging or production) with a 24 h delay. Business plan is $449/mo. |
| **Exploding Topics** | $39–$249/mo (secondary sources). Its long-horizon trends don't fit a weekly sports-news cadence. |
| **TikTok Research API** | Creators, advertisers and commercial users are **not eligible**. |
| **pytrends / unofficial Trends scraping** | Breaks often and risks breaching Google's terms. |
| **Sportradar / SportsDataIO / Genius Sports** | Enterprise contracts, no public price, display limits. Overkill for v1. Revisit only if a sponsor funds a data budget. |
| **TheSportsDB images/logos** | Images are uploaded by the crowd, so rights are not cleared. Use it for metadata only, if at all. |
| **Trending TikTok sounds** | Business accounts are limited to cleared music. E2A uses ElevenLabs music. |

## Data-source policy implied by this research
1. **Evidence (class A)** = official league, club or federation pages and FIBA LiveStats game pages, **read by a human** or quoted
   with a link. No automated pulls from sources without a licence.
2. **Structured helpers (class B)** = API-Basketball / BALLDONTLIE, only after owner approval. Always cross-check against class A
   before a number goes in the script.
3. **Discovery only** = Google News RSS, GDELT, WebSearch notes. These are never used as evidence. Store link + E2A's own summary, never
   the publisher's text.
4. **Images** = E2A-owned, then Commons/Openverse with a TASL attribution (title, author, source, licence) in the rights register. Agency or
   club photos need a written licence. `assets.rights_gate` blocks the render otherwise.

## Network allowlist changes the owner would need (only if they adopt the related tool)
`api-sports.io` / `v1.basketball.api-sports.io` (API-Basketball), `api.balldontlie.io`, `api.gdeltproject.org`,
`commons.wikimedia.org`, `api.openverse.org`, `factchecktools.googleapis.com`, and the PyPI/HF hosts for optional models.
Exact API hostnames must be confirmed in each vendor's docs. They were not verified this session.

## Licence/compliance flag for the owner
- **Remotion licence**: free only for organisations of **≤3 people**. Larger organisations need a Company Licence ($25/mo per creator seat
  or $0.01/render, min $100/mo; Enterprise from $500/mo, per remotion.dev pricing snippet). Owner should confirm E2A's tier.
  E2A WEEKLY adds renders but not seats.
- **Metricool API token** requires the Advanced/Custom plan. The claude.ai connector already covers the read-only analytics we need.

## Sources (official pages referenced; costs via search snippets on 2026-12-21)
balldontlie.io · api-sports.io/sports/nba · rapidapi.com/api-sports/api/api-basketball/pricing · newsapi.org/pricing ·
developers.google.com/search/blog/2025/07/trends-api · developers.google.com/fact-check/tools/api/terms ·
developers.tiktok.com/products/research-api · developers.tiktok.com/doc/research-api-faq ·
developers.facebook.com/docs/instagram-platform/reference/instagram-media/insights/ ·
developers.google.com/youtube/v3/determine_quota_cost · help.metricool.com/plans-add-ons-and-api-access-explained-xux1u ·
elevenlabs.io/pricing · elevenlabs.io/pricing/api · remotion.dev/docs/license · github.com/DIYgod/RSSHub ·
github.com/danielgatis/rembg · wordpress.github.io/openverse-api/reference/api/authentication_and_throttling.html ·
blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/ · euroleaguebasketball.net/euroleague-tv-tc-2025 · pypi.org/project/euroleague-api
