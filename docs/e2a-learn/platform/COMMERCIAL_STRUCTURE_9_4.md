# E2A Learn: commercial structure (PROJECT 9.4) — PROPOSAL

Status: **PROPOSAL / FUNCTIONAL_PROTOTYPE** (DEMO in `interactive/learn-site/`). Every price is **TBD = owner decision**.
No payment provider, no Stripe keys, no published plans, no real users. Written 21 Dec 2026 (V005 session, platform agent).

## 1. Products (only two)
| Product | What it is | Not included (by owner decision) |
|---|---|---|
| **LEARN** | The structured library: 3 levels (L1 Foundation, L2 Intermediate, L3 Advanced) × 7 categories (A–G), private-streamed masterclasses with chapters and captions, lesson resources (summary, court diagrams, drills, glossary, concepts), lesson checks and practice sets, personal progress. | forums, communities, chats, tutoring, coaching calls, social features |
| **CERTIFICATIONS** | Automated internal E2A Basketball IQ evaluations per level (questions drawn at random from the bank, balanced by difficulty, options shuffled, auto-graded) and an internal E2A certificate when passed. | official titles, federation licences, third-party accreditation, manual grading |

## 2. Tiers (what each includes)
| Tier | Price | LEARN | Practice | Certification attempts | Notes |
|---|---|---|---|---|---|
| **Free demo** | free | lessons marked `FREE_DEMO` in the catalog (proposal: 1 per level, plus every glossary/concept page) | first practice set | none (can see the blueprint and pass rules) | no card, no account needed in a first version (progress on the device) |
| **Learn monthly** | **TBD** / month | all lessons + resources | all practice sets | none included; buy attempts | cancel anytime; access ends at period end |
| **Learn annual** | **TBD** / year (proposal: ≈ 10 × monthly, owner decides) | all | all | **1 attempt** at L1 included (proposal) | best value; the included attempt is an attempt, not a pass |
| **Certification attempt** | **TBD** per attempt (per level) | — | — | 1 attempt at the chosen level | can be bought without a subscription? **owner decision** (proposal: yes, but the L1 → L2 → L3 order still applies) |

Launch discounts (proposal, all TBD): founding-member annual price for the first N members, a time-boxed % off the first year,
a bundle "annual + L1/L2/L3 attempts". Rules: a discount never changes what a tier includes, never applies to the result of
an evaluation, and is shown with its end date. Club/academy (B2B) seat licences: out of scope until the owner asks.

## 3. Certificate fee logic — never sells a pass
1. A payment can only create **LEARN / PRACTICE / CERT_ATTEMPT** entitlements (`grant_purchase` refuses anything else).
2. An attempt is **consumed when it starts**; abandoning it does not refund it (prevents buy-and-peek).
3. A certificate is issued **only** when the finished attempt reaches the pass mark **and** has no anti-guessing flags
   (average < 4 s per question, same answer every time). Paying more never changes the score or the pass mark.
4. Retake rules apply on top of entitlements: wait 24 h between attempts, max 3 per 30 days, a different draw each time
   (Innovation Lab `certify.py` rules; owner decision pending).
5. Level order: L2 requires the L1 certificate, L3 requires L2.
6. Every certificate states: *internal E2A Basketball learning certificate; not an official, federation, FIBA or
   coaching-licence qualification*. In development every certificate is stamped **DEMO – NOT VALID** with a fictitious name.
7. Refund policy for unused attempts and failed attempts: **owner/legal decision** (proposal: unused attempts refundable
   within the legal window; used attempts not refundable whatever the result, because the fee pays for the evaluation).

## 4. Entitlement model (data structure the site uses)
```json
{
  "user": {"id": "demo-user-001", "name": "Alex Demo (fictitious)"},
  "plan": "learn_annual",
  "entitlements": [
    {"id": "learn_annual-0", "product": "LEARN", "scope": "ALL", "source": "plan:learn_annual", "granted": "2026-12-21"},
    {"id": "learn_annual-1", "product": "PRACTICE", "scope": "ALL", "source": "plan:learn_annual", "granted": "2026-12-21"},
    {"id": "learn_annual-2", "product": "CERT_ATTEMPT", "level": "L1", "attempts": 1, "used": 0, "source": "plan:learn_annual"},
    {"id": "pack-1", "product": "CERT_ATTEMPT", "level": "ANY", "attempts": 1, "used": 0, "source": "demo:attempt-pack"}
  ],
  "attempts": [{"id": "AT-…", "exam": "EX-L1", "level": "L1", "started": 1766300000000, "form": [{"id": "Q…", "order": [2,0,1]}],
                "answers": {}, "finished": true, "pct": 87.5, "pass_pct": 80, "flags": [], "passed": true}]
}
```
- Browser DEMO: `localStorage["e2a_learn_site_v1"]` (switch plans and add attempt packs on **My account**; no payment).
- Server reference: `interactive/learn-site/tools/entitlements.py` (+ 9 tests) with `starts`/`ends` dates for
  subscriptions; the production backend must own entitlements, attempts, question selection and grading (a browser-only
  exam can be inspected; the prototype is for UX review only).
- Plans live in `build.py` (`PLANS`), every price `TBD`; the site shows them as proposals.

## 5. What the prototype demonstrates (end to end)
enter → LEARN or CERTIFICATIONS → level/category → lesson (labelled private-master placeholder, real duration/chapters)
→ resources → lesson check → progress → My account (DEMO plan) → evaluation → result (by concept + review) → DEMO
certificate if passed; failed attempt → no certificate, retake wait enforced. Tested by `tests/ui.test.js`.

## 6. Open owner decisions
Prices and currency (AUD/EUR); which lessons are free demo; whether attempts are sold without a subscription; number of
attempts included in annual; refund policy; launch discount size and duration; certificate verification page (server);
payment provider (none contracted); legal texts (terms, privacy, consumer law in AU/EU).
