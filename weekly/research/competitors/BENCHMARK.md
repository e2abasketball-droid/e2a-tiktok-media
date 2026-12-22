# E2A WEEKLY — Competitive benchmark → production decisions (v1, 2026-12-21)

Data: `formats.json` (42 creators/formats, 11 groups). Method: public web search only; no video downloads, no
logged-in scraping. **Pacing (cuts/s) was not measured.** No watch-time, retention or follower-growth figures are inferred.
Every metric in `formats.json` has a source and a date. Where a format note comes from general familiarity and not from a
source read in this session, `observation_basis = prior_knowledge_not_live_verified`. Treat those as hypotheses and check them by
watching 3 recent posts per account before relying on them.

## 1. What the landscape looks like (summary)
| Group | Examples (ids) | Dominant pattern | Gap E2A can own |
|---|---|---|---|
| Basketball news/culture | HoH, B/R, ESPN, NBA (CF-001/2/3/14) | 1 clip = 1 story, caption headline, meme voice, huge volume, rights-owned footage | Can't compete on footage or volume. Compete on **curation + explanation** |
| Euro basketball | EuroLeague, EL Women, BasketNews, Eurohoops, Dunkest (CF-004/5/8/9/10) | Official highlights, wire-style cards, fantasy stats | **No English weekly multi-league recap with a narrator** was found in this pass (inferred) |
| Tactics | BBall Breakdown, Thinking Basketball, Euro analysts (CF-011/12/41) | Long film study, shorts are excerpts; uses game footage (rights risk) | **Tactics inside a news recap**, drawn in 3D (no footage needed) |
| Recap creators | green-screen "what you missed" (CF-040) | Face-cam over screenshots, mostly NBA | Global scope + verified facts + motion design |
| Sports/football short | Overtime, 433, GOAL, OneFootball (CF-016/18-22) | Platform-native series, spin-off niche accounts, tongue-in-cheek captions | Series identity is the asset (Overtime "Fast Class" whiteboard series) |
| General news recap | NowThis, Axios, TLDR, Daily Show, Morning Brew (CF-023-27) | Sound-off captions (NowThis), fixed structure (Axios), humour as explainer (Morning Brew) | Borrow **structure discipline**, not voice |
| Explainers | Cleo Abram, Johnny Harris, Vox, Humphrey Yang, Kurzgesagt, Veritasium, 3D shorts (CF-028-34) | One idea, a signature visual language, physical analogies, counter-intuitive question | **Signature look** (navy/gold 3D court) as recognisable as Kurzgesagt's style |
| Virtual presenters | Lil Miquela, Channel 1, Hour One, AI-avatar accounts (CF-035-38) | Novelty persona; trust/uncanny risk; Miquela's following fell between the 2021 and 2025 snapshots | Use a **voice persona (Nathaniel)** plus a brand look before any avatar |

## 2. Benchmark matrix
Evidence key: **S** = public source this session (press, tracker, official release) · **K** = prior knowledge, not live-verified ·
**H** = E2A hypothesis to test.

