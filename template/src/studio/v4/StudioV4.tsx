// E2A CREATIVE STUDIO V4 "Make Them Stop" (owner Master Prompt V4, 18 Dec 2026). New composition; V1-V3 stay untouched.
// One cycle, 1080x1920, 30 fps. Sections: Reels-UI hook (owner counter table, labelled illustrative) -> camera enters the reel ->
// 4 clearly different formats (cinematic storytelling / athlete content / real-game analysis / advanced 3D) -> social proof
// (real E2A posts, profile, verified 70.3K) -> E2A -> NORTHGATE transformation on the SAME 3D action (court, parquet, stands,
// LED, kits: real materials re-rendered, not a tint) -> Vertex Performance (secondary) -> converging close + CTA, ending on the
// Reels card layout of frame 0 (conceptual loop, no repeated footage). Subtitles: E2A Minimal White standard (white only, no
// box, no coloured words). Art direction: navy / black / clean white / strategic gold; no flashes, glitches or particles.
import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/fonts';
import {LOGO} from '../../brand';

const F = (f: string) => staticFile(`fonts/e2a/${f}`);
const F4 = (f: string) => staticFile(`fonts/studio4/${f}`);
loadFont({family: 'Barlow Condensed', url: F('BarlowCondensed-800.woff2'), weight: '800'});
loadFont({family: 'Barlow Condensed', url: F('BarlowCondensed-600.woff2'), weight: '600'});
loadFont({family: 'Barlow Semi Condensed', url: F('BarlowSemiCondensed-600.woff2'), weight: '600'});
loadFont({family: 'Barlow Semi Condensed', url: F('BarlowSemiCondensed-500.woff2'), weight: '500'});
loadFont({family: 'Antonio', url: F4('Antonio-700.woff2'), weight: '700'});
loadFont({family: 'Big Shoulders Display', url: F4('BigShouldersDisplay-900.woff2'), weight: '900'});
loadFont({family: 'Kanit', url: F4('Kanit-800i.woff2'), weight: '800', style: 'italic'});
loadFont({family: 'Kanit', url: F4('Kanit-600.woff2'), weight: '600'});

const fps = 30;
const S = (s: number) => Math.round(s * fps);
const TITLE = "'Barlow Condensed', sans-serif";
const BODY = "'Barlow Semi Condensed', sans-serif";
const ANT = "'Antonio', sans-serif";
const BIG = "'Big Shoulders Display', sans-serif";
const KAN = "'Kanit', sans-serif";
const C = {navy: '#0B1C3D', ink: '#05080F', gold: '#C9A24D', off: '#F3EFE6'};
const NG = {red: '#C8102E', redD: '#8E0B20', ch: '#151517', off: '#F3EEE4'};
const VX = {lime: '#C6FF3D', gr: '#17181B'};
const ease = Easing.bezier(0.65, 0, 0.35, 1);
const out3 = Easing.out(Easing.cubic);
const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const BR = 'studio4/brands/';

export type Piece = [number, number, number, number?]; // [localFrom, localTo, sourceAt, rate]
export type Callout = {x: number; y: number; label: string; sub?: string; side?: 'l' | 'r'; at?: number};
export type Seg4 = {
  from: number; to: number; kind: 'hook' | 'shot' | 'analysis' | 'proof' | 'transform' | 'vertex' | 'close';
  src?: string; at?: number; rate?: number;
  pieces?: Piece[];                 // hook card sequence: [from, to, at] (local time)
  srcs?: string[];
  trans?: 'cut' | 'whip' | 'whipL' | 'match' | 'scan' | 'rise';
  move?: [number, number, number?, number?]; // scale from -> to (+ optional y drift px from -> to)
  grade?: 'cine' | 'natural' | 'cool3d' | 'vertex';
  fmt?: 'story' | 'athlete' | 'analysis' | '3d';
  tag?: {n: string; title: string; at?: number}; // format tag (only on the first shot of a format)
  call?: Callout[]; hud?: string; under?: {src: string; at: number; rate?: number};
  // analysis
  freezeAt?: number; freezeDur?: number; ring?: [number, number, number]; arrow?: [number, number][]; spot?: [number, number, number]; note?: string;
  scanAt?: number; scanSrc?: string; scanSrcAt?: number;
  // proof
  tiles?: {src: string; at: number}[];
  // transform
  tac?: {from: number; to: number; ring: [number, number, number, number]; arrow: [number, number][]; label: string};
  layers?: {src: string; pieces: Piece[]; show: [number, number]; wipeIn?: number; ng?: boolean}[]; idAt?: number; postAt?: number; postSrc?: string; postAt0?: number; ghost?: Piece[];
  // vertex
  shots?: {src: string; from: number; to: number; at: number; title: string; cue: string; stat: string; mode: 'reps' | 'timer'}[];
  // close
  cards?: {src: string; at: number}[];
};
export type Sub4 = {from: number; to: number; text: string; y?: number; x?: number; w?: number};
export type V4Props = {duration: number; segs: Seg4[]; subs?: Sub4[]; internal?: string};
export const studioV4Duration = (p: V4Props) => S(p.duration);

const gradeOf = (g?: Seg4['grade']) => (
  g === 'cine' ? 'contrast(1.08) saturate(0.9) brightness(0.97) sepia(0.06)'
    : g === 'cool3d' ? 'contrast(1.05) saturate(1.02)'
      : g === 'vertex' ? 'grayscale(0.62) contrast(1.18) brightness(0.9)'
        : 'contrast(1.04) saturate(1.04)');

const Vid: React.FC<{src: string; at?: number; rate?: number; style?: React.CSSProperties}> = ({src, at = 0, rate, style}) => (
  <OffthreadVideo src={staticFile(src)} startFrom={S(at)} muted playbackRate={rate ?? 1} style={{width: '100%', height: '100%', objectFit: 'cover', ...style}} />
);
// A clip played through a piecewise time map (speed ramps / slow-motion on the same continuous action)
const MVid: React.FC<{src: string; pieces: Piece[]; style?: React.CSSProperties; only?: [number, number]}> = ({src, pieces, style, only}) => (
  <>
    {pieces.map(([a, b, at, r], i) => {
      const lo = only ? Math.max(a, only[0]) : a, hi = only ? Math.min(b, only[1]) : b;
      if (hi <= lo) return null;
      const rate = r ?? 1;
      return (
        <Sequence key={i} from={S(lo)} durationInFrames={Math.max(1, S(hi) - S(lo))} layout="none">
          <AbsoluteFill><Vid src={src} at={at + (lo - a) * rate} rate={rate} style={style} /></AbsoluteFill>
        </Sequence>
      );
    })}
  </>
);

