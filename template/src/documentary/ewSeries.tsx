// E2A — THE EUROPEAN WAY series kit v1 (2026-12-08, built for EP02 "The Kid Who Conquered Europe").
// Data-driven, player-agnostic pieces for future episodes (swap photos / ages / clubs / achievements, keep the look):
//   SeriesPhoto      face-aligned photograph: give the face centre + face height in source pixels and the face position/size
//                    on screen; every photo of the same player lands with the face in the same place -> clean match cuts
//                    across ages (no morphing, no AI). Ken Burns = animate faceH; mask entrances (wipe / iris / bars).
//   AgeNumber        huge age counter that rolls from the previous age (13 -> 16 -> 19), gold, depth-layered
//   Chip             short label pill (year · event) for milestones
//   RouteBubble      a circular portrait that travels along a map arc (journey A -> B)
//   CareerRail       horizontal year rail with photo thumbnails (development years)
//   LightRays        soft gold rays for trophy / climax moments (no lens-flare plugin, pure CSS)
//   GrainVignette    film grain + vignette so photos of different sources sit in one grade
// Content (which photo, which age, which words) lives in the episode file; nothing here is Luka-specific.
import React from 'react';
import {AbsoluteFill, Img, staticFile, random} from 'remotion';
import {BODY} from '../theme';
import {DISPLAY, GOLD, GOLD_DEEP, NAVY, NAVY2, WHITE, clamp, eo, eio} from './EuropeanWay';

export type SeriesImage = {
  src: string; // path under public/
  w: number; // source pixel size
  h: number;
  face: [number, number]; // face centre in source px
  faceH: number; // face height (chin -> hairline) in source px
  credit: string; // on-screen attribution
  caption?: string; // date / event, shown after the credit
};

export type Mask = 'none' | 'wipeL' | 'wipeR' | 'wipeUp' | 'iris' | 'bars';

/** clip-path for an entrance mask, p 0..1 */
export const maskClip = (m: Mask, p: number, cx = 50, cy = 45): string | undefined => {
  const q = eio(p);
  if (m === 'none' || q >= 1) return undefined;
  if (m === 'wipeL') return `inset(0 ${100 - 100 * q}% 0 0)`;
  if (m === 'wipeR') return `inset(0 0 0 ${100 - 100 * q}%)`;
  if (m === 'wipeUp') return `inset(${100 - 100 * q}% 0 0 0)`;
  if (m === 'iris') return `circle(${(q * 120).toFixed(2)}% at ${cx}% ${cy}%)`;
  // bars: a diagonal parallelogram that opens
  const a = -30 + 160 * q;
  return `polygon(${a - 30}% 0, ${a + 30}% 0, ${a - 10}% 100%, ${a - 70}% 100%)`;
};

/**
 * Face-aligned photograph. The image is scaled so the face is faceSize px tall and its centre sits at (fx, fy) on screen
 * (inside the box). Never stretched: one uniform scale. If the scaled image would not cover the box, it is scaled up just
 * enough (coverage wins over face size) and the face position is kept as close as possible.
 */
export const SeriesPhoto: React.FC<{
  img: SeriesImage; box?: {x: number; y: number; w: number; h: number}; fx?: number; fy?: number; faceSize: number;
  a?: number; mask?: Mask; maskP?: number; maskAt?: [number, number]; grade?: 'doc' | 'warm' | 'cold' | 'bw'; blur?: number; dim?: number; radius?: number; border?: string; flip?: boolean;
}> = ({img, box = {x: 0, y: 0, w: 1080, h: 1920}, fx, fy, faceSize, a = 1, mask = 'none', maskP = 1, maskAt = [50, 45], grade = 'doc', blur = 0, dim = 0, radius = 0, border, flip = false}) => {
  if (a <= 0) return null;
  const tx = fx ?? box.w / 2;
  const ty = fy ?? box.h * 0.38;
  let s = faceSize / img.faceH;
  s = Math.max(s, box.w / img.w, box.h / img.h);
  const W = img.w * s, H = img.h * s;
  const fcx = (flip ? img.w - img.face[0] : img.face[0]) * s, fcy = img.face[1] * s;
  const left = clamp(tx - fcx, box.w - W, 0);
  const top = clamp(ty - fcy, box.h - H, 0);
  const filt = {
    doc: 'contrast(1.08) saturate(0.92)',
    warm: 'contrast(1.1) saturate(1.05) sepia(0.12)',
    cold: 'contrast(1.06) saturate(0.85) hue-rotate(-6deg)',
    bw: 'grayscale(1) contrast(1.15)',
  }[grade];
  return (
    <div style={{position: 'absolute', left: box.x, top: box.y, width: box.w, height: box.h, overflow: 'hidden', opacity: a, borderRadius: radius, clipPath: maskClip(mask, maskP, maskAt[0], maskAt[1]), border, boxSizing: 'border-box'}}>
      <Img src={staticFile(img.src)} style={{position: 'absolute', left, top, width: W, height: H, maxWidth: 'none', transform: flip ? 'scaleX(-1)' : undefined, filter: `${filt}${blur ? ` blur(${blur}px)` : ''}${dim ? ` brightness(${1 - dim})` : ''}`}} />
    </div>
  );
};

