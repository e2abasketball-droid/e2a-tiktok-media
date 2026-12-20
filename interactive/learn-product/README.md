# E2A Learn: product chooser, onboarding and plans mock (private prototype, V004 WS12)

Single offline HTML (`dist/e2a-learn-product.html`, ~36 KB). No accounts, no payments, no prices, nothing launched.
- **Products**: E2A Learn Players, Coaches, Basketball IQ, Teams; detail pages show target user, problem, value, what exists
  today with repo evidence paths, premium ideas, MVP, dependencies, effort estimate (dev-weeks) and pending work.
- **Get started**: role → level → position & age → goals (1–3) → personal starting path from the real lessons
  (`docs/e2a-learn/pilot-resources/out/lessons.json`) + linked Basketball IQ questions. Rules (shown in the UI): +3 per goal
  match, −1 per level of distance, +1 if written for the role/position, lessons > 1 level above (or above the age cap:
  U12 Foundation, U14 Intermediate) left out, prerequisites first, max 6 lessons. Uses `docs/e2a-learn/content/paths.json`
  as "curated paths" when present. Deep links `#/start/<product>` preselect the role.
- **Plans**: "PROTOTYPE – NO REAL PRICES – NOT FOR SALE", 4 tiers priced TBD, disabled buttons, comparison table.

Source of truth: `products.json` (also summarised in `docs/e2a-learn/product/PRODUCTS.md`).
```
python3 -I interactive/learn-product/build.py        # validates (evidence paths exist, no amounts/currencies, no payment code)
python3 -I interactive/learn-product/test_build.py   # 9 tests
NODE_PATH=$(npm root -g) node interactive/learn-product/tests/ui_test.js [screenshot_dir]   # Playwright, 3 viewports
```