// ---------------- icons (generic, drawn here) ----------------
const Heart: React.FC<{fill?: boolean; size?: number}> = ({fill, size = 64}) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><path d="M12 21s-7.5-4.6-9.5-9.2C1.2 8.6 3.3 5 6.8 5c2.1 0 3.4 1.1 4.2 2.4C11.8 6.1 13.1 5 15.2 5c3.5 0 5.6 3.6 4.3 6.8C17.5 16.4 12 21 12 21z"
    fill={fill ? '#FF3B5C' : 'none'} stroke={fill ? '#FF3B5C' : '#fff'} strokeWidth={1.8} strokeLinejoin="round" /></svg>
);
const Plane: React.FC<{size?: number}> = ({size = 60}) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><path d="M21 3 10 14M21 3l-7 18-4-7-7-4 18-7z" fill="none" stroke="#fff" strokeWidth={1.8} strokeLinejoin="round" /></svg>
);
const Repost: React.FC<{size?: number}> = ({size = 60}) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><path d="M4 9V7a2 2 0 0 1 2-2h12l-3-3M20 15v2a2 2 0 0 1-2 2H6l3 3" fill="none" stroke="#fff" strokeWidth={1.9} strokeLinecap="round" strokeLinejoin="round" /></svg>
);
const Bubble: React.FC<{size?: number}> = ({size = 60}) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><path d="M20 12a8 8 0 1 1-3.2-6.4A8 8 0 0 1 20 12zm0 0 1 6-4.6-2" fill="none" stroke="#fff" strokeWidth={1.8} strokeLinejoin="round" /></svg>
);

// Owner table (Master Prompt V4 §7): 0.0 / 0.5 / 1.0 / 1.5 / 2.0 / 2.5 s -> likes, sends, reposts. ILLUSTRATIVE figures.
const KEYS = [[0, 0, 0, 0], [0.5, 47, 3, 1], [1.0, 180, 17, 7], [1.5, 480, 46, 18], [2.0, 875, 84, 35], [2.5, 1284, 138, 62]];
const countAt = (t: number, col: number) => Math.round(interpolate(t, KEYS.map((r) => r[0]), KEYS.map((r) => r[col]), {...cl, easing: Easing.inOut(Easing.quad)}));
const fmt = (n: number) => n.toLocaleString('en-US');
const pulseAt = (t: number) => {let p = 1; for (const k of [0.5, 1.0, 1.5, 2.0, 2.5]) p = Math.max(p, interpolate(t - k, [-0.02, 0.08, 0.26], [1, 1.22, 1], cl)); return p;};

export const CARD = {w: 940, h: 1671, x: 70, y: 128};

// Reels shell used by the hook AND by the last frames (loop link). `p` = 0 shell visible, 1 = full bleed (UI gone).
const ReelShell: React.FC<{p: number; t: number; counters: boolean; children: React.ReactNode; caption?: string}> = ({p, t, counters, children, caption}) => {
  const card = CARD;
  const sc = 1 + (Math.max(1080 / card.w, 1920 / card.h) - 1) * p;
  const tx = (540 - (card.x + card.w / 2)) * p, ty = (960 - (card.y + card.h / 2)) * p;
  const ui = 1 - Math.min(1, p * 2.2);
  const likes = counters ? countAt(t, 1) : 0, sends = counters ? countAt(t, 2) : 0, reps = counters ? countAt(t, 3) : 0;
  const pl = counters ? pulseAt(t) : 1;
  const Stat: React.FC<{icon: React.ReactNode; n: number | string}> = ({icon, n}) => (
    <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6}}>
      {icon}
      <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 32, color: '#fff', fontVariantNumeric: 'tabular-nums', width: 120, textAlign: 'center', textShadow: '0 2px 8px rgba(0,0,0,0.8)'}}>{typeof n === 'number' ? fmt(n) : n}</div>
    </div>
  );
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <div style={{position: 'absolute', left: card.x, top: card.y, width: card.w, height: card.h, overflow: 'hidden', borderRadius: 34 * (1 - p),
        transform: `translate(${tx}px, ${ty}px) scale(${sc})`, transformOrigin: '50% 50%'}}>
        {children}
        <AbsoluteFill style={{opacity: ui, background: 'linear-gradient(180deg, rgba(0,0,0,0.42) 0%, rgba(0,0,0,0) 15%, rgba(0,0,0,0) 72%, rgba(0,0,0,0.55) 100%)'}} />
      </div>
      <div style={{position: 'absolute', left: card.x + 32, top: card.y + 30, display: 'flex', alignItems: 'center', gap: 16, opacity: ui, transform: `translateY(${-60 * p}px)`}}>
        <div style={{width: 70, height: 70, borderRadius: '50%', padding: 3, background: C.gold}}>
          <div style={{width: '100%', height: '100%', borderRadius: '50%', background: C.navy, overflow: 'hidden', border: '3px solid #000'}}><Img src={staticFile(LOGO)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /></div>
        </div>
        <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 34, color: '#fff', textShadow: '0 2px 8px rgba(0,0,0,0.7)'}}>e2a_basketball</div>
      </div>
      <div style={{position: 'absolute', right: 1080 - (card.x + card.w) + 22, top: card.y + card.h - 760, display: 'flex', flexDirection: 'column', gap: 26, alignItems: 'center',
        opacity: ui, transform: `translateX(${80 * p}px)`}}>
        <Stat icon={<div style={{transform: `scale(${pl})`}}><Heart fill={likes > 0} size={72} /></div>} n={likes} />
        <Stat icon={<Bubble size={62} />} n={counters ? '' : ''} />
        <Stat icon={<div style={{transform: `scale(${pl})`}}><Plane size={64} /></div>} n={sends} />
        <Stat icon={<div style={{transform: `scale(${pl})`}}><Repost size={66} /></div>} n={reps} />
      </div>
      <div style={{position: 'absolute', left: card.x + 32, top: card.y + 122, opacity: ui, fontFamily: BODY, fontWeight: 600, fontSize: 24, letterSpacing: 3, color: '#fff',
        background: 'rgba(0,0,0,0.45)', border: '1px solid #ffffff55', borderRadius: 8, padding: '5px 13px'}}>ILLUSTRATIVE FIGURES</div>
      {caption && <div style={{position: 'absolute', left: card.x + 32, top: card.y + card.h - 140, width: card.w - 220, opacity: ui, fontFamily: BODY, fontWeight: 500, fontSize: 29, color: '#eee', textShadow: '0 2px 8px #000'}}>
        <b style={{fontWeight: 600, color: '#fff'}}>e2a_basketball</b>&nbsp; {caption}</div>}
    </AbsoluteFill>
  );
};

