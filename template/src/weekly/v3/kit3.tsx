// E2A Weekly V3 — premium editorial kit (EP001 V003, 22 Dec 2026).
// Few elements, perfectly placed: team palettes, two type families (Anton display + Inter body),
// layered photo / giant type / cut-out / foreground text, purposeful reveals. No outlines, no patterns, no dev labels.
import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {clamp01, easeOut, easeInOut} from '../kit';
import '../../theme';

export const W = 1080, H = 1920;
export const DISPLAY = 'Anton, Impact, sans-serif';
export const BODY = 'Inter, Arial, sans-serif';
// Key zone for graphics (IG Reels / TikTok / Shorts UI safe): y 220–1310, x 60–1010; captions live at y 1360–1500.
export const ZONE = {top: 220, bottom: 1310, left: 64, right: 1016, capTop: 1365};

/** Team palettes (owner brief §19). One object per club; scenes never hard-code a club colour. */
export const PAL = {
  e2a: {bg: '#0B1C3D', deep: '#050D1F', acc: '#C9A24D', acc2: '#A9842F', fg: '#FFFFFF'},
  gsw: {blue: '#1D428A', yellow: '#FFC72C', cream: '#F3EFE6', ink: '#0E1E3F'},
  mil: {green: '#00471B', cream: '#EEE4CF', ink: '#062B13', black: '#0A0F0C'},
  bos: {green: '#007A33', deep: '#04281A', ink: '#021A10', white: '#FFFFFF'},
  mia: {black: '#0A0A0B', red: '#C8102E', deep: '#2A0309', yellow: '#F9A01B'},
  zvz: {red: '#C8102E', deep: '#5E0612', white: '#FFFFFF', black: '#0B0B0D'},
  emi: {red: '#D7141A', paper: '#F6F4F0', ink: '#141414', grey: '#8A8A8A'},
  wnba: {navy: '#0C2340', deep: '#061428', red: '#C8102E', orange: '#FA4616'},
  ahly: {red: '#7A0E14', deep: '#1E0204', gold: '#D9B45A', white: '#FFFFFF'},
};

export type Asset = {src: string; w: number; h: number; kind: string};
export type Cues = Record<string, number>;

export const p01 = (t: number, a: number, b: number, ease: (x: number) => number = easeOut) =>
  ease(clamp01((t - a) / Math.max(1e-6, b - a)));
export const lerp = (a: number, b: number, x: number) => a + (b - a) * x;
export {easeOut, easeInOut, clamp01};

/** fade/rise in at a, out at b (if given) */
export const inOut = (t: number, a: number, dIn = 0.28, b?: number, dOut = 0.22) =>
  p01(t, a, a + dIn) * (b === undefined ? 1 : 1 - p01(t, b - dOut, b, easeInOut));

// ------------------------------------------------------------------ backgrounds
export const Bg: React.FC<{c1: string; c2?: string; at?: string; style?: React.CSSProperties}> = ({c1, c2, at = '50% 35%', style}) => (
  <AbsoluteFill style={{background: c2 ? `radial-gradient(130% 90% at ${at}, ${c1} 0%, ${c2} 100%)` : c1, ...style}} />
);

/** Subtle light leak / vignette to give depth without patterns. */
export const Vignette: React.FC<{o?: number}> = ({o = 0.55}) => (
  <AbsoluteFill style={{background: `radial-gradient(120% 80% at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,${o}) 100%)`}} />
);

// ------------------------------------------------------------------ images
/** Cut-out (transparent PNG). cx = horizontal centre, bottom = y of its lower edge. fade = px faded at the bottom edge. */
export const Cut: React.FC<{a: Asset; h?: number; w?: number; cx: number; bottom: number; fade?: number; shadow?: boolean;
  scale?: number; dx?: number; dy?: number; flip?: boolean; style?: React.CSSProperties; origin?: string}> =
  ({a, h, w, cx, bottom, fade = 0, shadow = true, scale = 1, dx = 0, dy = 0, flip, style, origin = '50% 100%'}) => {
    const hh = h ?? (w! * a.h) / a.w;
    const ww = w ?? (h! * a.w) / a.h;
    const mask = fade ? `linear-gradient(to top, transparent 0px, black ${fade}px)` : undefined;
    return (
      // filter on a wrapper, mask on the image: filter + mask on one element made swangle paint a box of backdrop over the text behind
      <div style={{position: 'absolute', left: cx - ww / 2 + dx, top: bottom - hh + dy, width: ww, height: hh,
        transform: `scale(${scale})${flip ? ' scaleX(-1)' : ''}`, transformOrigin: origin,
        filter: shadow ? 'drop-shadow(0 26px 36px rgba(0,0,0,0.38))' : undefined, ...style}}>
        <Img src={staticFile(a.src)} style={{width: '100%', height: '100%', display: 'block', WebkitMaskImage: mask, maskImage: mask}} />
      </div>
    );
  };

