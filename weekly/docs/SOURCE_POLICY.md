# E2A WEEKLY — Source Policy (v1, 2026-12-22)

Database: `data/sources/sources.json` (125 sources, schema `schemas/source.schema.json`).
Coverage per competition: `data/sources/coverage_matrix.md`.

## 1. Categories
| Cat | What | Examples |
|---|---|---|
| A | Official competitions, federations, official stats | NBA.com, EuroLeague, FIBA, ACB, NBL, B.League, NCAA.com |
| B | Official clubs | Real Madrid, Barça, Valencia, Olympiacos, Sydney Kings |
| C | Reliable news organisations / reference stats | ESPN, AP, Reuters, Eurohoops, BasketNews, Marca, Gigantes, The Next |
| D | Identifiable specialist journalists (public professional handle + outlet only) | Shams Charania, Marc Stein, Olgun Uluc, Donatas Urbonas |
| E | Creators, secondary media, aggregator blogs | Thinking Basketball, Swish Appeal, Bolavip |
| F | Trend / rumour / conversation signals | Reddit, Google Trends, X trending, viral IG accounts |

**E and F are never evidence.** They only tell us what people are talking about.

## 2. What each claim type needs
| Claim | Minimum evidence |
|---|---|
| Result, score, standings, stat line | 1 A (official box score / game centre). C only if A unreachable, flagged `stat_unofficial`. |
| Record / milestone ("first ever", "most since") | A stats + C reference (Basketball-Reference, league release). If not both: do not claim. |
| Signing / transfer **confirmed** | A or B announcement. |
| Signing / transfer **reported** | 1 D tier-5 insider or 2 independent C/D → say "reportedly" / "per <outlet>". |
| Injury, medical, suspension, legal, off-court conduct | **Only A/B, or C quoting an official statement.** Never from D alone, never speculative. |
| Rumour | Label `RUMOR` on screen and in script; min **2 independent C/D** sources tracing to different originals. Aggregators (RealGM, HoopsHype, Eurohoops re-posts, Sportando re-posts) are not independent: trace to the original. |
| Quote | Original video/transcript or C outlet that recorded it; attribute in VO. |
| Trend angle ("everyone is talking about…") | F allowed, but the underlying fact still needs A/B/C. |

Reliability field (1–5) is a starting weight; tier-5 D insiders ≈ C, still below A/B.

## 3. Dates: event_date vs publication_date (no recycled news)
- Every story stores **event_date** (when it happened) and **publication_date** (when the source published).
- A story is eligible for week W only if **event_date ∈ W** (Mon–Sun, Australia/Sydney), or it is a new
  development of an older story whose *new* event happened in W.
- Republished/evergreen pieces, "on this day", anniversary posts, and aggregator re-posts with a fresh
  timestamp do **not** qualify. If event_date cannot be established → drop.
- Check timezone: US night games are next-day in Sydney; use the competition's local date for event_date.