const Hook: React.FC<{s: Seg4}> = ({s}) => {
  const t = useCurrentFrame() / fps; const d = s.to - s.from;
  const p = ease(interpolate(t, [d - 0.72, d], [0, 1], cl));
  return (
    <ReelShell p={p} t={t} counters caption="This is how we show the game.">
      <AbsoluteFill style={{transform: `scale(${1.06 - 0.06 * interpolate(t, [0, d], [0, 1], cl)})`}}>
        {(s.pieces ?? []).map(([a, b, at], i) => (
          <Sequence key={i} from={S(a)} durationInFrames={Math.max(1, S(b) - S(a))}><Vid src={s.srcs![i]} at={at} style={{filter: gradeOf(s.grade)}} /></Sequence>
        ))}
      </AbsoluteFill>
    </ReelShell>
  );
};

// ---------------- format language ----------------
const FormatTag: React.FC<{n: string; title: string; t: number; f?: Seg4['fmt']}> = ({n, title, t, f}) => {
  const a = interpolate(t, [0.08, 0.4], [0, 1], {...cl, easing: out3});
  const w = interpolate(t, [0.05, 0.45], [0, 1], {...cl, easing: ease});
  return (
    <div style={{position: 'absolute', left: 112, top: 226, opacity: a}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 16}}>
        <div style={{fontFamily: ANT, fontWeight: 700, fontSize: 30, color: C.gold, letterSpacing: 2}}>{n}</div>
        <div style={{width: 64 * w, height: 2, background: '#fff'}} />
        <div style={{fontFamily: f === 'story' ? ANT : TITLE, fontWeight: f === 'story' ? 700 : 800, fontSize: f === 'story' ? 36 : 40, letterSpacing: f === 'story' ? 9 : 5, color: '#fff',
          fontStyle: f === 'athlete' ? 'italic' : 'normal', textShadow: '0 2px 14px rgba(0,0,0,0.85)', clipPath: `inset(0 ${(1 - w) * 100}% 0 0)`}}>{title}</div>
      </div>
    </div>
  );
};

const Letterbox: React.FC<{t: number}> = ({t}) => {
  const k = interpolate(t, [0, 0.35], [0, 1], {...cl, easing: ease});
  return (<>
    <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 118 * k, background: '#000'}} />
    <div style={{position: 'absolute', left: 0, bottom: 0, width: 1080, height: 118 * k, background: '#000'}} />
  </>);
};

const CalloutView: React.FC<{c: Callout; t: number}> = ({c, t}) => {
  const a0 = c.at ?? 0.2;
  const k = interpolate(t, [a0, a0 + 0.3], [0, 1], {...cl, easing: out3});
  const r = c.side !== 'l'; const L = 150;
  return (
    <div style={{position: 'absolute', left: c.x, top: c.y, opacity: k}}>
      <div style={{position: 'absolute', left: -7, top: -7, width: 14, height: 14, borderRadius: 7, background: '#fff', boxShadow: '0 0 0 5px rgba(255,255,255,0.22)'}} />
      <div style={{position: 'absolute', left: r ? 0 : -L * k, top: -1, width: L * k, height: 2, background: '#ffffffcc'}} />
      <div style={{position: 'absolute', left: r ? L + 14 : -L - 14, top: -30, transform: r ? 'none' : 'translateX(-100%)', whiteSpace: 'nowrap', textAlign: r ? 'left' : 'right'}}>
        <div style={{fontFamily: TITLE, fontWeight: 800, fontStyle: 'italic', fontSize: 40, letterSpacing: 2, color: '#fff', textShadow: '0 2px 10px rgba(0,0,0,0.8)'}}>{c.label}</div>
        {c.sub && <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 24, letterSpacing: 2, color: '#ffffffc0', textShadow: '0 2px 8px #000'}}>{c.sub}</div>}
      </div>
    </div>
  );
};

const Hud: React.FC<{t: number; label: string}> = ({t, label}) => {
  const k = interpolate(t, [0, 0.3], [0, 1], {...cl, easing: out3});
  const B = (x: number, y: number, sx: number, sy: number) => (
    <path d={`M ${x} ${y + 60 * sy} L ${x} ${y} L ${x + 60 * sx} ${y}`} fill="none" stroke="#ffffffb0" strokeWidth={3} />
  );
  return (
    <AbsoluteFill style={{opacity: k}}>
      <svg width={1080} height={1920} style={{position: 'absolute'}}>
        {B(70, 330, 1, 1)}{B(1010, 330, -1, 1)}{B(70, 1600, 1, -1)}{B(1010, 1600, -1, -1)}
        <line x1={540} y1={940} x2={540} y2={980} stroke="#ffffff55" strokeWidth={2} /><line x1={520} y1={960} x2={560} y2={960} stroke="#ffffff55" strokeWidth={2} />
      </svg>
      <div style={{position: 'absolute', left: 92, top: 348, fontFamily: BODY, fontWeight: 600, fontSize: 24, letterSpacing: 4, color: '#ffffffd0'}}>{label}</div>
      <div style={{position: 'absolute', right: 92, top: 348, fontFamily: BODY, fontWeight: 600, fontSize: 24, letterSpacing: 4, color: C.gold, fontVariantNumeric: 'tabular-nums'}}>
        {`00:${String(Math.floor(t * 30) % 100).padStart(2, '0')}:${String(Math.floor(t * 30 * 30) % 30).padStart(2, '0')}`}</div>
    </AbsoluteFill>
  );
};

const transIn = (tr: Seg4['trans'], t: number): React.CSSProperties => {
  const k = interpolate(t, [0, 0.24], [0, 1], {...cl, easing: ease});
  if (tr === 'whip' || tr === 'whipL') {
    const dir = tr === 'whip' ? 1 : -1;
    return {transform: `translateX(${(1 - k) * 1080 * dir}px)`, filter: `blur(${(1 - k) * 14}px)`};
  }
  if (tr === 'match') {const z = interpolate(t, [0, 0.35], [1.18, 1], {...cl, easing: out3}); return {transform: `scale(${z})`};}
  if (tr === 'rise') return {transform: `translateY(${(1 - k) * 1920}px)`};
  return {};
};

