// E2A MG library: TRANSITIONS + time effects. `a` / `b` are any React nodes (video, 3D plate, board, photo).
// No automatic zooms: transitions move/mask; only the type transition scales TEXT, never footage.
import React from 'react';
import {AbsoluteFill, Freeze, useCurrentFrame, useVideoConfig} from 'remotion';
import {MG, SAFE, SHADOW, clamp01, durationOf, inOut, lerp, prog, useT} from './core';
import type {Pt} from './tactical';

// ---------------------------------------------------------------------------------------------- 15 match cut helper
export type MatchCutProps = {a: React.ReactNode; b: React.ReactNode; cutAt?: number; anchorA: Pt; anchorB: Pt; settle?: number; flash?: boolean; duration?: number};
/** offset that puts B's anchor on A's anchor (px). Use it to plan a match cut between two shots. */
export const matchOffset = (anchorA: Pt, anchorB: Pt): Pt => [anchorA[0] - anchorB[0], anchorA[1] - anchorB[1]];
/** <MatchCut a={<ShotA/>} b={<ShotB/>} cutAt={1.2} anchorA={[540,900]} anchorB={[600,1000]}/> : hard cut where B starts translated so its
 *  anchor (ball, rim, player) sits exactly where A's was, then eases to its own framing over `settle` s (translation only, no zoom). */
export const MatchCut: React.FC<MatchCutProps> = ({a, b, cutAt = 1.2, anchorA, anchorB, settle = 0.45, flash = false}) => {
  const t = useT();
  if (t < cutAt) return <AbsoluteFill>{a}</AbsoluteFill>;
  const k = prog(t, cutAt, cutAt + settle, (x) => 1 - Math.pow(1 - x, 3));
  const [dx, dy] = matchOffset(anchorA, anchorB);
  const fl = flash ? 1 - clamp01((t - cutAt) / 0.1) : 0;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{transform: `translate(${dx * (1 - k)}px, ${dy * (1 - k)}px)`}}>{b}</AbsoluteFill>
      {fl > 0 ? <AbsoluteFill style={{background: MG.white, opacity: 0.6 * fl}} /> : null}
    </AbsoluteFill>
  );
};
export const matchCutDuration = (p: {duration?: number}, fps = 30) => durationOf(p, 2.5, fps);

// ---------------------------------------------------------------------------------------------- 16 court-line wipe
export type CourtLineWipeProps = {a: React.ReactNode; b: React.ReactNode; at?: number; wipe?: number; origin?: Pt; duration?: number};
/** <CourtLineWipe a={<A/>} b={<B/>} origin={[540,1500]}/> : B is revealed inside a growing three-point-arc ring centred on the hoop
 *  (`origin`, px). The edge is a gold court line with a thin white inner line. */
export const CourtLineWipe: React.FC<CourtLineWipeProps> = ({a, b, at = 0.8, wipe = 0.75, origin = [540, 1500]}) => {
  const t = useT();
  const {width, height} = useVideoConfig();
  const maxR = Math.max(...[[0, 0], [width, 0], [0, height], [width, height]].map(([x, y]) => Math.hypot(x - origin[0], y - origin[1])));
  const k = prog(t, at, at + wipe, (x) => x * x * (3 - 2 * x));
  const r = maxR * k;
  return (
    <AbsoluteFill>
      <AbsoluteFill>{a}</AbsoluteFill>
      {k > 0 ? <AbsoluteFill style={{clipPath: `circle(${r}px at ${origin[0]}px ${origin[1]}px)`}}>{b}</AbsoluteFill> : null}
      {k > 0 && k < 1 ? (
        <svg width={width} height={height} style={{position: 'absolute', inset: 0}}>
          <circle cx={origin[0]} cy={origin[1]} r={r} fill="none" stroke={MG.gold} strokeWidth={14} />
          <circle cx={origin[0]} cy={origin[1]} r={Math.max(0, r - 16)} fill="none" stroke={MG.white} strokeWidth={3} opacity={0.8} />
        </svg>
      ) : null}
    </AbsoluteFill>
  );
};
export const courtLineWipeDuration = (p: {duration?: number}, fps = 30) => durationOf(p, 2.5, fps);

