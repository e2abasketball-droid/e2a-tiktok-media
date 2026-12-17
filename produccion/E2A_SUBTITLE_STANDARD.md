# E2A MINIMAL WHITE SUBTITLE STANDARD (owner rule, 2026-12-11 20:21Z, BSTS V3 brief)

**Default for every NEW E2A video.** Approved older videos are NOT re-rendered.

## Rule
- Pure / soft white text only (`#FAFAF7`). **No background box, no black rectangle, no plate.**
- **No yellow / gold / coloured words**, no keyword colouring, **no word-by-word, karaoke or flashing**, no unnecessary animation
  (a 0.1 s fade in/out per group is the only motion).
- Sans-serif (brand body font Inter), weight 600 (semibold), no thick outline; only a minimal soft dark shadow for legibility
  (`0 1px 2px rgba(0,0,0,.55), 0 2px 10px rgba(0,0,0,.35)`).
- Stable position inside the IG / TikTok / Shorts safe zones (default y 1290, x 80-1000), never over the ball, hands, protagonists
  or the rim (move with `subtitleY` / `subtitleYAt` when the action is low).
- Natural phrase grouping, 1-2 lines, synced to the REAL voice (Scribe word timings).
- Keep the four layers separate: **SUBTITLES** (white, voice only) / **TACTICAL GRAPHICS** (colours allowed: gold, blue, green, white,
  yellow; red only for defensive errors) / **EDITORIAL TITLES** (only key moments, not one per narrator phrase) / **BRANDING**.

## Implementation (shared component, no new component)
- `template/src/t3d/screen3d.tsx` `PremiumSubtitles` prop `look: 'white' | 'legacy'`, **default `'white'`**. In the white look the
  `keys` (gold words), `plate` and uppercase options are ignored on purpose.
- `template/src/t3d/Tactical3D.tsx` passes `episode.subtitleStyle ?? 'white'`.
- Legacy look (uppercase, gold keywords, plate) only for re-renders of approved old videos: `episode.subtitleStyle = 'legacy'`.
- Check: `tools/e2a_regression_suite.py` -> `TEST_SUBTITLE_001`; visual check of stills at phone size.
- First video: E2A_Box_Screen_The_Screener_V3.
