# 10 — Video-to-course integration (related objective; do not expand during other tasks)

Goal [OWNER]: reuse the social animations as educational assets for a future E2A basketball learning platform.

## What exists
- **E2A Film Room** (brief 2026-11-14): interactive course for players and club/youth coaches. Watch → pause → pick 1
  of 3 → see the consequence on an original E2A board / clean render. 12 lessons, 4 module tests, final exam;
  199 AUD price = unvalidated hypothesis. Learner UI in English, studio in Spanish. [OUTPUT]
  - Course artifact (same URL every round) v0.9 = radical simplification (dark cinematic, 4 lesson cards, one "Next");
    Studio editorial page; workspace doc with syllabus/decision log. Files `/mnt/project-files/film-room/v0.N/`.
    URLs in project memory `[[e2a-film-room-course]]`. Status: awaiting owner review of v0.9 + E2A tactical review.
  - Owner rules: no absolute rules; never grade with guaranteed baskets or invented fouls; no clues before answering;
    third-party diagrams/footage linked only; two E2A approvals per lesson (tactics before render, full lesson before
    publish); nothing public/paid/automated without explicit OK.
- **Course3D master** `template/src/course3d` (16:9 composition, profile course3d-0.2) + `tools/master_sheet.py`: one
  play → social 9:16 + course 16:9 from the same data. [CODE, branch akohki lineage]
- **Course-clean props** tool (IQ01 V3, `tactical/episodes/iq01v3/tools`): strips social-only overlays/hooks to get a
  lesson-ready version. IQ01 V2 `scenario.json` is a "course record". [CODE]
- **Structured play metadata**: plays carry `concept`, `claims`, `marks`, `canonical`, reads/branches, validator
  truth windows → directly usable as lesson data. PLAYBOOK register (39 published concepts / 53 videos) on Drive.

## Principles for master assets
Keep each play's canonical JSON + generator + validator + clean (no hook text) render path; graphics as data, not
burned in; keep both A/B reads as separate branches from one shared decision frame; record provenance and licences
(`config/asset_licences.json`). Unpublished reels may be internal references only; never force a hash match of media.

## Pending [PROPOSAL]
Lesson-ready exports for the best published plays (Spain PnR, zones, Hidden Layup two reads), interactive "pause and
choose" built from IQ freezes, Course3D update to the v33/V4 engines, coach sheets.
