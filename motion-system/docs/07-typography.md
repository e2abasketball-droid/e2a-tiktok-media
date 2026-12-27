# 07 · Kinetic typography (`type` module)

Text is a narrative tool, not decoration. Every type component in `template/src/mds/type/` follows one hierarchy and
one placement rule, and never covers the ball, players, rim, faces or the tactical advantage.

## Hierarchy (4 levels, never more)
| Level | Role | Style (`typeStyle({level})`) | Default size @1080 |
|---|---|---|---|
| 1 | main information (hook, title, figure) | Barlow Condensed 800, caps, lh 0.9 | 124 (calm 107, punch 176) |
| 2 | secondary information | Barlow Condensed 600, caps | 72 |
| 3 | subtitles (owner standard: white, no box) | Barlow Semi Condensed 600, sentence case | 64 |
| 4 | auxiliary (tag, source, series) | Barlow Semi Condensed 700, caps, tracked 0.12 em, gold | 32 |

Intensity (`'calm' | 'standard' | 'punch'`) changes rhythm (duration/ease) and level-1 scale, never the order of levels.
`typeMotion(intensity)` → calm = 18 f `EASE.calm`, standard = 11 f `EASE.enter`, punch = 9 f `EASE.punch`; exits 70 %.
Tags go **under** the block (`Lockup`), never as an eyebrow above a title.

## Components
| # | Export | File | What it does |
|---|---|---|---|
| 1 | `ImpactTitle` | `titles.tsx` | hook word/phrase: per-line mask from the baseline + 1.12→1 scale, no overshoot; optional gold rule; `face:'anton'` |
| 2 | `WordReveal` | `titles.tsx` | per-word reveal on narration timings (`words: {text,start,end}[]` in **seconds** relative to its Sequence) or auto stagger (≤ 15 f budget); `highlight` words in accent |
| 3 | `LineReveal` | `titles.tsx` | per-line mask from baseline; explicit `lines` keep editorial breaks |
| 4 | `MaskReveal` | `titles.tsx` | clip-path reveal `up/down/left/right` with optional thin gold leading line |
| 5 | `DepthTitle` | `scenic.tsx` | CSS perspective + N stacked layers (deep gold → navy), lands from a wider angle, ±1.2° drift |
| 6 | `OccludedTitle` | `scenic.tsx` | plate → text → alpha cut-out on top (text behind the subject; face stays in front) |
| 7 | `PathText` | `scenic.tsx` | text on an SVG path (`arcPath`, `trajectoryPath`); stroke draws, letters appear as it passes |
| 8 | `PhotoFillText` | `scenic.tsx` | huge caps filled with a photo (`background-clip:text`); gold outline draws, photo fills from baseline; small pan, never a zoom |
| 9 | `ClubColorText` | `scenic.tsx` | club palette: `twoTone`, `stripe`, `outline` (default E2A white/gold) |
| 10 | `ScenicType` | `scenic.tsx` | type painted on a CSS-3D court plane (procedural hardwood or navy), rolled on left→right |
| 11 | `CountUpNumber` | `numbers.tsx` | lands exactly on `value`; decimals, thousand separators, `currency` EUR/USD/AUD, `unit`, `label`, `source`, `sample` tag, magnitude `bar` |
| 12 | `VoiceScaledText` | `numbers.tsx` | emphasised words scale + weight up exactly at their spoken frame; optional `energy[]`; width reserved at weight 800 (no reflow) |
| 13 | `Lockup` | `titles.tsx` | title (1) + secondary (2, ≤ 62 % of title) + rule + tag (4) with the MDS rhythm |
Helpers: `style.ts` (`typeStyle`, `typeMotion`, `rhythm`), `fit.ts` (`useFontsReady`, `fitBox`, `useFit`), `place.ts`
(`placeText`, `usePlacement`, `defaultBox`), `block.tsx` (`useTypeBlock`, `TextBox`).

