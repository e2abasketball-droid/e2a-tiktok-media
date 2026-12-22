# E2A WEEKLY — Editorial Policy (v1, 2026-12-22)

Code: `e2aweekly/editorial.py` · weights: `data/editorial_weights.json` · taxonomy: `data/taxonomy.json`
Facts first: `docs/FACT_CHECKING_POLICY.md`. Sources: `docs/SOURCE_POLICY.md`.

## 1. What E2A WEEKLY is
A weekly 9:16 round-up of international basketball for an English-speaking audience (AU ↔ Europe bridge).
Facts and trust come before reach. A great story that we cannot verify does not go in.

## 2. Pipeline (each step is deterministic and re-runnable)
1. **Collect** (`collect.py`): RSS/Atom/JSON feeds from sources whose `automation_allowed` is `yes`/`rss_only`,
   manual intake (CSV / JSON / Markdown table) and **wire intake** for items a human/agent found with WebSearch
   (marked `wire: … not verified`). Publication date comes from the source. The event date is set only from an
   explicit date in the text or by the editor — **never** from the collection date.
2. **Recycled-news check**: items whose event date, publication date or explicit text dates are before the
   window get `recycled_suspect` and are blocked until a human clears them.
3. **Dedup** (`dedup.py`): one story = one group. Primary = best source category (A first), then earliest.
   Other members become supporting sources; later members are tracked as updates (new numbers listed).
4. **Classify** (`taxonomy.py`): multi-label, 26 categories + region + emotions.
5. **Fact-check** (`factcheck.py`): atomic claims → evidence → status. **Hard gate.**
6. **Score → select → order** (`editorial.py`), then script, second review, assets, QA, human approval.

## 3. The 26 categories
records · individual performances · big games · rivalries · surprising results · trades · signings · important
rumours · relevant injuries · comebacks/returns · young prospects · human stories · European basketball ·
incredible stats · rule changes · institutional decisions · verified controversies · curiosities · surprising plays ·
sport innovation · grassroots/youth · women's basketball · great coaches · international stories · tactical details ·
history linked to current events. Rules are keyword/regex on folded text; edit `taxonomy.json` by PR and keep
`tests/test_taxonomy.py` green. Competition → region map covers NBA, G League, NCAA, WNBA and women's leagues,
EuroLeague/EuroCup/BCL/domestic European leagues, FIBA/Olympics, NBL, B.League, CBA, BAL, etc.

## 4. Scoring (0–100) — weights are HYPOTHESES
Weighted mean of 14 factors in [0, 1]: audience relevance, notoriety, surprise, originality, recency, visual
potential, educational interest, conversation potential, share potential, sporting importance, Europe link, source
quality, authorised-asset availability, fit with the other stories. Every result carries a per-factor breakdown.
- Heuristics fill the factors; an editor can override any factor with `item.editorial_factors`.
- **Weights are hypotheses** (labelled in the JSON). They change only through a learning entry backed by analytics
  (≥ 3 episodes or an experiment), never because one video did well.
- **Verification is not a factor, it is a gate**: if `factcheck.gate` fails, the score is irrelevant and the story
  is listed under `rejected` with reasons.

## 5. Diversity (soft) and exceptional weeks
Target mix per episode: **NBA 35 % · Europe 30 % · International + Women 20 % · Curiosities + Tactical 15 %**.
- Selection is greedy: score + diversity bonus (target share − current share, × `diversity_strength`) + a small
  bonus for a not-yet-used lead emotion. Caps: one story per duplicate group, ≤ 2 stories per team.
- Soft, not hard: an over-represented bucket gets a penalty, never a ban.
- **Exceptional week override**: a story scoring ≥ `exceptional_score` (85) ignores the mix penalty. Record the
  reason in the episode notes ("Finals week", "historic record").
- NCAA counts in the NBA bucket; women's, international and other regions share the International + Women bucket;
  stories led by curiosity/tactical/rule/innovation categories count as Curiosities + Tactical.

## 6. Narrative order
Objective (weights in `editorial_weights.json → order`), exact search over all permutations for ≤ 8 stories, beam
search above:
- **Strong opener**: high score + surprise/curiosity/competitive emotion (the hook must pay off early).
- **Best closer last**: strong story with pride/human/admiration and title-level importance.
- **Density**: stronger stories earlier (retention), closer judged separately.
- **No same competition back-to-back** unless the stories are linked (shared team/player or `linked_with`);
  related stories go adjacent (bonus). Penalties for the same lead emotion or the same bucket back-to-back.
- `explain()` prints opener, closer, density and every transition term — paste it in the episode notes.
EP001 fixtures (8 verified stories) → Giannis · Red Star · Celtics · WNBA · Curry · Bucks penalty (linked via
Milwaukee) · Milan · Al Ahly (champions close). The human EP001 order grouped by league; both are acceptable, the
engine's order is a proposal and the editor decides.

## 7. Content rules (non-negotiable)
- Only CONFIRMED claims on screen or in voice. Rumours only labelled `RUMOR` on screen, never sensitive.
- **No invented quotes.** Quotes only verbatim from the primary source (video/transcript/official text).
- **No private thoughts or feelings attributed** ("he wanted revenge", "she was furious") unless the person said it
  on the record (then it is a quote and follows the quote rule).
- Injuries, legal/disciplinary matters, contracts and minors: official sources only, neutral wording, no speculation.
  Minors: no names/images unless official competition material and editorially necessary.
- **No AI-generated images or video of real events or real people.** Use authorised photos (licence + credit
  recorded), data graphics, diagrams or the E2A 3D engine clearly as illustration.
- Wording must match the evidence exactly: "biggest win in **club** history" (not EuroLeague), "nine straight"
  (not "nine regular-season" when the qualifier is unverified). Keep the source register (`SOURCES.md`) per episode.
- Final script passes the **second review** (`factcheck.second_review`) before voice generation.
- Publishing, paid generation and scheduled tasks need the owner's explicit approval (CLAUDE.md rules 8 and §4).

## 8. Corrections
If an error is found after publication: fix the source register, mark the claim RETRACTED or OUTDATED, tell the
owner the same day, and propose a pinned correction or re-edit. Never silently delete.
