// E2A MG2: SPORTS + CINEMATIC + REAL<->ANIMATION transitions. `a` and `b` are any nodes (video, 3D plate, board, photo).
// Each transition shows only one of a/b outside its window (no double render cost before/after the cut window).
import React from 'react';
import {AbsoluteFill, useVideoConfig} from 'remotion';
import {MG, SHADOW, durationOf, lerp, prog, useT} from '../mg/core';
import type {Pt} from './core2';

/** transition progress 0..1 (smoothstep) */
export const tk = (t: number, at: number, len: number) => { const x = Math.max(0, Math.min(1, (t - at) / Math.max(1e-6, len))); return x * x * (3 - 2 * x); };

// ---------------------------------------------------------------------------------------------- 21 streak wipe (sports)
export type StreakWipeProps = {a: React.ReactNode; b: React.ReactNode; at?: number; len?: number; angle?: number; duration?: number};
/** <StreakWipe a={<A/>} b={<B/>}/> : three slanted bands (gold, navy, white hairline) whip across the frame with speed lines; B is revealed
 *  behind the last band. Broadcast "replay" energy, 0.45 s. */
export const StreakWipe: React.FC<StreakWipeProps> = ({a, b, at = 1.0, len = 0.45, angle = 18}) => {
  const t = useT();
  const {width, height} = useVideoConfig();
  const k = tk(t, at, len);
  if (k <= 0) return <AbsoluteFill>{a}</AbsoluteFill>;
  if (k >= 1) return <AbsoluteFill>{b}</AbsoluteFill>;
  const slant = Math.tan((angle * Math.PI) / 180) * height;
  const span = width + slant + 600;
  const x = -slant - 300 + span * k; // leading edge
  const band = (off: number, w: number, fill: string, key: string) => (
    <polygon key={key} points={`${x - off},0 ${x - off - w},0 ${x - off - w - slant},${height} ${x - off - slant},${height}`} fill={fill} />
  );
  const rev = x - 260; // B visible left of the last band
  return (
    <AbsoluteFill>
      <AbsoluteFill>{a}</AbsoluteFill>
      <AbsoluteFill style={{clipPath: `polygon(0 0, ${rev}px 0, ${rev - slant}px ${height}px, 0 ${height}px)`}}>{b}</AbsoluteFill>
      <svg width={width} height={height} style={{position: 'absolute', inset: 0}}>
        {band(0, 120, MG.gold, 'g')}
        {band(120, 130, MG.navy, 'n')}
        {band(250, 10, MG.white, 'w')}
        {Array.from({length: 9}, (_, i) => {
          const yy = 200 + i * 180, l = 220 + ((i * 97) % 160);
          return <line key={i} x1={x + 40 - (yy / height) * slant} y1={yy} x2={x + 40 + l - (yy / height) * slant} y2={yy} stroke={MG.white} strokeWidth={4} opacity={0.5} />;
        })}
      </svg>
    </AbsoluteFill>
  );
};
export const streakWipeDuration = (p: {duration?: number}, fps = 30) => durationOf(p, 2.0, fps);

// ---------------------------------------------------------------------------------------------- 22 chevron wipe (sports)
export type ChevronWipeProps = {a: React.ReactNode; b: React.ReactNode; at?: number; len?: number; dir?: 'up' | 'right'; duration?: number};
/** <ChevronWipe a={<A/>} b={<B/>} dir="up"/> : stacked E2A chevrons (navy, gold, white) push through the frame, B is revealed inside the
 *  last chevron. dir "up" = towards the basket in basket-up formations (attack direction). */
export const ChevronWipe: React.FC<ChevronWipeProps> = ({a, b, at = 1.0, len = 0.6, dir = 'up'}) => {
  const t = useT();
  const {width: W, height: H} = useVideoConfig();
  const k = tk(t, at, len);
  if (k <= 0) return <AbsoluteFill>{a}</AbsoluteFill>;
  if (k >= 1) return <AbsoluteFill>{b}</AbsoluteFill>;
  const D = dir === 'up' ? H : W, X = dir === 'up' ? W : H;
  const depth = X * 0.45; // chevron point depth
  const travel = D + depth + 500;
  const lead = D + depth - travel * k; // apex position along the travel axis (for 'up' measured from the top)
  const chev = (off: number) => {
    const p = lead + off;
    const pts: Pt[] = dir === 'up'
      ? [[0, p + depth], [W / 2, p], [W, p + depth], [W, H + depth + 600], [0, H + depth + 600]]
      : [[W - p - depth, 0], [W - p, H / 2], [W - p - depth, H], [-depth - 600, H], [-depth - 600, 0]];
    return pts.map((q) => `${q[0]}px ${q[1]}px`).join(', ');
  };
  const poly = (off: number) => chev(off).split(', ').map((s) => s.replace(/px/g, '').replace(' ', ',')).join(' ');
  return (
    <AbsoluteFill>
      <AbsoluteFill>{a}</AbsoluteFill>
      <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
        <polygon points={poly(0)} fill={MG.navy} />
        <polygon points={poly(90)} fill={MG.gold} />
        <polygon points={poly(170)} fill={MG.white} />
      </svg>
      <AbsoluteFill style={{clipPath: `polygon(${chev(190)})`}}>{b}</AbsoluteFill>
    </AbsoluteFill>
  );
};
export const chevronWipeDuration = (p: {duration?: number}, fps = 30) => durationOf(p, 2.0, fps);

