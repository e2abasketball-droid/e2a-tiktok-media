// E2A Weekly MG Library v1 — shared look-aware primitives (Panel, Label, Display, Rule, PatternFill, LookBackground, Pos).
import React from 'react';
import {useLook, useClock, C, W, H, Pattern} from './theme';

/** Common props of every positioned component. x/y = top-left anchor in px (1080×1920); at = start delay (s). */
export type Base = {at?: number; x?: number; y?: number; scale?: number; style?: React.CSSProperties};

/** absolute positioning wrapper; when x is undefined the block is centred horizontally */
export const Pos: React.FC<{x?: number; y?: number; w?: number; scale?: number; style?: React.CSSProperties; children: React.ReactNode}> =
  ({x, y = 700, w, scale = 1, style, children}) => (
    <div style={{position: 'absolute', top: y, left: x ?? 0, right: x === undefined ? 0 : undefined, width: w,
      display: x === undefined ? 'flex' : 'block', justifyContent: 'center', transform: scale !== 1 ? `scale(${scale})` : undefined,
      transformOrigin: x === undefined ? 'top center' : 'top left', ...style}}>
      {children}
    </div>
  );

/** look-aware card: PREMIUM = navy gradient + gold top rule; FASTBREAK = slanted slab; GLOBAL = hairline frame on translucent navy */
export const Panel: React.FC<{children: React.ReactNode; pad?: number | string; fill?: string; style?: React.CSSProperties; accentEdge?: string}> =
  ({children, pad = '22px 30px', fill, style, accentEdge}) => {
  const L = useLook();
  const cut = L.cut;
  const clip = cut ? `polygon(${cut}px 0, 100% 0, calc(100% - ${cut}px) 100%, 0 100%)` : undefined;
  const bg = fill ?? (L.id === 'fastbreak' ? C.navyLift : L.panel);
  return (
    <div style={{position: 'relative', padding: pad, background: bg, borderRadius: L.radius, clipPath: clip,
      border: L.id === 'global' ? `1px solid ${L.panelBorder}` : undefined,
      borderTop: L.id === 'premium' ? `${L.ruleW}px solid ${accentEdge ?? L.accent}` : L.id === 'global' ? `1px solid ${L.panelBorder}` : undefined,
      boxShadow: L.id === 'fastbreak' ? undefined : L.shadow, paddingLeft: cut ? cut + 18 : undefined, paddingRight: cut ? cut + 18 : undefined, ...style}}>
      {L.id === 'fastbreak' && <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: cut + 10, background: accentEdge ?? L.accent}} />}
      {L.id === 'global' && <div style={{position: 'absolute', left: -1, top: -1, width: 26, height: 3, background: accentEdge ?? L.accent}} />}
      <div style={{position: 'relative'}}>{children}</div>
    </div>
  );
};

/** small uppercase label (kickers, units, chip text) */
export const Label: React.FC<{children: React.ReactNode; size?: number; color?: string; weight?: number; style?: React.CSSProperties}> =
  ({children, size = 24, color, weight, style}) => {
  const L = useLook();
  return <div style={{fontFamily: L.body, fontWeight: weight ?? (L.id === 'global' ? 600 : 800), fontSize: size, letterSpacing: L.labelTrack,
    color: color ?? L.muted, textTransform: 'uppercase', lineHeight: 1.15, ...style}}>{children}</div>;
};

/** display text (Anton) with the look's size factor, tracking and FASTBREAK skew */
export const Display: React.FC<{children: React.ReactNode; size?: number; color?: string; style?: React.CSSProperties; noSkew?: boolean}> =
  ({children, size = 96, color, style, noSkew}) => {
  const L = useLook();
  return <div style={{fontFamily: L.display, fontSize: size * L.displaySize, letterSpacing: L.displayTrack, color: color ?? L.ink, lineHeight: 0.98,
    transform: L.skew && !noSkew ? `skewX(${L.skew}deg)` : undefined, textTransform: 'uppercase', ...style}}>{children}</div>;
};

