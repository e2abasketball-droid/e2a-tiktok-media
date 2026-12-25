// E2A Graphics Engine V2: FLOOR PROJECTION LAYER. Tactical graphics are painted on a 2D canvas in COURT METRES and composited
// as light inside the floor shader (Court.ts). There is no geometry above the floor: nothing can flicker, z-fight or cover a
// foot; players occlude it, and it shows up in the reflections like any projected light.
//
// Write a painter:   registerPainter('myThing', (g, c, a) => { ring(g, 0, 5, 0.8, {color: C.gold}); });
// Use it in a spec:  "floor": [{"painter": "myThing", "args": {...}, "t0": 1.2, "t1": 3.4}]
//   g    CanvasRenderingContext2D, already transformed: 1 unit = 1 metre, x across, y from the baseline (y UP), any lineWidth in m
//   c    FloorCtx: play time t, in/out envelope k (0..1), helpers to read the play and the DRAWN players
// Colours: gold = attack, ice / white = defence and space, red only for a defensive error.
import type {Play} from '../tactical/play.ts';
import {routeOf} from '../tactical/play.ts';
import type {Anim} from './anim';
import {ballAt, hipsAt} from './anim';
import {clamp01, smooth} from './shader';
import {acrossOf, groundAt, markOf} from './vfx/geom';

export type V2 = [number, number];
export const C = {gold: '#F2C14E', goldDeep: '#C9A24D', ice: '#BFE0FF', white: '#FFFFFF', navy: '#0B1C3D', red: '#FF3B3B'};
export type Palette = {attack: string; defence: string; space: string; pass: string; error: string; ink: string};
export const PALETTE: Palette = {attack: C.gold, defence: C.ice, space: C.white, pass: '#FFF3D0', error: C.red, ink: '#FFFFFF'};
export type FloorCtx = {t: number; clip: number; play?: Play; anim: Anim; k: number; since: number; /** seconds until the item ends */ left: number; pal: Palette; yaw: number; /** metres of cap height that give 34 px on a 1080 x 1920 picture at a floor point (0 without a camera) */ cap: (p: V2) => number; /** where a floor point stands in a 1080 x 1920 picture, sideways: -1 = left edge, 1 = right edge (0 without a camera) */ across: (p: V2) => number; /** 0 = light on the floor, 1 = paint (light floors) */ ink: number;
  player: (id: string, dt?: number) => V2; /** steady ground point under the DRAWN body (feet and hips, smoothed over +-0.3 s) */ foot: (id: string, dt?: number) => V2; ball: () => [number, number, number]; mark: (m: string | number) => number};
export type FloorPainter = (g: CanvasRenderingContext2D, c: FloorCtx, args: any) => void;
export type FloorItem = {painter: string; args?: any; /** name of the idea it belongs to (director) */ beat?: string; t0?: number | string; t1?: number | string; in?: number; out?: number;
  /** life in CLIP seconds instead of play seconds: keeps running while the play is frozen (vfx/director.ts writes these) */ clip?: [number, number]};

const reg = new Map<string, FloorPainter>();
export const registerPainter = (name: string, p: FloorPainter) => { reg.set(name, p); };
export const painterNames = () => [...reg.keys()];

/** court window covered by the canvas and its density */
export const FLOOR = {x0: -8.6, x1: 8.6, y0: -1.6, y1: 15.6, ppm: 150};
/** full court (arena.farBasket): the canvas covers both halves up to the far inbounder (y 29.8) at a lower density, so the picture keeps
 *  about the same number of pixels; half-court worlds get the default window back. Set once per World, before its Court is made. */
export const setFloorWindow = (full: boolean) => { if (full) Object.assign(FLOOR, {y1: 29.8, ppm: 110}); else Object.assign(FLOOR, {y1: 15.6, ppm: 150}); };
export const floorSize = () => [Math.round((FLOOR.x1 - FLOOR.x0) * FLOOR.ppm), Math.round((FLOOR.y1 - FLOOR.y0) * FLOOR.ppm)] as const;

