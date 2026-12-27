// MDS transitions — original vector art used by the presentations (all drawn for E2A, no third-party assets):
// basketball, running-player silhouette, bust silhouette, tactical marker, procedural dot map.
import React from 'react';
import {C} from '../core/tokens';

export const BALL_ORANGE = '#C8692B';
export const BALL_SEAM = '#2A160A';

/** Original basketball drawing: orange body, soft top-left light, dark seams. Centered on (0,0), radius 50 (viewBox -50..50). */
export const BallSVG: React.FC<{size: number; rotate?: number; style?: React.CSSProperties; idSuffix?: string}> = ({size, rotate = 0, style, idSuffix = 'b'}) => (
  <svg width={size} height={size} viewBox="-52 -52 104 104" style={{overflow: 'visible', ...style}}>
    <defs>
      <radialGradient id={`ballShade${idSuffix}`} cx="38%" cy="34%" r="70%">
        <stop offset="0%" stopColor="#E08A4C" />
        <stop offset="55%" stopColor={BALL_ORANGE} />
        <stop offset="100%" stopColor="#8E4519" />
      </radialGradient>
    </defs>
    <circle r={50} fill={`url(#ballShade${idSuffix})`} />
    <g transform={`rotate(${rotate})`} fill="none" stroke={BALL_SEAM} strokeWidth={2.6} strokeLinecap="round">
      <line x1={0} y1={-50} x2={0} y2={50} />
      <line x1={-50} y1={0} x2={50} y2={0} />
      <path d="M -35.4 -35.4 Q -14 0 -35.4 35.4" />
      <path d="M 35.4 -35.4 Q 14 0 35.4 35.4" />
    </g>
    <circle r={49} fill="none" stroke="rgba(0,0,0,0.25)" strokeWidth={2} />
  </svg>
);

/** Running player silhouette, original drawing in a 100 x 200 box (head at top). */
export const PLAYER_PATH =
  'M 46 40 L 66 38 Q 76 40 80 52 L 92 78 Q 95 84 89 86 L 84 84 L 72 60 L 70 92 L 74 120 L 92 150 L 100 186 Q 101 194 94 194 L 86 192 L 80 158 L 62 132 L 52 160 L 30 196 Q 26 202 20 198 L 16 194 L 38 154 L 44 120 L 42 92 L 36 66 L 22 88 Q 18 94 13 90 L 12 86 L 28 54 Q 34 42 46 40 Z ' +
  'M 55 9 A 13 13 0 1 1 54.99 9 Z';
export const PLAYER_BOX = {w: 100, h: 200};

/** Head-and-shoulders silhouette in a 100 x 100 box (used as a growing mask). */
export const BUST_PATH =
  'M 50 12 C 61 12 68 21 68 33 C 68 45 61 56 50 56 C 39 56 32 45 32 33 C 32 21 39 12 50 12 Z ' +
  'M 6 100 C 8 80 18 70 36 65 L 43 60 L 57 60 L 64 65 C 82 70 92 80 94 100 Z';
export const BUST_BOX = {w: 100, h: 100};

/** E2A tactical marker (gold ring "O" with navy core), as used by the visual standard. viewBox -50..50. */
export const MarkerSVG: React.FC<{size: number; label?: string}> = ({size, label = '1'}) => (
  <svg width={size} height={size} viewBox="-52 -52 104 104" style={{overflow: 'visible'}}>
    <circle r={48} fill={C.navy} stroke={C.gold} strokeWidth={7} />
    <text y={17} textAnchor="middle" fontFamily='"Barlow Condensed", sans-serif' fontWeight={800} fontSize={50} fill={C.white}>
      {label}
    </text>
  </svg>
);

