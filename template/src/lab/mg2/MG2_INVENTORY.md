# E2A Motion Graphics Library 2 (Innovation Lab session 2, project 1.2, 2026-12-21)

Folder: `template/src/lab/mg2/` (lab only; nothing in production imports it). Builds on `template/src/lab/mg/` (26 components,
see `../mg/INVENTORY.md`). Rule: no duplicates. **NEW** = nothing comparable existed; **EXTEND** = an existing piece did part of it
(usually bound to a play file / one composition); **IMPROVED** = an existing MG component changed in place (opt-in, see below).

All components: screen-space px in 1080x1920, seconds, typed props with defaults, `<name>Duration(props, fps)` helper, brand
palette only (navy / gold / deep gold / white; RED only for defensive errors via `roleColour(team, error)`), Anton + Inter,
no font below 22 px (≥ 7 px at 360x640). Props schema: `specs.ts` (`MG2_SPECS`, `validateProps`).

## Anchors (follow a moving player)
Every anchor prop typed `Track` accepts a fixed `[x,y]`, keyframes `[{t,p:[x,y]}...]` or a function `(t)=>[x,y]` (local seconds).
- 2D board / tracked real video: pass keyframes from your tracker or `keysOf(fn, t0, t1)` to serialise.
- Tactical3D: `import {playerTrack3D, ballArcScreen} from '../lab/mg2/anchors3d'` (uses `../project3d.ts`, parity-tested with three.js):
  `playerTrack3D(episode, 'O3', {z: 0}, tA, tB, 1/30, sequenceStartSec)` -> feet track; `{z: 2.05}` -> head; `{z: 1.0}` -> body.
  `ballArcScreen(episode, t, [x,y,z0], [0,1.575,3.05], 4.4)` -> `{path, floor}` for `<BallTrajectory path floor/>` (true 3D arc).

