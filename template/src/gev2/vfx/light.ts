// E2A Graphics Engine V2, tactical effects: how light is drawn on the wood. One line = a darkened bed (contrast on honey maple), a soft halo,
// a thin core and a hot centre. On light floors (court.proj.ink = 1) the same call draws paint: no bed, no hot centre.
import type {V2} from './geom';
import {clamp} from './geom';
import {NOW} from './lines';

type G = CanvasRenderingContext2D;
export type Beam = {color: string; /** core width in metres */ w?: number; a?: number; glow?: number; under?: number; dash?: number[]; off?: number;
  /** alpha along the line: from `lo` at a to 1 at b */ fade?: {a: V2; b: V2; lo: number}; cap?: CanvasLineCap;
  /** false = only the dark bed and the glow: one soft shape under many short bars (a bed per bar leaves dark slits between them) */ core?: boolean};
const rgb = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
export const tint = (h: string, a: number) => { const c = rgb(h); return `rgba(${c[0]},${c[1]},${c[2]},${clamp(a).toFixed(4)})`; };
export const blend = (p: string, q: string, u: number) => { const a = rgb(p), b = rgb(q); return `#${a.map((x, i) => Math.round(x + (b[i] - x) * clamp(u)).toString(16).padStart(2, '0')).join('')}`; };
/** one knob for the weight of all lines: the thinnest must survive a phone, 360 px wide */
export const WEIGHT = 1.3;
/** soft edge out of n strokes, widest first: [width factor, alpha]. The alphas are chosen so that the SUM falls off smoothly from `top` at the core to 0 at k1:
 *  few strokes with a fixed alpha leave visible steps around every line on the dark key */
const falloff = (k1: number, k0: number, n: number, top: number, pow: number): [number, number][] => {
  let done = 0;
  return Array.from({length: n}, (_, i) => { const u = (i + 1) / n, T = top * u ** pow, q = 1 - (1 - T) / (1 - done); done = T; return [k1 + (k0 - k1) * (i / (n - 1)), q]; });
};
const BED = falloff(8, 1.6, 16, 0.52, 1.7), HALO = falloff(11, 1.5, 26, 0.44, 2.3), AREA = falloff(1.6, 0.12, 20, 0.62, 2);

export const beam = (g: G, p: Path2D, s: Beam, ink = 0) => {
  const w = (s.w ?? 0.06) * WEIGHT * NOW.p.weight, A = g.globalAlpha * (s.a ?? 1), gl = (s.glow ?? 1) * NOW.p.glow, un = (s.under ?? 1) * (1 - ink);
  if (A < 0.004) return;
  const paint = (c: string, a: number) => {
    if (!s.fade) return tint(c, a);
    const gr = g.createLinearGradient(s.fade.a[0], s.fade.a[1], s.fade.b[0], s.fade.b[1]);
    gr.addColorStop(0, tint(c, a * s.fade.lo));
    gr.addColorStop(0.55, tint(c, a * (s.fade.lo + (1 - s.fade.lo) * 0.62)));
    gr.addColorStop(1, tint(c, a));
    return gr;
  };
  g.save();
  g.globalAlpha = 1;
  g.lineCap = s.cap ?? 'round';
  g.lineJoin = 'round';
  g.setLineDash(s.dash ?? []);
  g.lineDashOffset = s.off ?? 0;
  if (un > 0) for (const [k, q] of BED) { g.lineWidth = w * k + 0.02; g.strokeStyle = paint('#000000', q * A * un); g.stroke(p); }
  if (gl > 0) for (const [k, q] of HALO) { g.lineWidth = w * k + 0.02; g.strokeStyle = paint(s.color, q * A * gl * (1 - 0.55 * ink)); g.stroke(p); }
  if (s.core === false) return g.restore();
  g.lineWidth = w;
  g.strokeStyle = paint(s.color, A);
  g.stroke(p);
  if (ink < 0.5) { g.lineWidth = w * 0.42; g.strokeStyle = paint(blend(s.color, '#FFFFFF', 0.6), A * 0.85); g.stroke(p); }
  g.restore();
};

