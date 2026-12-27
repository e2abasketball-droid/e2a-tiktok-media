// MDS DEMO A — "E2A Motion Design Showreel" (9:16, 30 fps, ~55 s).
// Shows what the system does by combining existing MDS components only (no new component logic):
// hook (logo hit + impact type) > TRANSITIONS > TYPE > DATA > MAPS > PHOTO > 3D > TACTICS > BRAND > outro.
// Timeline lives in timeline.json (shared with the SFX placement script). All sports data is fictional and carries the
// components' own SAMPLE DATA tag; the only facts are the FIBA 3-point distance and the computed Sydney-Barcelona distance.
// Photos: founders' frames rebuilt locally by `python3 -I tools/mds/photo_layers.py demo-assets` (gitignored).
import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {TransitionSeries} from '@remotion/transitions';
import {C, DUR, FONT, SAFE_9x16, TRACK} from '../../core/tokens';
import {life, ramp, rng, stagger} from '../../core/motion';
import {Field, HalfCourtSVG, Logo, Tag} from '../../core/primitives';
import {T} from '../../transitions';
import {DEMO_SCENES} from '../../transitions/demoScenes';
import {CountUpNumber, ImpactTitle, LineReveal, MaskReveal} from '../../type';
import {Team, Scoreboard, StatBars, PlayerCard, ShotChart, Shot, WorldMap, LocationCard, CITY, formatDistance, haversineKm} from '../../sports';
import {EditorialPhoto, ParallaxPhoto} from '../../photo';
import {DEMO_A, DEMO_B} from '../../photo/gallery';
import {Basketball3D, Stage3D, Trophy3D} from '../../three';
import {Court2D, Players2D} from '../../tactical/Court2D';
import {PassingLane, ScreenAdvantage} from '../../tactical/overlays';
import {TWIRL, TacticalStage, makeSpace} from '../../tactical/space';
import TL from './timeline.json';

// ------------------------------------------------------------------ timeline
type SceneDef = {id: string; dur: number; chapter: string | null};
type LinkDef = {tr: string; dur: number; props: Record<string, unknown>} | null;
const SCENES = TL.scenes as SceneDef[];
const LINKS = TL.links as LinkDef[];
/** absolute start frame of every scene (a transition overlaps the end of scene i and the start of scene i+1) */
export const SCENE_START: number[] = (() => {
  const s = [0];
  for (let i = 1; i < SCENES.length; i++) s.push(s[i - 1] + SCENES[i - 1].dur - (LINKS[i - 1]?.dur ?? 0));
  return s;
})();
export const DEMO_A_FRAMES = SCENE_START[SCENES.length - 1] + SCENES[SCENES.length - 1].dur;
export const MUSIC_FILE = 'mds/demos/A/showreel_mix.m4a';

/** chapters: [first frame fully in, last frame] in absolute frames, numbered in order of appearance */
const CHAPTERS = (() => {
  const out: {name: string; n: number; from: number; to: number}[] = [];
  SCENES.forEach((s, i) => {
    if (!s.chapter) return;
    const inAt = SCENE_START[i] + (LINKS[i - 1]?.dur ?? 0);
    const last = out[out.length - 1];
    const end = SCENE_START[i] + s.dur - (LINKS[i]?.dur ?? 0);
    if (last && last.name === s.chapter) last.to = end;
    else out.push({name: s.chapter, n: out.length + 1, from: inAt, to: end});
  });
  return out;
})();

// ------------------------------------------------------------------ shared bits
const W = 1080;
const H = 1920;
const SAFE = {x: SAFE_9x16.left, y: SAFE_9x16.top, w: W - SAFE_9x16.left - SAFE_9x16.right, h: H - SAFE_9x16.top - SAFE_9x16.bottom};

/** small chapter label at the bottom of the title-safe area (level 4 auxiliary) */
const ChapterLabel: React.FC<{n: number; name: string; dur: number}> = ({n, name, dur}) => {
  const f = useCurrentFrame();
  const {k} = life(f, 2, dur, DUR.quick);
  return (
    <div style={{position: 'absolute', left: SAFE.x, top: SAFE.y + SAFE.h - 44, display: 'flex', alignItems: 'center', gap: 14, opacity: k, textShadow: '0 2px 10px rgba(6,17,42,0.9)', filter: 'drop-shadow(0 2px 6px rgba(6,17,42,0.7))', transform: `translateX(${(1 - k) * -16}px)`}}>
      <span style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 30, color: C.gold, letterSpacing: TRACK.caps}}>{String(n).padStart(2, '0')}</span>
      <span style={{width: 28, height: 2, background: C.gold}} />
      <span style={{fontFamily: FONT.sub, fontWeight: 700, fontSize: 26, color: C.white, letterSpacing: TRACK.label}}>{name}</span>
    </div>
  );
};

