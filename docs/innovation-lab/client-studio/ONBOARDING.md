# Client Studio: brand onboarding (Lab Wave D, 2026-12-20, branch lab/client2)

From a short brief to a validated brand file, crest, stills and a one-page pitch sheet. All demos are FICTIONAL
(`is_demo: true`, "Concept identity · not a real <kind>" on every output). Never present a real club as a client.

## 1. Onboard (one command)
    python3 -I tools/lab/client/onboard_brand.py --name "Kestrel Bay College Basketball" --short KB --type academy \
        --colors "#123F35,#8FD3E8" --tone school --id DEMO_P10_E_SCHOOL \
        [--logo mark.png --logo-authorised] [--eyebrow/--tagline/--cta/--rival] [--floor/--intro/--crest-shape] [--real-client]

Inputs: name, short (2-4 chars), type (club | academy | federation | brand | league | school; league/school added in Wave F, opt-in), 1-3 hex colours (primary[,accent[,text]]),
optional logo PNG, tone keyword (matchday | development | institutional | campaign | community + aliases such as school,
league, youth, official, dynamic). Outputs:
- `template/src/lab/brands/<ID>.json` (BrandConfig + v2 block, only written when there is no ERROR; `--force` to inspect)
- `template/src/lab/brands/preflight/<ID>.preflight.{json,md}` (all checks, auto-fixes, problems)
- `template/public/lab/brands/<ID>_crest.png` (generated crest via `make_brand_crest.py`) or `<ID>_logo.png` (copied logo)
- final call to `template/scripts/lab-brand-qc.mts` (authority; `--skip-ts-qc` to skip). Exit 0 = PASS, 2 = ERROR.

What the pre-flight checks (Python port of `brandDerive.ts`, numbers identical to the TS QC for the P10 demos):
| check | rule | on failure |
|---|---|---|
| ink on primary | WCAG >= 4.5 | 3rd colour replaced by white / near-black (FIXED); mid-tone primary = ERROR (or `--autofix-primary`) |
| accent on primary, number on jersey, home vs auto rival kit, text on identity tile, accent on theme | >= 3 / 3 / 3 / 3 / 2 | accent moved lighter/darker in its own hue until all pass (FIXED), else ERROR |
| red reserved for defensive errors | accent (rings, pass lanes) in the red family or within 20 deg / contrast < 1.6 of the error red = ERROR; red identity = WARN | |
| court | identity (key paint) and accent (3D marks) vs parquet: contrast >= 1.5 or hue gap >= 40 deg | floor stain auto-switched (maple / ash / ebony), else WARN |
| intro wordmark | longest word measured with the real bundled display font vs the card width of the layout (grid 900 px @200, arena 960 @150, institutional 860 @104, campaign 1000 @160) | intro layout switched (FIXED); forced `--intro` = WARN |
| logo | exists, readable, PNG, >= 512 px (ERROR < 256), aspect, has alpha, not empty, padding < 50 %, contrast vs primary >= 1.5; real client needs `--logo-authorised` | ERROR / WARN |
| naming | real league / club names refused for demos (safety-net list, not a trademark check), short / id / rival format | ERROR |
| distinctness | vs every brand in `brands/` and vs the E2A navy / gold | WARN |
Default derived colours: defence = neutral mix of ink and primary; error = `#E04A3F` (dark bg) / `#C2412D` (light bg).

## 2. Stills (2D cheap, 3D one still, all under the render lock)
    cd template && npx remotion bundle src/lab/client/OverlayCard.tsx --out-dir /tmp/b2d     # LabBrandIntro / LabBrandOutro / LabBrandOverlayCard
    npx remotion bundle src/lab/brandv2/entry.tsx --out-dir /tmp/b3d                          # LabBrandShowcase (3D)
    python3 -I ../tools/lab/gen_brand_showcase_props.py src/lab/brands/<ID>.json lab/brands/<ID>_crest.png /tmp/<ID>.json
    flock /tmp/lab/render.lock npx remotion still /tmp/b2d LabBrandOverlayCard out.png --props=card.json --frame=30 --gl=swangle ...
    flock /tmp/lab/render.lock npx remotion still /tmp/b3d LabBrandShowcase play.png --props=/tmp/<ID>.json --frame=165 ...
Card props: `{"brand": <brand json>, "crest": "lab/brands/<ID>_crest.png", "show": "scoreboard" | "lower" | "both"}`.
Intro frame 60, outro frame 80. `OverlayCard.tsx` is a new file with its own `registerRoot` (Root.tsx untouched).

## 3. Pitch pack
    python3 -I tools/lab/client/pitch_pack.py template/src/lab/brands/<ID>.json <stills_dir> <prefix> <out_base>
One A4 page (JPG + PDF, 200 dpi): header in the brand colours, "What your <kind> gets", the 4 real stills
(<prefix>_intro / _play / _overlays / _outro .png), 7 deliverables, palette with roles, fonts / layouts, WCAG QC table, the
concept disclaimer. No prices, no client claims. The script asserts that the layout does not overflow.

## 4. Tests
    python3 -m pytest -q tools/lab/client/test_onboard_brand.py      # 16 tests: good / bad colours, red, court, wordmark, logos, names, pitch pack

## Findings
- Audit of the 4 P10 demos through the CLI: A, C, D PASS. **B Talvero FAILS `accent_vs_error`**: its orange accent
  `#D9531A` is 10 deg / contrast 1.27 from its error red `#C2412D`, so its rings and pass lanes could read as defensive errors.
  B was not changed (existing demo); suggested fix: a less red orange or an amber accent, or a different error colour for light brands.
- First E still clipped "BASKETBALL" in the grid intro: that is why the wordmark check exists (now auto-switches to institutional).
- Limits: fonts measured without letter-spacing; the court check uses the mid tone of each parquet stain; the real-name list
  is a safety net, not a trademark search (no network).
- Wave F (lab/polishmg): types `league` (default tone matchday) and `school` (default tone community) added; existing types unchanged
  (lab-brand-qc output byte-identical for the 7 demos). `DEMO_P10_E_SCHOOL` re-onboarded as type school (only `v2.kind` changed: the
  concept label now reads "not a real school"; crest identical). Talvero fixed variant `DEMO_P10_B_ACADEMY_V2` (accent `#B86E00` amber,
  hue gap 28 deg from the error red; `--supersedes DEMO_P10_B_ACADEMY`): onboard PASS 0 warnings, lab-brand-qc PASS. The original B file is
  kept; `supersedes` makes lab-brand-qc report (not fail) the deliberate B vs B_V2 similarity. Defence colour is the derived `#7C7B7D`
  (B had `#5B6270`).