/** age counter that rolls from `from` to `to` when it changes; digits are Anton, gold, with a soft depth shadow */
export const AgeNumber: React.FC<{value: number; from?: number; p?: number; x?: number; y: number; size: number; color?: string; a?: number; align?: 'center' | 'left' | 'right'; outline?: boolean}> = ({
  value, from, p = 1, x = 540, y, size, color = GOLD, a = 1, align = 'center', outline = false,
}) => {
  if (a <= 0) return null;
  const q = eo(p);
  const shown = from === undefined ? value : Math.round(from + (value - from) * q);
  const punch = from === undefined ? 1 : 1 + 0.08 * Math.sin(Math.PI * clamp(p * 1.2));
  const tf = align === 'center' ? 'translateX(-50%)' : align === 'right' ? 'translateX(-100%)' : '';
  return (
    <div style={{position: 'absolute', left: x, top: y, transform: `${tf} scale(${punch})`, transformOrigin: 'center', opacity: a, fontFamily: DISPLAY, fontSize: size, lineHeight: 0.9, letterSpacing: size * 0.01,
      color: outline ? 'transparent' : color, WebkitTextStroke: outline ? `${Math.max(3, size * 0.012)}px ${color}` : undefined,
      textShadow: outline ? undefined : `0 ${size * 0.02}px 0 ${GOLD_DEEP}, 0 ${size * 0.05}px ${size * 0.12}px rgba(0,0,0,0.55)`}}>
      {shown}
    </div>
  );
};

export const Chip: React.FC<{text: string; x?: number; y: number; a?: number; enter?: number; gold?: boolean; size?: number; align?: 'center' | 'left' | 'right'}> = ({text, x = 540, y, a = 1, enter = 1, gold = false, size = 30, align = 'center'}) => {
  if (a <= 0 || enter <= 0) return null;
  const e = eo(enter);
  const tf = align === 'center' ? 'translateX(-50%)' : align === 'right' ? 'translateX(-100%)' : '';
  return (
    <div style={{position: 'absolute', left: x, top: y, transform: `${tf} translateY(${(1 - e) * 24}px)`, opacity: a * clamp(enter * 2), whiteSpace: 'nowrap',
      padding: `${size * 0.32}px ${size * 0.8}px`, borderRadius: size * 0.4, background: gold ? GOLD : 'rgba(11,28,61,0.88)', border: `3px solid ${gold ? GOLD : 'rgba(201,162,77,0.85)'}`,
      fontFamily: BODY, fontWeight: 800, fontSize: size, letterSpacing: size * 0.09, color: gold ? NAVY : WHITE, boxShadow: '0 10px 26px rgba(0,0,0,0.45)'}}>
      {text}
    </div>
  );
};

/** soft gold light rays behind a subject (climax / trophy). p = intensity 0..1, rot in deg (slowly animated by caller) */
export const LightRays: React.FC<{cx: number; cy: number; p: number; rot: number; n?: number}> = ({cx, cy, p, rot, n = 14}) =>
  p <= 0 ? null : (
    <AbsoluteFill style={{opacity: p, mixBlendMode: 'screen'}}>
      <div style={{position: 'absolute', left: cx - 1400, top: cy - 1400, width: 2800, height: 2800, transform: `rotate(${rot}deg)`,
        background: `repeating-conic-gradient(from 0deg, rgba(201,162,77,0.32) 0deg ${180 / n / 2}deg, rgba(201,162,77,0) ${180 / n}deg ${360 / n}deg)`,
        WebkitMaskImage: 'radial-gradient(circle, rgba(0,0,0,1) 0%, rgba(0,0,0,0.5) 25%, rgba(0,0,0,0) 55%)', maskImage: 'radial-gradient(circle, rgba(0,0,0,1) 0%, rgba(0,0,0,0.5) 25%, rgba(0,0,0,0) 55%)'}} />
      <div style={{position: 'absolute', left: cx - 500, top: cy - 500, width: 1000, height: 1000, borderRadius: 500, background: 'radial-gradient(circle, rgba(255,226,150,0.35), rgba(201,162,77,0) 70%)'}} />
    </AbsoluteFill>
  );

