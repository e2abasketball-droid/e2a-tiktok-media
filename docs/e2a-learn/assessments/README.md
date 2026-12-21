# E2A Basketball IQ Certifications — assessments (V005)

Internal E2A evaluations (Foundation / Intermediate / Advanced). **Not** official titles, federation licences or
third-party accreditations; paying never guarantees passing. Prices: TBD. Status: **PENDING_HUMAN_REVIEW**.

## Files
| File | What | Built by |
|---|---|---|
| `bank.json` | 240 items (contract `e2a.learn.qbank/v1`): L1 60 / L2 80 / L3 100 | `tools/learn_assess/build_bank.py` |
| `media/*.svg` | question freeze frames / diagrams (no ids or answers inside) | same |
| `build_report.json` | candidates, duplicates dropped, surplus, levels raised by the academy floor | same |
| `exams.json` | EXAM-L1/L2/L3 blueprints, pass criteria + reasoning, scoring, retake, anti-guessing | `tools/learn_assess/exam.py blueprints` |
| `CERTIFICATES.md` | demo certificate + production verification design | — |

## Commands
```
python3 -I tools/learn_assess/build_bank.py          # rebuild bank + media + report (runs the validator)
python3 -I tools/learn_assess/validate_bank.py       # schema, keys, ambiguity, leaks, lessons, rules, geometry, academy floor
python3 -I tools/learn_assess/exam.py check [--production]
python3 -I tools/learn_assess/exam.py form EXAM-L2 --seed 7
python3 tools/learn_assess/tests/test_{textsim,bank,exam,certificate}.py
python3 -I tools/learn_assess/certificate.py demo --name "Alex Example" --exam EXAM-L2 --out /tmp/cert
python3 interactive/learn-certify/build.py && node interactive/learn-certify/tests/ui_test.js
```

## Review status
- `AUTO_VALIDATED`: answer checked against master play data (tracks/ball/marks) or the master narration. **Not** a coach approval.
- `COACH_REVIEW`: authored or lab-board items, most FIBA rule items (text not live-verified against the 2024 rulebook).
- `COACH_APPROVED`: none yet. Production exams use only AUTO_VALIDATED + COACH_APPROVED (`exam.py check --production`
  currently fails on the CMP-RULES minimum).

## Levels and competencies (reconciled with academy.json)
- Item level ≥ lowest academy level of its lessons (knowledge floor); 18 items were raised for this.
- `competency` = blueprint competency (CMP-READ/SPACE/ACTIONS/ZONE/DEF/SYSTEMS/RULES, provisional), used by exam minimums.
- `academy_competencies` = academy.json competencies (lesson competencies at the item level, else the `CMP2ACADEMY` map
  in `build_bank.py`). Thin: L1-C1 (6), L3-C3 (3); empty: L1-C5 (team roles).
- Consequences: no zone minimum at Foundation, no spacing minimum at Intermediate (academy teaches them at L2 / L1).
