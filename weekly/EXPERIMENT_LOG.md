# E2A WEEKLY — experiment log (v1, 22 Dec 2026)

Registry: `weekly/data/experiments.json` (schema `experiment`). Learning log: `weekly/data/learning.json`.
Rules: one variable per experiment · ≥ 4 real episodes per arm, alternating weeks · no conclusion from a single week ·
DEMO data never counts (`analytics.conclusions_allowed`) · primary metric normalised per 1k views (follows/1k, shares/1k)
from Metricool snapshots at 24 h / 72 h / 168 h · result stays HYPOTHESIS until the sample rule is met
(`experiments.can_conclude`). Opening A/B tests change only the first 3 s (`hooks.ab_variants`) and reuse the same voice
take for the body (a new hook line needs a short extra take: owner approval).

## Planned experiments (status: planned, none started)
| ID | Variable | Control | Variant | Primary metric |
|---|---|---|---|---|
| EXP-001 | hook structure (first 3 s) | multi-story montage hook | single-story hook | follows/1k |
| EXP-002 | presenter layer | no presenter | owner recording in PIP (never AI avatar) | follows/1k |
| EXP-003 | length | ~75 s STANDARD | 60 s FAST / 90 s EXTENDED | shares/1k |
| EXP-004 | stories per episode | 8 | 6 / 10 | shares/1k |
| EXP-005 | narration tone | neutral energetic | one fact-free humour line | shares/1k |
| EXP-006 | graphic density | huge headlines | minimal graphics | follows/1k |
| EXP-007 | story order | NBA first | strongest story first | follows/1k |
| EXP-008 | CTA | spoken + end card | end card only | follows/1k |
| EXP-009 | story counter | counter + pips | none | completion |
| EXP-010 | tactical insert | info-only | one tactical detail | saves/1k |
Secondary metrics for all: views, avg watch time, completion, shares/1k, saves/1k, profile-visit→follow conversion.

## Calendar proposal (owner to approve; nothing scheduled)
Weeks 1–8: EXP-001 (alternate control/variant weekly; same story count and length). Weeks 9–16: EXP-007. Only one
experiment live at a time unless the variables cannot interact (e.g. EXP-009 with EXP-008 after week 16).

## Results
| Date | Experiment | Episodes (control/variant) | Primary metric | Decision | Evidence class |
|---|---|---|---|---|---|
| — | — | 0 / 0 | — | none yet | — |

## Seeded learning (EP001, data/learning.json)
13 entries: 5 TECHNICAL_ERROR (doubled player, headline behind cut-out, anchor collisions, Commons 429, hot SFX bus),
2 PRODUCTION_RULE (jersey masking, wording instead of unverified qualifiers), 2 CONFIRMED_BY_EVIDENCE (speaking rate,
credit rates), 1 OBSERVATION (static hold on a stat card), 2 BRAND_PREFERENCE (montage hook default, gold numbers in
captions), 1 HYPOTHESIS (single-story cold open → EXP-001).