const Shot: React.FC<{s: Seg4}> = ({s}) => {
  const t = useCurrentFrame() / fps; const d = s.to - s.from;
  const [z0, z1, y0, y1] = s.move ?? [1.0, 1.05, 0, 0];
  const u = interpolate(t, [0, d], [0, 1], cl);
  const z = z0 + (z1 - z0) * u, dy = (y0 ?? 0) + ((y1 ?? 0) - (y0 ?? 0)) * u;
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      {s.under && t < 0.3 && <AbsoluteFill><Vid src={s.under.src} at={s.under.at} rate={s.under.rate} style={{filter: gradeOf(s.grade)}} /></AbsoluteFill>}
      <AbsoluteFill style={transIn(s.trans, t)}>
        <AbsoluteFill style={{transform: `translateY(${dy}px) scale(${z})`}}>
          {s.pieces ? <MVid src={s.src!} pieces={s.pieces} style={{filter: gradeOf(s.grade)}} /> : <Vid src={s.src!} at={s.at} rate={s.rate} style={{filter: gradeOf(s.grade)}} />}
        </AbsoluteFill>
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.34) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 58%, rgba(0,0,0,0.45) 100%)'}} />
        {s.fmt === 'story' && <AbsoluteFill style={{background: 'radial-gradient(120% 80% at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.35) 100%)'}} />}
        {s.fmt === 'story' && <Letterbox t={t} />}
        {(s.call ?? []).map((c, i) => <CalloutView key={i} c={c} t={t} />)}
        {s.hud && <Hud t={t} label={s.hud} />}
        {s.tag && <FormatTag n={s.tag.n} title={s.tag.title} t={t - (s.tag.at ?? 0)} f={s.fmt} />}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// Real-game analysis: play -> brief freeze (spotlight on the key player, ring, direction arrow) -> continue -> scan line
// turns the real possession into the virtual one (3D underneath).
const Analysis: React.FC<{s: Seg4}> = ({s}) => {
  const t = useCurrentFrame() / fps;
  const fa = s.freezeAt ?? 0.6, fd = s.freezeDur ?? 0.5, at = s.at ?? 0;
  const k = interpolate(t, [fa, fa + fd], [0, 1], cl);
  const annO = interpolate(t, [fa + fd + 0.3, fa + fd + 0.5], [1, 0], cl);
  const spotO = interpolate(t, [fa, fa + 0.15, fa + fd, fa + fd + 0.25], [0, 1, 1, 0], cl);
  const sa = s.scanAt ?? 99;
  const sc = interpolate(t, [sa, sa + 0.42], [0, 1], {...cl, easing: ease});
  const lineY = sc * 2000 - 40;
  const [sx, sy, sr] = s.spot ?? [540, 900, 420];
  const ring = s.ring, pts = s.arrow ?? [];
  const dPath = pts.length === 3 ? `M ${pts[0][0]} ${pts[0][1]} Q ${pts[1][0]} ${pts[1][1]} ${pts[2][0]} ${pts[2][1]}` : '';
  const end = pts[2], prev = pts[1];
  const ang = end && prev ? Math.atan2(end[1] - prev[1], end[0] - prev[0]) * 180 / Math.PI : 0;
  const real = (
    <>
      <Sequence durationInFrames={S(fa)} layout="none"><AbsoluteFill><Vid src={s.src!} at={at} style={{filter: gradeOf('natural')}} /></AbsoluteFill></Sequence>
      <Sequence from={S(fa)} durationInFrames={S(fd)} layout="none"><AbsoluteFill><Vid src={s.src!} at={at + fa} rate={0.004} style={{filter: gradeOf('natural')}} /></AbsoluteFill></Sequence>
      <Sequence from={S(fa + fd)} layout="none"><AbsoluteFill><Vid src={s.src!} at={at + fa} style={{filter: gradeOf('natural')}} /></AbsoluteFill></Sequence>
    </>
  );
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      {s.scanSrc && t >= sa && <AbsoluteFill><Vid src={s.scanSrc} at={(s.scanSrcAt ?? 0) + 0} style={{filter: gradeOf('cool3d')}} />
        <Hud t={t - sa} label="CAM 02 · PLAYER HEIGHT" /></AbsoluteFill>}
      <AbsoluteFill style={{clipPath: t >= sa ? `polygon(0 ${lineY}px, 1080px ${lineY}px, 1080px 1920px, 0 1920px)` : undefined}}>
        <AbsoluteFill style={{transform: `scale(${1 + 0.05 * k})`, transformOrigin: `${sx}px ${sy}px`}}>{real}</AbsoluteFill>
        {/* spotlight: everything except the key player desaturates and darkens during the freeze */}
        <AbsoluteFill style={{opacity: spotO, backdropFilter: 'grayscale(1) brightness(0.55)', WebkitBackdropFilter: 'grayscale(1) brightness(0.55)',
          maskImage: `radial-gradient(circle ${sr}px at ${sx}px ${sy}px, transparent 70%, #000 100%)`, WebkitMaskImage: `radial-gradient(circle ${sr}px at ${sx}px ${sy}px, transparent 70%, #000 100%)`}} />
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.32) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.4) 100%)'}} />
        {t >= fa && <svg width={1080} height={1920} style={{position: 'absolute', opacity: annO}}>
          {ring && <circle cx={ring[0]} cy={ring[1]} r={ring[2]} fill="none" stroke={C.gold} strokeWidth={7}
            strokeDasharray={2 * Math.PI * ring[2]} strokeDashoffset={2 * Math.PI * ring[2] * (1 - interpolate(k, [0, 0.4], [0, 1], cl))} />}
          {dPath && <path d={dPath} fill="none" stroke="#fff" strokeWidth={10} strokeLinecap="round" strokeDasharray={1600} strokeDashoffset={1600 * (1 - interpolate(k, [0.25, 0.8], [0, 1], cl))} />}
          {end && <path d="M -28 -20 L 6 0 L -28 20" transform={`translate(${end[0]} ${end[1]}) rotate(${ang})`} fill="none" stroke="#fff" strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" opacity={interpolate(k, [0.7, 0.85], [0, 1], cl)} />}
        </svg>}
        {s.note && <div style={{position: 'absolute', left: 112, top: 330, opacity: annO * interpolate(k, [0.3, 0.6], [0, 1], cl), fontFamily: TITLE, fontWeight: 800, fontSize: 44, letterSpacing: 3, color: C.gold, textShadow: '0 2px 12px #000'}}>{s.note}</div>}
        {s.tag && <FormatTag n={s.tag.n} title={s.tag.title} t={t} f="analysis" />}
      </AbsoluteFill>
      {t >= sa && sc < 1 && <>
        <div style={{position: 'absolute', left: 0, top: lineY - 1, width: 1080, height: 3, background: '#fff', boxShadow: '0 0 18px rgba(255,255,255,0.7)'}} />
        <svg width={1080} height={160} style={{position: 'absolute', left: 0, top: lineY - 160, opacity: 0.35}}>
          {Array.from({length: 13}).map((_, i) => <line key={i} x1={i * 90} y1={0} x2={i * 90} y2={160} stroke="#fff" strokeWidth={1} />)}
          {Array.from({length: 4}).map((_, i) => <line key={'h' + i} x1={0} y1={i * 45 + 25} x2={1080} y2={i * 45 + 25} stroke="#fff" strokeWidth={1} />)}
        </svg>
      </>}
    </AbsoluteFill>
  );
};