| # | Element that works | Evidence | Replicable principle (never copy brand/graphics/scripts) | Risk | E2A differentiation | Concrete application |
|---|---|---|---|---|---|---|
| 1 | Payoff in the first second | S (NewsWhip on NowThis; HoH caption-first) | Frame 1 = the strongest image + 1 headline line | A cold open without context confuses viewers | 3D court + gold number already moving at t=0 | Hook spoken over the story 01 visual. No logo intro |
| 2 | Readable with sound off | S (Digiday on NowThis) | Every story readable from the on-screen text alone | Text overload | Minimal white subtitles (rule 13) + one stat card | 1 key number per story on screen |
| 3 | Numbered list structure | K (SportsCenter Top 10, recap creators) / EP001 | Visible progress (01/08) lowers abandonment anxiety (H) | Feels like a template | Numbers in Anton gold. The tactical segment gets a special marker | Keep 01/NN counter and a progress bar |
| 4 | Fixed sections ("Why it matters") | K (Axios) | Same skeleton every week = faster comprehension | Monotony | "E2A Lens" tactical segment as signature section | Formula SF-I once per episode |
| 5 | Series identity on one platform | S (Overtime Shorty entry: series + platform-first) | Recognisable recurring name + cadence | Over-production | "E2A WEEKLY · EP0NN" every Monday (AU) | Same weekday and time. Same opening sting (no ball-bounce SFX) |
| 6 | Voice of a friend, not an anchor | S (Digiday on Overtime) | Conversational second person | Too casual for coaches | Nathaniel: warm-expert register | Short sentences, contractions, 1 humour device per 2-3 stories |
| 7 | Humour as an explainer | S (Morning Brew avoids trend-chasing; sketches) | Joke that *carries* the fact | Jokes about people/nations | humour.json safe devices only | Max 3 devices per episode, none on sensitive stories |
| 8 | Physical analogies for big numbers | S (Humphrey Yang rice video) | Make abstract stats tangible | Analogies can mislead | 3D court as the analogy (e.g. shots shown as dots on the floor) | 1 "stat visualised on court" per episode |
| 9 | Counter-intuitive question | K (Veritasium, Thinking Basketball) | Ask, then answer within 4 s | Unanswered questions = clickbait | Answer with data or a diagram | Hook cat. G / D, promise check in `hooks.py` |
| 10 | Signature visual language | K (Kurzgesagt, Johnny Harris maps) | Own one look, use it everywhere | Production cost | Navy/gold 3D court = E2A "map" | Every story transition passes through the court |
| 11 | Shorts as idea tests | S (Cleo Abram summaries) | Use weekly stories to find long-form/tactical topics | Scattered effort | Best-performing story → full tactical reel next week | Learning log entry per episode |
| 12 | Spin-off niche accounts | S (Overtime WBB/SZN) | Segment audiences later | Splits a small audience | Not now. Revisit at scale | No new accounts (owner decision) |
| 13 | Rights-owned footage | S (EuroLeague/NBA own it; BasketNews reported a copyright strike) | Don't build on footage you don't own | Strikes and takedowns | 3D reconstructions + licensed photos only | Rights register gate (ARCHITECTURE gate 2) |
| 14 | Avatar presenter | S (Channel 1 plans; Miquela snapshots 3M→2.4M) | A persona needs a narrative, not just a face | Uncanny valley, trust, AI labelling | Voice persona first | No avatar in EP002-EP005 without owner test |
| 15 | Fan-culture memes | K (HoH, Basketball Forever, 433) | Cultural reference = shareability | Brand dilution, rights on memes | Coach/player in-jokes, not memes | Use HU devices, not third-party meme media |
| 16 | Stat-first cards | K (HoopsHype, Dunkest, GOAL) | Big numeral + one line | Unverified stats spread fast | Every stat has a source line + CONFIRMED gate | Stat card component with `source` prop |

## 3. Positioning in one line
**"The weekly basketball recap for people who watch the whole world, and want to understand the game, not just see it."**
Europe + Australia + US scope, verified facts, one drawn play per week, the navy/gold 3D look, Nathaniel's voice.

## 4. Production decisions (proposed; owner approval needed where marked)
1. **D1 – Hook rule:** spoken hook ≤ 12 words and on screen from t=0, chosen from `data/hooks/hooks.json`. The
   `promise` field must be satisfied by the selected stories (automatic check in `hooks.py::check_promise`). Keep HK-008
   (the EP001 line) as the A/B **control** hook.
2. **D2 – Story budget:** FAST episodes 6-8 stories in 60-80 s (EP001 = 8/77 s). One "hero" story may run 10-14 s. The others
   run 6-9 s. Choose a formula from `formulas.json` by category and stay inside its word range.