// ---------------------------------------------------------------------------------------------- 17 typography transition
export type TypeTransitionProps = {a: React.ReactNode; b: React.ReactNode; word?: string; at?: number; zoom?: number; size?: number; duration?: number};
/** <TypeTransition a={<A/>} b={<B/>} word="READ"/> : a big Anton word lands on A, then B appears INSIDE the letters while the word grows
 *  through the frame (text scales, never the footage). */
export const TypeTransition: React.FC<TypeTransitionProps> = ({a, b, word = 'READ', at = 0.5, zoom = 0.7, size = 300}) => {
  const t = useT();
  const {width, height} = useVideoConfig();
  const id = 'mgtt' + React.useId().replace(/[^a-zA-Z0-9]/g, '');
  const land = prog(t, at, at + 0.3);
  const z = prog(t, at + 0.45, at + 0.45 + zoom, (x) => x * x * x);
  const scale = lerp(1, 45, z);
  const cx = width / 2, cy = height / 2;
  const textEl = (fill?: string) => (
    <text x={cx} y={cy + size * 0.36} textAnchor="middle" fontFamily={MG.display} fontSize={size} fill={fill}
      transform={`translate(${cx} ${cy}) scale(${scale}) translate(${-cx} ${-cy})`}>{word}</text>
  );
  if (z >= 1) return <AbsoluteFill>{b}</AbsoluteFill>;
  return (
    <AbsoluteFill>
      <AbsoluteFill>{a}</AbsoluteFill>
      {land > 0 ? <AbsoluteFill style={{background: MG.navyDeep, opacity: 0.55 * land}} /> : null}
      <svg width={width} height={height} style={{position: 'absolute', inset: 0}}>
        <defs><clipPath id={id} clipPathUnits="userSpaceOnUse">{textEl()}</clipPath></defs>
        {z <= 0 && land > 0 ? <g opacity={land}>{textEl(MG.white)}</g> : null}
      </svg>
      {z > 0 ? <AbsoluteFill style={{clipPath: `url(#${id})`}}>{b}</AbsoluteFill> : null}
    </AbsoluteFill>
  );
};
export const typeTransitionDuration = (p: {duration?: number}, fps = 30) => durationOf(p, 2.5, fps);

// ---------------------------------------------------------------------------------------------- 18 slow-motion reveal ramp
export type SlowMoRampProps = {children?: React.ReactNode; rampAt?: number; rate?: number; rampIn?: number; slowFor?: number; rampOut?: number; badge?: boolean; duration?: number};
/** speed (x real time) at output time s */
export const rampSpeed = (s: number, p: Required<Omit<SlowMoRampProps, 'children' | 'badge' | 'duration'>>) => {
  const {rampAt, rate, rampIn, slowFor, rampOut} = p;
  if (s < rampAt) return 1;
  if (s < rampAt + rampIn) return lerp(1, rate, (s - rampAt) / rampIn);
  if (s < rampAt + rampIn + slowFor) return rate;
  if (s < rampAt + rampIn + slowFor + rampOut) return lerp(rate, 1, (s - rampAt - rampIn - slowFor) / rampOut);
  return 1;
};
/** <SlowMoRamp rampAt={0.8} rate={0.3}><MyPlate/></SlowMoRamp> : time-remaps the children (speed ramp 1x -> rate -> 1x via <Freeze>)
 *  for the reveal moment; optional small "SLOW MOTION" badge. Works on Remotion content and <OffthreadVideo>. */
