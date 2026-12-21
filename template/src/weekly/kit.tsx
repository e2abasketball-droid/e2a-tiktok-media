// E2A Weekly — shared design kit (colours, type, easing, photo layer). One place to restyle the series.
import React from 'react';
import {Img, interpolate, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import '../theme'; // registers Anton + Inter (brand rule 4)

export const C = {
  navy: '#0B1C3D', navyDeep: '#06122A', gold: '#C9A24D', goldDeep: '#A9842F', white: '#FFFFFF', black: '#05070D',
  red: '#E0303A', grey: 'rgba(255,255,255,0.55)',
};
export const DISPLAY = 'Anton, Impact, sans-serif';
export const BODY = 'Inter, Arial, sans-serif';
export const W = 1080, H = 1920;
// Safe zones for IG Reels / TikTok / Shorts (px). Nothing important outside them.
export const SAFE = {top: 200, bottom: 1560, left: 70, right: 960};

export type Shot = {type: string; start: number; end: number; [k: string]: any};

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

/** seconds since the shot started (local), and shot length */
export const useLocal = (shot: Shot) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = f / fps; // inside a <Sequence from=start>, frame is already local
  return {t, f, fps, len: shot.end - shot.start};
};

export const prog = (t: number, a: number, b: number, ease = easeOut) => ease(clamp01((t - a) / Math.max(1e-6, b - a)));

export const src = (base: string, p: string) => staticFile(base + p);

/** Full-bleed documentary photo. Static composition + small lateral parallax drift (no automatic zoom, owner rule 14 Dec).
 *  Optional cut-out (same canvas as the photo) is drawn by <Cutout> on top so text can sit between the two layers. */
export const Photo: React.FC<{base: string; img: string; focus?: number[]; drift?: string; t: number; len: number;
  dim?: number; grade?: string; style?: React.CSSProperties}> = ({base, img, focus = [0.5, 0.5], drift, t, len, dim = 0.45, grade, style}) => {
  const p = clamp01(t / Math.max(0.5, len));
  const d = 26; // px of travel over the whole shot
  const dx = drift === 'left' ? -d * p : drift === 'right' ? d * p : 0;
  const dy = drift === 'up' ? -d * p : drift === 'down' ? d * p : 0;
  return (
    <div style={{position: 'absolute', inset: 0, overflow: 'hidden', ...style}}>
      <Img src={src(base, img)} style={{position: 'absolute', left: -40, top: -40, width: W + 80, height: H + 80, objectFit: 'cover',
        objectPosition: `${focus[0] * 100}% ${focus[1] * 100}%`, transform: `translate(${dx}px, ${dy}px)`,
        filter: grade ?? 'contrast(1.08) saturate(1.05)'}} />
      <div style={{position: 'absolute', inset: 0, background: `linear-gradient(180deg, rgba(6,18,42,${dim * 0.9}) 0%, rgba(6,18,42,${dim * 0.35}) 35%, rgba(6,18,42,${dim * 0.8}) 70%, rgba(6,18,42,${Math.min(0.96, dim + 0.45)}) 100%)`}} />
    </div>
  );
};

export const Cutout: React.FC<{base: string; cut: string; focus?: number[]; drift?: string; t: number; len: number; style?: React.CSSProperties}> =
  ({base, cut, focus = [0.5, 0.5], drift, t, len, style}) => {
  const p = clamp01(t / Math.max(0.5, len));
  const d = 26;
  const dx = drift === 'left' ? -d * p : drift === 'right' ? d * p : 0;
  const dy = drift === 'up' ? -d * p : drift === 'down' ? d * p : 0;
  return <Img src={src(base, cut)} style={{position: 'absolute', left: -40, top: -40, width: W + 80, height: H + 80, objectFit: 'cover',
    objectPosition: `${focus[0] * 100}% ${focus[1] * 100}%`, transform: `translate(${dx}px, ${dy}px)`,
    filter: 'drop-shadow(0 18px 40px rgba(0,0,0,0.55)) contrast(1.08) saturate(1.05)', ...style}} />;
};

