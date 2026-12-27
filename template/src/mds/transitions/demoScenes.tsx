// MDS transitions — 9 reusable demo scenes for galleries and tests (designed, on-brand, no third-party media).
// Layout scales with the short side (u = short/1080) so the scenes work in 9:16 and 16:9.
import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {C, FONT, TRACK} from '../core/tokens';
import {drawOn, ramp} from '../core/motion';
import {Field, HalfCourtSVG, Hardwood, Logo, Tag} from '../core/primitives';
import {DotMap, MarkerSVG, PLACES, mapProjector} from './art';
import {useDims} from './lib';

const useU = () => {
  const d = useDims();
  return {...d, u: d.short / 1080};
};

/** A: tactical half court (basket up) with horns alignment. */
export const SceneCourt: React.FC = () => {
  const {w, h, u, portrait} = useU();
  const f = useCurrentFrame();
  const CW = portrait ? w * 0.86 : h * 0.62;
  const CH = (CW * 14.6) / 15.6;
  const left = portrait ? (w - CW) / 2 : w * 0.62 - CW / 2, top = portrait ? h * 0.27 : h * 0.2;
  const P = (x: number, y: number) => ({x: left + ((x + 7.8) / 15.6) * CW, y: top + ((y + 0.3) / 14.6) * CH});
  const spots: [number, number, string][] = [[0, 9.2, '1'], [-2.45, 5.8, '4'], [2.45, 5.8, '5'], [-6.4, 1.1, '2'], [6.4, 1.1, '3']];
  const ms = 76 * u;
  return (
    <Field>
      <div style={{position: 'absolute', left: portrait ? 80 * u : 120 * u, top: portrait ? 250 : h * 0.36}}>
        <Tag size={30 * u}>Tactics</Tag>
        <div style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 104 * u, color: C.white, lineHeight: 1, letterSpacing: TRACK.display, marginTop: 6 * u}}>HORNS SET</div>
      </div>
      <HalfCourtSVG opacity={0.5} width={0.06} style={{position: 'absolute', left, top: top - 0.3 * (CH / 14.6), width: CW, height: CH}} />
      {spots.map(([x, y, l], i) => {
        const p = P(x, y);
        const k = ramp(f, 4 + i * 2, 10);
        return (
          <div key={i} style={{position: 'absolute', left: p.x - ms / 2, top: p.y - ms / 2, transform: `scale(${0.6 + 0.4 * k})`, opacity: k}}>
            <MarkerSVG size={ms} label={l} />
          </div>
        );
      })}
    </Field>
  );
};

/** B: typographic statement card. */
export const SceneStatement: React.FC<{lines?: string[]}> = ({lines = ['MORE', 'THAN A', 'GAME']}) => {
  const {u, portrait, w} = useU();
  const f = useCurrentFrame();
  return (
    <Field color={C.navyDeep} vignette={0.25}>
      <AbsoluteFill style={{justifyContent: 'center', paddingLeft: portrait ? 96 * u : w * 0.12}}>
        <div style={{width: 120 * u, height: 8 * u, background: C.gold, marginBottom: 36 * u, transform: `scaleX(${ramp(f, 2, 14)})`, transformOrigin: 'left'}} />
        {lines.map((l, i) => (
          <div key={i} style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 200 * u, lineHeight: 0.9, color: i === lines.length - 1 ? C.gold : C.white, letterSpacing: TRACK.display, opacity: ramp(f, i * 3, 10), transform: `translateY(${(1 - ramp(f, i * 3, 14)) * 30 * u}px)`}}>
            {l}
          </div>
        ))}
      </AbsoluteFill>
    </Field>
  );
};

/** C: hardwood floor with a big number (the 24-second shot clock: a rule, not a stat). */
export const SceneHardwood: React.FC<{num?: string; label?: string}> = ({num = '24', label = 'Second shot clock'}) => {
  const {u} = useU();
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Hardwood seed={5} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 80% 60% at 50% 45%, rgba(0,0,0,0) 40%, rgba(40,20,5,0.35) 100%)'}} />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', flexDirection: 'column'}}>
        <div style={{fontFamily: FONT.impact, fontSize: 560 * u, lineHeight: 0.95, color: C.navy, transform: `scale(${0.96 + 0.04 * ramp(f, 0, 20)})`}}>{num}</div>
        <Tag color={C.navy} size={44 * u} style={{marginTop: 10 * u}}>{label}</Tag>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** D: E2A logo plate (brand moment). */
export const SceneLogo: React.FC = () => {
  const {u} = useU();
  const f = useCurrentFrame();
  return (
    <Field color={C.navy}>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 40 * u}}>
        <Logo h={400 * u} style={{opacity: ramp(f, 0, 12)}} />
        <Tag size={34 * u} style={{opacity: ramp(f, 6, 12)}}>More than a game</Tag>
      </AbsoluteFill>
    </Field>
  );
};

