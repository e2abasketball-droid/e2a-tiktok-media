# Creative Studio Technology (Lab S2, team F `studio3`, 2026-12-20)

Four tools on top of the Brand Engine v2, pb2v and the Video Factory. Nothing is re-implemented; all new files; engine,
Root.tsx, plays and production defaults untouched. Every demo identity is FICTIONAL and carries the concept disclaimer.

## 6.1 Club Identity Generator
    python3 -I tools/lab/studio/club_identity.py <brand.json> <factory spec | LabBrand3D props | episode> --out DIR \
        [--overrides o.json] [--camera-json <factory run>/camera/keys.json] [--window t0,t1 --dur s] [--intro-frames N --outro-frames N]
    cd template && flock /tmp/lab/render.lock npx remotion still|render src/lab/studio/entry.tsx LabClubIdentity out --props=DIR/props.json ...
    python3 -I tools/lab/studio/identity_sheet.py DIR1 DIR2 DIR3 --out sheet.jpg      # stills under the lock + side-by-side sheet

From one brand JSON it derives a complete visual language (`identity.json`, `IDENTITY.md`):
palette roles; home kit (jersey, separate shorts, trim, numbers, socks, v-collar, by kit style classic / contrast / clean / training)
and a neutral guest kit (never red, contrast >= 3 vs home jersey and shorts); bundled fonts only (unknown = Anton/Inter + WARN);
court (parquet stain, auto-switched when the key paint would not read on it; key paint; apron colour; crest size/opacity; optional
apron wordmark via `{"apron": "short"|"name"}`, which moves the crest to 12.6 m because the engine paints the word under it); scoreboard style; overlay accent (moved in its
own hue until it reads on the floor and stays away from the error red); transition family (shutter / slash / dip / iris, frames);
end screen. Layout family (arena / campaign / institutional / grid) sets the defaults; any field can be overridden.
QC rows: ink on primary, numbers on both kits, home vs guest, shorts vs guest, overlay on floor, overlay vs error hue, key paint on
floor, apron word. Exit 2 on ERROR.

Composition `LabClubIdentity` (`template/src/lab/studio/ClubIdentity.tsx`, own entry `entry.tsx`): BrandIntro -> transition ->
Tactical3D with the identity's explicit kits/theme/court registered under `lab_club_<id>` in the existing opt-in registries ->
scoreboard + lower third -> transition -> BrandOutro (end screen). Source plays used as they are (factory spec: through
`gen_brand3d_props.py`, same PREMIUM options; a spec-local pb2v play is swapped in and horns-only accent overlays dropped).

Measured: 3 identities (Ironvale club, Vantryx brand, Corvinia federation) on `p1-horns-two-reads` with the factory smart-camera keys:
12 stills in 58 s (incl. lock), all QC PASS. One 5.3 s clip (Vantryx, 36 intro + 78 3D + 45 end frames, concurrency 2, png):
363 s wall under the lock on the shared machine.

## 6.2 Tactical Video Generator (coach request)
    python3 -I tools/lab/studio/coach_request.py tools/lab/studio/requests/demo_board_new_club.json --out DIR [--render]
Request: `input.board` (path or inline e2a.playbook/v1) or `input.text`; `club.brand_json` or club colours (onboarded with
`onboard_brand.py` into DIR; crest under git-ignored `template/public/lab/requests/`). Stages: input -> club -> pb2v (validation,
reads, cut plan, factory spec, factory run) -> club_identity on the pb2v spec. Board request without render: PASS in 30 s.
**Text hook**: `tools/lab/studio/coach_request.py:text_to_board` loads `tools/lab/text2play/text2play.py:text_to_board(text, concept)`
when that module exists (team A, not on this branch) -> today status `BLOCKED_TEXT_INPUT`, exit 3, message asks for a board.

## 6.3 Commercial Showcase Generator
    python3 -I tools/lab/studio/showcase.py --prospect club|academy|federation|brand|school --out DIR [--no-render] [--clip x.mp4]
Private folder: reel candidate (identity props + stills), tactical animation (coach request), education lesson card, comparison
sheet (3 identity directions for the same brand, same play), one-page pitch pack (`pitch_pack.py`, JPG + PDF), FORMAT_PROPOSAL.md
(no prices), INTERNAL_ESTIMATE.md (cost estimator, internal, not an offer). Refuses `is_demo: false` brands.

## 6.4 Production Cost Estimator
    python3 -I tools/lab/studio/cost_estimator.py tools/lab/studio/jobs/club_monthly_pack.json --md out.md [--config cost_assumptions.json]
Every line tagged MEASURED (file:line read at run time from AUDIT.md, C-render-benchmark.md, PB2V.md; the tool FAILS if a figure
disappears), ASSUMPTION (`tools/lab/studio/cost_assumptions.json`, editable, unvalidated) or DERIVED (formula shown).
One voice take per video: versions and revisions never add narration cost. Output says "INTERNAL INDICATIVE ESTIMATE ... not an offer".

## Tests
    python3 -m pytest -q tools/tests/test_lab_studio3.py     # 28 tests (club identity, coach request e2e no render, showcase no render, estimator)

## Limits
- brandv2 `campaign` intro card assumes a dark primary (white tagline): showcase directions skip it for light brands.
- Layout override also sets the outro family unless `outro` is given.
- Court lines stay white (engine literal); the apron word uses the engine's existing `courtLook.word`.
- Transitions are 2D overlays at the cuts; MG library (`template/src/lab/mg`) not yet used for club transitions.
- Brand accent rings/lanes exist only for horns plays (generator rule); other plays get no accent overlays yet.
- Human hours, rates, margin and compute cost are ASSUMPTIONS; no past production was ever timed.
