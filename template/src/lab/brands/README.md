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
