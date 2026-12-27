# 09 · Data visualisation and maps (MDS module `sports`)

## Charts (`stats.tsx`, `scores.tsx`, `court.tsx`)
| Component | What it shows | Rules |
|---|---|---|
| PlayerCompare | 2 players, mirrored bars per stat | leader per row gold, other neutral white; `lowerIsBetter` for TOV/fouls; ≤ 5 rows on 9:16 |
| StatBars | ranked horizontal bars | one `highlight` row; same unit for every row |
| Standings / StatTable | table with columns | `columns: {key,label,width,decimals}`; ≤ 8 rows on 9:16 |
| ScoreTimeline | score progression, two lines | `[minute, score]` points; `minutes` 40 (FIBA) / 48 (NBA) |
| PercentRing / PercentBar | one percentage | `reference` tick only when real and given |
| RecordBadge | a verified record | `previous` only when known |
| PerformanceRadar | 5–6 axis profile | ratings are editorial: mark `sample` unless sourced |
| ShotChart | made/missed on a half court | metres, FIBA geometry from `core/HalfCourtSVG`, basket up; zones as a row (or on court with x/y) |

## Money (`money.tsx`)
- `formatMoney` compact (`€1.25M`) for the hero number, full (`€1,250,000`) as the second line.
- **Magnitude is drawn only from props**: `unit` (each square = amount) or `reference` ({amount,label}). No unit / reference
  → the number alone. ContractCard computes `AVG … / YEAR` from total and years (honest arithmetic, no extra claims).

## Maps (`geo.tsx`)
- Land: Natural Earth 1:50m (public domain) via `world-atlas@2.0.2` (ISC), simplified to ~0.25° and Antarctica removed →
  `template/src/mds/sports/data/world-land.json` (154 KB). Regenerate with `motion-system/data/world-land.gen.mjs`
  (temporary install in /tmp; **no runtime dependency** added to `template/`).
- Projection: Natural Earth I (same polynomial as d3's `geoNaturalEarth1`), rotated to the circular mean longitude of the
  route; rings crossing the cut meridian are drawn twice (±360°). `fitProjection(points, box)` fits any set of points.
- WorldMap: `stops: {name, at:[lon,lat], sub}` (multi-leg ok), great-circle arcs (`greatCircle` slerp) drawn on with a
  travelling dot, pins with one ripple, labels placed beside the pin or below it when they would leave the safe zone,
  distance count-up = sum of haversine legs ("GREAT-CIRCLE DISTANCE", not flight distance). `CITY` has a few coordinates.
- LocationCard (alias CityPin): regional crop, pin drop, `formatCoord`, facts (only real; else `sample`).

```tsx
<WorldMap stops={[{name: 'Sydney', at: CITY.SYDNEY, sub: 'Australia'}, {name: 'Barcelona', at: CITY.BARCELONA, sub: 'Spain'}]}
  fitBox={{x: 170, y: 520, w: 680, h: 480}} outAt={130} source="Computed from city coordinates (haversine)" />
```

## Formatting (`format.ts`, pure, no imports)
`formatMoney`, `groupThousands`, `roundTo`, `formatPercent`, `formatClock` (mm:ss, ceil for countdowns, tenths < 60 s option),
`formatShotClock`, `formatDistance` (km/mi), `haversineKm`, `formatCoord`, `formatSigned` (true minus), `formatRecord`,
`formatMetres`, `formatFeetInches`. Tests: `node --experimental-strip-types tools/mds/tests/sports_format.test.mjs` (41 assertions).

## Limitations
- Land path is ~15k points: maps cost ~2× a card per frame (still ~45 ms/frame in the gallery at concurrency 3).
- No country borders or region highlighting yet; no zoom/camera move on maps (deliberately static framing).
- Labels avoid the safe zone but not each other when two stops are very close.