/** centres a sports component inside the title-safe area (leaves room for the chapter label) */
const Center: React.FC<{children: React.ReactNode}> = ({children}) => (
  <div style={{position: 'absolute', left: SAFE.x, top: SAFE.y, width: SAFE.w, height: SAFE.h - 70, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{children}</div>
);

// fictional teams (no real club identity)
const HARBOUR: Team = {name: 'Harbour City', short: 'HBC', color: '#14595E'};
const COSTA: Team = {name: 'Costa Blanca', short: 'CBL', color: '#E9E4D8'};
const S = 'Fictional example';

const SHOTS: Shot[] = (() => {
  const r = rng(7);
  const out: Shot[] = [];
  for (let i = 0; i < 22; i++) {
    const a = (r() * 0.9 + 0.05) * Math.PI;
    const d = i % 3 === 0 ? 6.9 + r() * 0.6 : i % 3 === 1 ? 1 + r() * 2 : 3.5 + r() * 2;
    out.push({x: Math.cos(a) * d * -1, y: 1.575 + Math.sin(a) * d, made: r() < 0.5});
  }
  return out;
})();

// ------------------------------------------------------------------ scenes
const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const hit = ramp(f, 0, 10, 'punch');
  const ring = ramp(f, 0, 20, 'enter');
  const out = ramp(f, 70, 10, 'exit');
  return (
    <Field vignette={0.45}>
      <HalfCourtSVG opacity={0.1} style={{position: 'absolute', left: 90, top: 1290, width: 900}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 330, display: 'flex', justifyContent: 'center', opacity: 1 - out}}>
        <div style={{position: 'relative', transform: `scale(${1.22 - 0.22 * hit})`, opacity: Math.min(1, hit * 1.6)}}>
          <Logo h={210} />
          <div style={{position: 'absolute', left: '50%', top: '50%', width: 420 * ring, height: 420 * ring, marginLeft: -210 * ring, marginTop: -210 * ring, borderRadius: '50%', border: `3px solid ${C.gold}`, opacity: 0.8 * (1 - ring)}} />
        </div>
      </div>
      <ImpactTitle text="Motion design system" face="anton" inAt={10} outAt={82} maxLines={2} align="center" box={{x: SAFE.x, y: 700, w: SAFE.w + 40, h: 420}} />
      <Sequence from={30} layout="none">
        <FadeTag out={50} style={{position: 'absolute', left: 0, right: 0, top: 1170, textAlign: 'center'}}>E2A Sports · Showreel v1</FadeTag>
      </Sequence>
    </Field>
  );
};

const FadeTag: React.FC<{out: number; style: React.CSSProperties; children: React.ReactNode; color?: string; size?: number}> = ({out, style, children, color, size = 30}) => {
  const f = useCurrentFrame();
  const {k} = life(f, 0, out, DUR.std);
  return <Tag color={color} size={size} style={{...style, opacity: k, transform: `translateY(${(1 - k) * 12}px)`}}>{children}</Tag>;
};

const TypeScene: React.FC = () => (
  <Field vignette={0.35}>
    <HalfCourtSVG opacity={0.14} style={{position: 'absolute', left: 90, top: 420, width: 900}} />
    <MaskReveal text="Read the game" direction="right" inAt={4} outAt={86} box={{x: SAFE.x + 16, y: 640, w: SAFE.w - 16, h: 320}} />
    <CountUpNumber value={6.75} decimals={2} unit="m" label="FIBA three-point distance" source="FIBA Official Basketball Rules"
      bar={{max: 7.24, caption: 'vs 7.24 m at the top of the NBA arc'}} inAt={84} outAt={205} box={{x: SAFE.x + 16, y: 520, w: SAFE.w - 16, h: 560}} />
  </Field>
);

const DataScene: React.FC<{children: React.ReactNode}> = ({children}) => (
  <Field vignette={0.3}>
    <Center>{children}</Center>
  </Field>
);

const SYD_BCN = [{name: 'Sydney', at: CITY.SYDNEY, sub: 'Australia'}, {name: 'Barcelona', at: CITY.BARCELONA, sub: 'Spain'}];

const FA = {scale: 1.3, cx: 0.48, cy: 0.6};
const FB = {scale: 1.25, cx: 0.6, cy: 0.62};
const PhotoShade: React.FC = () => <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(6,17,42,0) 70%, rgba(6,17,42,0.8) 100%)'}} />;

