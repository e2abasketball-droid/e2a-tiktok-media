# E2A VERTICAL EDITORIAL GRID v1 + ELITE SPORTS EDITING SYSTEM v2

Origin: owner brief 14 Dec 2026 20:15Z (E2A Originals EP03 *The Hammer Action* V2, sections 4, 5 and 33).
Code: `template/src/cinematic/e2aEditorial.tsx` (opt-in segment types of `E2ACinematic`), first used by
`tactical/episodes/hammer/_gen-hammer-cinematic-v2.py`. Builds on `E2A_ELITE_SPORTS_EDITING_STANDARD.md` (EP02 V3 rules: no automatic
photo zoom, voice-first mix, typography system B, white subtitles).

## 1. Grid (1080 x 1920, 30 fps)
| Zone | y (px) | Use |
|---|---|---|
| Platform top UI | 0-150 | nothing important (internal-preview tag only) |
| Header | 160-430 | kicker 24-30 px tracked 6, display titles 110-210 px, left margin 72 |
| Hero | 430-1400 | protagonist, photo, 3D action, broadcast picture + detail |
| **Subtitles** | top 1450 | white Subtitles V4 (56-72 px, max 2 lines); the ONLY exception is the Dual Sync seam (y 893) |
| Footer | 1600-1790 | CTA, logo, credits (15-16 px) |
| Platform bottom UI | 1790-1920 | nothing |

- Margins 72 px left / right; text left-aligned on x 72 unless the composition is symmetrical (collective hero = centred).
- Protagonist: centred for the TEAM (collective), on the right third for an individual (coach), with the name BEHIND him on the left.
- Type scale (Barlow Condensed 800 / Barlow Semi Condensed 600, OFL, `public/fonts/e2a`): display XL 500-560 (outline only, depth),
  display L 180-210, display M 110-130, sub 34, label 22-30 (tracked 3-6), credit 15-16.
- Graphics never inside the subtitle zone; labels never on feet or faces; one gold element per frame (gold = selection, silver = context).

## 2. Art direction (Spurs, EP03)
Deep black / charcoal / graphite backgrounds that are *designed*: one selective light, a very faint brushed-metal texture, at most one
court-line drawing; silver for context, white for type, E2A gold only for the thing the viewer must follow. Real footage and photos keep
their own colour (no monochrome filter); only a light per-material grade (contrast 1.03-1.05, saturation 0.82-1.04).

## 3. Reusable layouts
- **L1 BROADCAST VERTICAL** (`broadcast`): the whole 16:9 broadcast picture at full width (y 230, every mark, scorebug and credit kept) +
  a synced DETAIL window (y 872, 1080 x 540) cut from the same frames, crop keyed in source time so it follows the action, a thin silver
  box on the picture showing where the detail comes from, tracked rings (feet points in source px) and short labels with a leader.
  No stretching, no blurred filler, no invented frames.
- **L2 EDITORIAL HERO** (`compose`): designed background + depth typography BEHIND the cut-out + cut-out revealed by a mask with a thin
  leading line + short identification line + one rule. Variants: collective (centred, year in outline), coach (name behind, coach right).
- **L3 FULL-BLEED PHOTO + TYPE** (`compose`): the photograph at full width, melted into black by gradient masks (no frame, no strip),
  title above or below on the grid.
- **3D plates** (Tactical3D V2 look, broadcast-side cameras) and **Dual Action Sync** (`split`): two windows of the same 3D play at the
  same play time, the subtitle on the seam, a shared SYNC clock as proof.

## 4. Components (name in the brief -> implementation)
| Brief name | Implementation |
|---|---|
| Collective Hero Reveal | `compose` L2 (trio cut-out, outline year, court lines, team mark) |
| Premium Sports Editorial / Elite Sports Typography | grid above + TYPO B |
| Historical Photo Composition | `compose` L3 (gradient masks) + `img.fade` |
| Dual Action Sync | `split` + plates rendered from ONE remap (`_gen-hammer-plates-v2.py` dA/dB) |
| Weak-Side Spotlight | 3D: camera crane overhead -> broadcast side + `sideTint` + rings + `vision.lite` |
| Broadcast Vertical Integration / Professional Player Tracking | `broadcast` (detail keys + `tracks`) |
| Invisible Player Replay | `broadcast` at 0.5x + `spot` + tracked rings (Duncan / Durant / Green) |
| Court-Line Transition | `compose` rule at the 3D sideline + two frozen-plate `video` layers revealed from that line |
| Premium Team Outro | `compose` L3 + gold path linking the heads + CTA |
| Minimal screen mark | `screenTag.minimal` (wall bar + leader + label off the feet) |
| Pass tied to the ball | `ballPath.follow` (drawn behind the ball, release -> catch) |

Rules kept: no automatic zoom anywhere (photos static, plates only move with their 3D camera), every effect has a function.