// ---------------------------------------------------------------- shapes
export const poly = (p: V2[], close = false) => {
  const q = new Path2D();
  if (!p.length) return q;
  q.moveTo(p[0][0], p[0][1]);
  if (p.length < 3) p.slice(1).forEach((v) => q.lineTo(v[0], v[1]));
  else { for (let i = 1; i < p.length - 1; i++) q.quadraticCurveTo(p[i][0], p[i][1], (p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2); q.lineTo(p[p.length - 1][0], p[p.length - 1][1]); }
  if (close) q.closePath();
  return q;
};
/** straight edges */
export const edges = (p: V2[], close = true) => { const q = new Path2D(); p.forEach((v, i) => (i ? q.lineTo(v[0], v[1]) : q.moveTo(v[0], v[1]))); if (close) q.closePath(); return q; };
/** closed smooth curve through the middle of the edges */
export const blob = (p: V2[]) => {
  const q = new Path2D(), n = p.length, m = (i: number): V2 => [(p[i % n][0] + p[(i + 1) % n][0]) / 2, (p[i % n][1] + p[(i + 1) % n][1]) / 2];
  const s = m(n - 1);
  q.moveTo(s[0], s[1]);
  for (let i = 0; i < n; i++) { const e = m(i); q.quadraticCurveTo(p[i][0], p[i][1], e[0], e[1]); }
  q.closePath();
  return q;
};
export const arc = (x: number, y: number, r: number, a0 = 0, a1 = Math.PI * 2) => { const q = new Path2D(); q.arc(x, y, r, a0, a1); return q; };
/** ring of n arcs with gaps, turned by `spin`; on = how much of every arc is drawn (0..1) */
export const broken = (x: number, y: number, r: number, n: number, gap: number, spin = 0, on = 1) => {
  const q = new Path2D(), step = (Math.PI * 2) / n;
  for (let i = 0; i < n; i++) { const a = spin + i * step, b = a + step * (1 - gap) * clamp(on); q.moveTo(x + r * Math.cos(a), y + r * Math.sin(a)); q.arc(x, y, r, a, b); }
  return q;
};
/** soft pool of light (hole = dark centre, 0..1) */
export const pool = (g: G, x: number, y: number, r: number, color: string, a: number, hole = 0) => {
  const gr = g.createRadialGradient(x, y, 0, x, y, r);
  for (let i = 0; i <= 8; i++) { const u = i / 8, e = Math.exp(-3.2 * u * u) * (1 - u ** 4); gr.addColorStop(u, tint(color, a * e * (hole ? clamp((u - hole * 0.5) / Math.max(0.05, hole * 0.5)) : 1))); }
  g.fillStyle = gr;
  g.beginPath();
  g.arc(x, y, r, 0, 7);
  g.fill();
};
/** area of light, from a (alpha lo) to b (alpha hi): almost clear in the middle, brighter along its edges, like light through a template. A flat
 *  gold fill on navy looks brown; on light floors (ink) it is a plain tint */
export const wash = (g: G, p: Path2D, color: string, a: V2, b: V2, lo: number, hi: number, ink = 0) => {
  const c = ink < 0.5 ? blend(color, '#FFFFFF', 0.28) : color;
  const gr = (h: string, k: number) => { const q = g.createLinearGradient(a[0], a[1], b[0], b[1]); q.addColorStop(0, tint(h, lo * k)); q.addColorStop(1, tint(h, hi * k)); return q; };
  if (ink < 1) { g.fillStyle = gr('#000000', 0.5 * (1 - ink)); g.fill(p); }
  g.fillStyle = gr(c, ink < 0.5 ? 0.36 : 1);
  g.fill(p);
  if (ink > 0.5) return;
  g.save();
  g.clip(p);
  g.lineJoin = 'round';
  g.setLineDash([]);
  for (const [w, k] of AREA) { g.lineWidth = w; g.strokeStyle = gr(c, k * 1.15); g.stroke(p); }
  g.restore();
};
/** open arrow head of light at the end of a direction */
export const head = (g: G, at: V2, dir: number, size: number, s: Beam, ink = 0) => {
  const q = new Path2D(), c = Math.cos(dir), n = Math.sin(dir), P = (u: number, v: number): V2 => [at[0] + (c * u - n * v) * size, at[1] + (n * u + c * v) * size];
  const [a, b, d, e] = [P(0, 0), P(-1, 0.62), P(-0.68, 0), P(-1, -0.62)];
  q.moveTo(...a); q.lineTo(...b); q.lineTo(...d); q.lineTo(...e); q.closePath();
  g.save();
  const A = g.globalAlpha * (s.a ?? 1);
  g.globalAlpha = 1;
  if (ink < 0.5) for (const [k, z] of [[0.3, 0.16], [0.14, 0.3]]) { g.lineWidth = size * k; g.lineJoin = 'round'; g.strokeStyle = tint('#000000', z * A); g.stroke(q); }
  g.lineWidth = size * 0.34;
  g.strokeStyle = tint(s.color, 0.1 * A);
  g.stroke(q);
  g.fillStyle = tint(ink < 0.5 ? blend(s.color, '#FFFFFF', 0.25) : s.color, A);
  g.fill(q);
  g.restore();
};
/** words and numbers lying on the floor, turned to the camera (yaw in degrees); size = cap height in metres */
export const floorText = (g: G, text: string, x: number, y: number, size: number, color: string, yaw: number, ink = 0, align: CanvasTextAlign = 'center') => {
  g.save();
  g.translate(x, y);
  g.rotate((yaw * Math.PI) / 180 + Math.PI);
  g.scale(size / 100, -size / 100);
  g.font = `400 ${100 / 0.86}px Anton, Impact, sans-serif`;
  g.letterSpacing = '4px';
  g.textAlign = align;
  g.textBaseline = 'middle';
  g.lineJoin = 'round';
  const A = g.globalAlpha;
  if (ink < 0.5) for (const [w, a] of [[70, 0.05], [58, 0.08], [46, 0.11], [34, 0.16], [24, 0.3], [15, 0.75]]) { g.lineWidth = w; g.globalAlpha = A * a; g.strokeStyle = '#000000'; g.strokeText(text, 0, 4); }
  g.globalAlpha = A;
  g.fillStyle = color;
  g.fillText(text, 0, 4);
  g.restore();
};
/** a measured figure on the wood: 7.3 m, 0.4 s. Figures in cells of equal width (a running number neither trembles nor changes its width), the unit small and lower case, as it is
 *  written. size = cap height of the figures in metres, the middle of the whole at x, y. FIGURE = widths in em of Anton, for a generator that looks for a free place */
export const FIGURE = {cell: 0.505, dot: 0.235, gap: 0.09, unit: 0.62, em: 1 / 0.86};
export const floorFigure = (g: G, value: string, unit: string, x: number, y: number, size: number, color: string, yaw: number, ink = 0) => {
  const E = 100 * FIGURE.em, cells = [...value].map((ch) => (/\d/.test(ch) ? FIGURE.cell : FIGURE.dot) * E);
  g.save();
  g.translate(x, y);
  g.rotate((yaw * Math.PI) / 180 + Math.PI);
  g.scale(size / 100, -size / 100);
  g.textBaseline = 'alphabetic';
  g.lineJoin = 'round';
  g.letterSpacing = '0px';
  const big = `400 ${E}px Anton, Impact, sans-serif`, small = `400 ${E * FIGURE.unit}px Anton, Impact, sans-serif`;
  g.font = small;
  const uw = unit ? g.measureText(unit).width : 0, W = cells.reduce((s, w) => s + w, 0) + (unit ? FIGURE.gap * E + uw : 0), A = g.globalAlpha;
  const each = (f: (text: string, x: number) => void) => {
    let p = -W / 2;
    g.font = big;
    g.textAlign = 'center';
    [...value].forEach((ch, i) => { f(ch, p + cells[i] / 2); p += cells[i]; });
    if (unit) { g.font = small; g.textAlign = 'left'; f(unit, p + FIGURE.gap * E); }
  };
  if (ink < 0.5) for (const [w, a] of [[70, 0.05], [58, 0.08], [46, 0.11], [34, 0.16], [24, 0.3], [15, 0.75]]) { g.lineWidth = w; g.globalAlpha = A * a; g.strokeStyle = '#000000'; each((t, q) => g.strokeText(t, q, 50)); }
  g.globalAlpha = A;
  g.fillStyle = color;
  each((t, q) => g.fillText(t, q, 50));
  g.restore();
};
/** numbered node: disc of light with a dark figure */
export const badge = (g: G, n: string, x: number, y: number, r: number, color: string, yaw: number, ink = 0) => {
  pool(g, x, y, r * 2.4, ink < 0.5 ? '#000000' : color, 0.5 * (1 - ink) + 0.12 * ink);
  g.fillStyle = color;
  g.beginPath();
  g.arc(x, y, r, 0, 7);
  g.fill();
  g.save();
  g.translate(x, y);
  g.rotate((yaw * Math.PI) / 180 + Math.PI);
  g.scale(r / 100, -r / 100);
  g.font = '400 138px Anton, Impact, sans-serif';
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.fillStyle = ink < 0.5 ? '#0B1C3D' : '#FFFFFF';
  g.fillText(n, 0, 10);
  g.restore();
};