const ParallaxScene: React.FC = () => (
  <AbsoluteFill style={{background: C.navy}}>
    <ParallaxPhoto photo={DEMO_A} framing={FA} drift={{x: 44, y: -10}} dof={4} />
    <PhotoShade />
    <Sequence from={14} layout="none">
      <FadeTag out={86} size={28} color={C.white} style={{position: 'absolute', left: SAFE.x, top: SAFE.y + 20, textShadow: '0 2px 10px rgba(6,17,42,0.8)'}}>Layered parallax · no zoom</FadeTag>
    </Sequence>
  </AbsoluteFill>
);

const EditorialScene: React.FC = () => (
  <AbsoluteFill style={{background: C.navy}}>
    <EditorialPhoto photo={DEMO_B} framing={FB} word="FOUNDERS" />
    <PhotoShade />
  </AbsoluteFill>
);

const BallScene: React.FC = () => (
  <AbsoluteFill>
    <Stage3D camera={{type: 'dolly', fromDist: 3.6, toDist: 3.0, target: [0, 0.62, 0], dur: 95, ease: 'calm'}} contact={1.0} bloom={0.15}>
      <Basketball3D position={[0, 0.62, 0]} />
    </Stage3D>
    <PhotoShade />
  </AbsoluteFill>
);

const TrophyScene: React.FC = () => (
  <AbsoluteFill>
    <Stage3D camera={{type: 'orbit', fromDeg: -30, toDeg: 18, radius: 4.4, height: 1.55, target: [0, 0.78, 0], dur: 95, ease: 'move'}} contact={1.2} bloom={0.15}>
      <Trophy3D spin={0} />
    </Stage3D>
    <PhotoShade />
  </AbsoluteFill>
);

// Twirl action (HELP branch), play seconds 2.75 -> 4.55 over the scene: screen advantage, then the passing lane
const TAC_T0 = 2.75;
const TAC_T1 = 4.55;
const TacticsScene: React.FC = () => {
  const f = useCurrentFrame();
  const dur = 210;
  const t = TAC_T0 + ((TAC_T1 - TAC_T0) * Math.min(f, dur)) / dur;
  const space = makeSpace(TWIRL.branches.A, t, {alt: TWIRL.branches.B});
  return (
    <Field vignette={0.3}>
      <TacticalStage space={space}>
        <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute', inset: 0}}>
          <Court2D />
          <Players2D trail={1} />
          <ScreenAdvantage screener="O5" defender="X4" target="O4" label="SECOND SCREEN" inAt={14} outAt={112} />
          <PassingLane from="O1" to="O4" clear={0.9} ignore={['X1']} inAt={104} outAt={204} />
        </svg>
      </TacticalStage>
    </Field>
  );
};

const SWATCHES = [
  {name: 'Navy', hex: C.navy, border: true},
  {name: 'Gold', hex: C.gold},
  {name: 'Deep gold', hex: C.goldDeep},
  {name: 'White', hex: C.white},
];
const BrandScene: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Field color={C.navyDeep} vignette={0.3}>
      <LineReveal lines={['One system', 'one brand']} inAt={4} outAt={118} align="left" box={{x: SAFE.x + 16, y: 520, w: SAFE.w - 16, h: 300}} />
      <div style={{position: 'absolute', left: SAFE.x + 16, top: 900, display: 'flex', gap: 26}}>
        {SWATCHES.map((s, i) => {
          const {k} = life(f, 24 + stagger(i, SWATCHES.length, 4), 118, DUR.std);
          return (
            <div key={s.name} style={{opacity: k, transform: `translateY(${(1 - k) * 30}px)`, display: 'flex', flexDirection: 'column', gap: 12}}>
              <div style={{width: 180, height: 180, borderRadius: 12, background: s.hex, border: s.border ? `2px solid ${C.hairline}` : 'none'}} />
              <div style={{fontFamily: FONT.sub, fontWeight: 700, fontSize: 26, color: C.white, letterSpacing: TRACK.caps, textTransform: 'uppercase'}}>{s.name}</div>
              <div style={{fontFamily: FONT.body, fontWeight: 500, fontSize: 22, color: C.mist}}>{s.hex}</div>
            </div>
          );
        })}
      </div>
      <Sequence from={44} layout="none">
        <FadeTag out={74} size={26} color={C.mist} style={{position: 'absolute', left: SAFE.x + 16, top: 1240}}>Barlow Condensed · Barlow Semi Condensed · Inter Tight</FadeTag>
      </Sequence>
    </Field>
  );
};