/** Framed photo (object-fit cover inside a box), optional focus and slow push. */
export const Pic: React.FC<{a: Asset; x: number; y: number; w: number; h: number; focus?: [number, number]; push?: number;
  radius?: number; style?: React.CSSProperties; imgStyle?: React.CSSProperties; children?: React.ReactNode}> =
  ({a, x, y, w, h, focus = [0.5, 0.5], push = 0, radius = 0, style, imgStyle, children}) => (
    <div style={{position: 'absolute', left: x, top: y, width: w, height: h, overflow: 'hidden', borderRadius: radius, ...style}}>
      <Img src={staticFile(a.src)} style={{width: '100%', height: '100%', objectFit: 'cover',
        objectPosition: `${focus[0] * 100}% ${focus[1] * 100}%`, transform: `scale(${1 + push})`, transformOrigin: `${focus[0] * 100}% ${focus[1] * 100}%`, ...imgStyle}} />
      {children}
    </div>
  );

/** Small, honest archive label (owner §10/§16: file photos must not mislead). */
export const FileTag: React.FC<{x: number; y: number; text?: string; dark?: boolean}> = ({x, y, text = 'FILE PHOTO', dark = true}) => (
  <div style={{position: 'absolute', left: x, top: y, padding: '7px 12px 6px', background: dark ? 'rgba(0,0,0,0.55)' : 'rgba(255,255,255,0.8)',
    color: dark ? 'rgba(255,255,255,0.92)' : '#111', fontFamily: BODY, fontWeight: 700, fontSize: 19, letterSpacing: 2.4, borderRadius: 4}}>{text}</div>
);

// ------------------------------------------------------------------ type
export const Kicker: React.FC<{children: React.ReactNode; color: string; size?: number; ls?: number; style?: React.CSSProperties}> =
  ({children, color, size = 30, ls = 6, style}) => (
    <div style={{fontFamily: BODY, fontWeight: 800, fontSize: size, letterSpacing: ls, color, textTransform: 'uppercase', ...style}}>{children}</div>
  );

export const Disp: React.FC<{children: React.ReactNode; size: number; color: string; lh?: number; ls?: number; style?: React.CSSProperties}> =
  ({children, size, color, lh = 0.9, ls = 0, style}) => (
    <div style={{fontFamily: DISPLAY, fontSize: size, lineHeight: lh, letterSpacing: ls, color, textTransform: 'uppercase', whiteSpace: 'nowrap', ...style}}>{children}</div>
  );

/** Mask reveal: content slides out from behind an invisible edge (no boxes, no outlines). */
export const Reveal: React.FC<{p: number; dir?: 'up' | 'down' | 'left' | 'right'; dist?: number; style?: React.CSSProperties; children: React.ReactNode}> =
  ({p, dir = 'up', dist = 1, style, children}) => {
    const q = 1 - p;
    const tr = dir === 'up' ? `translateY(${q * 100 * dist}%)` : dir === 'down' ? `translateY(${-q * 100 * dist}%)`
      : dir === 'left' ? `translateX(${q * 100 * dist}%)` : `translateX(${-q * 100 * dist}%)`;
    return (
      <div style={{overflow: 'hidden', ...style}}>
        <div style={{transform: tr, opacity: p > 0 ? 1 : 0}}>{children}</div>
      </div>
    );
  };

/** Number transform: the old value leaves upward through a mask while the new one rises in (no long count-ups). */
export const Swap: React.FC<{a: React.ReactNode; b: React.ReactNode; p: number; style?: React.CSSProperties}> = ({a, b, p, style}) => {
  const h = Number(style?.height ?? 200);
  return (
    <div style={{position: 'relative', overflow: 'hidden', ...style}}>
      <div style={{position: 'absolute', left: 0, top: 0, right: 0, transform: `translateY(${-p * h * 1.05}px)`, opacity: p >= 1 ? 0 : 1}}>{a}</div>
      <div style={{position: 'absolute', left: 0, top: 0, right: 0, transform: `translateY(${(1 - p) * h * 1.05}px)`, opacity: p <= 0 ? 0 : 1}}>{b}</div>
    </div>
  );
};

/** Thin connector line (stat → subject). */
export const Line: React.FC<{x1: number; y1: number; x2: number; y2: number; p: number; color?: string; w?: number}> =
  ({x1, y1, x2, y2, p, color = 'rgba(255,255,255,0.7)', w = 2}) => {
    const len = Math.hypot(x2 - x1, y2 - y1); const ang = Math.atan2(y2 - y1, x2 - x1);
    return <div style={{position: 'absolute', left: x1, top: y1, width: len * p, height: w, background: color,
      transform: `rotate(${ang}rad)`, transformOrigin: '0 50%'}} />;
  };

export const Dot: React.FC<{x: number; y: number; r?: number; color: string; p?: number}> = ({x, y, r = 7, color, p = 1}) => (
  <div style={{position: 'absolute', left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: r, background: color, transform: `scale(${p})`}} />
);
