# E2A Weekly — Real-audience analysis plan & normalised metrics spec

Date 2026-12-21. Team B. Data access: **Metricool connector (brand 7681319) only, and only from an owner thread.**
This spec was written without calling Metricool. Field availability comes from official docs seen via search snippets
(`studies.json` AUD-P03, P05, P06, P08), which are **not live-verified**. Before building anything, confirm the fields with
`getAnalyticsAvailableMetrics` in an owner thread.

## 1. Normalised metrics (per post)
Denominator `V` = views as defined per platform: Instagram `views` (Reels), TikTok `view_count`, YouTube Shorts
`engagedViews`, because raw Shorts views count every replay since 31 Mar 2025. Use **reach** as a second denominator where
available (Instagram), because Mosseri frames signals as "per reach" (AUD-P01).

| Metric | Formula | Why |
|---|---|---|
| sends_per_1k | shares / V × 1000 | Top Instagram signal for non-follower reach (AUD-P01) |
| saves_per_1k | saved / V × 1000 | Reference/educational value |
| follows_per_1k | follows attributed to post / V × 1000 | Owner's primary goal |
| comments_per_1k | comments / V × 1000 | Conversation |
| profile_visits_per_1k | profile visits from post / V × 1000 | Intent to explore |
| likes_per_1k | likes / V × 1000 | Kept for context only, not a goal |
| avg_pct_watched | avg watch time / duration (IG, TikTok); averageViewPercentage (YT) | Retention |
| skip_3s | reels_skip_rate (IG); 1 − "stayed to watch" (YT) | Hook quality |
| completion | watched full video % (TikTok); n/a elsewhere | End-to-end retention |
| pv_to_follow | follows / profile visits | Profile conversion |
| nonfollower_share | reach from non-followers / reach (if exposed) | Discovery |

### Controls and normalisation
1. **Account size at publish date:** record follower count F_t at publish time (daily follower series). Report
   `V / F_t` (views per follower) and compare rates within follower-size bands (e.g. <5k, 5–20k, 20–50k, 50k+). E2A grew
   from ~500 to ~72k in about 7 weeks, so cross-period raw comparisons are invalid.
2. **Performance vs trailing median:** for each metric `m`, compute
   `rel_m = m_post / median(m over the previous 10 posts of the same format and platform)`. Report the log-ratio, and flag
   anything above 1.5× or below 0.67×.
3. **Age of post:** compare only at fixed ages (snapshots at 24 h, 72 h, 7 d, 28 d). Instagram data can lag up to 48 h, so
   the 24 h snapshot is provisional. TikTok Studio "All content" exposes only the last 7 days, so export weekly.
4. **Duration:** include duration as a covariate (bins: <30 s, 30–60 s, 60–90 s, >90 s). Avg % watched falls mechanically
   with length.
5. **Platform:** never pool across platforms. Normalise within platform first, then compare rel_m.
6. **Paid/boost:** use organic metrics only. The Instagram API `total_*` metrics include ads (AUD-P03).
7. **Trial reels / collabs / crossposts:** flag them and analyse separately. Crossposted Reels have separate
   `facebook_views` and `crossposted_views` counts.

Minimum model (once n ≥ 30 posts): `log(rate+ε) ~ format_class + log(F_t) + duration_bin + weekday + platform`, as a
robust regression. Until then, use descriptive medians plus rel_m only.

## 2. Availability table
✓ = documented · ✗ = not documented/not available · ? = unconfirmed. "Native" means the in-app insights screen. "API" means
the public API (what Metricool can ingest).