export const paintFloor = (g: CanvasRenderingContext2D, items: FloorItem[], base: Omit<FloorCtx, 'k' | 'since' | 'left'>) => {
  const [w, h] = floorSize();
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.globalAlpha = 1;
  g.globalCompositeOperation = 'source-over';
  g.clearRect(0, 0, w, h);
  let n = 0;
  for (const it of items) {
    const p = reg.get(it.painter);
    if (!p) throw new Error(`gev2: unknown floor painter "${it.painter}" (known: ${painterNames().join(', ')})`);
    const [t0, t1] = it.clip ?? [it.t0 === undefined ? -1e9 : base.mark(it.t0), it.t1 === undefined ? 1e9 : base.mark(it.t1)], now = it.clip ? base.clip : base.t;
    const kin = it.in ?? 0.25, kout = it.out ?? 0.25;
    const k = Math.min(kin > 0 ? smooth(0, kin, now - t0) : now >= t0 ? 1 : 0, kout > 0 ? smooth(0, kout, t1 - now) : now <= t1 ? 1 : 0);
    if (k <= 0.001) continue;
    n++;
    g.save();
    g.setTransform(FLOOR.ppm, 0, 0, -FLOOR.ppm, -FLOOR.x0 * FLOOR.ppm, FLOOR.y1 * FLOOR.ppm);
    g.globalAlpha = k;
    g.lineCap = 'round';
    g.lineJoin = 'round';
    p(g, {...base, k, since: now - t0, left: t1 - now}, it.args ?? {});
    g.restore();
  }
  return n;
};