// ------------------------------------------------------------------ procedural dot map
// Very rough continent outlines (lon, lat) — stylised, not a geographic reference. Window lon -25..165, lat -48..62.
const LAND: [number, number][][] = [
  // Europe (incl. Iberia)
  [[-9.5, 36.5], [-9, 43.5], [-1.5, 43.5], [-4.5, 48.5], [2, 51], [8, 54], [10, 58], [5, 62], [20, 62], [28, 60], [40, 60], [42, 45], [36, 41], [28, 41], [26, 38], [23, 36.5], [20, 40], [16, 38], [12.5, 44], [8, 44], [3, 43], [0, 39], [-2, 36.7], [-5.5, 36]],
  // Africa
  [[-17, 21], [-10, 30], [-6, 35.8], [10, 37], [11, 33], [20, 31], [32, 31.5], [35, 28], [43, 12], [51, 12], [40, -5], [40, -15], [35, -24], [27, -34], [19, -34.8], [15, -27], [12, -17], [13, -6], [9, 4], [-8, 4.5], [-13, 8], [-17, 14]],
  // Asia (coarse)
  [[42, 45], [40, 60], [60, 62], [90, 62], [120, 62], [142, 58], [140, 46], [130, 42], [122, 39], [121, 31], [117, 24], [108, 21], [106, 10], [100, 13], [99, 7], [103, 1.5], [98, 8], [97, 17], [92, 21], [88, 22], [80, 15], [77, 8], [72, 21], [67, 25], [57, 25], [56, 27], [50, 30], [48, 29], [44, 38], [36, 37], [36, 41]],
  // Arabia
  [[35, 28], [43, 12.5], [52, 16], [59, 22], [56, 26], [50, 25], [48, 29], [36, 32]],
  // Indonesia / New Guinea (coarse)
  [[95, 5], [106, -6], [116, -8.5], [128, -8.5], [141, -9], [150, -10], [141, -2.5], [131, -1], [119, 1], [109, 2], [100, 1]],
  // Australia
  [[114, -22], [114.5, -34], [118, -35], [124, -33.8], [131, -31.5], [138, -35], [141, -38.2], [147, -39], [150.5, -36.5], [153.5, -28], [153, -25], [146, -19], [145.5, -14.5], [142.5, -10.7], [141.5, -17], [136.5, -12], [131, -11.3], [126, -14], [121.5, -19], [117, -20.5]],
  // New Zealand
  [[172.5, -34.5], [178.5, -37.5], [175, -41.5], [171, -44], [166.5, -46], [168, -44], [173, -40.5]],
];
export const MAP_WIN = {lon0: -25, lon1: 165, lat0: -48, lat1: 62};
const inPoly = (x: number, y: number, poly: [number, number][]) => {
  let ins = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) ins = !ins;
  }
  return ins;
};
let DOTS: {lon: number; lat: number}[] | null = null;
/** land dots on a 2-degree grid (computed once, deterministic) */
export const mapDots = () => {
  if (DOTS) return DOTS;
  const out: {lon: number; lat: number}[] = [];
  for (let lat = MAP_WIN.lat1; lat >= MAP_WIN.lat0; lat -= 2)
    for (let lon = MAP_WIN.lon0; lon <= MAP_WIN.lon1; lon += 2) if (LAND.some((p) => inPoly(lon, lat, p))) out.push({lon, lat});
  DOTS = out;
  return out;
};
export const PLACES: Record<string, {lon: number; lat: number; label: string}> = {
  madrid: {lon: -3.7, lat: 40.4, label: 'MADRID'},
  barcelona: {lon: 2.2, lat: 41.4, label: 'BARCELONA'},
  sydney: {lon: 151.2, lat: -33.9, label: 'SYDNEY'},
  melbourne: {lon: 145, lat: -37.8, label: 'MELBOURNE'},
};

/** Dot map drawn into a box (w x h). `project` returns pixel coordinates for a lon/lat (equirectangular, fit by width). */
export const mapProjector = (w: number, h: number) => {
  const spanLon = MAP_WIN.lon1 - MAP_WIN.lon0, spanLat = MAP_WIN.lat1 - MAP_WIN.lat0;
  const s = Math.min(w / spanLon, (h * 0.9) / spanLat);
  const ox = (w - spanLon * s) / 2, oy = (h - spanLat * s) / 2;
  return {s, project: (lon: number, lat: number) => ({x: ox + (lon - MAP_WIN.lon0) * s, y: oy + (MAP_WIN.lat1 - lat) * s})};
};

export const DotMap: React.FC<{w: number; h: number; dot?: string; highlight?: string[]; children?: React.ReactNode}> = ({w, h, dot = 'rgba(255,255,255,0.32)', highlight = [], children}) => {
  const {s, project} = mapProjector(w, h);
  const r = s * 0.62;
  return (
    <svg width={w} height={h} style={{position: 'absolute', left: 0, top: 0}}>
      {mapDots().map((d, i) => {
        const p = project(d.lon, d.lat);
        return <circle key={i} cx={p.x} cy={p.y} r={r} fill={dot} />;
      })}
      {highlight.map((k) => {
        const pl = PLACES[k];
        if (!pl) return null;
        const p = project(pl.lon, pl.lat);
        return <circle key={k} cx={p.x} cy={p.y} r={r * 2.2} fill={C.gold} />;
      })}
      {children}
    </svg>
  );
};
