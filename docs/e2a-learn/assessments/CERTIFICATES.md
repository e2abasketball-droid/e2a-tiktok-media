# E2A Basketball IQ Certifications — certificate design (V005)

Status: **EXPERIMENT** (demo only). Nothing here issues a real certificate.

## What a certificate is (and is not)
- An **internal E2A evaluation** of demonstrated Basketball IQ knowledge at one level (Foundation / Intermediate / Advanced).
- It is **not** an official title, a federation coaching licence, or a third-party accreditation. Paying never guarantees
  passing. Every certificate carries this statement.
- Prices: **TBD** (none published).

## Demo implementation (this branch)
| Piece | Where |
|---|---|
| Generator (SVG + PNG + PDF + record JSON) | `tools/learn_assess/certificate.py` (`demo`, `issue`, `verify`) |
| Renderer (SVG → PNG/PDF, headless Chromium) | `tools/learn_assess/svg_render.js` |
| Offline app (exam → result → demo certificate → verify) | `interactive/learn-certify/` (`build.py` → `dist/`) |
| Tests | `tools/learn_assess/tests/test_certificate.py`, `interactive/learn-certify/tests/` |

- Record fields (canonical order, `|`-joined): `cert_id, name, exam, level, evaluation, date, pct (%.1f), form_id,
  key_source, demo`.
- Code = first 16 base32 chars of HMAC-SHA256(key, canonical record), shown as `XXXX-XXXX-XXXX-XXXX`.
- Keys:
  - `demo`: a **public** constant (`E2A-LEARN-DEMO-KEY-NOT-SECRET`) used by the offline app. Anyone can forge it — that
    is why every demo certificate is stamped **DEMO – NOT VALID**.
  - `dev`: random key read from `$E2A_CERT_DEV_KEY` or `~/.config/e2a/cert_dev_key` (mode 0600). **Never committed.**
- Safeguards: refuses to issue for a failed or "not certifiable" attempt; refuses non-fictional names unless explicitly
  overridden (development uses only the fictitious names list); always renders the DEMO stamp and the disclaimer.
- Logo: the 2026 "E2A Sports Academy" PNG from the main checkout (`template/public/brand/e2a-logo-2026.png`), embedded
  as-is (resampled), never redrawn. Palette navy `#0B1C3D`, gold `#C9A24D`; fonts Anton + Inter embedded.

## Production design (NOT implemented — needs owner decision)
1. **Server-side issuance only.** The browser never holds the signing key. The client sends the attempt (form id, seed,
   answers, timings); the server regenerates the form from the seed, re-grades it with the same code as `exam.py`, applies
   the anti-guessing rules and the retake policy, and only then issues.
2. **Signature:** Ed25519 (preferred: public key can be published so anyone can verify offline) or HMAC-SHA256 with a
   secret in a managed secret store (never in a repo, never in the client). Key rotation with a `kid` in the record.
3. **Public verify page** `/verify/<cert_id>`: shows name as issued, level, date, status (VALID / REVOKED / EXPIRED if
   a validity period is chosen) — no score breakdown, no email.
4. **Revocation list** (e.g. fraud, item-bank leak); verify page reads it.
5. **Identity:** at minimum a verified email account; proctoring is out of scope and must not be implied.
6. **Item pool:** only `AUTO_VALIDATED` + `COACH_APPROVED` items (`exam.py check --production`). Today the production check
   **fails** for all levels on the CMP-RULES minimum until a coach approves the rule items.
7. **Data protection:** store the minimum (name, email, results); retention policy and deletion on request; no personal data
   in this public repo.
8. Wording review by the owner (and legal advice if sold) before any public use.

## Open decisions for the owner
- Validity period (none / 2 years)? Name shown as typed or as on account? Price (TBD)? Who signs (E2A Sports Academy)?
- Coach review of all `COACH_REVIEW` items, especially FIBA rule items (text not live-verified against the 2024 rulebook).