const Outro: React.FC = () => {
  const f = useCurrentFrame();
  const k = ramp(f, 0, DUR.slow, 'enter');
  return (
    <Field vignette={0.45}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 470, display: 'flex', justifyContent: 'center', opacity: k}}>
        <Logo h={300} />
      </div>
      <LineReveal lines={['More than', 'a game']} inAt={22} align="center" box={{x: SAFE.x, y: 860, w: SAFE.w + 40, h: 300}} />
      <Sequence from={48} layout="none">
        <FadeTag out={1e6} size={26} color={C.mist} style={{position: 'absolute', left: 0, right: 0, top: 1240, textAlign: 'center'}}>E2A Motion Design System · v1</FadeTag>
      </Sequence>
    </Field>
  );
};

const SCENE_EL: Record<string, () => React.ReactNode> = {
  hook: () => <Hook />,
  'tr-court': () => React.createElement(DEMO_SCENES.court),
  'tr-hardwood': () => React.createElement(DEMO_SCENES.hardwood),
  'tr-editorial': () => React.createElement(DEMO_SCENES.editorial),
  type: () => <TypeScene />,
  'data-score': () => (
    <DataScene>
      <Scoreboard home={{...HARBOUR, score: 84}} away={{...COSTA, score: 79}} period="Q4" clock={134} clockRunning label="Round 14 · Example league" source={S} sample />
    </DataScene>
  ),
  'data-bars': () => (
    <DataScene>
      <StatBars title="Assists per game" highlight={1} decimals={1} rows={[{label: 'Silva', value: 7.9}, {label: 'Navarro', value: 7.2}, {label: 'Brennan', value: 6.4}, {label: 'Duarte', value: 5.8}]} source={S} sample />
    </DataScene>
  ),
  'data-player': () => (
    <DataScene>
      <PlayerCard name="Mateo Navarro" number={7} position="Point guard" team={HARBOUR} context="Per game" stats={[{label: 'PTS', value: 18.4, decimals: 1}, {label: 'AST', value: 7.2, decimals: 1}, {label: 'REB', value: 3.9, decimals: 1}]} source={S} sample />
    </DataScene>
  ),
  'data-shots': () => (
    <DataScene>
      <ShotChart title="Shot chart" shots={SHOTS} zones={[{label: 'Paint', made: 7, att: 10}, {label: 'Mid-range', made: 2, att: 4}, {label: 'Three', made: 3, att: 8}]} source={S} sample />
    </DataScene>
  ),
  'map-world': () => (
    <Field vignette={0.3}>
      <WorldMap stops={SYD_BCN} fitBox={{x: 170, y: 520, w: 680, h: 480}} source="Computed from city coordinates (haversine)" />
    </Field>
  ),
  'map-location': () => (
    <DataScene>
      <LocationCard name="Barcelona" country="Spain" at={CITY.BARCELONA} facts={[{label: 'Time zone (winter)', value: 'UTC+1'}, {label: 'From Sydney', value: formatDistance(haversineKm(CITY.SYDNEY, CITY.BARCELONA))}]} source="Coordinates; distance computed" />
    </DataScene>
  ),
  'photo-parallax': () => <ParallaxScene />,
  'photo-editorial': () => <EditorialScene />,
  '3d-ball': () => <BallScene />,
  '3d-trophy': () => <TrophyScene />,
  tactics: () => <TacticsScene />,
  brand: () => <BrandScene />,
  outro: () => <Outro />,
};

export const MdsDemoAShowreel: React.FC<{audio?: boolean}> = ({audio = true}) => {
  const children: React.ReactNode[] = [];
  SCENES.forEach((s, i) => {
    children.push(
      <TransitionSeries.Sequence key={s.id} durationInFrames={s.dur} name={s.id}>
        {SCENE_EL[s.id]()}
      </TransitionSeries.Sequence>,
    );
    const l = LINKS[i];
    if (i < LINKS.length && l) {
      const d = T(l.tr);
      children.push(<TransitionSeries.Transition key={`t${i}`} presentation={d.make(l.props)} timing={d.timing(l.dur)} />);
    }
  });
  return (
    <AbsoluteFill style={{background: C.navy}}>
      <TransitionSeries>{children}</TransitionSeries>
      {CHAPTERS.map((c) => (
        <Sequence key={c.name} from={c.from} durationInFrames={c.to - c.from} layout="none" name={`chapter ${c.name}`}>
          <ChapterLabel n={c.n} name={c.name} dur={c.to - c.from} />
        </Sequence>
      ))}
      {audio && <Audio src={staticFile(MUSIC_FILE)} />}
    </AbsoluteFill>
  );
};
