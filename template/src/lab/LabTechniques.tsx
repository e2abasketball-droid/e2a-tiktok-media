// E2A INNOVATION LAB (2026-12-19) - project B, first group of 5 reusable techniques (cards in
// editing-library/techniques/tec-lab-*.json) + project D white-label tactical explainer (TacticalExplainerDemo).
// Every overlay is anchored to the canonical sampler (no hand-placed coordinates); all timings are parameters.
import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import '../theme';
import {sample} from '../tactical/play.ts';
import type {Play} from '../tactical/play.ts';
import {Board} from './Board';
import type {BrandConfig} from './brandkit';
import {BRANDS, E2A} from './brandkit';
import hornsA from '../../tactical/plays/horns-rp-a-help.json';

const PLAY = hornsA as unknown as Play;
const W = 1080;
const BOARD_Y = 540;

/** maps output time -> play time with an optional freeze (hold) at `freezeAt` for `freezeLen` seconds */
export const timeMap = (sec: number, start: number, freezeAt?: number, freezeLen = 0): {t: number; frozen: number} => {
  const t = start + sec;
  if (freezeAt === undefined || t < freezeAt) return {t, frozen: 0};
  if (t < freezeAt + freezeLen) return {t: freezeAt, frozen: (t - freezeAt) / freezeLen};
  return {t: t - freezeLen, frozen: 0};
};

const dist = (a: number[], b: number[]) => Math.hypot(a[0] - b[0], a[1] - b[1]);
/** nearest defender distance of a player at play time t (used by T05 / T11: the number on screen is measured) */
export const spaceOf = (play: Play, id: string, t: number): number => {
  const f = sample(play, t);
  return Math.min(...play.players.filter((p) => p.team === 'X').map((p) => dist(f.players[id].pos, f.players[p.id].pos)));
};

const Title: React.FC<{text: string; brand: BrandConfig; at: number; y?: number; size?: number}> = ({text, brand, at, y = 150, size = 110}) => {
  // T10 typographic rally: the words rise through a mask and settle (no bounce), one idea, short
  const frame = useCurrentFrame(); const {fps} = useVideoConfig();
  return (
    <div style={{position: 'absolute', top: y, left: 0, width: W, textAlign: 'center', display: 'flex', justifyContent: 'center', gap: 26}}>
      {text.split(' ').map((w, i) => {
        const p = spring({frame: frame - at * fps - i * 3, fps, config: {damping: 200, mass: 0.6}});
        return (
          <div key={i} style={{overflow: 'hidden', height: size * 1.1}}>
            <div style={{fontFamily: brand.display, fontSize: size, lineHeight: 1.1, color: i === text.split(' ').length - 1 ? brand.secondary : brand.ink,
              transform: `translateY(${(1 - p) * size * 1.15}px)`, textTransform: 'uppercase', letterSpacing: 1}}>{w}</div>
          </div>
        );
      })}
    </div>
  );
};

export type TechniqueId = 'T02' | 'T04' | 'T05' | 'T10' | 'T11';
export type TechniqueProps = {technique: TechniqueId; brandId?: string};

const PARAMS = {start: 5.6, freezeAt: 7.4, freezeLen: 1.4, focus: 'X4', open: 'O4', passer: 'O1'};

