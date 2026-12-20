# Lab D02: brand configs (white-label)

One JSON per identity, `BrandConfig` shape (`../brandkit.ts`). Everything else is derived by `../whitelabel3d.tsx`:
3D kits (home identity + neutral rival), engine theme (accent, stands, background, centre-court logo) and court look.

New client in 3 commands (no code):
1. `template/src/lab/brands/<CLIENT_ID>.json` (authorised `logo` path, or leave it out for a generated crest)
2. `python3 -I tools/lab/make_brand_crest.py template/src/lab/brands/<ID>.json template/public/lab/brands/<ID>_crest.png template/public/anton.woff2`
   (skip if the client gave an authorised logo; never redraw a third-party logo)
3. `python3 -I tools/lab/gen_brand3d_props.py template/src/lab/brands/<ID>.json lab/brands/<ID>_crest.png /tmp/<ID>.json [--play <validated id>]`
   then `cd template && npx remotion render src/index.ts LabBrand3D out.mp4 --props=/tmp/<ID>.json --gl=swangle --concurrency=4 ...`

The two demo identities here are invented (`is_demo: true`) and always render with "(concept)" and
"Concept demo, not a real club". Real clients need written authorisation for name and logo.

## Brand Engine v2 (Lab P10 Client Studio, 2026-12-20, opt-in)

An optional `v2` block adds the presentation layer; without it every v1 output is byte-identical (checked: v1 props
and v1 crest diff = 0). Fields (type `BrandV2` in `../brandkit.ts`): `display_font` / `body_font` (bundled only:
Anton, Inter, Barlow Condensed, Barlow Semi Condensed, Archivo, Archivo Black, Inter Tight), `scoreboard`
(block | pill | minimal | slash), `intro` / `outro` (arena | grid | institutional | campaign), `floor` (maple | ash | ebony),
`accent_weight` (light | regular | bold: 3D ring + pass lane added by the props generator, horns plays), `crest_shape`
(circle | shield | roundsquare | hexagon), `rival` (neutral 3-letter guest code), `kind`, `eyebrow`, `tagline`, `cta`.

2D layers in `../brandv2/`: BrandIntro, BrandOutro, BrandScoreboard (fictional score/clock/period), BrandLowerThird;
composition `LabBrandShowcase` = intro -> LabBrand3D -> outro (own entry `../brandv2/entry.tsx`, Root.tsx untouched).

    node --experimental-strip-types template/scripts/lab-brand-qc.mts template/src/lab/brands/<ID>.json   # contrast/font QC (from template/)
    python3 -I tools/lab/make_brand_crest.py template/src/lab/brands/<ID>.json template/public/lab/brands/<ID>_crest.png
    python3 -I tools/lab/gen_brand_showcase_props.py template/src/lab/brands/<ID>.json lab/brands/<ID>_crest.png /tmp/<ID>.json
    cd template && npx remotion render src/lab/brandv2/entry.tsx LabBrandShowcase out.mp4 --props=/tmp/<ID>.json ...

Four P10 concept identities: `DEMO_P10_A_CLUB` (Ironvale Basketball Club), `DEMO_P10_B_ACADEMY` (Talvero Rise Academy),
`DEMO_P10_C_FEDERATION` (Corvinia Basketball Federation), `DEMO_P10_D_BRAND` (Vantryx). All invented, all `is_demo`.

## Onboarding CLI (Lab Wave D client2, 2026-12-20)
`python3 -I tools/lab/client/onboard_brand.py --name ... --short ... --type club|academy|federation|brand --colors "#..,#.." --tone ...`
writes a validated `<ID>.json` here, `preflight/<ID>.preflight.{json,md}` and the crest; see
`docs/innovation-lab/client-studio/ONBOARDING.md`. New concept identity: `DEMO_P10_E_SCHOOL` (Kestrel Bay College Basketball).

Wave F: `DEMO_P10_B_ACADEMY_V2` = Talvero fixed variant (amber accent, `supersedes: DEMO_P10_B_ACADEMY`, passes the red-proximity check);
`DEMO_P10_E_SCHOOL` now `v2.kind: school` (new opt-in types league / school).