// ---------------------------------------------------------------- drawing helpers (metres)
export type Stroke = {color?: string; width?: number; alpha?: number; glow?: number; dash?: number[]; dashOffset?: number};
/** one path, drawn as a soft halo plus a crisp core (no shadowBlur: slow and resolution dependent) */
export const strokeGlow = (g: CanvasRenderingContext2D, s: Stroke = {}) => {
  const w = s.width ?? 0.07, a = g.globalAlpha * (s.alpha ?? 1), gl = s.glow ?? 1;
  g.strokeStyle = s.color ?? C.gold;
  g.setLineDash(s.dash ?? []);
  g.lineDashOffset = s.dashOffset ?? 0;
  if (gl > 0) for (const [k, q] of [[6.5, 0.05], [4.2, 0.07], [2.6, 0.13]] as const) {
    g.globalAlpha = a * q * gl;
    g.lineWidth = w * k;
    g.stroke();
  }
  g.globalAlpha = a;
  g.lineWidth = w;
  g.stroke();
  g.setLineDash([]);
  g.globalAlpha = a / (s.alpha ?? 1);
};
export const ring = (g: CanvasRenderingContext2D, x: number, y: number, r: number, s: Stroke & {fill?: number; from?: number; to?: number} = {}) => {
  if (s.fill) {
    const gr = g.createRadialGradient(x, y, r * 0.2, x, y, r);
    gr.addColorStop(0, `${s.color ?? C.gold}00`);
    gr.addColorStop(1, `${s.color ?? C.gold}${Math.round(255 * s.fill).toString(16).padStart(2, '0')}`);
    g.fillStyle = gr;
    g.beginPath();
    g.arc(x, y, r, 0, 7);
    g.fill();
  }
  g.beginPath();
  g.arc(x, y, r, s.from ?? 0, s.to ?? Math.PI * 2);
  strokeGlow(g, s);
};
export const lengthOf = (p: V2[]) => p.reduce((s, q, i) => (i ? s + Math.hypot(q[0] - p[i - 1][0], q[1] - p[i - 1][1]) : 0), 0);
export const cutPath = (p: V2[], a: number, b: number): V2[] => {
  const L = lengthOf(p), s0 = L * clamp01(a), s1 = L * clamp01(b);
  const out: V2[] = [];
  let s = 0;
  for (let i = 1; i < p.length; i++) {
    const d = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
    const at = (q: number): V2 => { const u = d < 1e-9 ? 0 : (q - s) / d; return [p[i - 1][0] + (p[i][0] - p[i - 1][0]) * u, p[i - 1][1] + (p[i][1] - p[i - 1][1]) * u]; };
    if (s + d >= s0 && s <= s1) {
      if (!out.length) out.push(at(Math.max(s, s0)));
      out.push(at(Math.min(s + d, s1)));
    }
    s += d;
  }
  return out;
};
const trace = (g: CanvasRenderingContext2D, p: V2[]) => {
  g.beginPath();
  g.moveTo(p[0][0], p[0][1]);
  if (p.length < 3) { for (const q of p.slice(1)) g.lineTo(q[0], q[1]); return; }
  for (let i = 1; i < p.length - 1; i++) g.quadraticCurveTo(p[i][0], p[i][1], (p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2);
  g.lineTo(p[p.length - 1][0], p[p.length - 1][1]);
};
export type PathStyle = Stroke & {arrow?: boolean; taper?: boolean; head?: number; ribbon?: boolean};
/** path with progress 0..1; arrow head at the moving end; ribbon = wide translucent band under the core */
export const path = (g: CanvasRenderingContext2D, pts: V2[], progress = 1, s: PathStyle = {}) => {
  let p = cutPath(pts, 0, progress);
  if (p.length < 2 || lengthOf(p) < 0.05) return;
  const w = s.width ?? 0.08, hs = s.head ?? w * 4.4;
  const end = p[p.length - 1];
  const L = lengthOf(p), back = cutPath(p, Math.max(0, 1 - (hs * 1.1) / L), 1)[0];
  const dir = Math.atan2(end[1] - back[1], end[0] - back[0]);
  if (s.arrow !== false && L > hs) p = cutPath(p, 0, 1 - (hs * 0.8) / L);
  if (s.ribbon) {
    trace(g, p);
    const a = g.globalAlpha;
    g.globalAlpha = a * 0.22;
    g.strokeStyle = s.color ?? C.gold;
    g.lineWidth = w * 4.6;
    g.lineCap = 'butt';
    g.stroke();
    g.lineCap = 'round';
    g.globalAlpha = a;
  }
  trace(g, p);
  strokeGlow(g, s);
  if (s.arrow !== false && L > hs) {
    g.save();
    g.translate(end[0], end[1]);
    g.rotate(dir);
    g.fillStyle = s.color ?? C.gold;
    g.beginPath();
    g.moveTo(0, 0);
    g.lineTo(-hs, hs * 0.55);
    g.lineTo(-hs * 0.72, 0);
    g.lineTo(-hs, -hs * 0.55);
    g.closePath();
    g.fill();
    g.restore();
  }
};
export const zone = (g: CanvasRenderingContext2D, poly: V2[], s: Stroke & {fill?: number; hatch?: boolean} = {}) => {
  g.beginPath();
  poly.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])));
  g.closePath();
  const a = g.globalAlpha;
  g.fillStyle = s.color ?? C.ice;
  g.globalAlpha = a * (s.fill ?? 0.2);
  g.fill();
  g.globalAlpha = a;
  if (s.hatch) {
    const xs = poly.map((p) => p[0]), ys = poly.map((p) => p[1]);
    g.save();
    g.clip();
    g.beginPath();
    for (let q = Math.min(...xs) - (Math.max(...ys) - Math.min(...ys)); q < Math.max(...xs); q += 0.34) { g.moveTo(q, Math.min(...ys)); g.lineTo(q + Math.max(...ys) - Math.min(...ys), Math.max(...ys)); }
    g.globalAlpha = a * 0.28;
    g.strokeStyle = s.color ?? C.ice;
    g.lineWidth = 0.035;
    g.stroke();
    g.restore();
    g.globalAlpha = a;
    g.beginPath();
    poly.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])));
    g.closePath();
  }
  if ((s.width ?? 0.05) > 0) strokeGlow(g, {width: 0.05, ...s});
};
/** corridor (passing or driving lane) from a to b: gradient band, brighter at the target */
export const corridor = (g: CanvasRenderingContext2D, a: V2, b: V2, w0: number, w1: number, s: Stroke & {fill?: number} = {}) => {
  const L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / L, ny = (b[0] - a[0]) / L;
  const col = s.color ?? C.gold, gr = g.createLinearGradient(a[0], a[1], b[0], b[1]);
  const hx = (q: number) => Math.round(255 * clamp01(q)).toString(16).padStart(2, '0');
  gr.addColorStop(0, `${col}${hx((s.fill ?? 0.4) * 0.15)}`);
  gr.addColorStop(1, `${col}${hx(s.fill ?? 0.4)}`);
  g.fillStyle = gr;
  g.beginPath();
  g.moveTo(a[0] + (nx * w0) / 2, a[1] + (ny * w0) / 2);
  g.lineTo(b[0] + (nx * w1) / 2, b[1] + (ny * w1) / 2);
  g.lineTo(b[0] - (nx * w1) / 2, b[1] - (ny * w1) / 2);
  g.lineTo(a[0] - (nx * w0) / 2, a[1] - (ny * w0) / 2);
  g.closePath();
  g.fill();
};
/** E2A tactical pulse: rings that leave a point in time with the action (age in seconds since the hit) */
export const pulse = (g: CanvasRenderingContext2D, x: number, y: number, age: number, s: Stroke & {r?: number; rings?: number; life?: number} = {}) => {
  const n = s.rings ?? 2, life = s.life ?? 0.9, a = g.globalAlpha;
  for (let i = 0; i < n; i++) {
    const u = (age - i * 0.16) / life;
    if (u <= 0 || u >= 1) continue;
    const e = 1 - (1 - u) ** 3;
    g.globalAlpha = a * (1 - u) ** 1.4;
    ring(g, x, y, 0.35 + e * (s.r ?? 1.6), {...s, width: (s.width ?? 0.09) * (1 - 0.55 * u)});
  }
  g.globalAlpha = a;
};
/** text lying on the floor, readable from a camera at that yaw (degrees, 0 = behind half court) */
export const label = (g: CanvasRenderingContext2D, text: string, x: number, y: number, size = 0.5, s: {color?: string; yaw?: number; align?: CanvasTextAlign; font?: string; spacing?: number; plate?: boolean} = {}) => {
  g.save();
  g.translate(x, y);
  g.rotate(((s.yaw ?? 0) * Math.PI) / 180 + Math.PI); // the 3D camera looks towards the baseline: its right is -x
  g.scale(size / 100, -size / 100);
  g.font = `400 ${100 / 0.86}px ${s.font ?? 'Anton, Impact, sans-serif'}`;
  g.letterSpacing = `${(s.spacing ?? 0.03) * 100}px`;
  g.textAlign = s.align ?? 'center';
  g.textBaseline = 'middle';
  if (s.plate) {   // E2AL-059 gev2: navy plate + thin rim behind the word (old telestration3d floorText plate:true)
    const fs = 100 / 0.86, w = g.measureText(text).width + fs * 0.7, h = fs * 1.35;
    const x0 = (s.align ?? 'center') === 'center' ? -w / 2 : (s.align === 'right' || s.align === 'end') ? -w + fs * 0.35 : -fs * 0.35;
    g.beginPath(); g.roundRect(x0, -h / 2 + 4, w, h, fs * 0.22);
    g.fillStyle = 'rgba(11,28,61,0.78)'; g.fill();
    g.strokeStyle = s.color ?? C.white; g.lineWidth = fs * 0.06; g.stroke();
  }
  g.fillStyle = s.color ?? C.white;
  g.fillText(text, 0, 4);
  g.restore();
};
export const route = (play: Play | undefined, id: string, t0: number, t1: number): V2[] => (play ? (routeOf(play, id, t0, t1) as V2[]) : []);
const arg = (c: FloorCtx, v: any, d: V2 = [0, 0]): V2 => (typeof v === 'string' ? (v === 'ball' ? (c.ball().slice(0, 2) as V2) : c.player(v)) : (v ?? d));