## Components (31)
| # | Component | File | Family | Origin | Owner list item | Reused / extended |
|---|---|---|---|---|---|---|
| 1 | PlayerHighlight | focus.tsx | FOCUS | EXTEND | player highlight | T04 anchored ring / tactical Ring (play-bound) -> follows a Track, pulse + rotating arc + chip |
| 2 | BallHighlight | focus.tsx | FOCUS | NEW | ball highlight | - |
| 3 | ScreenPulse | focus.tsx | FOCUS | NEW | screen pulse | - |
| 4 | PlayerSpotlight | focus.tsx | FOCUS | EXTEND | player spotlight | screen3d FocusVignette / ewKit Spotlight card -> moving theatre beam + floor pool |
| 5 | PlayerIsolation | focus.tsx | FOCUS | NEW | player isolation | - (renders children twice: 2D/video only) |
| 6 | PlayerTag | focus.tsx | FOCUS | EXTEND | sports lower thirds (on-court) | screen3d PinLabel -> follow chip with safe-area side flip |
| 7 | MovementArrow | court.tsx | COURT | EXTEND | movement arrows | PathReveal (notation) -> tapered telestrator ribbon, flowing chevrons, sprint ticks |
| 8 | PassLine | court.tsx | COURT | EXTEND | pass lines | tactical PassLane / T05 (play-bound) -> lane MEASURED from px (laneCheck), ball travel chest/bounce/lob, catch pop |
| 9 | BallTrajectory | court.tsx | COURT | NEW | ball trajectories | - (2D arc or projected true 3D arc + floor shadow, make/miss) |
| 10 | DistanceIndicator | court.tsx | COURT | EXTEND | distance indicators | tactical Separation / T11 -> live tape with metre ticks |
| 11 | AdvantageMeter | court.tsx | COURT | NEW | advantage indicators | (AdvantageBadge = static count; this = advantage changing over time) |
| 12 | NumbersAdvantage | court.tsx | COURT | NEW | numerical superiority | count COMPUTED with point-in-polygon |
| 13 | CourtZone | court.tsx | COURT | EXTEND | dynamic on-court 2D graphics | tactical OpenSpace -> poly/ellipse, hatch/grid/fill, sweep reveal |
| 14 | MatchupLinks | court.tsx | COURT | NEW | dynamic on-court 2D graphics | tethers; red + live metres only when gap > maxGapM (defensive error) |
| 15 | GhostCompare | compare.tsx | COMPARE | NEW | two-action comparison | sequential + rewind + onion-skin ghost (no split screen) |
| 16 | CorrectWrong | compare.tsx | COMPARE | EXTEND | correct vs wrong | MistakeVsCorrection (text card) -> wraps the two clips: freeze ✕, rewind, ✓ |
| 17 | SlowMoTreatment | time.tsx | TIME | EXTEND | slow-motion treatment | SlowMoRamp (speed ramp) -> constant-rate look: bars, grade, echo, tag |
| 18 | TacticalZoom | time.tsx | TIME | NEW | controlled tactical zoom | cap 1.6, never shows an edge (500-case test), reticle |
| 19 | DepthOfField | time.tsx | TIME | NEW | depth effects | tilt-shift band + rack focus |
| 20 | ParallaxStack | time.tsx | TIME | NEW | depth effects | 2.5D layers, drift capped 80 px |
| 21 | StreakWipe | transitions2.tsx | TRANSITION | NEW | sports transitions | - |
| 22 | ChevronWipe | transitions2.tsx | TRANSITION | NEW | sports transitions | - |
| 23 | BloomDissolve | transitions2.tsx | TRANSITION | NEW | cinematic transitions | - |
| 24 | LetterboxSlit | transitions2.tsx | TRANSITION | EXTEND | cinematic transitions | E2ACinematic bars/iris (internal) -> standalone, title in the slit |
| 25 | RealToAnimation | transitions2.tsx | TRANSITION | NEW | real-video <-> animation | lock-on rings glide real -> board positions, scan line + blueprint seam |
| 26 | SportsLowerThird | broadcast.tsx | BROADCAST | EXTEND | sports lower thirds | PlayerLowerThird (player ID) -> topic / coach / quote |
| 27 | ScoreBug | broadcast.tsx | BROADCAST | EXTEND | scoreboards | pro Scoreboard (full-screen card) -> compact live bug: clock, shot clock, possession, roll-up |
| 28 | ParticleField | broadcast.tsx | PARTICLES | NEW | particle systems | seeded dust / embers with depth |
| 29 | ParticleBurst | broadcast.tsx | PARTICLES | EXTEND | particle systems | pro Burst -> seeded sparks with drag + gravity |
| 30 | FreezeWrap (improved) | ../mg/tactical.tsx | TIME | IMPROVED | freeze frame | + `push` (≤ 1.08), `flash`, `desaturate` (all opt-in; defaults = previous output) |
| 31 | TwoReadsIntro (improved) | ../mg/intros.tsx | COMPARE | IMPROVED | two-action comparison | opt-in `mode:'sequential'` (owner rule no split-screen gameplay: pass it for gameplay); default stays `mode:'split'` (session-1 look, restored by qcfix); `contentFade:false` = content solid from frame 0 (no navy frame after a cut) |

Totals: 29 new components (15 NEW, 14 EXTEND) + 2 improved existing ones.

