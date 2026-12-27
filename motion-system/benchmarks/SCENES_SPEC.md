# MDS lab — shared design spec for the technology comparison

One spec, three implementations: (a) Remotion `interpolate` (`template/src/mds/lab/remotion/`), (b) Remotion + GSAP via
`core/gsap.useGsapValues` (`template/src/mds/lab/gsap/`), (c) HyperFrames HTML + paused GSAP timeline
(`motion-system/lab/hyperframes/s1..s3/`). Any difference between the three renders is a technology difference, not a
design difference.

## Common
- 1080 x 1920, 30 fps, 180 frames (6 s) per scene. Frame `n` = time `n/30` s. Ranges below are `[start, end]` in frames:
  progress `k = ease((f - start) / (end - start))`, clamped to 0..1.
- Background: flat navy `#0B1C3D` (S3 scene B: white `#FFFFFF`). No vignette, no gradients, no blur, no shadows.
- Colours (MDS tokens): navy `#0B1C3D`, gold `#C9A24D`, deep gold `#A9842F`, white, mist `rgba(255,255,255,0.72)`,
  haze `rgba(255,255,255,0.42)`, hairline `rgba(255,255,255,0.16)`.
- Fonts (local OFL, `template/public/fonts/e2a`): Barlow Condensed 700/800 (display, numbers with `tabular-nums`),
  Barlow Semi Condensed 600 (labels).
- Eases (cubic-bezier, identical numbers in all three): `enter` (0.16, 1, 0.3, 1) · `exit` (0.5, 0, 0.75, 0) ·
  `move` (0.65, 0, 0.35, 1). No springs (GSAP and HyperFrames have no native Remotion-spring equivalent; kept out so the
  frame-accuracy probes are comparable).
- Safe zone 9:16: top 230, bottom 470 (content ends at y 1450), left 64, right 150 (content ends at x 930).
- Every scene showing numbers carries a `SAMPLE DATA` tag (Barlow Semi Condensed 600, 26 px, haze, letter-spacing 0.12em,
  right-aligned to x 930, top 262). The numbers are placeholders, not real stats.

## S1 — Player presentation (`MdsLabS1*`, `hyperframes/s1`)
Portrait: one frame of the owner's `Video2_Alfred.MP4` (frame 60, crop 540x600 at 250,690 of the rotated 1080x1920
picture). It is NOT committed (public repo): `python3 tools/mds/mds_bench.py setup` extracts it to
`template/public/mds-lab/portrait.jpg` and to each HyperFrames project's `assets/`.

| Element | Box / style | Animation |
|---|---|---|
| Logo (2026, `brand.ts`) | left 64, top 240, height 100 | opacity 0→1 `[0,14]` enter |
| SAMPLE DATA tag | see Common | static |
| Portrait | left 380, top 360, 550 x 611, `object-fit: cover` | clip reveal from bottom (`inset(r% 0 0 0)`, r 100→0) `[0,18]` enter. No zoom. |
| Number "07" | Barlow Condensed 800, 280 px, gold, left 64, top 360, line-height 1 | opacity 0→1 and x −60→0 `[8,26]` enter |
| Gold rule (PROBE) | left 64, top 1010, height 8, gold | width 0→420 `[14,32]` enter |
| Name "ALFRED" | Barlow Condensed 800, 140 px, white, left 64, top 1036, line-height 1, mask box overflow hidden | y +100 %→0 inside the mask `[20,38]` enter |
| Role "FOUNDER · E2A BASKETBALL" | Barlow Semi Condensed 600, 40 px, gold, letter-spacing 0.12em, left 64, top 1190 | opacity 0→1, y +20→0 `[28,42]` enter |
| Stats x3 (sample) | top 1270, columns at x 64 / 344 / 624; value Barlow Condensed 700 86 px white; label Barlow Semi Condensed 600 30 px mist, letter-spacing 0.04em, 8 px below | i = 0..2: opacity 0→1, y +30→0 `[36+3i, 50+3i]` enter |
| Exit (all except tag) | | opacity 1→0, y 0→−40 `[160,173]` exit |
Stats: `12 / YEARS COACHING`, `2 / COUNTRIES`, `300+ / PLAYERS` (sample).