## 4. Copyright and access
- Repo is public: no third-party footage, frames, photos or full-text copies. Headlines + own wording + link.
- Never bypass paywalls (The Athletic hard; ESPN+, Marca+, L'Équipe, Gazzetta metered).
- FIBA states its content may not be duplicated/redistributed: facts only, rewritten.
- Social (X/Instagram): manual reading only; X API is paid → not used. No scraping.
- `automation_allowed` is `unknown` for almost everything: robots/ToS could **not** be read (see §7).
  Until a human reads them, poll by hand or via the RSS feeds only.

## 5. Weekly coverage plan
**Daily (Mon–Sun, ~15 min, morning Sydney):**
- A: NBA.com (news + injury report + transactions), EuroLeague, ACB, NBL, FIBA (during windows).
- C: ESPN NBA feed, Eurohoops, BasketNews, Sportando, Marca/AS/Mundo Deportivo (Spain), ESPN AU.
- D: Shams Charania, Marc Stein, Donatas Urbonas, Olgun Uluc, Jonathan Givony (draft weeks).
- F: r/nba, r/Euroleague top-of-day (signal only).

**Twice weekly (Tue + Fri):** EuroCup, BCL, WNBA (off-season news), NCAA M/W (ESPN ncb, NCAA.com,
The Next), B.League, LNB France, LBA, BBL, BSL, GBL, ABA, Gigantes/Solobasket (Spanish youth/women/FEB).

**Weekly (Sun, before scripting):** BAL/FIBA Africa, LNB Argentina, NBB, BCLA, KBL/CBA (via Asia-basket),
WNBL, Basketball Australia, FEB, Google Trends AU/ES/US, stat checks on Basketball-Reference/official stats.

**Season calendar notes:** WNBA and BAL are off-season in Dec–Feb (news = transactions/expansion);
NBL and WNBL in season Sep–Mar; NZNBL Apr–Aug; FIBA qualifier windows Nov / Feb / summer.

## 6. Counts (2026-12-22)
By category: A 38 · B 13 · C 43 · D 16 · E 8 · F 7 = **125**.
By region (country of source): US 44 · Spain 22 · Australia/NZ 11 · Greece 6 · Italy 6 · France 5 ·
Switzerland (FIBA/IOC) 4 · Serbia 4 · UK 4 · Germany 3 · Turkey 3 · Argentina 3 · Lithuania 2 ·
Japan 2 · Brazil 2 · Korea 1 · China 1 · Senegal 1 · Côte d'Ivoire 1.

## 7. RSS feeds
**Verified (fetched and parsed): 0.** The build container could not reach any news host
(DNS-blocked: espn.com, nba.com, euroleaguebasketball.net, eurohoops.net, sportando.basketball,
hoopshype.com, marca CDN; tool-refused: bbc, guardian, reddit). Nothing below was fetched.

Listed, not verified (from feed directories or search index; test before use):
- ESPN NBA `https://www.espn.com/espn/rss/nba/news` (Feeder reports live)
- ESPN NCAA men `https://www.espn.com/espn/rss/ncb/news`
- RealGM Wiretap `https://basketball.realgm.com/rss/wiretap/51/0.xml` (search index shows RSS 2.0)
- BBC Sport basketball `https://feeds.bbci.co.uk/sport/basketball/rss.xml`
- Guardian basketball `https://www.theguardian.com/sport/basketball/rss`
- Tuttosport basket `https://www.tuttosport.com/rss/basket`
- The Pick and Roll `https://www.pickandroll.com.au/feed`
- TalkBasket `https://www.talkbasket.net/feed`
- Bolavip basketball `https://bolavip.com/en/rss/feed/basketball` (E, discovery only)
- Reddit `/r/nba/.rss`, `/r/Euroleague/.rss`, `/r/NBL/.rss` (F, signal only)
- Exist but exact URL not captured: FIBA RSS page (`fiba.basketball/en/news/fcom-news-news-feeds`),
  Eurohoops (`/el/feed/` Greek, `/basket/spain/feed` ACB), AS (`feeds.as.com/mrss-s/...`),
  Mundo Deportivo (`/feed/rss/...`), NBL (FeedSpot entry), Gigantes Daily podcast.

## 8. Gaps and blockers
- **Blocker:** allow the hosts above in the session network settings, then run a feed check and set
  `rss_status: verified` + read robots/ToS to fill `automation_allowed`.
- No official RSS known for: NBA.com, EuroLeague, ACB, NBL, B.League, BasketNews, Sportando, HoopsHype.
  Plan: manual polling or page-change watch; ask leagues for press/media feeds.
- Thin coverage: Turkey, Greece, Serbia (C sources are placeholders to vet), Asia beyond Japan,
  Africa (BAL off-season), Latin America, WNBL. German C source weak.
- Domains to confirm: WNBL, TBF/BSL section, BCLA season slug, several D handles marked "verify".
- Official stats APIs (stats.nba.com, api-live.euroleague.net) have no published licence → manual only.