export const LabTechnique: React.FC<TechniqueProps> = ({technique, brandId = 'E2A'}) => {
  const frame = useCurrentFrame(); const {fps} = useVideoConfig();
  const brand = BRANDS[brandId] ?? E2A;
  const sec = frame / fps;
  const freeze = technique === 'T02' || technique === 'T05' || technique === 'T11';
  const {t, frozen} = timeMap(sec, PARAMS.start, freeze ? PARAMS.freezeAt : undefined, PARAMS.freezeLen);
  const tt = Math.min(t, PLAY.duration);
  const inFreeze = frozen > 0;
  const dimAmt = technique === 'T02' && inFreeze ? Math.min(1, frozen * 4) : 0;
  const measured = spaceOf(PLAY, PARAMS.open, PARAMS.freezeAt);
  return (
    <AbsoluteFill style={{background: brand.primary}}>
      <div style={{position: 'absolute', top: BOARD_Y, left: 0}}>
        <Board play={PLAY} t={tt} size={W} brand={brand} dimExcept={[PARAMS.focus, PARAMS.open, 'O5', PARAMS.passer]} dim={dimAmt}
          under={technique === 'T05' && inFreeze ? ({px, s, f}) => {
            // T05 passing window: corridor from the passer's hands to the receiver, drawn ONLY when no defender is inside it
            const a = f.players[PARAMS.passer].pos, b = f.players[PARAMS.open].pos;
            const n = Math.hypot(b[0] - a[0], b[1] - a[1]); const ux = (b[0] - a[0]) / n, uy = (b[1] - a[1]) / n;
            const w = 0.9; const o = Math.min(1, frozen * 3);
            const pts = [[a[0] - uy * w * 0.4, a[1] + ux * w * 0.4], [b[0] - uy * w, b[1] + ux * w], [b[0] + uy * w, b[1] - ux * w], [a[0] + uy * w * 0.4, a[1] - ux * w * 0.4]]
              .map(([x, y]) => px(x, y).join(',')).join(' ');
            const clear = PLAY.players.filter((p) => p.team === 'X').every((p) => {
              const q = f.players[p.id].pos; const k = ((q[0] - a[0]) * ux + (q[1] - a[1]) * uy);
              if (k < 0 || k > n) return true; return Math.abs((q[0] - a[0]) * uy - (q[1] - a[1]) * ux) > w * 0.6;
            });
            return <polygon points={pts} fill={clear ? brand.secondary : brand.error} opacity={0.32 * o} />;
            void s;
          } : undefined}
          over={({px, s, f}) => {
            const out: React.ReactNode[] = [];
            if (technique === 'T04' || technique === 'T02') {
              // T04 player highlight: ring anchored to the sampled position every frame, under-scaled so it never covers the ball
              const p = f.players[PARAMS.focus].pos; const [x, y] = px(p[0], p[1]);
              const k = interpolate(sec, [0.3, 0.7], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
              out.push(<circle key="ring" cx={x} cy={y} r={0.75 * s * (1.4 - 0.4 * k)} fill="none" stroke={brand.secondary} strokeWidth={6} opacity={k} />);
            }
            if ((technique === 'T05' || technique === 'T11') && inFreeze) {
              const p = f.players[PARAMS.open].pos; const [x, y] = px(p[0], p[1]);
              out.push(<circle key="space" cx={x} cy={y} r={Math.min(measured, 2.2) * s * Math.min(1, frozen * 2.5)} fill="none" stroke={brand.secondary}
                strokeWidth={4} strokeDasharray="14 10" />);
            }
            return out;
          }} />
      </div>
      {technique === 'T10' && <Title text="Watch X4" brand={brand} at={0.2} />}
      {technique === 'T02' && <Title text={inFreeze || sec > PARAMS.freezeAt - PARAMS.start ? 'X4 helps' : 'Horns'} brand={brand} at={inFreeze ? PARAMS.freezeAt - PARAMS.start : 0.1} />}
      {technique === 'T04' && <Title text="Key defender" brand={brand} at={0.1} />}
      {technique === 'T05' && (sec >= PARAMS.freezeAt - PARAMS.start
        ? <Title key="b" text="Window open" brand={brand} at={PARAMS.freezeAt - PARAMS.start} />
        : <Title key="a" text="Find the pass" brand={brand} at={0.1} />)}
      {technique === 'T11' && (() => {
        // T11 counter: the figure is MEASURED on the play (nearest defender to O4 at the freeze), ends exact, holds before leaving
        const p = interpolate(frozen, [0.05, 0.55], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
        const v = inFreeze ? measured * p : 0;
        return inFreeze ? (
          <div style={{position: 'absolute', top: 120, width: W, textAlign: 'center', color: brand.ink}}>
            <div style={{fontFamily: brand.display, fontSize: 190, lineHeight: 1, color: brand.secondary}}>{v.toFixed(1)} m</div>
            <div style={{fontFamily: brand.body, fontSize: 46, fontWeight: 700, marginTop: 10}}>of space for Four</div>
          </div>
        ) : <Title text="How open?" brand={brand} at={0.1} />;
      })()}
    </AbsoluteFill>
  );
};

export const labTechniqueFrames = (id: TechniqueId, fps = 30) =>
  Math.round(fps * ((id === 'T02' || id === 'T05' || id === 'T11') ? 3.4 + PARAMS.freezeLen : id === 'T10' ? 2.4 : 3.6));

// ---------- project D: white-label tactical explainer (same action, any identity) ----------
const Monogram: React.FC<{brand: BrandConfig; size: number}> = ({brand, size}) =>
  brand.logo ? <Img src={staticFile(brand.logo)} style={{width: size, height: 'auto'}} /> : (
    <div style={{width: size, height: size, borderRadius: size / 2, border: `${size * 0.05}px solid ${brand.secondary}`, display: 'grid', placeItems: 'center',
      fontFamily: brand.display, fontSize: size * (brand.short.length > 2 ? 0.3 : 0.4), color: brand.ink, letterSpacing: 2}}>{brand.short}</div>
  );

export const TacticalExplainerDemo: React.FC<{brandId: string}> = ({brandId}) => {
  const frame = useCurrentFrame(); const {fps} = useVideoConfig();
  const brand = BRANDS[brandId] ?? E2A; const sec = frame / fps;
  const INTRO = 1.6;
  const play = Math.max(0, sec - INTRO);
  const {t, frozen} = timeMap(play, 4.2, PARAMS.freezeAt, 1.6);
  const tt = Math.min(t, PLAY.duration);
  const introO = interpolate(sec, [INTRO - 0.35, INTRO], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const inFreeze = frozen > 0;
  const after = t > PARAMS.freezeAt + 0.01 && !inFreeze;
  return (
    <AbsoluteFill style={{background: brand.primary, color: brand.ink}}>
      <div style={{position: 'absolute', top: BOARD_Y, left: 0}}>
        <Board play={PLAY} t={tt} size={W} brand={brand} dimExcept={['X4', 'O4', 'O5', 'O1']} dim={inFreeze ? Math.min(1, frozen * 4) : 0}
          over={({px, s, f}) => {
            const p = f.players.X4.pos; const [x, y] = px(p[0], p[1]);
            const q = f.players.O4.pos; const [x2, y2] = px(q[0], q[1]);
            return <g>
              {sec > INTRO + 1.2 && <circle cx={x} cy={y} r={0.75 * s} fill="none" stroke={brand.secondary} strokeWidth={6} />}
              {inFreeze && <circle cx={x2} cy={y2} r={1.4 * s * Math.min(1, frozen * 3)} fill="none" stroke={brand.secondary} strokeWidth={4} strokeDasharray="14 10" />}
            </g>;
          }} />
      </div>
      <div style={{position: 'absolute', top: 110, left: 70, right: 70, display: 'flex', alignItems: 'center', gap: 28}}>
        <Monogram brand={brand} size={120} />
        <div>
          <div style={{fontFamily: brand.body, fontWeight: 700, fontSize: 34, opacity: 0.8}}>{brand.name}{brand.is_demo ? ' (concept)' : ''}</div>
          <div style={{fontFamily: brand.display, fontSize: 84, lineHeight: 1.05, textTransform: 'uppercase'}}>
            {inFreeze ? <span>X4 helps. <span style={{color: brand.secondary}}>Four is open.</span></span> : after ? <span style={{color: brand.secondary}}>Kick it out.</span> : 'Horns: watch X4'}
          </div>
        </div>
      </div>
      {brand.producer_credit && (
        <div style={{position: 'absolute', bottom: 70, width: W, textAlign: 'center', fontFamily: brand.body, fontSize: 26, opacity: 0.6}}>
          Concept demo, not a real club · Produced by E2A Studio
        </div>
      )}
      {introO > 0 && (
        <AbsoluteFill style={{background: brand.primary, opacity: introO, display: 'grid', placeItems: 'center'}}>
          <div style={{textAlign: 'center'}}>
            <div style={{display: 'flex', justifyContent: 'center'}}><Monogram brand={brand} size={300} /></div>
            <div style={{fontFamily: brand.display, fontSize: 96, marginTop: 40, textTransform: 'uppercase'}}>{brand.name}</div>
            <div style={{fontFamily: brand.body, fontSize: 36, fontWeight: 600, color: brand.secondary, marginTop: 8}}>Tactical explainer</div>
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
export const TACTICAL_DEMO_FRAMES = 30 * 9;