/** horizontal rule that draws in (width 0 → w) */
export const Rule: React.FC<{w?: number; p?: number; color?: string; thick?: number; style?: React.CSSProperties}> = ({w = 300, p = 1, color, thick, style}) => {
  const L = useLook();
  return <div style={{width: w * p, height: thick ?? Math.max(1, L.ruleW), background: color ?? L.rule, ...style}} />;
};

/** SVG pattern fill for competition themes (stripes / dots / chevrons / grid / waves). Decorative, low opacity. */
export const PatternFill: React.FC<{pattern: Pattern; color: string; w?: number; h?: number; opacity?: number; id?: string}> =
  ({pattern, color, w = W, h = H, opacity = 0.14, id = 'p'}) => {
  if (pattern === 'none') return null;
  const pid = `pat-${id}-${pattern}`;
  const tile: Record<Exclude<Pattern, 'none'>, React.ReactNode> = {
    stripes: <path d="M -10 40 L 40 -10 M 10 50 L 50 10" stroke={color} strokeWidth={6} />,
    dots: <circle cx={10} cy={10} r={3.2} fill={color} />,
    chevrons: <path d="M 0 30 L 20 14 L 40 30" stroke={color} strokeWidth={5} fill="none" />,
    grid: <path d="M 40 0 L 0 0 L 0 40" stroke={color} strokeWidth={1.5} fill="none" />,
    waves: <path d="M 0 20 Q 10 8 20 20 T 40 20" stroke={color} strokeWidth={3} fill="none" />,
  };
  const size = pattern === 'dots' ? 20 : 40;
  return (
    <svg width={w} height={h} style={{position: 'absolute', inset: 0, opacity}}>
      <defs><pattern id={pid} width={size} height={size} patternUnits="userSpaceOnUse">{tile[pattern]}</pattern></defs>
      <rect width={w} height={h} fill={`url(#${pid})`} />
    </svg>
  );
};

/** full-frame background for the active look (graphic shots without a photo plate) */
export const LookBackground: React.FC<{accent?: string}> = ({accent}) => {
  const {look: L, t} = useClock();
  const a = accent ?? L.accent;
  if (L.id === 'fastbreak') {
    return (
      <div style={{position: 'absolute', inset: 0, background: L.bgDeep, overflow: 'hidden'}}>
        <div style={{position: 'absolute', left: -300, top: 1200 - t * 30, width: 1800, height: 260, background: L.bg, transform: 'rotate(-14deg)'}} />
        <div style={{position: 'absolute', left: -300, top: 520 - t * 18, width: 1800, height: 18, background: a, opacity: 0.55, transform: 'rotate(-14deg)'}} />
        <div style={{position: 'absolute', left: -300, top: 1520 - t * 24, width: 1800, height: 6, background: a, opacity: 0.4, transform: 'rotate(-14deg)'}} />
      </div>
    );
  }
  if (L.id === 'global') {
    return (
      <div style={{position: 'absolute', inset: 0, background: `linear-gradient(180deg, ${L.bg} 0%, ${L.bgDeep} 100%)`}}>
        <svg width={W} height={H} style={{position: 'absolute', inset: 0, opacity: 0.12}}>
          {Array.from({length: 13}).map((_, i) => <line key={'v' + i} x1={i * 90} y1={0} x2={i * 90} y2={H} stroke="#fff" strokeWidth={1} />)}
          {Array.from({length: 22}).map((_, i) => <line key={'h' + i} x1={0} y1={i * 90} x2={W} y2={i * 90} stroke="#fff" strokeWidth={1} />)}
        </svg>
      </div>
    );
  }
  return (
    <div style={{position: 'absolute', inset: 0, background: `radial-gradient(110% 65% at 50% 40%, ${a}2E 0%, ${L.bg} 48%, ${L.bgDeep} 100%)`}}>
      <svg width={W} height={H} style={{position: 'absolute', inset: 0, opacity: 0.1}}>
        <g fill="none" stroke="#fff" strokeWidth={3} transform={`translate(0 ${-8 * Math.min(1, t / 3)})`}>
          <circle cx={540} cy={1180} r={170} /><line x1={0} y1={1180} x2={W} y2={1180} />
          <path d="M 60 420 L 60 600 Q 540 1060 1020 600 L 1020 420" /><rect x={360} y={420} width={360} height={380} />
        </g>
      </svg>
    </div>
  );
};
