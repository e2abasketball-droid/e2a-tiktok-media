# E2A WEEKLY — Fact-Checking Policy (v1, 2026-12-22)

Code: `e2aweekly/factcheck.py` · schema: `schemas/claim.schema.json` · tests: `tests/test_factcheck.py`
Source categories A–F and minimum evidence per claim type: `docs/SOURCE_POLICY.md` (this file implements it).

## 1. Atomic claims
Every story is split into **one claim per checkable fact** (`claims_for(item)`): each `key_facts` entry (split on
`;`) and each `statistics` object. Kinds: identity, date, opponent, score, stat, record, competition,
transaction, injury, legal, quote, schedule, other. Claim ids are deterministic (`cl_` + hash of news_id + text).
Write key facts so that one sentence = one fact the viewer will hear or read.

## 2. Evidence
`{url, source_category, quote?, checked_at, checked_by}` — a page counts only if it was **read in full**
(not a search snippet, not a 401/paywall page). Link with `attach()` or `link_evidence()` (explicit claim ids, or
same story + every number of the claim present in the quoted text). Sort order: best category first; the first
URL becomes `primary_source`.

## 3. Statuses
| Status | Meaning | Set by |
|---|---|---|
| CONFIRMED | Meets the evidence rule below | rules |
| PENDING | No evidence, or not enough (single C, C/D for a strict kind, quote not verbatim) | rules |
| DISPUTED | Sources contradict, or our wording is contradicted (`contradictions` filled) | editor → rules |
| RUMOR | Only D–F evidence | rules |
| RETRACTED | Was confirmed, source withdrew/corrected it | editor (terminal) |
| OUTDATED | True when published, overtaken by events (streak ended, record broken) | editor (terminal) |

## 4. Evidence rules (`evaluate`)
1. No evidence → **PENDING**. Terminal statuses are kept. Contradictions → **DISPUTED**.
2. **Strict kinds** — score, stat, record, transaction, injury, legal — need **≥ 1 category A/B** source.
3. **Sensitive claims** — injury, legal/disciplinary, contract/salary, minors, quotes — need A/B, always.
4. **Quotes** need A/B **and** the quoted words verbatim in that source's text (`evidence.quote`). A C outlet
   reporting a quote leaves it PENDING until the original video/transcript is found (stricter than SOURCE_POLICY §2;
   if the owner accepts C-recorded quotes, change it here and in code together).
5. Other kinds: ≥ 1 A/B, or **≥ 2 independent C** (different domains; re-posts of the same original do not count).
6. Only D/E/F → **RUMOR**. A single C or C+D for a strict kind → PENDING.
Confidence: A 0.95, B 0.90, 2×C 0.80, PENDING 0.3–0.5, RUMOR/DISPUTED 0.2.

## 5. The gate (`gate(item, used_claim_ids, claims)`)
A story is selectable only if **every claim used on screen or in voice** passes:
- status CONFIRMED (sensitive ones with A/B evidence), or
- status RUMOR **and** labelled `RUMOR` on screen (`rumor_label`), not sensitive, backed by an A/B source or
  ≥ 2 independent C/D sources. Injuries/legal never run as rumours.
Also blocking: no claims, unknown claim id, item REJECTED/EXPIRED, `recycled_suspect`, missing `event_date`.
Claims not used (`on_screen: false`) may stay PENDING/DISPUTED — they document what we chose **not** to say.

## 6. Writing rules that follow from the evidence
- Say exactly what the source says. Qualifiers ("regular-season", "EuroLeague record", "career high") are claims
  of their own; if unverified, drop the qualifier, not the rule.
- **No invented quotes, no paraphrase inside quotation marks, no private thoughts attributed.**
- Injuries/legal: official status only ("ruled out", "suspended through Aug 31, 2027"), no diagnosis guessing.
- Minors: no personal details beyond official competition material.
- Numbers: use the official box score; if two A sources disagree → DISPUTED until resolved.
- **No AI images/video of real events or people**, ever presented as real.

## 7. Second review (`second_review(script_text, claims, items)`)
Run on the **final** script (and again after any edit), before voice generation:
- extracts every number (digits **and words**: "thirty-seven" = 37, "fifteen million dollars" = $15M, "fifteenth"
  = 15th) and every proper noun (aliases resolved: "Red Star" = Crvena Zvezda, "Steph" = Stephen Curry);
- each must be supported by a **CONFIRMED** claim (or the confirmed stories' metadata); score margins count as
  supported (113-73 → "by forty"); story enumerators ("One.", "And eight.") are ignored;
- anything unsupported is listed in `unsupported_numbers` / `unsupported_names` → fix the script or add evidence.
A pass is necessary, not sufficient: a human still reads the script against `SOURCES.md`.

## 8. EP001 reference (fixtures `data/fixtures/ep001_*.json`)
8 stories, 33 claims: 31 CONFIRMED (NBA.com, Warriors/NBA.com, EuroLeague, WNBA, FIBA pages read 21 Dec 2026),
1 PENDING ("nine straight **regular-season** games": NBA.com says "9th straight W"; Reuters link HTTP 401),
1 DISPUTED ("biggest margin in **EuroLeague** history": the source says **club** history). The real EP001 script
passes the second review against these fixtures. Negative fixtures (`negative_cases.json`): a category-F transfer
rumour (RUMOR, blocked), a creator-only ACL injury (RUMOR + sensitive, blocked), a quote with no primary source
(PENDING, blocked).

## 9. Record keeping
Store claims and evidence in SQLite (`store.py`, tables `claims`, `evidence`) and export per episode to
`episodes/epNNN/`. Keep the human-readable register `SOURCES.md` next to the episode. Never commit paywalled
article text or third-party media; quote only the few words needed as evidence.
