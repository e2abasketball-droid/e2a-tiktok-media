# 02 — Brand identity in motion (E2A MDS v1)

E2A Basketball / E2A Sports Academy — the bridge between Australia and European (mainly Spanish) basketball.
Motto **MORE THAN A GAME**. This page says what every MDS component must respect; values live in
`template/src/mds/core/tokens.ts` and `template/src/brand.ts`.

## 1. Palette (owner rule 4)
| Token | Hex | Role |
|---|---|---|
| `C.navy` | `#0B1C3D` | Base field, cards, the "E2A night" |
| `C.navyDeep` / `C.navyLift` | `#06112A` / `#132B57` | Depth steps (no gradients between brand hues) |
| `C.gold` | `#C9A24D` | Accent: attack, key number, underline, active state |
| `C.goldDeep` | `#A9842F` | Pressed / secondary accent, small type on light |
| `C.goldLight` | `#E2C47F` | Highlights on gold only |
| `C.white` | `#FFFFFF` | Type, subtitles (subtitles use soft white `#FAFAF7`) |
| `C.error` | `#D64545` | **Defence errors only.** Never decoration, never news, never "danger" UI |
| `C.open` | `#3FBF8A` | Open space / correct read, tactical only, sparingly |
Rules: one accent per frame (gold); team colours live only inside a team card; client re-skins go through the `palette` prop
(`Palette` type) — never by editing components. No neon, no rainbow, no generic two-hue gradients.

## 2. Type system
| Use | Font (local OFL, `core/fonts.ts`) | Weight | Size (px @1080 w) |
|---|---|---|---|
| Display / titles (L1 main info) | Barlow Condensed | 800 | `TYPE.h1` 124, hook `TYPE.hero` 176 |
| Secondary (L2) | Barlow Condensed | 700 | `TYPE.h2` 86 / `h3` 62 |
| Subtitles (L3) | Barlow Semi Condensed | 600 | `TYPE.sub` 64 (56–72 auto) |
| Labels / chips (L4) | Barlow Semi Condensed | 700, tracking `0.12em` caps | `TYPE.label` 36 |
| Body / sources | Inter Tight | 400–600 | `TYPE.micro` 26 |
| Impact word (one per video) | Anton / Archivo Black | — | hook only |
Hierarchy is `main > secondary > subtitles > auxiliary` (`LEVEL`). Max two weights per frame. Titles 2–5 words.
Legacy episodes keep Anton + Inter (CLAUDE.md rule 4); new MDS work uses the Barlow system B of the Elite Standard.

## 3. Logo rules
- Only the **2026 "E2A Sports Academy" logo**: `LOGO` from `template/src/brand.ts` (`brand/e2a-logo-2026.png`).
- **Aspect is fixed**: `LOGO_ASPECT = 873 / 759` — always size by one dimension and derive the other.
  `mds_art_audit.py` fails a logo box off by more than ±3 %.
- Never redraw, recolour, outline, distort, crop, rotate, add glow/shadow, or animate parts of it. Allowed motion:
  opacity, uniform scale ≤ 1.04, a mask/light reveal passing over it.
- Never the old white logo (`e2a_logo_white.png`, retired). Clear space ≥ 25 % of the logo height. Inside safe zones.

## 4. Voice and tone (on screen)
- English, short, confident, coach-like. Verbs over adjectives ("Watch the help defender", not "An amazing play").
- Claims only what can be shown or sourced; numbers carry a `source`; samples show a visible "SAMPLE DATA" tag.
- No AI labels unless required. No hype words without proof ("elite", "best ever") outside approved trial hooks.
- Subtitles = what the narrator (Nathaniel) says, white, no box, no karaoke (owner rule 13).

## 5. What makes E2A recognisable (the signature)
1. Navy night field + one gold accent; everything else white.
2. Barlow Condensed titles that **live inside the image** (depth typography, number behind the athlete), not stacked boxes.
3. The signature ease: fast decisive entrance, long soft landing; exits quicker than entrances.
4. Thin gold rules / underlines and segmented rings instead of boxes, glows and badges.
5. Stillness: static compositions, motion from masks, type and cuts; no auto-zoom photos.
6. The basketball is always readable: graphics step aside for the ball, the players and the rim.
7. Voice first, purposeful sound (E2A SFX library only, never ball bounces).
8. Endings that loop or resolve on a question; short logo, no long outro.

## 6. Never
Neon glows, generic gradients, glassmorphism, gradient text, hard offset shadows, emoji icons, eyebrow kickers above titles,
01/02 section numbers as decoration, red outside defence errors, old logo, distorted logo, third-party logos/music without
permission, invented stats, text over the ball/players/rim/faces.