/** E: scoreboard card (SAMPLE DATA, placeholder numbers). */
export const SceneScoreboard: React.FC = () => {
  const {u} = useU();
  const f = useCurrentFrame();
  const row = (team: string, score: string, gold: boolean, i: number) => (
    <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: 760 * u, padding: `${20 * u}px 0`, borderBottom: i === 0 ? `2px solid ${C.hairline}` : undefined, opacity: ramp(f, i * 4, 10)}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 22 * u}}>
        <div style={{width: 12 * u, height: 72 * u, background: gold ? C.gold : C.white}} />
        <span style={{fontFamily: FONT.display, fontWeight: 700, fontSize: 72 * u, color: C.white, letterSpacing: TRACK.caps}}>{team}</span>
      </div>
      <span style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 190 * u, color: gold ? C.gold : C.white, lineHeight: 1}}>{score}</span>
    </div>
  );
  return (
    <Field color={C.navyDeep}>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', flexDirection: 'column'}}>
        <Tag size={32 * u} color={C.mist} style={{marginBottom: 24 * u}}>Final · Round 6</Tag>
        {row('ACADEMY', '78', true, 0)}
        {row('VISITORS', '74', false, 1)}
        <div style={{marginTop: 40 * u, border: `2px solid ${C.gold}`, padding: `${6 * u}px ${16 * u}px`}}>
          <Tag size={24 * u}>Sample data</Tag>
        </div>
      </AbsoluteFill>
    </Field>
  );
};

/** F: stylised dot map, Australia <-> Spain. */
export const SceneMap: React.FC = () => {
  const {w, h, u, portrait} = useU();
  const f = useCurrentFrame();
  const mh = portrait ? h * 0.42 : h * 0.8;
  const top = (h - mh) / 2;
  const {project} = mapProjector(w, mh);
  const a = project(PLACES.madrid.lon, PLACES.madrid.lat), b = project(PLACES.sydney.lon, PLACES.sydney.lat);
  const mx = (a.x + b.x) / 2, my = Math.min(a.y, b.y) - mh * 0.32;
  const d = `M ${a.x} ${a.y} Q ${mx} ${my} ${b.x} ${b.y}`;
  const L = Math.hypot(b.x - a.x, b.y - a.y) * 1.25;
  return (
    <Field>
      <div style={{position: 'absolute', left: 80 * u, top: portrait ? 260 : 60 * u}}>
        <Tag size={30 * u}>The bridge</Tag>
        <div style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 96 * u, color: C.white, lineHeight: 1, marginTop: 6 * u}}>AUSTRALIA — SPAIN</div>
      </div>
      <div style={{position: 'absolute', left: 0, top, width: w, height: mh}}>
        <DotMap w={w} h={mh} highlight={['madrid', 'sydney']}>
          <path d={d} fill="none" stroke={C.gold} strokeWidth={3 * u} strokeDasharray={`${L} ${L}`} strokeDashoffset={drawOn(ramp(f, 4, 30, 'move'), L).strokeDashoffset} />
        </DotMap>
      </div>
    </Field>
  );
};

/** G: white editorial card. */
export const SceneEditorial: React.FC<{lines?: string[]; tag?: string}> = ({lines = ['READ THE', 'HELP', 'DEFENDER'], tag = 'Coaching Lab'}) => {
  const {u, portrait, w} = useU();
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#F4F1EA'}}>
      <AbsoluteFill style={{justifyContent: 'center', paddingLeft: portrait ? 96 * u : w * 0.12}}>
        <Tag color={C.goldDeep} size={32 * u}>{tag}</Tag>
        <div style={{height: 24 * u}} />
        {lines.map((l, i) => (
          <div key={i} style={{fontFamily: FONT.display, fontWeight: 800, fontSize: 150 * u, lineHeight: 0.92, color: C.navy, opacity: ramp(f, i * 3, 10)}}>
            {l}
          </div>
        ))}
        <div style={{width: 160 * u, height: 6 * u, background: C.gold, marginTop: 40 * u, transform: `scaleX(${ramp(f, 6, 14)})`, transformOrigin: 'left'}} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** H: frame from an owned E2A video (court floor; no people, no third-party marks). */
export const SceneReal: React.FC<{variant?: 1 | 2}> = ({variant = 1}) => (
  <AbsoluteFill style={{background: C.ink}}>
    <Img src={staticFile(variant === 2 ? 'mds/demo/real-floor-2.jpg' : 'mds/demo/real-floor.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
  </AbsoluteFill>
);

export const DEMO_SCENES = {
  court: SceneCourt,
  statement: SceneStatement,
  hardwood: SceneHardwood,
  logo: SceneLogo,
  scoreboard: SceneScoreboard,
  map: SceneMap,
  editorial: SceneEditorial,
  real: () => <SceneReal variant={1} />,
  real2: () => <SceneReal variant={2} />,
} as const;
export type DemoSceneId = keyof typeof DEMO_SCENES;