3. **D3 – Signature segment "E2A Lens":** exactly one tactical micro-lens (SF-I) per episode, drawn with the 3D engine and
   labelled as an illustration. This is the main differentiator: none of the 42 benchmarked formats combines news
   recap and a drawn play (inferred from this pass).
4. **D4 – Global mix quota:** at least 50 % of stories from outside the NBA, with at least 1 European competition and at least 1
   Australian/NBL or FIBA item when one is available and verified. This supports hooks in categories E/F/K.
5. **D5 – Sound-off completeness:** every story is understandable muted: minimal white subtitles (rule 13), 1 stat card,
   1 team/competition label. No extra text layers (max 2 overlays, Visual Standard v1).
6. **D6 – Numbered progress:** keep the 01/NN counter plus a thin gold progress bar. The tactical segment gets the "LENS" marker
   in place of a number.
7. **D7 – Humour budget:** at most 3 devices per episode from `humour.json`, at most 1 per story, never on injury, legal, tragedy,
   nationality or body stories. Narrator delivery uses the device's single audio tag. No meme media from third parties.
8. **D8 – Verified-only claims:** words like "record", "first since", "history" or "only" appear only with a CONFIRMED claim
   and an on-screen source line. Hooks with `clickbait_risk = medium` need an editor tick.
9. **D9 – No footage dependency:** visuals = 3D court + licensed/owned photos + stat graphics. Game footage only with a
   recorded licence (rights gate). This avoids the copyright-strike risk seen at BasketNews.
10. **D10 – Close & CTA:** one CTA only, tied to the series ("New episode every Monday. Follow E2A."). Optional comment
    question from a G-category device ("Which story is your number one?"). Never "link in bio" spam.
11. **D11 – Series cadence:** fixed weekday and time slot (proposal: Monday AU morning, which covers the EU Sunday evening and
    the US Sunday). **Owner decision.** No scheduling without an explicit owner order.
12. **D12 – Presenter:** voice-only Nathaniel persona for EP002-EP005. An avatar/virtual presenter is a separate experiment
    (cost, AI-label and trust review). **Owner decision.**
13. **D13 – Test plan (hypotheses, unmeasured):** rotate hook categories (B control vs C/D/J challengers) one per episode.
    Log the results in the learning log with the evidence class. Never claim a winner from a single episode.
14. **D14 – Recurring visual reuse:** one transition grammar (camera move across the court between stories). New effects
    only if they improve clarity (rule 6, CLARITY > FRAMEWORK).
15. **D15 – Feeder loop:** the story with the best normalised retention, measured by A3 later, becomes a candidate for a full
    tactical reel the next week (Cleo-Abram-style idea testing).

## 5. Risks & limits of this benchmark
- Many format notes are `prior_knowledge_not_live_verified` (no video viewing was allowed). Before decisions D3/D5/D6
  are locked, a human should spot-check 3 recent posts each for CF-001, 004, 016, 023, 040 and 041.
- Follower figures are snapshots from trackers/press with different dates. They are not comparable and say nothing about
  watch time.
- The "no English weekly multi-league recap with tactics" gap is an inference from this pass, not an exhaustive search.
- The commercial ties of some outlets (e.g. betting at Basketball Forever's parent, per SmartCompany) are a reason **not** to
  emulate their monetisation.

## 6. Sources consulted (public)
Social Blade (HoH TikTok), Eurohoops (EuroLeague records), FIBA (EL Women 1M followers), SmartCompany & Shareablee
(Basketball Forever), Wikipedia/SpeakRJ (Thinking Basketball, BasketNews, Cleo Abram), Shorty Awards/Wharton/Digiday
(Overtime), HypeAuditor & NewsWhip (433), SF Standard/Fortune/Money/Benzinga (Humphrey Yang), Digiday & NewsWhip
(NowThis), Adweek/CreatorDB/BusinessOfContent (Morning Brew), TechCrunch/dot.LA/The Star (Lil Miquela), PetaPixel/Yahoo
(Channel 1). Full URLs are in `formats.json → public_metrics[].source`.
