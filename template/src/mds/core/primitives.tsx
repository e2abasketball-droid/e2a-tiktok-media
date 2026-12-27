// MDS v1 — shared visual primitives: backdrops, court drawing, logo, labels, gallery caption.
// Minimal by design: navy field, hairline court geometry, gold used as the single accent.
import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {C, FONT, TRACK} from './tokens';
import {LOGO, LOGO_ASPECT} from '../../brand';

/** Flat navy field with an optional very soft vignette (no neon, no generic gradients). */
export const Field: React.FC<{color?: string; vignette?: number; children?: React.ReactNode; style?: React.CSSProperties}> = ({color = C.navy, vignette = 0.35, children, style}) => (
  <AbsoluteFill style={{background: color, ...style}}>
    {vignette > 0 && (
      <AbsoluteFill style={{background: `radial-gradient(ellipse 85% 70% at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,${vignette}) 100%)`}} />
    )}
    {children}
  </AbsoluteFill>
);

/** Half court in FIBA metres drawn into an SVG viewBox (x: -7.5..7.5, y: 0 baseline .. 14 half line). */
export const HalfCourtSVG: React.FC<{stroke?: string; width?: number; opacity?: number; style?: React.CSSProperties; children?: React.ReactNode}> = ({stroke = C.white, width = 0.05, opacity = 0.35, style, children}) => {
  const arc = (() => {
    // 3pt: corners 0.9 m from sideline up to 2.99 m, arc radius 6.75 from basket (0, 1.575)
    const r = 6.75, by = 1.575, cx = 6.6;
    const yC = by + Math.sqrt(r * r - cx * cx);
    return `M ${-cx} 0 L ${-cx} ${yC.toFixed(3)} A ${r} ${r} 0 0 0 ${cx} ${yC.toFixed(3)} L ${cx} 0`;
  })();
  return (
    <svg viewBox="-7.8 -0.3 15.6 14.6" style={{overflow: 'visible', ...style}}>
      <g fill="none" stroke={stroke} strokeWidth={width} opacity={opacity} strokeLinecap="round">
        <rect x={-7.5} y={0} width={15} height={14} />
        <path d={arc} />
        <rect x={-2.45} y={0} width={4.9} height={5.8} />
        <circle cx={0} cy={5.8} r={1.8} />
        <path d="M -1.25 1.575 A 1.25 1.25 0 0 0 1.25 1.575" />
        <circle cx={0} cy={1.575} r={0.225} />
        <line x1={-0.9} y1={1.2} x2={0.9} y2={1.2} />
        <path d="M -1.8 14 A 1.8 1.8 0 0 1 1.8 14" />
      </g>
      {children}
    </svg>
  );
};

export const Logo: React.FC<{h: number; style?: React.CSSProperties}> = ({h, style}) => (
  <Img src={staticFile(LOGO)} style={{height: h, width: h * LOGO_ASPECT, objectFit: 'contain', ...style}} />
);

/** Auxiliary label (level 4): small caps, tracked, gold or white. */
export const Tag: React.FC<{children: React.ReactNode; color?: string; size?: number; style?: React.CSSProperties}> = ({children, color = C.gold, size = 30, style}) => (
  <div style={{fontFamily: FONT.sub, fontWeight: 700, fontSize: size, letterSpacing: TRACK.label, textTransform: 'uppercase', color, ...style}}>{children}</div>
);

/** Caption used ONLY in gallery / showcase compositions to name the component on screen. */
export const GalleryCaption: React.FC<{index?: number; name: string; note?: string; dark?: boolean}> = ({index, name, note, dark = true}) => (
  <div style={{position: 'absolute', left: 64, right: 64, bottom: 120, display: 'flex', flexDirection: 'column', gap: 8, zIndex: 50}}>
    <div style={{display: 'flex', alignItems: 'baseline', gap: 18}}>
      {index !== undefined && <span style={{fontFamily: FONT.display, fontWeight: 700, fontSize: 40, color: C.gold}}>{String(index).padStart(2, '0')}</span>}
      <span style={{fontFamily: FONT.display, fontWeight: 700, fontSize: 52, color: dark ? C.white : C.navy, letterSpacing: TRACK.caps, textTransform: 'uppercase'}}>{name}</span>
    </div>
    {note && <span style={{fontFamily: FONT.sub, fontWeight: 500, fontSize: 30, color: dark ? C.mist : C.navy}}>{note}</span>}
  </div>
);

/** Procedural hardwood texture (SVG turbulence): owned, no third-party image. */
export const Hardwood: React.FC<{tone?: string; opacity?: number; seed?: number}> = ({tone = '#B5824F', opacity = 1, seed = 3}) => (
  <AbsoluteFill style={{opacity}}>
    <svg width="100%" height="100%" preserveAspectRatio="none">
      <defs>
        <filter id={`wood${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.004 0.18" numOctaves={3} seed={seed} />
          <feColorMatrix values="0 0 0 0 0.71  0 0 0 0 0.51  0 0 0 0 0.31  0 0 0 0.55 0" />
          <feComposite in2="SourceGraphic" operator="in" />
        </filter>
      </defs>
      <rect width="100%" height="100%" fill={tone} />
      <rect width="100%" height="100%" fill={tone} filter={`url(#wood${seed})`} />
    </svg>
  </AbsoluteFill>
);
