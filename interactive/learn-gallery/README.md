# E2A Learn V005 · session gallery (private build)

Status: **FUNCTIONAL_PROTOTYPE** (the page) · contents carry their own status labels. 0 credits.

One self-contained HTML page (`dist/e2a-learn-v005-gallery.html`, ~6.5 MB, 79 embedded JPEGs, no video) showing everything
the V005 session (21 Dec 2026) produced: summary numbers, new lessons, corrected videos (P0 / SYS-7 / audio), academy
structure, interactive situations, certifications, platform, launch kit, continuous learning, quality & tests, pending
owner decisions. Every card shows a status label and who reviewed it (automatic / AI review / human: none yet).

Data are read from the real files: `docs/e2a-learn/**` (inventory, qa/V005, fixes/V005, academy, assessments, knowledge,
automation, platform, launch, review/V005) and the private project folder `/mnt/project-files/E2A_LEARN/` (stills,
contact sheets, screenshots). The build embeds stills from unpublished masters and private paths, so **`dist/` is
git-ignored: never commit or publish the HTML**.

```
python3 interactive/learn-gallery/build.py [--out DIR] [--quality 72] [--max-mb 12]   # shrinks images if > max-mb
NODE_PATH=$(npm root -g) node interactive/learn-gallery/tests/smoke_test.js dist/e2a-learn-v005-gallery.html [shotsDir]
```
Smoke test (desktop 1280x900 + phone 390x844): no horizontal overflow, 0 console/page errors, all 11 sections with
content, every card with a status label and "Reviewed by", 0 broken images, no embedded video.
The test counts in section 10 are the coordinator's integration numbers (not re-run by this build).