// Social proof: real E2A posts in a moving perspective grid -> the grid lands as the profile -> verified figure goes central.
const Proof: React.FC<{s: Seg4}> = ({s}) => {
  const t = useCurrentFrame() / fps; const tiles = s.tiles ?? [];
  const cols = 3, TW = 360, TH = 640;
  const pan = interpolate(t, [0, 1.6], [0, 1], {...cl, easing: Easing.inOut(Easing.sin)});
  const land = interpolate(t, [1.25, 1.85], [0, 1], {...cl, easing: ease});
  const big = interpolate(t, [2.0, 2.55], [0, 1], {...cl, easing: ease});
  const n = interpolate(t, [1.55, 2.35], [0, 70.3], {...cl, easing: out3});
  // camera: tilted perspective grid travelling, then flattening into the profile grid
  const rotX = 24 * (1 - land), rotZ = -9 * (1 - land);
  const gy = interpolate(pan, [0, 1], [-520, 160]) * (1 - land) + 640 * land;
  const gs = 1.15 * (1 - land) + 0.98 * land;
  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
      <AbsoluteFill style={{perspective: 1600, opacity: 1 - big * 0.82}}>
        <div style={{position: 'absolute', left: 540 - (cols * TW) / 2 * gs, top: gy, width: cols * TW, transformOrigin: '50% 0%',
          transform: `scale(${gs}) rotateX(${rotX}deg) rotateZ(${rotZ}deg)`}}>
          {tiles.map((c, i) => (
            <div key={i} style={{position: 'absolute', left: (i % cols) * TW, top: Math.floor(i / cols) * TH, width: TW - 6, height: TH - 6, overflow: 'hidden', background: '#111'}}>
              <Vid src={c.src} at={c.at} style={{filter: 'contrast(1.03)'}} />
            </div>
          ))}
        </div>
      </AbsoluteFill>
      {/* profile header (verified figures from the owner's screenshot, 17 Dec 2026) */}
      <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 640, background: `linear-gradient(180deg, #000 0%, #000 82%, rgba(0,0,0,0) 100%)`, opacity: land * (1 - big)}}>
        <div style={{position: 'absolute', left: 80, top: 250, width: 170, height: 170, borderRadius: '50%', padding: 5, background: C.gold}}>
          <div style={{width: '100%', height: '100%', borderRadius: '50%', overflow: 'hidden', background: C.navy, border: '5px solid #000'}}><Img src={staticFile(LOGO)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /></div>
        </div>
        <div style={{position: 'absolute', left: 300, top: 262, fontFamily: BODY, fontWeight: 600, fontSize: 40, color: '#fff'}}>e2a_basketball</div>
        <div style={{position: 'absolute', left: 300, top: 322, display: 'flex', gap: 52}}>
          {[['50', 'posts'], [`${n.toFixed(1)}K`, 'followers'], ['104', 'following']].map(([a, b], i) => (
            <div key={i} style={{textAlign: 'left'}}>
              <div style={{fontFamily: TITLE, fontWeight: 800, fontSize: 52, color: i === 1 ? C.gold : '#fff', fontVariantNumeric: 'tabular-nums', transform: i === 1 ? `scale(${1 + 0.12 * interpolate(t, [1.55, 2.0], [0, 1], cl)})` : undefined, transformOrigin: 'left center'}}>{a}</div>
              <div style={{fontFamily: BODY, fontWeight: 500, fontSize: 26, color: '#ffffffb0'}}>{b}</div>
            </div>
          ))}
        </div>
      </div>
      {/* the follower figure becomes the centre of the frame */}
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: big}}>
        <div style={{textAlign: 'center', marginTop: -170, transform: `scale(${0.85 + 0.15 * big + 0.035 * Math.max(0, t - 2.5)})`}}>
          <div style={{fontFamily: TITLE, fontWeight: 800, fontSize: 250, lineHeight: 0.9, color: '#fff'}}>70,000<span style={{color: C.gold}}>+</span></div>
          <div style={{fontFamily: TITLE, fontWeight: 600, fontSize: 54, letterSpacing: 12, color: '#fff', marginTop: 14}}>PEOPLE FOLLOW E2A</div>
          <div style={{width: 120 * big, height: 4, background: C.gold, margin: '22px auto 0'}} />
          <div style={{fontFamily: BODY, fontWeight: 500, fontSize: 25, color: '#ffffff90', marginTop: 18}}>70.3K Instagram followers · @e2a_basketball · 17 Dec 2026</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------- E2A -> NORTHGATE ----------------
const wipeY = (k: number) => 2150 - k * 2450; // line travels from the near baseline to the far end of the court
const WipeClip = (k: number): React.CSSProperties => {
  const yl = wipeY(k) + 110, yr = wipeY(k) - 110;
  return {clipPath: `polygon(0 ${yl}px, 1080px ${yr}px, 1080px 1920px, 0 1920px)`};
};
const WipeLine: React.FC<{k: number}> = ({k}) => {
  if (k <= 0 || k >= 1) return null;
  const y = wipeY(k);
  return (
    <svg width={1080} height={1920} style={{position: 'absolute'}}>
      <line x1={0} y1={y + 110} x2={1080} y2={y - 110} stroke={NG.red} strokeWidth={16} opacity={0.35} />
      <line x1={0} y1={y + 110} x2={1080} y2={y - 110} stroke={NG.off} strokeWidth={4} />
      <line x1={0} y1={y + 150} x2={1080} y2={y - 70} stroke={NG.red} strokeWidth={2} opacity={0.8} />
    </svg>
  );
};

const NgScore: React.FC<{k: number; t: number}> = ({k}) => (
  <div style={{position: 'absolute', left: 112, top: 236, display: 'flex', alignItems: 'stretch', height: 78, opacity: k, transform: `translateY(${(1 - k) * -30}px)`, boxShadow: '0 10px 30px rgba(0,0,0,0.45)'}}>
    <div style={{background: NG.ch, display: 'flex', alignItems: 'center', padding: '0 14px'}}><Img src={staticFile(BR + 'northgate_icon.png')} style={{height: 58}} /></div>
    <div style={{background: NG.red, display: 'flex', alignItems: 'center', padding: '0 18px', fontFamily: BIG, fontWeight: 900, fontSize: 52, color: NG.off, letterSpacing: 2}}>NGT</div>
    <div style={{background: NG.off, display: 'flex', alignItems: 'center', padding: '0 18px', fontFamily: BIG, fontWeight: 900, fontSize: 52, color: NG.ch, fontVariantNumeric: 'tabular-nums'}}>64 – 61</div>
    <div style={{background: NG.ch, display: 'flex', alignItems: 'center', padding: '0 16px', fontFamily: BIG, fontWeight: 900, fontSize: 40, color: NG.off}}>Q4 · 1:48</div>
  </div>
);