export const SlowMoRamp: React.FC<SlowMoRampProps> = ({children, rampAt = 0.8, rate = 0.3, rampIn = 0.25, slowFor = 1.0, rampOut = 0.25, badge = true}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const P = {rampAt, rate, rampIn, slowFor, rampOut};
  let src = 0;
  for (let i = 0; i < f; i++) src += rampSpeed(i / fps, P);
  const s = f / fps;
  const slow = clamp01((1 - rampSpeed(s, P)) / Math.max(1e-6, 1 - rate));
  return (
    <AbsoluteFill>
      <Freeze frame={Math.round(src)}>{children}</Freeze>
      <AbsoluteFill style={{boxShadow: `inset 0 0 220px rgba(6,15,34,${0.6 * slow})`}} />
      {badge ? <div style={{position: 'absolute', right: 1080 - SAFE.right + 10, top: SAFE.top + 30, fontFamily: MG.body, fontWeight: 900, fontSize: 28, letterSpacing: 5,
        color: MG.white, textShadow: SHADOW, opacity: slow}}>SLOW MOTION · {rate}×</div> : null}
    </AbsoluteFill>
  );
};
/** output length for a given source length (frames): solves the ramp numerically */
export const slowMoRampDuration = (p: SlowMoRampProps & {sourceSeconds: number}, fps = 30) => {
  const P = {rampAt: p.rampAt ?? 0.8, rate: p.rate ?? 0.3, rampIn: p.rampIn ?? 0.25, slowFor: p.slowFor ?? 1.0, rampOut: p.rampOut ?? 0.25};
  let src = 0, f = 0;
  while (src < p.sourceSeconds * fps && f < 100000) { src += rampSpeed(f / fps, P); f++; }
  return f;
};

// ---------------------------------------------------------------------------------------------- 19 replay / real-time badge
export type ReplayMode = 'replay' | 'realtime' | 'live';
export type ReplayBadgeProps = {mode?: ReplayMode; label?: string; sweep?: boolean; duration?: number};
/** <ReplayBadge mode="replay"/> : broadcast-style badge top-left in the safe zone. 'replay' adds a short rewind sweep on entry;
 *  'realtime' = gold dot + REAL TIME (use when returning to 1x after a slow-mo or freeze). */
export const ReplayBadge: React.FC<ReplayBadgeProps> = ({mode = 'replay', label, sweep = true, duration = 2.5}) => {
  const t = useT();
  const a = inOut(t, duration, 0.12, 0.25);
  const txt = label ?? (mode === 'replay' ? 'REPLAY' : mode === 'realtime' ? 'REAL TIME' : 'LIVE');
  const icon = mode === 'replay' ? '◀◀' : '●';
  const p = prog(t, 0, 0.3);
  const dot = mode === 'replay' ? 1 : 0.55 + 0.45 * Math.cos(t * Math.PI * 2);
  return (
    <AbsoluteFill>
      {mode === 'replay' && sweep && t < 0.45 ? (
        <AbsoluteFill style={{opacity: 1 - t / 0.45}}>
          {Array.from({length: 6}, (_, i) => (
            <div key={i} style={{position: 'absolute', left: 0, right: 0, top: ((t * 3600 + i * 330) % 1920) | 0, height: 3, background: 'rgba(255,255,255,0.35)'}} />
          ))}
        </AbsoluteFill>
      ) : null}
      <div style={{position: 'absolute', left: 60, top: SAFE.top + 30, display: 'flex', alignItems: 'stretch', opacity: a, transform: `translateX(${(1 - p) * -40}px)`}}>
        <div style={{background: MG.gold, color: MG.navy, fontFamily: MG.body, fontWeight: 900, fontSize: 30, padding: '8px 14px', opacity: mode === 'replay' ? 1 : dot}}>{icon}</div>
        <div style={{background: 'rgba(11,28,61,0.88)', color: MG.white, fontFamily: MG.body, fontWeight: 900, fontSize: 30, letterSpacing: 6, padding: '8px 18px'}}>{txt}</div>
      </div>
    </AbsoluteFill>
  );
};
export const replayBadgeDuration = (p: Partial<ReplayBadgeProps>, fps = 30) => durationOf(p, 2.5, fps);