Probe: gold-rule right edge x = 64 + 420·enter((f−14)/18) at f = 17, 20, 26 (row y 1014).

## S2 — Statistics composition (`MdsLabS2*`, `hyperframes/s2`)
| Element | Box / style | Animation |
|---|---|---|
| Title "SEASON PROFILE" | Barlow Condensed 800, 110 px, white, left 64, top 250, mask | y +100 %→0 `[0,18]` enter |
| SAMPLE DATA tag | Common | static |
| Bar rows i = 0..3 | row top 470 + 150 i. Label (Barlow Semi Condensed 600, 36 px, mist) at row top. Track left 64, top row+50, 760 x 28, hairline. Fill same box, width 760·v/100·k. Fill colour: gold for i = 2 (highlight), white for the others | label opacity 0→1 `[12+4i, 24+4i]` enter; fill and count-up `[20+4i, 50+4i]` enter |
| Count-up | Barlow Condensed 700, 64 px, white, tabular, left 850, top row+30: `round(v·k)%` | same k as its fill |
| Chart label "LAST 8 GAMES · POINTS" | Barlow Semi Condensed 600, 30 px, mist, left 64, top 1080 | opacity `[56,66]` enter |
| Chart baseline | left 64, top 1400, 866 x 2, hairline | width 0→866 `[50,62]` enter |
| Line | 8 points x = 64 + 866·j/7, y = 1400 − 260·p/30, gold stroke 6, round joins | draw-on (dash offset) `[60,100]` enter |
| End dot | disc Ø24 gold centred on the last point (SVG circle in (a)/(b), HTML div in (c), see RESULTS.md §3) | scale 0→1 `[98,108]` enter |
| Exit (all except tag) | | opacity 1→0 `[162,175]` exit |
Data (sample): bars `AT THE RIM 62`, `MID-RANGE 48`, `CORNER 3 71`, `ABOVE THE BREAK 3 39`; line `12 15 11 18 21 19 24 27`.

Probe: bar-0 fill right edge x = 64 + 760·0.62·enter((f−20)/30) at f = 24, 30, 36 (row y 534).

## S3 — Multi-element transition with typography (`MdsLabS3*`, `hyperframes/s3`)
Scene A (navy) — 3 choreographed elements:
| Element | Style | In | Out |
|---|---|---|---|
| Headline "SPACING" | Barlow Condensed 800, 200 px, white, left 64, top 600 | opacity, y +60→0 `[0,18]` enter | opacity→0, y→−80 `[60,73]` exit |
| Subline "Five out. One drive." | Barlow Semi Condensed 600, 52 px, mist, left 64, top 830 | opacity, y +40→0 `[5,23]` enter | `[64,77]` exit, same moves |
| Gold marker | circle Ø160, gold, centre (700, 1100) | scale 0→1 `[10,28]` enter | scale→0 `[68,81]` exit |

Type-wipe: a full-height gold panel (1300 x 1920) carrying "E2A" (Barlow Condensed 800, 520 px, navy, top 700, centred in
the panel) travels left: panel left x = 1080 → −1300 over `[72,102]` move. Scene B (white) is revealed to the right of
the panel's trailing edge: clip `inset(0 0 0 Rpx)` with R = panel left + 1300 (clamped 0..1080).

Scene B (white) — 3 elements:
| Element | Style | In |
|---|---|---|
| Headline "TIMING" | Barlow Condensed 800, 200 px, navy, left 64, top 600 | opacity, x +80→0 `[96,114]` enter |
| Gold rule | left 64, top 830, height 10, gold | width 0→480 `[101,119]` enter |
| Subline "The pass arrives before the help." | Barlow Semi Condensed 600, 52 px, navy, left 64, top 870 | opacity, y +40→0 `[106,124]` enter |
Hold to frame 179.

Probe: panel left edge x = 1080 − 2380·move((f−72)/30) at f = 80, 87, 94 (row y 1700, below the "E2A" type).

## Edit test (ease of modification)
On S2 in each technology: (1) colour change — highlight bar gold → deep gold `#A9842F`; (2) timing shift — every bar fill
and count-up starts 6 frames later. Count edited lines (`diff -U0`), not characters.