/** Thin court-line texture used on graphic (non-photo) shots, so plates never look like a flat web page. */
export const CourtPlate: React.FC<{accent: string; t: number}> = ({accent, t}) => (
  <div style={{position: 'absolute', inset: 0, background: `radial-gradient(120% 70% at 50% 38%, ${accent}33 0%, ${C.navy} 46%, ${C.navyDeep} 100%)`}}>
    <svg width={W} height={H} style={{position: 'absolute', inset: 0, opacity: 0.16}}>
      <g fill="none" stroke="#fff" strokeWidth={3} transform={`translate(0 ${-10 * clamp01(t / 3)})`}>
        <circle cx={540} cy={1180} r={170} />
        <line x1={0} y1={1180} x2={W} y2={1180} />
        <path d="M 60 420 L 60 600 Q 540 1060 1020 600 L 1020 420" />
        <rect x={360} y={420} width={360} height={380} />
        <circle cx={540} cy={800} r={120} />
      </g>
    </svg>
  </div>
);

export const fmt = (n: number) => Math.round(n).toLocaleString('en-US');

/** Small honest source / licence line for every documentary image (CC BY / BY-SA attribution). */
export const Credit: React.FC<{text?: string; t: number}> = ({text, t}) => !text ? null : (
  <div style={{position: 'absolute', left: SAFE.left, top: 1318, fontFamily: BODY, fontSize: 19, fontWeight: 500, letterSpacing: 0.4,
    color: 'rgba(255,255,255,0.62)', opacity: prog(t, 0.15, 0.45), textShadow: '0 1px 4px rgba(0,0,0,0.8)', maxWidth: 820}}>{text}</div>
);

export const ScoreBug: React.FC<{s: any; t: number; accent: string; delay?: number; y?: number}> = ({s, t, accent, delay = 0.35, y = 1150}) => {
  if (!s) return null;
  const p = prog(t, delay, delay + 0.35);
  const aWin = s.as > s.bs;
  const cell = (name: string, score: number, win: boolean) => (
    <div style={{display: 'flex', alignItems: 'baseline', gap: 14}}>
      <span style={{fontFamily: BODY, fontWeight: 800, fontSize: 30, letterSpacing: 1.5, color: win ? C.white : C.grey}}>{name}</span>
      <span style={{fontFamily: DISPLAY, fontSize: 58, color: win ? accent : C.grey}}>{Math.round(score * prog(t, delay, delay + 0.8))}</span>
    </div>
  );
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', flexDirection: 'column', alignItems: 'center',
      opacity: p, transform: `translateY(${(1 - p) * 24}px)`}}>
      <div style={{display: 'flex', gap: 34, alignItems: 'baseline', padding: '6px 0', borderTop: `3px solid ${accent}`, borderBottom: '1px solid rgba(255,255,255,0.25)'}}>
        {cell(s.a, s.as, aWin)}<span style={{fontFamily: DISPLAY, fontSize: 40, color: C.grey}}>–</span>{cell(s.b, s.bs, !aWin)}
      </div>
      {s.note && <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 22, letterSpacing: 3, color: C.grey, marginTop: 8}}>{s.note}</div>}
    </div>
  );
};

/** Big display text with a mask reveal (wipe from below), used for titles and numbers. */
export const Reveal: React.FC<{t: number; at?: number; dur?: number; children: React.ReactNode; style?: React.CSSProperties}> =
  ({t, at = 0, dur = 0.32, children, style}) => {
  const p = prog(t, at, at + dur);
  return (
    <div style={{overflow: 'hidden', ...style}}>
      <div style={{transform: `translateY(${(1 - p) * 105}%)`}}>{children}</div>
    </div>
  );
};

export const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
export {interpolate};