| Metric | Instagram native | Instagram API (Reels) | TikTok Studio | TikTok Display API | YouTube Studio | YouTube Analytics API | Metricool |
|---|---|---|---|---|---|---|---|
| Views | ✓ | ✓ `views` | ✓ | ✓ `view_count` | ✓ | ✓ `views`, `engagedViews` | ✓ |
| Reach (unique) | ✓ | ✓ `reach` | ? (viewers) | ✗ | ? (unique viewers) | ✗ per video (channel-level only ?) | ✓ avg reach |
| Likes | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ `likes` | ✓ |
| Comments | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ `comments` | ✓ |
| Shares / sends | ✓ | ✓ `shares` | ✓ | ✓ `share_count` | ✓ | ✓ `shares` | ✓ |
| Saves | ✓ | ✓ `saved` | ✓ (favorites) | ✗ | ✗ (no save metric) | ✗ | ✓ |
| Avg watch time | ✓ | ✓ `ig_reels_avg_watch_time` | ✓ | ✗ | ✓ AVD | ✓ `averageViewDuration` | ? (not confirmed) |
| Avg % watched | ? (derive) | derive from avg time / duration | derive | ✗ | ✓ | ✓ `averageViewPercentage` | ? |
| 3-s skip / swipe-away | ✓ (skip rate) | ✓ `reels_skip_rate` (Dec 2025) | ? (retention curve) | ✗ | ✓ viewed vs swiped away | ✗ ? | ? |
| Completion (full watch) | ✗ | ✗ | ✓ watched full % | ✗ | ✗ (retention curve) | ✗ | ? |
| Follows from post | ✓ (in-app) | ✗ for Reels (FEED/STORY only) | ✓ (new followers per post ?) | ✗ | ✓ subs gained | ✓ `subscribersGained` (watch-page only) | ? |
| Profile visits from post | ✓ (in-app) | ✗ for Reels (FEED/STORY only) | ? | ✗ | ✗ | ✗ | ? |
| Non-follower share | ✓ | ? | ✓ traffic source | ✗ | ✓ traffic source | ✓ traffic source dims | ? |
| Reposts | ✓ | ✓ `reposts` (Dec 2025) | ✓ | ✗ | ✗ | ✗ | ? |

**Key gap:** follows and profile visits per Reel are not in the Instagram API for REELS (AUD-P03). The owner must read them
manually from the in-app insights (or a Metricool field, if Metricool exposes one; unconfirmed) and log them in a sheet at
fixed ages. Account-level daily follower deltas are the fallback, but they mix multiple posts.

## 3. Historical-video classification scheme
Assign each historical post **one primary class** and **0–2 secondary tags**. Classes:

| Code | Class | Definition / example |
|---|---|---|
| TAC | Tactics | Set plays, coverages, zone attacks (e.g. Double Pin vs 2-3) |
| EDU | Education / rules | Rules explained, Basketball IQ, how-to |
| PLY | Plays / highlights | Breakdown of a specific real play or moment |
| HIS | History | Historical teams/players, "how X changed the game" |
| PSY | Psychology / mindset | Mental game, leadership, confidence |
| EUR | European basketball | ACB, EuroLeague, Spanish NT, European style |
| NBA | NBA | NBA-centric content |
| STA | Stats | Data-led stories, numbers |
| ENT | Entertainment | Comedy, quiz, trends |
| COM | Commercial | Academy/camp/service promotion |
| NEWS | News recap | E2A Weekly episodes (new) |

Extra coded fields per post: `format` (3D tactical / photo+stats / real footage / talking voice / quiz), `duration_s`,
`hook_type` (question / bold claim / visual / number), `has_presenter`, `cta_type` (none/follow/send/save/comment),
`wpm`, `n_visual_changes_per_10s`, `publish_dt_sydney`, `followers_at_publish`.

Known context (**owner-reported aggregate, not re-verified**): top Reels were 3D tactical explainers (Double Pin vs 2-3
zone ~1.96M reach; Spain PnR ~1M). NBA–Europe documentary Reels and short A/B/C quiz Reels underperformed (<6k reach).
Working hypothesis: TAC/EUR with explanatory value outperform HIS and ENT for this audience. Test this by computing rel_m
by class once the data has been pulled in an owner thread.

## 4. Procedure (owner thread only)
1. Use `getAnalyticsAvailableMetrics` (Instagram, TikTok, YouTube) to confirm the fields above.
2. Pull post-level data for all Reels since Oct 2026, plus the daily follower series.
3. Classify the posts with the scheme above (manual sheet, two-pass check).
4. Compute the normalised metrics and rel_m, and report medians by class and format.
5. Feed the results into EXP-001…EXP-010 (see `FINDINGS.md`), and log each E2A Weekly episode at 24 h, 72 h, 7 d and 28 d.
No publishing, scheduling or editing of posts is part of this plan.
