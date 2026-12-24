# E2A Basketball IQ internal certificates: rules and end-to-end automation (prototype)

"E2A Basketball IQ - Foundation / Intermediate / Advanced" are **internal E2A learning certificates**. Every certificate
says: *"Internal E2A Basketball learning certificate. Not an official, federation, FIBA or coaching-licence qualification."*

## Rules (single source: `tools/lab/learnlab/certify.py`; proposals until the owner approves them)
| Level | Questions | Pool | Pass | Prerequisite |
|---|---|---|---|---|
| Foundation | 8 | foundation | 80 % | - |
| Intermediate | 10 | >= 7 intermediate + foundation | 75 % | Foundation |
| Advanced | 10 | >= 5 advanced + intermediate | 70 % | Intermediate |

- Pool = items with status AUTO_AGREE only. An item flagged for coach review enters the pool only after a coach clears it.
- Anti-guessing: random draw per attempt, options shuffled per attempt, average < 4 s per question = not certifiable,
  same letter on every question = not certifiable.
- Retakes: 24 h between attempts, max 3 per 30 days, a retake shares at most 50 % of the questions with the previous form.
- Certificate = record {cert_id, name, level, date, score, form_id} + code = HMAC-SHA256(secret, canonical record) in base32
  (XXXX-XXXX-XXXX). `verify` recomputes it (constant-time). Changing name, level, date or score breaks the code.
- The secret is read from `E2A_CERT_SECRET` on the server; it is never in the repo. Without it the placeholder key is used
  and the certificate is stamped DEMO - NOT VALID. The static web page holds only the placeholder key (tested: its demo
  code verifies with the Python reference, tampered records fail).

## End-to-end automation (no manual grading)
1. Item bank: `gen_items.py` regenerates items when plays change; `validate_items.py --deep` gates them (a changed play
   sha256 invalidates its items); coach review clears flags.
2. Form: server calls `make_form(level, seed=attempt_id, previous=last form)`; the client gets prompts, clip frames and
   option labels, **never the answers** (the static prototype embeds them: acceptable for a demo only).
3. Grading: server `grade(form, answers, seconds)`; returns score + per-question feedback and justification.
4. Issue: `issue()` + `render_png/render_pdf` (Pillow, E2A 2026 logo); store the record; email or download link.
5. Verification page: `/verify?code=...` looks up the record and runs `verify()`.
6. Logs: attempts per user for the retake rules.

## Decisions the owner must make
- Hosting: e2a-web (static + one small API function) vs. an LMS; where records are stored.
- Authentication: email magic link / Google / platform accounts (needed for retake limits and names on certificates).
- Secret management for `E2A_CERT_SECRET` (hosting provider secrets) and who can revoke certificates.
- Price / access (free, course bundle) and the public wording of the certificate.
- Coach review of the 22 flagged items and the pass marks above.
- Pool size (learn5, 21 Dec): 16 foundation, 22 intermediate, 8 advanced AUTO_AGREE items (was 9 / 14 / 6); forms are
  balanced by a difficulty proxy (`certify.difficulty`). For real retakes the pool should be >= 3x the form size per level
  (~25-30 items each): advanced is still short. Coach review of the 35 flagged items (22 wave 1 + 13 learn5, listed in items_report.md).