const Transform: React.FC<{s: Seg4}> = ({s}) => {
  const t = useCurrentFrame() / fps; const d = s.to - s.from;
  const L = s.layers ?? [];
  const idAt = s.idAt ?? 99, postAt = s.postAt ?? 99;
  const idk = interpolate(t, [idAt, idAt + 0.3], [0, 1], {...cl, easing: out3});
  // finished social piece: the full-bleed Northgate shot settles into a post card (mirror of the hook's camera move)
  const pk = interpolate(t, [postAt, postAt + 0.4], [0, 1], {...cl, easing: ease});
  const cardW = 860, cardH = 1075, cx = 110, cy = 300;
  const scl = 1 - (1 - cardW / 1080) * pk;
  const vis = (i: number) => t >= L[i].show[0] && t < L[i].show[1];
  return (
    <AbsoluteFill style={{background: '#0A0A0B', overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: cx * pk, top: cy * pk, width: 1080, height: 1920 - (1920 - cardH / scl) * pk, transform: `scale(${scl})`, transformOrigin: '0 0', overflow: 'hidden', borderRadius: 24 * pk / scl}}>
        {L.map((l, i) => {
          const wk = l.wipeIn !== undefined ? interpolate(t, [l.wipeIn, l.wipeIn + 0.45], [0, 1], {...cl, easing: ease}) : 1;
          return (
            <AbsoluteFill key={i} style={l.wipeIn !== undefined && wk < 1 ? WipeClip(wk) : undefined}>
              {vis(i) && <MVid src={l.src} pieces={l.pieces} style={{filter: l.ng ? 'contrast(1.12) saturate(1.06) brightness(0.9)' : gradeOf('cool3d')}} />}
            </AbsoluteFill>
          );
        })}
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.3) 0%, rgba(0,0,0,0) 20%, rgba(0,0,0,0) 62%, rgba(0,0,0,0.42) 100%)'}} />
        {L.map((l, i) => l.wipeIn !== undefined ? <WipeLine key={'w' + i} k={interpolate(t, [l.wipeIn, l.wipeIn + 0.45], [0, 1], {...cl, easing: ease})} /> : null)}
        {/* Northgate tactical graphics (floor ring + drive path), only while the camera is nearly still */}
        {s.tac && t >= s.tac.from && t < s.tac.to && (() => {
          const g = s.tac!; const k = interpolate(t, [g.from, g.from + 0.3], [0, 1], {...cl, easing: out3});
          const [p0, p1, p2] = g.arrow; const ang = Math.atan2(p2[1] - p1[1], p2[0] - p1[0]) * 180 / Math.PI;
          return (
            <svg width={1080} height={1920} style={{position: 'absolute'}}>
              <ellipse cx={g.ring[0]} cy={g.ring[1]} rx={g.ring[2] * (0.6 + 0.4 * k)} ry={g.ring[3] * (0.6 + 0.4 * k)} fill="rgba(200,16,46,0.22)" stroke={NG.red} strokeWidth={7} opacity={k} />
              <path d={`M ${p0[0]} ${p0[1]} Q ${p1[0]} ${p1[1]} ${p2[0]} ${p2[1]}`} fill="none" stroke={NG.off} strokeWidth={9} strokeDasharray="26 16" strokeLinecap="round"
                opacity={k} style={{strokeDashoffset: -t * 60}} />
              <path d="M -30 -22 L 6 0 L -30 22" transform={`translate(${p2[0]} ${p2[1]}) rotate(${ang})`} fill="none" stroke={NG.off} strokeWidth={9} strokeLinecap="round" opacity={k} />
              <g opacity={k}><rect x={g.ring[0] - 130 - g.label.length * 22} y={g.ring[1] + 40} width={g.label.length * 22 + 30} height={56} fill={NG.red} />
                <text x={g.ring[0] - 115 - g.label.length * 22} y={g.ring[1] + 82} fontFamily="Big Shoulders Display" fontWeight={900} fontSize={42} fill={NG.off}>{g.label}</text></g>
            </svg>
          );
        })()}
        {/* Northgate identity layer (from "Your identity") */}
        <AbsoluteFill style={{opacity: idk * (1 - pk)}}>
          <NgScore k={idk} t={t} />
          <div style={{position: 'absolute', left: 112, top: 336, transform: `translateX(${(1 - idk) * -40}px)`}}>
            <div style={{fontFamily: BIG, fontWeight: 900, fontSize: 64, lineHeight: 0.92, color: NG.off, letterSpacing: 1}}>GAME<br /><span style={{color: NG.red}}>BREAKDOWN</span></div>
          </div>
        </AbsoluteFill>
      </div>
      {/* post chrome */}
      {pk > 0 && <AbsoluteFill style={{opacity: pk}}>
        <div style={{position: 'absolute', left: cx, top: cy - 120, display: 'flex', alignItems: 'center', gap: 16}}>
          <div style={{width: 80, height: 80, borderRadius: '50%', background: NG.ch, border: `3px solid ${NG.red}`, display: 'flex', alignItems: 'center', justifyContent: 'center', overflow: 'hidden'}}>
            <Img src={staticFile(BR + 'northgate_crest.png')} style={{height: 64}} /></div>
          <div>
            <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 34, color: '#fff'}}>northgate.bc</div>
            <div style={{fontFamily: BODY, fontWeight: 500, fontSize: 24, color: '#ffffff90'}}>Northgate Arena</div>
          </div>
        </div>
        <div style={{position: 'absolute', left: cx + 28, top: cy + 40, display: 'flex', alignItems: 'center', gap: 0}}>
          <div style={{background: NG.red, padding: '6px 16px', fontFamily: BIG, fontWeight: 900, fontSize: 46, color: NG.off}}>MATCHDAY 12</div>
          <div style={{background: NG.ch, padding: '6px 16px', fontFamily: BIG, fontWeight: 900, fontSize: 46, color: NG.off}}>HOME</div>
        </div>
        <div style={{position: 'absolute', left: cx, top: cy + cardH + 26, display: 'flex', gap: 34, alignItems: 'center'}}>
          <Heart fill size={58} /><Bubble size={54} /><Plane size={54} />
        </div>
        <div style={{position: 'absolute', left: cx, top: cy + cardH + 100, width: cardW, fontFamily: BODY, fontWeight: 500, fontSize: 28, color: '#ffffffd0'}}>
          <b style={{color: '#fff', fontWeight: 600}}>northgate.bc</b>&nbsp; Built at home. Played our way. 🔴⚫</div>
      </AbsoluteFill>}
      {t >= (L[1]?.wipeIn ?? 0) && <div style={{position: 'absolute', right: 112, top: 340, textAlign: 'right', fontFamily: BODY, fontWeight: 600, fontSize: 22, letterSpacing: 4, color: '#ffffffa0',
        opacity: interpolate(t, [(L[1]?.wipeIn ?? 0), (L[1]?.wipeIn ?? 0) + 0.3], [0, 1], cl) * (pk > 0 ? 0 : 1)}}>CONCEPT DESIGN · FICTIONAL CLUB</div>}
      {pk > 0 && <div style={{position: 'absolute', left: 0, width: 1080, bottom: 250, textAlign: 'center', fontFamily: BODY, fontWeight: 600, fontSize: 22, letterSpacing: 4, color: '#ffffff90', opacity: pk}}>CONCEPT DESIGN · FICTIONAL CLUB</div>}
      {void d}
    </AbsoluteFill>
  );
};