## Usage
```tsx
import {ImpactTitle, Lockup, CountUpNumber} from '../mds/type';

<Sequence from={0} durationInFrames={90}>
  <ImpactTitle text="Read the help" intensity="punch" outAt={86} />
</Sequence>
<Sequence from={90} durationInFrames={120}>
  <Lockup title="Weak side help" secondary="Help early, recover on the catch" tag="Coaching Lab"
    slots={[topBand, lowerBand]} subjects={[{kind: 'face', ...faceBox}, {kind: 'ball', ...ballBox}]} outAt={116} />
</Sequence>
<CountUpNumber value={6.75} decimals={2} unit="m" label="FIBA three-point distance" source="FIBA Official Basketball Rules" />
```
Common props (all optional): `inAt`, `outAt` (frames relative to the Sequence), `intensity`, `level`, `palette`, `box`,
`slots`, `subjects`, `respectSafe`, `ease` (name from `EASE`), `align`, `color`, `size` (max px), `maxLines`.

## Fitting (never cut text)
`fitBox` uses `@remotion/layout-utils` (`measureText`, `fitTextOnNLines`): one line at the preferred size if it fits,
otherwise the largest size that fits `maxLines` within the box width and height, then a **balance** pass (same line count,
smallest widest line: no dangling last word). Measurements are taken only after `useFontsReady()` (it holds the render with
`delayRender` until the E2A fonts are loaded), because layout-utils caches results and a fallback-font measurement would
stick. Text is never clipped: below 40 % of the preferred size it is flagged `fits:false` but still drawn whole.

## Placement (never cover the basketball)
Pass `subjects` (core/layout `Subject`: ball, player, face, rim, advantage…) and `slots` (candidate boxes, in order).
`placeText` returns: the first slot clear of every subject (with per-kind margins from core/layout) and inside the safe zone
→ else the same slots shrunk to 85 % and 70 % around their centre → else **`hidden: true` and the component renders
nothing**. Dropping a label is always better than covering the ball. Placement is resolved per frame from the props; keep
subjects static during a label's life (moving subjects make the label jump slots — re-cut instead).

## When to use / not use
- ImpactTitle: hooks, one decisive word. Not for explanations (use Lockup / WordReveal).
- WordReveal / VoiceScaledText: key narrated sentence, ≤ 8 words. Not for continuous subtitles (use the `subs` module;
  the owner subtitle standard forbids karaoke colouring in subtitles).
- LineReveal / MaskReveal: documentary and chapter titles. Calm intensity in Stories.
- DepthTitle: once per video at most (episode title, concept name). Never over gameplay.
- OccludedTitle: player/coach intro on owner footage with a proper alpha cut-out of the **same frame**. Bg and cut-out must
  move together (no clean plate = no parallax between them).
- PathText: rule distances, trajectories, arcs. Keep ≤ 30 characters.
- PhotoFillText: openers, place names. Only owner photos.
- ClubColorText: team tours, matchday cards. Real club colours only with permission; galleries use concept palettes.
- ScenicType: openers / closers (motto, chapter). Not during tactical explanation.
- CountUpNumber: only real figures with `source`; placeholders must set `sample` (visible SAMPLE DATA tag).
- Lockup: the default for main + secondary information.

## Limitations
- `PathText` does not auto-fit (SVG text on a path): pick `size` so the text fits ~50 % of the path length.
- `ScenicType` plane is CSS 3D, not a tracked camera: it does not match real footage perspective automatically. The painted
  text itself is drawn flat at its projected position (affine fit) because the headless renderer (swangle) shears any text,
  SVG text or canvas placed inside a `rotateX` plane (tested 3 ways); the court lines stay on the real 3D plane.
- `OccludedTitle` needs an alpha cut-out. Gallery cut-outs were made with `rembg` (u2net_human_seg) offline; without one,
  pass `cutout=""` and `fallbackSubject` (procedural shape) — a geometric mask is a fallback, not a look.
- Gallery photo frames (`template/public/mds/type/*`) come from the founders' own videos and are **not committed** (public
  repo, personal data); recreate them with the commands in `template/public/mds/type/README.md`.
- 16:9 works (boxes and safe zone read `useVideoConfig`), but the gallery is only built for 9:16.