// ---------------------------------------------------------------- built-in painters
/** identity ring under a player: {id, color?, r?, num?} ; ids: list */
registerPainter('ring', (g, c, a) => {
  for (const id of (a.ids ?? [a.id]) as string[]) {
    const [x, y] = c.player(id);
    const col = a.color ?? (id.startsWith('X') ? c.pal.defence : c.pal.attack);
    ring(g, x, y, a.r ?? 0.52, {color: col, width: a.width ?? 0.055, fill: a.fill ?? 0.45, glow: a.glow ?? 1});
  }
});
/** E2A pulse on the ball handler or a point: {at, every?} */
registerPainter('pulse', (g, c, a) => {
  const [x, y] = arg(c, a.at);
  pulse(g, x, y, a.every ? c.since % a.every : c.since, {color: a.color ?? c.pal.attack, r: a.r, rings: a.rings, life: a.life});
});
/** the route of a player between two play times, revealed with the action: {id, from, to, lead?} */
registerPainter('route', (g, c, a) => {
  const t0 = c.mark(a.from), t1 = c.mark(a.to);
  const pts = route(c.play, a.id, t0, t1);
  if (pts.length < 2) return;
  const pr = a.full ? 1 : clamp01((c.t + (a.lead ?? 0.35) - t0) / Math.max(1e-3, t1 - t0));
  path(g, pts, pr, {color: a.color ?? (a.id.startsWith('X') ? c.pal.defence : c.pal.attack), width: a.width ?? 0.09, ribbon: a.ribbon ?? true, dash: a.dash});
});
/** pass line from a to b (players, points or 'ball'): {a, b, progress?} */
registerPainter('pass', (g, c, a) => {
  const p = arg(c, a.a), q = arg(c, a.b);
  path(g, [p, q], a.progress ?? smooth(0, a.draw ?? 0.35, c.since), {color: a.color ?? c.pal.pass, width: a.width ?? 0.07, dash: a.dash ?? [0.26, 0.2], dashOffset: -c.t * 1.6});
});
/** lane: {a, b, w0, w1} */
registerPainter('corridor', (g, c, a) => corridor(g, arg(c, a.a), arg(c, a.b), a.w0 ?? 0.5, a.w1 ?? 1.4, {color: a.color ?? c.pal.attack, fill: a.fill}));
/** polygon zone: {poly, color?, hatch?} ; circle zone: {at, r} */
registerPainter('zone', (g, c, a) => {
  if (a.poly) zone(g, a.poly, {color: a.color ?? c.pal.space, fill: a.fill ?? 0.2, hatch: a.hatch, width: a.width});
  else { const [x, y] = arg(c, a.at); ring(g, x, y, a.r ?? 1, {color: a.color ?? c.pal.space, fill: a.fill ?? 0.5, width: a.width ?? 0.05, dash: a.dash}); }
});
/** screen mark: a bar on the floor where the screen is set, square to the screened defender: {id, on} */
registerPainter('screen', (g, c, a) => {
  const [x, y] = c.player(a.id), [u, v] = arg(c, a.on);
  const th = Math.atan2(v - y, u - x), d = 0.42, w = 0.62;
  const cx = x + Math.cos(th) * d, cy = y + Math.sin(th) * d;
  g.beginPath();
  g.moveTo(cx - Math.sin(th) * w, cy + Math.cos(th) * w);
  g.lineTo(cx + Math.sin(th) * w, cy - Math.cos(th) * w);
  strokeGlow(g, {color: a.color ?? c.pal.attack, width: 0.13, glow: 1.2});
});
registerPainter('label', (g, c, a) => { const [x, y] = arg(c, a.at); label(g, a.text, x + (a.dx ?? 0), y + (a.dy ?? 0), a.size ?? 0.5, {color: a.color ?? c.pal.ink, yaw: a.yaw ?? c.yaw, align: a.align}); });

export const makeCtx = ({ink = 0, cam, ...o}: {t: number; clip: number; play?: Play; anim: Anim; pal: Palette; yaw: number; ink?: number; cam?: {pos: number[]; fov: number; target?: number[]}}): Omit<FloorCtx, 'k' | 'since' | 'left'> => ({
  ...o,
  ink,
  // text lies on the floor: its height shrinks with the distance and with the flat angle; not more than 0.85 m, a low camera would fill the court with it
  cap: (p) => { if (!cam) return 0; const [x, y, z] = cam.pos, d2 = (x - p[0]) ** 2 + (y - p[1]) ** 2 + z * z; return Math.min(0.85, (34 * d2 * Math.tan((cam.fov * Math.PI) / 360)) / (960 * Math.max(0.5, z))); },
  across: cam?.target ? acrossOf(cam.pos, cam.target, cam.fov) : () => 0,
  foot: (id, dt = 0) => groundAt(o.anim, id, o.t + dt),
  player: (id, dt = 0) => { const h = hipsAt(o.anim, id, o.t + dt); return [h[0], h[1]]; },
  ball: () => ballAt(o.anim, o.t),
  mark: (m) => markOf((o.play as any)?.marks, m),
});