// ---------------- VERTEX PERFORMANCE (secondary, short) ----------------
const Vertex: React.FC<{s: Seg4}> = ({s}) => {
  const t = useCurrentFrame() / fps;
  const shots = s.shots ?? [];
  const firstAt = shots[0]?.from ?? 0.5;
  // mark reveal: three chevrons climb, the top one in lime, then the wordmark
    const ch = [0, 1, 2].map((i) => interpolate(t, [-0.03 + i * 0.07, 0.13 + i * 0.07], [0, 1], {...cl, easing: out3}));
  const wk = interpolate(t, [0.22, 0.4], [0, 1], {...cl, easing: out3});
  const revealOut = interpolate(t, [firstAt - 0.08, firstAt + 0.16], [0, 1], {...cl, easing: ease});
  return (
    <AbsoluteFill style={{background: VX.gr, overflow: 'hidden'}}>
      {shots.map((sh, i) => {
        const lt = t - sh.from; const dd = sh.to - sh.from;
        if (t < sh.from - 0.2 || t >= sh.to) return null;
        const a = interpolate(lt, [0.05, 0.3], [0, 1], {...cl, easing: out3});
        const val = sh.mode === 'reps' ? Math.min(8, 3 + Math.floor(interpolate(lt, [0, dd], [0, 2.99], cl))) : 12 + Math.floor(interpolate(lt, [0, dd], [0, 3.99], cl));
        return (
          <Sequence key={i} from={S(sh.from)} durationInFrames={S(dd)} layout="none">
            <AbsoluteFill style={{clipPath: i === 0 ? `polygon(${(1 - revealOut) * 140}% 0, 140% 0, 140% 100%, ${(1 - revealOut) * 140 - 30}% 100%)` : undefined}}>
              <AbsoluteFill style={{transform: `scale(${1.04 + 0.04 * interpolate(lt, [0, dd], [0, 1], cl)})`}}>
                <Vid src={sh.src} at={sh.at} style={{filter: gradeOf('vertex')}} />
              </AbsoluteFill>
              <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(10,11,12,0.55) 0%, rgba(10,11,12,0) 34%, rgba(10,11,12,0) 60%, rgba(10,11,12,0.6) 100%)'}} />
              {/* Vertex production layer */}
              <Img src={staticFile(BR + 'vertexp_wordmark_light.png')} style={{position: 'absolute', left: 112, top: 236, height: 64}} />
              <div style={{position: 'absolute', right: 112, top: 252, fontFamily: KAN, fontWeight: 600, fontSize: 22, letterSpacing: 3, color: '#ffffffb0'}}>CONCEPT DESIGN</div>
              <div style={{position: 'absolute', left: 112, top: 360, opacity: a, transform: `translateX(${(1 - a) * -40}px)`}}>
                <div style={{fontFamily: KAN, fontWeight: 800, fontStyle: 'italic', fontSize: 98, lineHeight: 0.95, color: '#fff', letterSpacing: -1, whiteSpace: 'pre-line'}}>{sh.title}</div>
                <div style={{display: 'flex', alignItems: 'center', gap: 16, marginTop: 14}}>
                  <div style={{width: 46, height: 10, background: VX.lime, transform: 'skewX(-20deg)'}} />
                  <div style={{fontFamily: KAN, fontWeight: 600, fontSize: 34, color: VX.lime, letterSpacing: 1}}>{sh.cue}</div>
                </div>
              </div>
              <div style={{position: 'absolute', right: 112, top: 600, textAlign: 'right', opacity: a}}>
                <div style={{fontFamily: KAN, fontWeight: 800, fontStyle: 'italic', fontSize: 128, lineHeight: 1, color: VX.lime, fontVariantNumeric: 'tabular-nums'}}>{sh.mode === 'reps' ? `0${val}` : `0:${val}`}</div>
                <div style={{fontFamily: KAN, fontWeight: 600, fontSize: 26, letterSpacing: 4, color: '#fff'}}>{sh.stat}</div>
                <div style={{width: 220, height: 6, background: '#ffffff30', marginTop: 12, marginLeft: 'auto'}}>
                  <div style={{width: `${interpolate(lt, [0, dd], [20, 100], cl)}%`, height: '100%', background: VX.lime}} />
                </div>
              </div>
            </AbsoluteFill>
          </Sequence>
        );
      })}
      {t < firstAt + 0.16 && <AbsoluteFill style={{opacity: 1, clipPath: `polygon(0 0, ${(1 - revealOut) * 140}% 0, ${(1 - revealOut) * 140 - 30}% 100%, 0 100%)`, background: `radial-gradient(75% 55% at 50% 42%, #3A3D44 0%, #26282D 55%, ${VX.gr} 100%)`}}>
        <svg width={1080} height={1920} style={{position: 'absolute'}}>
          {[0, 1, 2].map((i) => (
            <path key={i} d={`M ${400} ${930 - i * 70} L 540 ${830 - i * 70} L 680 ${930 - i * 70}`} fill="none" stroke={i === 2 ? VX.lime : '#fff'} strokeWidth={34} strokeLinejoin="miter"
              opacity={ch[i]} transform={`translate(0 ${(1 - ch[i]) * 40})`} />
          ))}
        </svg>
        <Img src={staticFile(BR + 'vertexp_wordmark_light.png')} style={{position: 'absolute', left: 540 - 300, top: 1010, width: 600, opacity: wk, transform: `translateY(${(1 - wk) * 20}px)`}} />
        <div style={{position: 'absolute', width: 1080, top: 1250, textAlign: 'center', fontFamily: KAN, fontWeight: 600, fontSize: 22, letterSpacing: 4, color: '#ffffff90', opacity: wk}}>CONCEPT DESIGN · FICTIONAL BRAND</div>
      </AbsoluteFill>}
    </AbsoluteFill>
  );
};