## Usage (one line each)
```tsx
import {PlayerHighlight, BallHighlight, ScreenPulse, PlayerSpotlight, PlayerIsolation, PlayerTag, MovementArrow, PassLine, BallTrajectory,
  DistanceIndicator, AdvantageMeter, NumbersAdvantage, CourtZone, MatchupLinks, GhostCompare, CorrectWrong, SlowMoTreatment, TacticalZoom,
  DepthOfField, ParallaxStack, StreakWipe, ChevronWipe, BloomDissolve, LetterboxSlit, RealToAnimation, SportsLowerThird, ScoreBug,
  ParticleField, ParticleBurst} from '../lab/mg2';

<PlayerHighlight at={feet} team="O" label="SHOOTER"/>                       // error={true} -> red ring (defensive error only)
<BallHighlight track={ballTrack} trail={0.35}/>
<ScreenPulse beats={[wordStart('NOW')]}/>                                     // 1-2 per reel
<PlayerSpotlight at={feet} label="THE ROLLER"/>                               // OK over Tactical3D
<PlayerIsolation at={body} radius={110}><Board/></PlayerIsolation>            // 2D/video only (renders children twice)
<PlayerTag at={head} number="3" name="SHOOTER"/>
<MovementArrow points={[p0,p1,p2]} kind="drive" label="DRIVE"/>               // cut | drive | relocate | sprint
<PassLine from={o1} to={o2} defenders={[x1,x2,x3,x4,x5]} at={0.6} kind="chest"/>   // label auto: LANE OPEN / LANE CLOSED
<BallTrajectory from={hands} to={rim} lift={300} result="make"/>             // or path/floor from ballArcScreen()
<DistanceIndicator a={o4} b={x4} tone="space" label="CLOSEOUT"/>              // tone error -> red
<AdvantageMeter from={0} to={1.5}/>
<NumbersAdvantage zone={poly} offence={oPts} defence={xPts}/>                // "2 v 1" computed
<CourtZone shape={{kind:'ellipse', c, rx:120, ry:70}} style="hatch" label="GAP"/>
<MatchupLinks pairs={[{o:o4, x:x4}]} maxGapM={2.5}/>
<GhostCompare a={<OptionA/>} b={<OptionB/>} switchAt={1.3}/>                  // ghostCompareDuration({aSeconds,bSeconds})
<CorrectWrong wrong={<Bad/>} right={<Good/>} why="Move it."/>                 // defensive -> red ✕
<SlowMoTreatment rate={0.4}><Plate/></SlowMoTreatment>                        // slowMoTreatmentDuration({sourceSeconds})
<TacticalZoom focus={o4} scale={1.35} label="THE READ"><Plate/></TacticalZoom>
<DepthOfField focusY={980} rackTo={460} rackAt={1}><Plate/></DepthOfField>
<ParallaxStack layers={[{node:<Bg/>,depth:0.2},{node:<Cut/>,depth:0.6},{node:<Title/>,depth:1}]}/>
<StreakWipe a={<A/>} b={<B/>} at={1}/>   <ChevronWipe a b dir="up"/>   <BloomDissolve a b/>   <LetterboxSlit a b title="CHAPTER 2"/>
<RealToAnimation real={<Footage/>} anim={<Board/>} anchors={[{real:[x,y], anim:[x,y], label:'1'}]}/>
<SportsLowerThird variant="topic" kicker="KEY CONCEPT" title="WEAK-SIDE TAG"/>
<ScoreBug home={{abbr:'E2A', score:62, events:[{t:1.1, pts:3}], accent:true}} away={{abbr:'OPP', score:63}} clock={58.4}/>  // demo values only
<ParticleField kind="dust"/>   <ParticleBurst at={rim} time={1.2}/>
<FreezeWrap freezeAt={0.6} hold={1.5} focus={p} push={1.06} flash desaturate={0.8}><Plate/></FreezeWrap>
<TwoReadsIntro left="HELP" right="STAY" leftContent={<A/>} rightContent={<B/>} mode="sequential" contentFade={false}/>   // sequential is OPT-IN (default = split)
```

## Commands
```bash
cd template
# selftest (schema + deterministic frame checks + static legibility/palette scan)
npx esbuild src/lab/mg2/selftest2.ts --bundle --platform=node --outfile=/tmp/lab/mg2/selftest2.cjs --log-level=error \
  --loader:.png=empty --loader:.woff2=empty && node /tmp/lab/mg2/selftest2.cjs
# gallery video (2D, ~84 s) / one component still
flock /tmp/lab/render.lock npx remotion render src/lab/mg2/entry2.tsx MG2Gallery out.mp4 --gl=swangle --concurrency=2 --timeout=240000 --browser-executable=...
flock /tmp/lab/render.lock npx remotion still src/lab/mg2/entry2.tsx MG2One f.png --props='{"index":7}' --frame=50 ...
```

## Limits (honest)
- PlayerIsolation, GhostCompare, SlowMoTreatment (echo), DepthOfField render their children 2+ times: use on 2D boards / video /
  pre-rendered 3D clips, never around a live `Tactical3D` (two WebGL canvases, double cost). `specs.ts` flags them `multiRender`.
- TacticalZoom over 3D is a 2D scale of the rendered canvas (softens pixels): keep ≤ 1.35 there or move the 3D camera.
- Gallery plates are generated (no footage); "real video" is a graded stand-in plate labelled as such. Scores are demo values.
- Anchoring to 3D (`anchors3d.ts`) is type-checked and uses the parity-tested projector, but was not rendered over a 3D plate in
  this session (CPU budget).
