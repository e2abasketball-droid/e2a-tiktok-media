# 14 — Art direction: E2A rubric, anti-patterns and the automatic audit

Adapted from the Impeccable references (`motion-system/vendor-skills/impeccable/reference/`: craft-floor, critique-rubric,
typeset, layout, quieter, distill, colorize, audit) to **vertical sports video**. Taste stays human; the audit tool catches
the mechanical failures so the human pass can focus on the frame.

## 1. E2A rubric (score each 0–4 on stills at phone size, 360 px wide)
| Criterion | 4 = elite | 0 = reject |
|---|---|---|
| Hierarchy | Main info reads in 1 s; one hero per frame | Three things shout |
| Basketball first | Ball, players, rim, faces, advantage fully visible | A label covers the read |
| Alignment & grid | Shared edges, intentional asymmetry | Things "almost" aligned |
| Spacing | Tight groups, generous separation, negative space | Crowded, edge-to-edge |
| Typography | Barlow system, ≤ 2 weights, 2–5 word titles, tracking ≥ −0.04em | Giant text without function, mixed fonts |
| Colour | Navy + one gold accent + white; red only on a defence error | Neon, rainbow, generic gradient |
| Motion | Signature ease, exits shorter, ≤ 3 moving, purposeful | Everything bounces, linear slides |
| Narrative clarity | Every graphic answers the current line of voice | Decoration, effects that age fast |
| Originality | Recognisably E2A without the logo | Stock template look |
| Restraint | Nothing can be removed | One element too many |
A delivery needs ≥ 3 on every line and no 0/1 anywhere.

## 2. Anti-patterns (and the fix)
| Anti-pattern | Why it hurts | Fix |
|---|---|---|
| Excess neon / glow halos | Cheap, fights the gold accent, ages fast | Flat brand colour, thin gold rule |
| Generic gradients (two-hue, mesh) | Template look, banding on compression | Flat navy steps (`navyDeep/navy/navyLift`) |
| Gratuitous animation | Steals attention from the play | Animate only what the voice names |
| Exaggerated / hard offset shadows | Neobrutalist costume, dirty on video | Soft dark shadow only for legibility |
| Giant text without function | Covers action, says nothing | `TYPE.h1` max for main info; hero size only in the hook |
| Oversaturation | Skin and floor look fake, off-brand | Grade neutral, saturate only the accent |
| Template look (eyebrow kickers, 01/02 numbers, glass cards, emoji icons, gradient text) | Generic, anyone could have made it | Type inside the image, thin rules, real icons in one stroke |
| Effects that age fast (glitch, RGB split, light leaks, flash zaps) | Dated in months | Masks, cuts, light reveals with a reason |
| Repetitive moves | Viewer predicts and tunes out | One entrance pattern for meaning; vary the content, not the trick |
| Unnecessary zooms (photo auto-zoom, digital zoom on 3D) | Owner rule; soft image | Separated-layer parallax, camera moves inside 3D, max 1–2 motivated pushes |
| Crowded screens | Nothing reads on a phone | `mds_density.py` budget; 1 idea at a time |
| Amateur look (misaligned, mixed fonts, off-brand colours, logo distorted) | Kills authority | Tokens only; `mds_art_audit.py` + visual pass |

## 3. Automatic audit — `tools/mds/mds_art_audit.py`
```bash
python3 tools/mds/mds_art_audit.py still1.png still2.jpg --layout layout.json --json audit.json --md audit.md
python3 tools/mds/mds_art_audit.py render.mp4 --frames 8     # samples 8 frames evenly
```
Criteria (0–100, each with reasons and metrics):
| Criterion | Measurement |
|---|---|
| palette | saturated pixels (S > 0.45, V > 0.30) outside brand hues (gold, tactical red/green; dark navy allowed); red area > 2 % flagged |
| neon | very saturated + very bright area (S > 0.75, V > 0.88), gold excluded |
| banding | rows split at hard edges; long edge-free segments that change level = gradient; wide flat bands with ≥ 1.5-level steps = banding; > 50 % gradient = "generic gradient?" |
| clutter | edge density + count of text-like marks (scipy connected components) |
| negative_space | share of quiet 12-px blocks (< 25 % crowded, > 97 % empty) |
| contrast | WCAG ratio per text box: declared `fg/bg`, or estimated from pixels inside the box (4.5:1 small, 3:1 large) |
| safe_zone | text/logo boxes vs IG/TikTok UI zones (9:16 top 230, bottom 470, left 64, right 150; 16:9 54/90/96/96); without layout: text-like marks in UI bands (estimate) |
| balance | visual-weight centroid; only strong lopsidedness is penalised (asymmetry is E2A) |
| saturation | mean saturation of bright pixels + oversaturated area |
| elements | number of distinct graphic blocks (> 8 = too many competing) |
| logo | logo box aspect vs 873/759 ± 3 % |
| overlap | text boxes over `ball/player/face/rim/subject/advantage` boxes |
Frame status: PASS (≥ 75 and no criterion < 50), WARN (≥ 55), FAIL (< 55 or two criteria < 30). The markdown ends with the
**human / Claude checklist**: hierarchy, alignment, spacing, typography, colour, originality, natural animation, narrative
clarity, unnecessary complexity, "template look?", basketball first.

Calibration: four approved E2A covers (`media/manual/*-cover.*`) score 92–96 PASS; synthetic neon bars FAIL; a 3-level
stepped gradient shows banding; a frame with 45 labels and 30 boxes is flagged as cluttered (tests: `tools/mds/tests/test_art_audit.py`).

## 4. Limits
- Pixel statistics, not understanding: it cannot judge hierarchy, originality or whether a graphic helps the story.
- Without a layout JSON, safe-zone and contrast are estimates (court lines and jersey numbers look like "text").
- Hue rules assume the E2A palette; for a Creative Studio client palette, read the palette score as information only.