// ---------------------------------------------------------------------------------------------- 23 bloom dissolve (cinematic)
export type BloomDissolveProps = {a: React.ReactNode; b: React.ReactNode; at?: number; len?: number; warmth?: number; duration?: number};
/** <BloomDissolve a={<A/>} b={<B/>}/> : cinematic dissolve: A blurs and over-exposes into a warm gold-white bloom, B resolves out of the
 *  blur. Use between chapters / documentary beats, not inside a tactical explanation. */
export const BloomDissolve: React.FC<BloomDissolveProps> = ({a, b, at = 1.0, len = 0.8, warmth = 0.6}) => {
  const t = useT();
  const k = tk(t, at, len);
  if (k <= 0) return <AbsoluteFill>{a}</AbsoluteFill>;
  if (k >= 1) return <AbsoluteFill>{b}</AbsoluteFill>;
  const peak = 1 - Math.abs(k - 0.5) * 2; // 0 -> 1 -> 0
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{filter: `blur(${14 * Math.min(1, k * 2)}px) brightness(${1 + 0.8 * Math.min(1, k * 2)})`, opacity: 1 - Math.max(0, (k - 0.4) / 0.3)}}>{a}</AbsoluteFill>
      <AbsoluteFill style={{filter: `blur(${14 * Math.min(1, (1 - k) * 2)}px) brightness(${1 + 0.8 * Math.min(1, (1 - k) * 2)})`, opacity: Math.min(1, Math.max(0, (k - 0.3) / 0.3))}}>{b}</AbsoluteFill>
      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 45%, rgba(255,246,225,${0.85 * peak}) 0%, rgba(230,195,116,${0.55 * peak * warmth}) 45%, rgba(169,132,47,${0.25 * peak * warmth}) 100%)`, mixBlendMode: 'screen'}} />
    </AbsoluteFill>
  );
};
export const bloomDissolveDuration = (p: {duration?: number}, fps = 30) => durationOf(p, 2.4, fps);

// ---------------------------------------------------------------------------------------------- 24 letterbox slit (cinematic)
export type LetterboxSlitProps = {a: React.ReactNode; b: React.ReactNode; at?: number; len?: number; title?: string; duration?: number};
/** <LetterboxSlit a={<A/>} b={<B/>} title="CHAPTER 2"/> : black bars close to a thin gold slit (optional title in the slit), then open
 *  on B. Film-chapter cut. */
export const LetterboxSlit: React.FC<LetterboxSlitProps> = ({a, b, at = 0.8, len = 1.0, title}) => {
  const t = useT();
  const {height: H} = useVideoConfig();
  const k = tk(t, at, len);
  if (k <= 0) return <AbsoluteFill>{a}</AbsoluteFill>;
  if (k >= 1) return <AbsoluteFill>{b}</AbsoluteFill>;
  const close = k < 0.5 ? (k / 0.5) : (1 - k) / 0.5; // 0 -> 1 -> 0
  const e = close * close * (3 - 2 * close);
  const gap = lerp(H / 2, 6, e);
  return (
    <AbsoluteFill>
      <AbsoluteFill>{k < 0.5 ? a : b}</AbsoluteFill>
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: H / 2 - gap, background: '#000'}} />
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: H / 2 - gap, background: '#000'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: H / 2 - 2, height: 4, background: MG.gold, opacity: e}} />
      {title ? <div style={{position: 'absolute', left: 0, right: 0, top: H / 2 - 110, textAlign: 'center', fontFamily: MG.display, fontSize: 76, letterSpacing: 10,
        color: MG.white, opacity: Math.max(0, (e - 0.7) / 0.3), textShadow: SHADOW}}>{title}</div> : null}
    </AbsoluteFill>
  );
};
export const letterboxSlitDuration = (p: {duration?: number}, fps = 30) => durationOf(p, 2.6, fps);

// ---------------------------------------------------------------------------------------------- 25 real video <-> animation
export type AnchorPair = {real: Pt; anim: Pt; label?: string};
export type RealToAnimationProps = {real: React.ReactNode; anim: React.ReactNode; at?: number; len?: number; dir?: 'toAnim' | 'toReal'; anchors?: AnchorPair[]; tag?: string; duration?: number};
/** <RealToAnimation real={<Footage/>} anim={<Board/>} anchors={[{real:[400,900], anim:[420,880]}]}/> : the bridge between a real clip and
 *  its tactical animation. Tracking rings LOCK ON the players in the real clip, a scan line sweeps up the court turning the frame into
 *  the animation (thin blueprint grid at the seam), and the rings glide from their real positions to the animated ones, so the viewer
 *  keeps track of WHO is who across the change. dir "toReal" goes back to the footage. */
export const RealToAnimation: React.FC<RealToAnimationProps> = ({real, anim, at = 0.9, len = 0.9, dir = 'toAnim', anchors = [], tag}) => {
  const t = useT();
  const {width: W, height: H} = useVideoConfig();
  const lock = prog(t, Math.max(0, at - 0.5), at);
  const k = tk(t, at, len);
  const from = dir === 'toAnim' ? real : anim, to = dir === 'toAnim' ? anim : real;
  const y = H * (1 - k); // scan line moves up
  const after = prog(t, at + len, at + len + 0.5);
  const showRings = lock > 0 && after < 1;
  return (
    <AbsoluteFill>
      <AbsoluteFill>{k < 1 ? from : to}</AbsoluteFill>
      {k > 0 && k < 1 ? (
        <>
          <AbsoluteFill style={{clipPath: `polygon(0 ${y}px, ${W}px ${y}px, ${W}px ${H}px, 0 ${H}px)`}}>{to}</AbsoluteFill>
          <AbsoluteFill style={{clipPath: `polygon(0 ${y}px, ${W}px ${y}px, ${W}px ${Math.min(H, y + 220)}px, 0 ${Math.min(H, y + 220)}px)`,
            backgroundImage: `linear-gradient(rgba(201,162,77,0.45) 2px, transparent 2px), linear-gradient(90deg, rgba(201,162,77,0.45) 2px, transparent 2px)`,
            backgroundSize: '54px 54px'}} />
          <div style={{position: 'absolute', left: 0, right: 0, top: y - 3, height: 6, background: MG.gold, boxShadow: `0 0 30px 6px ${MG.goldLight}`}} />
        </>
      ) : null}
      {showRings ? (
        <svg width={W} height={H} style={{position: 'absolute', inset: 0, opacity: lock * (1 - after)}}>
          {anchors.map((p, i) => {
            const s = dir === 'toAnim' ? p.real : p.anim, e = dir === 'toAnim' ? p.anim : p.real;
            const q: Pt = [lerp(s[0], e[0], k), lerp(s[1], e[1], k)];
            const r = 56 + 30 * (1 - lock);
            return (
              <g key={i}>
                <circle cx={q[0]} cy={q[1]} r={r} fill="none" stroke={MG.gold} strokeWidth={6} />
                {[0, 1, 2, 3].map((j) => { const g = (j * Math.PI) / 2; return <line key={j} x1={q[0] + Math.cos(g) * (r - 14)} y1={q[1] + Math.sin(g) * (r - 14)} x2={q[0] + Math.cos(g) * (r + 16)} y2={q[1] + Math.sin(g) * (r + 16)} stroke={MG.gold} strokeWidth={5} />; })}
                {p.label ? <text x={q[0]} y={q[1] - r - 16} textAnchor="middle" fontFamily={MG.body} fontWeight={900} fontSize={32} fill={MG.white} style={{paintOrder: 'stroke'}} stroke={MG.navy} strokeWidth={6}>{p.label}</text> : null}
              </g>
            );
          })}
        </svg>
      ) : null}
      <div style={{position: 'absolute', top: 240, left: 60, fontFamily: MG.body, fontWeight: 900, fontSize: 30, letterSpacing: 5, color: MG.navy, background: MG.gold,
        padding: '6px 14px', borderRadius: 8, opacity: lock * (1 - k)}}>{tag ?? (dir === 'toAnim' ? 'REAL → BOARD' : 'BOARD → REAL')}</div>
    </AbsoluteFill>
  );
};
export const realToAnimationDuration = (p: {duration?: number}, fps = 30) => durationOf(p, 2.6, fps);
