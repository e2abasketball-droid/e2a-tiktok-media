// E2A MG2: BROADCAST graphics (sports lower thirds, compact score bug) + tasteful deterministic PARTICLES.
// Particles use a seeded PRNG (core2 rng): the same seed gives the same frame in every render (no Math.random()).
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {MG, SAFE, SHADOW, durationOf, inOut, prog, useT} from '../mg/core';
import {clockText, ptAt, rng, scoreAt} from './core2';
import type {Pt, Track} from './core2';

// ---------------------------------------------------------------------------------------------- 26 sports lower third
export type LowerThirdVariant = 'topic' | 'coach' | 'quote';
export type SportsLowerThirdProps = {variant?: LowerThirdVariant; kicker?: string; title: string; sub?: string; y?: number; duration?: number};
/** <SportsLowerThird variant="topic" kicker="KEY CONCEPT" title="WEAK-SIDE TAG" sub="Who helps the helper"/> : broadcast slab with an
 *  angled gold edge; the slab wipes in, text rises through a mask, a gold rule sweeps under the title. topic = gold kicker chip,
 *  coach = name + role, quote = italic line between quote marks. (PlayerLowerThird in ../mg/documentary stays for player IDs.) */
export const SportsLowerThird: React.FC<SportsLowerThirdProps> = ({variant = 'topic', kicker, title, sub, y = 1130, duration = 2.6}) => {
  const t = useT();
  const a = inOut(t, duration, 0.05, 0.3);
  const s = prog(t, 0, 0.4);
  const tx = prog(t, 0.2, 0.55);
  const rule = prog(t, 0.45, 0.9);
  const W = SAFE.right - SAFE.left;
  const quote = variant === 'quote';
  return (
    <AbsoluteFill style={{opacity: a}}>
      <div style={{position: 'absolute', left: SAFE.left, top: y, width: W, clipPath: `polygon(0 0, ${s * 100}% 0, calc(${s * 100}% - 40px) 100%, 0 100%)`}}>
        <div style={{background: 'linear-gradient(90deg, rgba(11,28,61,0.96), rgba(11,28,61,0.86))', padding: '26px 60px 30px 34px', borderLeft: `12px solid ${MG.gold}`}}>
          {kicker ? (
            <div style={{overflow: 'hidden', height: 44}}>
              <div style={{transform: `translateY(${(1 - tx) * 44}px)`}}>
                {variant === 'topic'
                  ? <span style={{fontFamily: MG.body, fontWeight: 900, fontSize: 28, letterSpacing: 5, color: MG.navy, background: MG.gold, padding: '3px 12px', borderRadius: 6}}>{kicker}</span>
                  : <span style={{fontFamily: MG.body, fontWeight: 900, fontSize: 30, letterSpacing: 5, color: MG.gold}}>{kicker}</span>}
              </div>
            </div>
          ) : null}
          <div style={{overflow: 'hidden', marginTop: 8}}>
            <div style={{transform: `translateY(${(1 - tx) * 110}px)`, fontFamily: quote ? MG.body : MG.display, fontStyle: quote ? 'italic' : 'normal', fontWeight: quote ? 800 : 400,
              fontSize: quote ? 50 : 84, lineHeight: 1.1, color: MG.white}}>{quote ? `“${title}”` : title}</div>
          </div>
          <div style={{height: 6, width: `${rule * 60}%`, background: MG.gold, marginTop: 10, borderRadius: 3}} />
          {sub ? <div style={{fontFamily: MG.body, fontWeight: 700, fontSize: 34, color: MG.muted, marginTop: 12, opacity: prog(t, 0.55, 0.85)}}>{sub}</div> : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};
export const sportsLowerThirdDuration = (p: {duration?: number}, fps = 30) => durationOf(p, 2.6, fps);

// ---------------------------------------------------------------------------------------------- 27 score bug
export type BugTeam = {abbr: string; score: number; events?: {t: number; pts: number}[]; accent?: boolean};
export type ScoreBugProps = {home: BugTeam; away: BugTeam; period?: string; clock?: number; running?: boolean; shotClock?: number; possession?: 'home' | 'away'; x?: number; y?: number; duration?: number};
/** <ScoreBug home={{abbr:'E2A', score:62, events:[{t:1.2, pts:3}], accent:true}} away={{abbr:'OPP', score:60}} period="Q4" clock={58.4}/> :
 *  compact broadcast bug (top-left, inside the safe area): team abbreviations, scores that roll up on each event (+3 flash),
 *  period, game clock counting down (ss.s under a minute), optional shot clock and possession arrow. Demo values only: never
 *  show a real score you have not verified. (pro/graphics Scoreboard stays as the big full-screen score card.) */
export const ScoreBug: React.FC<ScoreBugProps> = ({home, away, period = 'Q4', clock = 58.4, running = true, shotClock, possession, x = SAFE.left, y = SAFE.top + 10, duration = 2.6}) => {
  const t = useT();
  const a = inOut(t, duration, 0.2, 0.25);
  const c = running ? clock - t : clock;
  const sc = shotClock !== undefined ? Math.max(0, (running ? shotClock - t : shotClock)) : undefined;
  const row = (tm: BugTeam, side: 'home' | 'away') => {
    const v = scoreAt(tm.score, tm.events ?? [], t);
    const last = (tm.events ?? []).filter((e) => t >= e.t).pop();
    const age = last ? t - last.t : 9;
    const flash = age < 0.8 ? 1 - age / 0.8 : 0;
    const roll = age < 0.25 ? age / 0.25 : 1;
    return (
      <div style={{display: 'flex', alignItems: 'center', height: 64, background: flash ? `rgba(201,162,77,${0.35 * flash})` : 'transparent'}}>
        <div style={{width: 10, height: 64, background: tm.accent ? MG.gold : MG.white}} />
        <div style={{width: 120, paddingLeft: 16, fontFamily: MG.body, fontWeight: 900, fontSize: 34, letterSpacing: 2, color: MG.white}}>{tm.abbr}</div>
        <div style={{width: 22, fontSize: 24, color: MG.gold}}>{possession === side ? '◀' : ''}</div>
        <div style={{width: 96, height: 64, overflow: 'hidden', textAlign: 'right', paddingRight: 16}}>
          <div style={{fontFamily: MG.display, fontSize: 50, lineHeight: '64px', color: tm.accent ? MG.gold : MG.white, transform: `translateY(${(1 - roll) * 40}px)`}}>{v}</div>
        </div>
        {flash > 0 && last ? <div style={{position: 'absolute', left: 290, fontFamily: MG.display, fontSize: 40, color: MG.gold, opacity: flash, textShadow: SHADOW}}>+{last.pts}</div> : null}
      </div>
    );
  };
  return (
    <AbsoluteFill style={{opacity: a}}>
      <div style={{position: 'absolute', left: x, top: y, transform: `translateY(${(1 - prog(t, 0, 0.35)) * -30}px)`, display: 'flex', borderRadius: 12, overflow: 'hidden',
        boxShadow: '0 8px 24px rgba(0,0,0,.4)', background: 'rgba(11,28,61,0.94)'}}>
        <div style={{position: 'relative'}}>
          {row(home, 'home')}
          <div style={{height: 2, background: 'rgba(255,255,255,0.15)'}} />
          {row(away, 'away')}
        </div>
        <div style={{width: 150, background: MG.navyDeep, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 2}}>
          <div style={{fontFamily: MG.body, fontWeight: 900, fontSize: 28, letterSpacing: 3, color: MG.gold}}>{period}</div>
          <div style={{fontFamily: MG.display, fontSize: 44, color: MG.white}}>{clockText(c)}</div>
          {sc !== undefined ? <div style={{fontFamily: MG.body, fontWeight: 900, fontSize: 26, color: sc < 5 ? MG.goldLight : MG.muted}}>{Math.ceil(sc)}</div> : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};
export const scoreBugDuration = (p: {duration?: number}, fps = 30) => durationOf(p, 2.6, fps);

// ---------------------------------------------------------------------------------------------- 28 particle field
export type ParticleFieldProps = {kind?: 'dust' | 'embers'; count?: number; seed?: number; area?: {x: number; y: number; w: number; h: number}; color?: string; opacity?: number; duration?: number};
/** deterministic particle states at time t (pure, tested) */
export const particleField = (t: number, count: number, seed: number, area: {x: number; y: number; w: number; h: number}, kind: 'dust' | 'embers') => {
  const r = rng(seed);
  return Array.from({length: count}, () => {
    const x0 = r(), y0 = r(), z = 0.3 + 0.7 * r(), ph = r() * Math.PI * 2, sp = 0.4 + r();
    const vy = kind === 'embers' ? -0.05 * sp : -0.012 * sp; // area heights per second
    const yy = (((y0 + vy * t) % 1) + 1) % 1;
    const xx = x0 + 0.015 * Math.sin(t * 0.8 * sp + ph);
    return {x: area.x + xx * area.w, y: area.y + yy * area.h, z, a: 0.5 + 0.5 * Math.sin(t * 1.3 * sp + ph)};
  });
};
/** <ParticleField kind="dust"/> : slow dust motes in the light (or rising embers) with depth (size, blur, opacity by z). Ambient only:
 *  keep it behind text, opacity <= 0.6, never over a tactical read. */
export const ParticleField: React.FC<ParticleFieldProps> = ({kind = 'dust', count = 46, seed = 7, area = {x: 0, y: 0, w: 1080, h: 1920}, color, opacity = 0.55, duration = 2.6}) => {
  const t = useT();
  const a = inOut(t, duration, 0.5, 0.5) * opacity;
  const col = color ?? (kind === 'embers' ? MG.goldLight : '#FFF4DC');
  const ps = particleField(t, count, seed, area, kind);
  return (
    <AbsoluteFill style={{opacity: a, pointerEvents: 'none'}}>
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
        <defs><filter id="pfBlur"><feGaussianBlur stdDeviation="2.2" /></filter></defs>
        {ps.map((p, i) => (
          <circle key={i} cx={p.x} cy={p.y} r={(kind === 'embers' ? 3.5 : 2.6) + 5 * p.z} fill={col} opacity={(0.25 + 0.75 * p.a) * p.z} filter={p.z < 0.55 ? 'url(#pfBlur)' : undefined} />
        ))}
      </svg>
    </AbsoluteFill>
  );
};
export const particleFieldDuration = (p: {duration?: number}, fps = 30) => durationOf(p, 2.6, fps);

// ---------------------------------------------------------------------------------------------- 29 particle burst
export type ParticleBurstProps = {at: Track; time?: number; count?: number; seed?: number; spread?: number; color?: string; life?: number; duration?: number};
/** deterministic spark positions at age (s) after the burst (pure, tested): radial velocity, drag, gravity */
export const burstSparks = (age: number, count: number, seed: number, spread: number) => {
  const r = rng(seed);
  return Array.from({length: count}, (_, i) => {
    const ang = (i / count) * Math.PI * 2 + (r() - 0.5) * 0.5, v = spread * (0.55 + 0.45 * r()), len = 10 + 18 * r();
    const d = v * (1 - Math.exp(-age * 4)); // drag-limited travel (px)
    const g = 260 * age * age; // gravity (px)
    return {x: Math.cos(ang) * d, y: Math.sin(ang) * d + g, ang, len};
  });
};
/** <ParticleBurst at={rimPx} time={1.2}/> : one short gold spark burst (make, key word, reveal). 20-30 sparks, 0.7 s, then gone. */
export const ParticleBurst: React.FC<ParticleBurstProps> = ({at, time = 0.3, count = 26, seed = 3, spread = 260, color = MG.gold, life = 0.75}) => {
  const t = useT();
  const age = t - time;
  if (age < 0 || age > life) return null;
  const c: Pt = ptAt(at, time);
  const fade = 1 - age / life;
  const ps = burstSparks(age, count, seed, spread);
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <svg width="100%" height="100%" style={{position: 'absolute', inset: 0}}>
        <circle cx={c[0]} cy={c[1]} r={20 + 120 * (1 - fade)} fill="none" stroke={color} strokeWidth={6 * fade} opacity={fade} />
        {ps.map((p, i) => (
          <line key={i} x1={c[0] + p.x} y1={c[1] + p.y} x2={c[0] + p.x - Math.cos(p.ang) * p.len * fade} y2={c[1] + p.y - Math.sin(p.ang) * p.len * fade}
            stroke={i % 4 === 0 ? MG.white : color} strokeWidth={5} strokeLinecap="round" opacity={fade} />
        ))}
      </svg>
    </AbsoluteFill>
  );
};
export const particleBurstDuration = (p: {duration?: number}, fps = 30) => durationOf(p, 1.0, fps);