/** per-frame film grain (seeded, deterministic) + vignette: unifies photos from different cameras */
export const GrainVignette: React.FC<{frame: number; grain?: number; vig?: number}> = ({frame, grain = 0.06, vig = 0.55}) => {
  const ox = Math.floor(random(`gx${frame}`) * 200), oy = Math.floor(random(`gy${frame}`) * 200);
  return (
    <>
      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 52%, rgba(0,0,0,${vig}) 100%)`, pointerEvents: 'none'}} />
      <AbsoluteFill style={{opacity: grain, mixBlendMode: 'overlay', pointerEvents: 'none',
        backgroundImage: `url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' seed='${frame % 7}'/></filter><rect width='240' height='240' filter='url(%23n)'/></svg>")`,
        backgroundPosition: `${ox}px ${oy}px`}} />
    </>
  );
};

/** circular portrait bubble (used on maps / rails) */
export const Bubble: React.FC<{img: SeriesImage; x: number; y: number; r: number; a?: number; ring?: string}> = ({img, x, y, r, a = 1, ring = GOLD}) =>
  a <= 0 ? null : (
    <div style={{position: 'absolute', left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: r, overflow: 'hidden', border: `5px solid ${ring}`, opacity: a, boxShadow: '0 14px 34px rgba(0,0,0,0.55)', background: NAVY2}}>
      <SeriesPhoto img={img} box={{x: 0, y: 0, w: 2 * r - 10, h: 2 * r - 10}} fx={r - 5} fy={r - 5} faceSize={r * 0.95} />
    </div>
  );

/** point on the same quadratic arc arcPath() draws (EuropeanWay.tsx), u 0..1 */
export const arcPoint = (a: [number, number], b: [number, number], u: number, lift = 0.28): [number, number] => {
  const m: [number, number] = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  const dx = b[0] - a[0], dy = b[1] - a[1];
  const L = Math.hypot(dx, dy) || 1;
  const c: [number, number] = [m[0] + (dy / L) * L * lift, m[1] - Math.abs((dx / L) * L * lift)];
  const v = 1 - u;
  return [v * v * a[0] + 2 * v * u * c[0] + u * u * b[0], v * v * a[1] + 2 * v * u * c[1] + u * u * b[1]];
};

/** horizontal career rail: years with thumbnails that light up in order; `lit` = index progress (0..n) */
export const CareerRail: React.FC<{items: {year: string; img: SeriesImage; tag?: string}[]; y: number; lit: number; a?: number; focus?: number}> = ({items, y, lit, a = 1, focus = -1}) => {
  if (a <= 0) return null;
  const n = items.length;
  const X0 = 130, X1 = 950;
  const xs = items.map((_, i) => X0 + ((X1 - X0) * i) / (n - 1));
  const line = clamp(lit / (n - 1)) * (X1 - X0);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, height: 520, opacity: a}}>
      <div style={{position: 'absolute', left: X0, width: X1 - X0, top: 360, height: 6, borderRadius: 3, background: 'rgba(255,255,255,0.2)'}} />
      <div style={{position: 'absolute', left: X0, width: line, top: 360, height: 6, borderRadius: 3, background: GOLD, boxShadow: '0 0 16px rgba(201,162,77,0.8)'}} />
      {items.map((it, i) => {
        const l = clamp(lit - i + 1);
        const f = i === focus ? 1 : 0;
        const W = 190 + 40 * f, H = 260 + 50 * f;
        return (
          <div key={it.year} style={{position: 'absolute', left: xs[i] - W / 2, top: 330 - H - 20 * l, width: W, opacity: 0.25 + 0.75 * eo(l)}}>
            <div style={{position: 'relative', width: W, height: H, borderRadius: 16, overflow: 'hidden', border: `4px solid ${l > 0.5 ? GOLD : 'rgba(255,255,255,0.3)'}`, boxShadow: l > 0.5 ? '0 0 26px rgba(201,162,77,0.55)' : undefined, transform: `scale(${0.92 + 0.08 * eo(l)})`}}>
              <SeriesPhoto img={it.img} box={{x: 0, y: 0, w: W - 8, h: H - 8}} fx={(W - 8) / 2} fy={(H - 8) * 0.36} faceSize={H * 0.26} grade={l > 0.5 ? 'doc' : 'bw'} />
            </div>
            <div style={{position: 'absolute', left: W / 2 - 22, top: H + 22 + 20 * l, width: 44, height: 44, borderRadius: 22, background: l > 0.5 ? GOLD : NAVY2, border: `5px solid ${GOLD}`}} />
            <div style={{position: 'absolute', left: -60, right: -60, top: H + 82 + 20 * l, textAlign: 'center', fontFamily: DISPLAY, fontSize: 52, color: l > 0.5 ? WHITE : 'rgba(255,255,255,0.5)'}}>{it.year}</div>
            {it.tag && <div style={{position: 'absolute', left: -80, right: -80, top: H + 146 + 20 * l, textAlign: 'center', fontFamily: BODY, fontWeight: 800, fontSize: 19, letterSpacing: 1.5, color: GOLD, opacity: eo(l), lineHeight: 1.25}}>{it.tag}</div>}
          </div>
        );
      })}
    </div>
  );
};
