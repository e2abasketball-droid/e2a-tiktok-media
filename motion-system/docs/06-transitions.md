# 06 — Transitions (MDS v1)

30 purposeful transitions, built as custom presentations for `@remotion/transitions` 4.0.539, plus `cut` and
`crossfade` baselines. Code: `template/src/mds/transitions/`. Catalog: `motion-system/catalog/transitions.json`.
Gallery: `/mnt/project-files/E2A_MOTION_DESIGN_SYSTEM/transitions/MdsTransitionGallery.mp4` (73 s, 1080x1920).

**Rule zero: most edits are cuts.** Use a designed transition only when it says something (same action next moment,
concept -> court, chapter change, travel, loop). At most one "signature" transition type per reel, used 1-3 times.

## Usage
```tsx
import {TransitionSeries} from '@remotion/transitions';
import {T} from '../mds/transitions';

<TransitionSeries>
  <TransitionSeries.Sequence durationInFrames={90}><Hook /></TransitionSeries.Sequence>
  <TransitionSeries.Transition presentation={T('tr.ball-wipe').make({direction: 'right'})} timing={T('tr.ball-wipe').timing()} />
  <TransitionSeries.Sequence durationInFrames={120}><Court /></TransitionSeries.Sequence>
</TransitionSeries>
```
- `T(id)` returns `{name, make(props?), timing(dur?), defaultDur, purpose}`; unknown ids throw. `TRANSITIONS`, `BASELINES`
  (`tr.cut`, `tr.crossfade`) and every factory (`ballWipe`, `courtLines`, ...) are also exported.
- `timing()` is linear: every presentation applies its own E2A easing inside. `speed-ramp` and `freeze-frame` assume
  linear timing for their time remap (do not pass a spring timing to them).
- Each scene must be at least as long as its adjacent transitions (TransitionSeries rule).
- Preview one: composition `MdsTransition` (9:16) or `MdsTransition16x9` with props `{"id":"tr.court-lines"}`.

## The 30 (id — purpose)
| # | id | purpose | status |
|---|---|---|---|
| 1 | tr.ball-wipe | pass -> catch, shot -> result | candidate |
| 2 | tr.ball-match-cut | same ball, two moments (`from`/`to` circles) | candidate |
| 3 | tr.through-player | foreground body hides the cut (`src` cut-out optional) | candidate |
| 4 | tr.court-lines | concept -> court | candidate |
| 5 | tr.object-wipe | recurring object carries the viewer | candidate |
| 6 | tr.shape-morph | detail -> context | candidate |
| 7 | tr.animated-mask | chapter change | experimental |
| 8 | tr.speed-ramp | energy change | candidate |
| 9 | tr.whip-pan | same place, new angle | candidate |
| 10 | tr.type-wipe | key word opens the next idea | candidate |
| 11 | tr.real-to-3d | footage <-> 3D / diagram | candidate |
| 12 | tr.photo-to-video | archive still -> live | candidate |
| 13 | tr.tactical-to-real | drawn read stays over the real play | candidate |
| 14 | tr.parallax | step deeper | experimental |
| 15 | tr.layer-slide | brand beat between items | candidate |
| 16 | tr.camera-3d | option A -> option B | candidate |
| 17 | tr.seamless-zoom | whole -> part | experimental |
| 18 | tr.split-reveal | section opener, 0.3-0.5 s, **never during gameplay** | candidate |
| 19 | tr.light-reveal | spotlight a protagonist / reveal | candidate |
| 20 | tr.scoreboard-flip | scores, numbers | candidate |
| 21 | tr.team-color | team/side identity (palette via `colors`) | candidate |
| 22 | tr.logo-reveal | **brand moments only** | experimental |
| 23 | tr.silhouette | introduce a person | experimental |
| 24 | tr.map-to-place | travel, Australia <-> Spain | experimental |
| 25 | tr.perspective-3d | myth -> fact, before -> after | candidate |
| 26 | tr.type-match-cut | one word across contexts | candidate |
| 27 | tr.freeze-frame | mark the key moment | candidate |
| 28 | tr.light-sweep | premium polish between cards | experimental |
| 29 | tr.texture-wipe | back to the floor | candidate |
| 30 | tr.loop-circle | last frame -> first frame loop | candidate |

Parameters, durations, use/avoid and profiles per transition: see the catalog JSON.

## Implementation notes
- All presentations go through `lib.present()`, which makes them an exact identity at rest (exiting at p<=0, entering
  at p>=1). TransitionSeries nests a scene inside both its entering and exiting presentations, so without this a backdrop
  or a multi-copy effect drawn at rest would cover or duplicate the neighbouring scene (bug found and fixed in testing).
- Masks: CSS `clip-path` (`circle`, `inset ... round`, `path()` in px, `url(#clipPath)` for text / silhouette / court
  area; transforms go on the clip element itself, never on a `<g>` inside `<clipPath>`), CSS radial/linear masks for soft
  edges. Directional blur = inline SVG `feGaussianBlur stdDeviation="x 0"` used through `filter:url(#id)`.
- 9:16 / 16:9: geometry reads `useVideoConfig()` (bars, seams, flap rows, map size, court scale adapt).
- Art is original: SVG basketball (#C8692B, dark seams), player and bust silhouettes, tactical marker, procedural dot map
  (rough stylised outlines, not geography), procedural hardwood (core `Hardwood`). Logo only via `brand.ts`.
- Demo scenes (`demoScenes.tsx`): court, statement, hardwood number, logo plate, scoreboard (SAMPLE DATA), dot map,
  editorial card, two frames from the founder's own video (`public/mds/demo/real-floor*.jpg`: floor only, cropped to
  exclude people and the venue's third-party banners/crests).

## Cost
Gallery: 118.5 s for 2190 frames at 1080x1920 (≈54 ms/frame incl. bundling, concurrency 3). Expensive with video
children: `scoreboard-flip` (one copy of the scene per row), `split-reveal` and `type-wipe` (two copies during the
transition), `texture-wipe` (SVG turbulence each frame).

## Known limitations
- `animated-mask` stagger reads stair-like and the gold edge is thin; `parallax` cue is soft; `seamless-zoom` middle is
  blurry with text-heavy outgoing; `logo-reveal` circle opens over the logo itself (needs a cleaner fly-through);
  `silhouette` is a generic bust and overlaps outgoing text; `map-to-place` outlines are crude and 42 frames is long;
  `light-sweep` mid-point is a double exposure. All marked `experimental`.
- `through-player` / `object-wipe` `src` (cut-out PNG) mode is implemented but not render-tested; `silhouette` has no
  `src` mode yet (default SVG bust only). Use owned cut-outs only.
- `layer-slide` puts 3-4 frames of solid colour full-frame: use sparingly.
- No sound is attached: if an SFX is wanted, place it from `template/public/sfx/e2a/` with the sound-events tool.
