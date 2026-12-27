// MDS v1 · sports — shared internals: base props, palette resolution, card surface, numerals, source / SAMPLE DATA footer.
// Every sports component: data via typed props + `source`, `sample` shows a visible "SAMPLE DATA" tag, palette-aware,
// timing in frames relative to its own Sequence (inAt / outAt), size driven by `width` (all metrics scale with it).
import React from 'react';
import {Img, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, DUR, E2A_PALETTE, FONT, Palette, TRACK} from '../core/tokens';
import {life} from '../core/motion';

export type SportsBase = {
  /** frame (relative to the Sequence) when the entrance starts */
  inAt?: number;
  /** frame when the element has fully left; omit to stay on screen */
  outAt?: number;
  /** px width of the component; every inner metric scales with it */
  width?: number;
  palette?: Palette;
  /** where the numbers come from ("Official box score, ACB, 14 Dec 2026"); shown as a discreet footer */
  source?: string;
  /** placeholder data: shows a visible SAMPLE DATA tag (mandatory for galleries / mock-ups) */
  sample?: boolean;
  style?: React.CSSProperties;
};

export type Team = {
  name: string;
  /** 3-4 letter code for tight layouts */
  short?: string;
  /** team colour as a plain swatch (no logos unless authorised: see `crest`) */
  color?: string;
  /** authorised crest image (staticFile path) — otherwise a monogram is drawn */
  crest?: string;
};

export const FAR = 1e9;

/** Resolves palette, frame, life cycle and the scale unit u (1 at the component's design width). */
export const useSports = (p: SportsBase, designW: number, inDur: number = DUR.std, outDur?: number) => {
  const frame = useCurrentFrame();
  const {fps, width: W, height: H} = useVideoConfig();
  const pal = p.palette ?? E2A_PALETTE;
  const width = p.width ?? designW;
  const u = width / designW;
  const inAt = p.inAt ?? 0;
  const outAt = p.outAt ?? FAR;
  const L = life(frame, inAt, outAt, inDur, outDur);
  return {frame, fps, W, H, pal, width, u, inAt, outAt, L, t: frame - inAt, portrait: H > W};
};

/** relative luminance -> readable text colour on a team colour */
export const textOn = (hex: string | undefined, dark = C.navy, light = C.white): string => {
  if (!hex || !/^#?[0-9a-f]{6}$/i.test(hex)) return light;
  const h = hex.replace('#', '');
  const ch = [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) / 255).map((c) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4));
  const lum = 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2];
  return lum > 0.4 ? dark : light;
};

export const initials = (name: string, n = 2) =>
  name.split(/\s+/).filter(Boolean).map((w) => w[0]).join('').slice(0, n).toUpperCase();

/** Numerals: display face, tabular figures, no layout jitter during count-ups. */
export const Num: React.FC<{children: React.ReactNode; size: number; color?: string; weight?: number; style?: React.CSSProperties}> = ({children, size, color = C.white, weight = 700, style}) => (
  <span style={{fontFamily: FONT.display, fontWeight: weight, fontSize: size, lineHeight: 1, color, fontVariantNumeric: 'tabular-nums', fontFeatureSettings: '"tnum" 1', letterSpacing: '0', ...style}}>{children}</span>
);

/** Small caps label (level 4). */
export const Lbl: React.FC<{children: React.ReactNode; size: number; color?: string; weight?: number; track?: string; style?: React.CSSProperties}> = ({children, size, color = C.mist, weight = 700, track = TRACK.label, style}) => (
  <span style={{fontFamily: FONT.sub, fontWeight: weight, fontSize: size, lineHeight: 1.1, letterSpacing: track, textTransform: 'uppercase', color, ...style}}>{children}</span>
);

/** Display name (caps, condensed). */
export const Name: React.FC<{children: React.ReactNode; size: number; color?: string; weight?: number; style?: React.CSSProperties}> = ({children, size, color = C.white, weight = 700, style}) => (
  <span style={{fontFamily: FONT.display, fontWeight: weight, fontSize: size, lineHeight: 1, letterSpacing: TRACK.caps, textTransform: 'uppercase', color, ...style}}>{children}</span>
);