// ---------------- CLOSE: productions converge into E2A, CTA, and land on the Reels card of frame 0 ----------------
const Close: React.FC<{s: Seg4}> = ({s}) => {
  const t = useCurrentFrame() / fps; const d = s.to - s.from;
  const cards = s.cards ?? [];
  const fan = interpolate(t, [-0.12, 0.45], [0, 1], {...cl, easing: out3});
  const merge = interpolate(t, [0.55, 0.95], [0, 1], {...cl, easing: ease});
  const logo = interpolate(t, [0.8, 1.15], [0, 1], {...cl, easing: out3});
  const lines = ['YOUR SPORT.', 'YOUR IDENTITY.', 'OUR CREATIVITY.'];
  const lineAt = [0.95, 1.2, 1.45];
  const dm = interpolate(t, [1.5, 1.85], [0, 1], {...cl, easing: out3});
  const loopP = 1 - ease(interpolate(t, [d - 0.75, d - 0.05], [0, 1], cl)); // 1 full bleed -> 0 Reels card
  const drift = interpolate(t, [0, d], [0, 1], cl);
  const start = [[-700, -300, -14], [1300, -200, 12], [-600, 2200, 10], [1400, 2100, -12]];
  const fanPos = [[150, 520, -8], [560, 470, 7], [190, 930, 6], [590, 980, -6]];
  const inner = (
    <AbsoluteFill style={{background: `radial-gradient(90% 60% at 50% 38%, #142C57 0%, ${C.navy} 46%, ${C.ink} 100%)`}}>
      <svg width={1080} height={1920} style={{position: 'absolute', opacity: 0.07, transform: `translateY(${-30 * drift}px)`}}>
        <g fill="none" stroke="#fff" strokeWidth={3}><circle cx={540} cy={1920} r={360} /><line x1={0} y1={1920} x2={1080} y2={1920} /><circle cx={540} cy={1920} r={720} /><circle cx={540} cy={0} r={360} /></g>
      </svg>
      {cards.map((c, i) => {
        const [sx, sy, sr] = start[i]; const [fx, fy, fr] = fanPos[i];
        const x = sx + (fx - sx) * fan, y = sy + (fy - sy) * fan, r = sr + (fr - sr) * fan;
        const mx = x + (540 - 170 - x) * merge, my = y + (560 - 300 - y) * merge;
        const sc = 1 - 0.75 * merge;
        return (
          <div key={i} style={{position: 'absolute', left: mx, top: my, width: 340, height: 604, overflow: 'hidden', borderRadius: 18, boxShadow: '0 30px 60px rgba(0,0,0,0.5)',
            transform: `rotate(${r * (1 - merge)}deg) scale(${sc})`, opacity: 1 - interpolate(merge, [0.7, 1], [0, 1], cl)}}>
            <Vid src={c.src} at={c.at} />
          </div>
        );
      })}
      <Img src={staticFile(LOGO)} style={{position: 'absolute', left: 540 - 140, top: 300, width: 280, opacity: logo, transform: `scale(${0.8 + 0.2 * logo})`}} />
      <div style={{position: 'absolute', top: 660, width: 1080, textAlign: 'center'}}>
        {lines.map((l, i) => {
          const k = interpolate(t, [lineAt[i], lineAt[i] + 0.28], [0, 1], {...cl, easing: out3});
          return <div key={i} style={{overflow: 'hidden', height: 118}}><div style={{fontFamily: TITLE, fontWeight: 800, fontSize: 112, lineHeight: 1.04, color: i === 2 ? C.gold : '#fff', transform: `translateY(${(1 - k) * 100}%)`}}>{l}</div></div>;
        })}
      </div>
      <div style={{position: 'absolute', top: 1060, width: 1080, textAlign: 'center', opacity: dm, transform: `translateY(${(1 - dm) * 24}px)`}}>
        <div style={{fontFamily: TITLE, fontWeight: 600, fontSize: 38, letterSpacing: 12, color: '#fff'}}>WORK WITH E2A</div>
        <div style={{display: 'inline-flex', alignItems: 'baseline', gap: 24, marginTop: 20, background: C.gold, padding: '14px 44px', borderRadius: 10,
          transform: `scale(${1 + 0.025 * Math.sin(Math.max(0, t - 2.2) * 4.2)})`}}>
          <span style={{fontFamily: TITLE, fontWeight: 600, fontSize: 50, letterSpacing: 6, color: C.ink}}>DM US</span>
          <span style={{fontFamily: TITLE, fontWeight: 800, fontSize: 84, letterSpacing: 4, color: C.ink}}>“CONTENT”</span>
        </div>
        <div style={{fontFamily: BODY, fontWeight: 500, fontSize: 29, color: '#ffffffb0', marginTop: 22}}>Clubs · Academies · Federations · Sports brands</div>
      </div>
    </AbsoluteFill>
  );
  return <ReelShell p={loopP} t={0} counters={false}>{inner}</ReelShell>;
};

const SegView: React.FC<{s: Seg4}> = ({s}) => {
  switch (s.kind) {
    case 'hook': return <Hook s={s} />;
    case 'analysis': return <Analysis s={s} />;
    case 'proof': return <Proof s={s} />;
    case 'transform': return <Transform s={s} />;
    case 'vertex': return <Vertex s={s} />;
    case 'close': return <Close s={s} />;
    default: return <Shot s={s} />;
  }
};

// E2A Minimal White Subtitles: white only, no box, no coloured words, 1-2 lines synced to the real voice
const SubView: React.FC<{s: Sub4}> = ({s}) => {
  const f = useCurrentFrame(); const a = interpolate(f, [0, 3], [0, 1], cl);
  return (
    <div style={{position: 'absolute', top: s.y ?? 1300, width: s.w ?? 860, left: s.x ?? 110, textAlign: 'center', opacity: a}}>
      <span style={{fontFamily: BODY, fontWeight: 600, fontSize: 60, lineHeight: 1.14, color: '#FFFFFF', textShadow: '0 2px 4px rgba(0,0,0,0.9), 0 0 24px rgba(0,0,0,0.65)'}}>{s.text}</span>
    </div>
  );
};

export const StudioV4: React.FC<V4Props> = (p) => (
  <AbsoluteFill style={{background: '#000'}}>
    {p.segs.map((s, i) => (
      <Sequence key={`s${i}`} from={S(s.from)} durationInFrames={Math.max(1, S(s.to) - S(s.from))}><SegView s={s} /></Sequence>
    ))}
    {(p.subs ?? []).map((s, i) => (
      <Sequence key={`u${i}`} from={S(s.from)} durationInFrames={Math.max(1, S(s.to) - S(s.from))}><SubView s={s} /></Sequence>
    ))}
    {p.internal && <div style={{position: 'absolute', top: 24, left: 0, width: 1080, textAlign: 'center', fontFamily: BODY, fontWeight: 600, fontSize: 22, letterSpacing: 2, color: '#ffde59'}}>{p.internal}</div>}
  </AbsoluteFill>
);