export const SampleTag: React.FC<{u: number; pal: Palette}> = ({u, pal}) => (
  <span style={{fontFamily: FONT.sub, fontWeight: 700, fontSize: 22 * u, letterSpacing: TRACK.label, color: pal.textSoft, border: `${Math.max(1, 1.5 * u)}px solid ${pal.textSoft}`, borderRadius: 4 * u, padding: `${3 * u}px ${8 * u}px`, whiteSpace: 'nowrap', lineHeight: 1.1}}>
    SAMPLE DATA
  </span>
);

/** Footer row: source on the left, SAMPLE DATA tag on the right. Renders nothing when neither is set. */
export const Footer: React.FC<{u: number; pal: Palette; source?: string; sample?: boolean; style?: React.CSSProperties}> = ({u, pal, source, sample, style}) => {
  if (!source && !sample) return null;
  return (
    <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 16 * u, marginTop: 22 * u, ...style}}>
      <span style={{fontFamily: FONT.body, fontWeight: 500, fontSize: 22 * u, color: pal.textSoft, opacity: 0.9, lineHeight: 1.2}}>{source ? `Source: ${source}` : ''}</span>
      {sample && <SampleTag u={u} pal={pal} />}
    </div>
  );
};

/** Card surface: flat palette surface, full hairline border, soft offset shadow. No glass, no side bars. */
export const Card: React.FC<{u: number; pal: Palette; width: number; children: React.ReactNode; pad?: number; style?: React.CSSProperties}> = ({u, pal, width, children, pad = 36, style}) => (
  <div style={{width, boxSizing: 'border-box', padding: pad * u, background: pal.surface, border: `${Math.max(1, 1.5 * u)}px solid ${pal.line}`, borderRadius: 14 * u, boxShadow: `0 ${18 * u}px ${48 * u}px rgba(0,0,0,0.32)`, ...style}}>
    {children}
  </div>
);

/** Standard entrance/exit transform for cards: rise in, drift up and fade out. */
export const enterStyle = (L: {k: number; inK: number; outK: number}, u: number, rise = 46): React.CSSProperties => ({
  opacity: L.k,
  transform: `translateY(${(1 - L.inK) * rise * u - L.outK * rise * 0.5 * u}px)`,
});

/** polyline length (for SVG draw-on) */
export const polyLen = (pts: [number, number][]) => {
  let s = 0;
  for (let i = 1; i < pts.length; i++) s += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
  return s;
};
/** point at fraction k along a polyline (for travelling heads) */
export const pointAt = (pts: [number, number][], k: number): [number, number] => {
  const total = polyLen(pts);
  let target = total * Math.max(0, Math.min(1, k));
  for (let i = 1; i < pts.length; i++) {
    const seg = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    if (target <= seg || i === pts.length - 1) {
      const f = seg ? Math.min(1, target / seg) : 0;
      return [pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f];
    }
    target -= seg;
  }
  return pts[pts.length - 1];
};
export const toPath = (pts: [number, number][]) => pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ');

/** text drawn in a team mark: the short code if given, else the initials */
export const markText = (team: Team) => (team.short ? team.short.slice(0, 3) : initials(team.name, 3)).toUpperCase();

/** Team colour chip or authorised crest / monogram. */
export const TeamMark: React.FC<{team: Team; size: number; pal: Palette; shape?: 'square' | 'circle'}> = ({team, size, pal, shape = 'square'}) => {
  const bg = team.color ?? pal.accentDeep;
  return (
    <div style={{width: size, height: size, flex: 'none', borderRadius: shape === 'circle' ? '50%' : size * 0.16, background: bg, display: 'flex', alignItems: 'center', justifyContent: 'center', overflow: 'hidden', border: `${Math.max(1, size * 0.03)}px solid rgba(255,255,255,0.18)`}}>
      {team.crest ? (
        <Img src={staticFile(team.crest)} style={{width: '78%', height: '78%', objectFit: 'contain'}} />
      ) : (
        <span style={{fontFamily: FONT.display, fontWeight: 800, fontSize: size * (markText(team).length > 2 ? 0.34 : 0.42), color: textOn(bg), letterSpacing: '0.02em'}}>{markText(team)}</span>
      )}
    </div>
  );
};
