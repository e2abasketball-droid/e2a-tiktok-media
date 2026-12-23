// E2A Graphics Engine V2, tactical effects: geometry, timing and basketball measures. Pure (no DOM, no three.js), so painters, director
// and tests share one source. Everything is a function of the baked animation and a time: nothing depends on the previous frame.
import type {Anim} from '../anim';

export type V2 = [number, number];
export const HOOP: V2 = [0, 1.575];
export const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (a: number, b: number, x: number) => { const t = clamp((x - a) / (b - a || 1e-9)); return t * t * (3 - 2 * t); };
export const easeOut = (x: number) => 1 - (1 - clamp(x)) ** 3;
/** easeOut with a small overshoot (6 %): things that lock in */
export const easeLock = (x: number) => { const u = clamp(x) - 1; return 1 + 2.1 * u * u * u + 1.1 * u * u; };
export const mix = (a: number, b: number, u: number) => a + (b - a) * u;
export const dist = (a: V2, b: V2) => Math.hypot(a[0] - b[0], a[1] - b[1]);
export const lerp2 = (a: V2, b: V2, u: number): V2 => [mix(a[0], b[0], u), mix(a[1], b[1], u)];
export const team = (id: string) => (id.startsWith('X') ? 'X' : 'O');

/** standard timing of the library (seconds): draw-on, fade, shortest life of a graphic with a word */
export const TIMING = {draw: 0.36, fade: 0.26, read: 0.9, step: 0.42};

// ---------------------------------------------------------------- where the DRAWN bodies stand
const tracks = new WeakMap<Anim, Map<string, Float32Array>>();
/** ground anchor of a body for every baked frame, smoothed over +-0.3 s (symmetric: no lag, no jitter): under the hips while he moves, between
 *  the feet when both are planted (the file only gives a foot while it stands: support = 0 means no position) */
export const groundTrack = (a: Anim, id: string): Float32Array => {
  let m = tracks.get(a);
  if (!m) tracks.set(a, (m = new Map()));
  let g = m.get(id);
  if (g) return g;
  const p = a.players[id];
  if (!p) throw new Error(`gev2 vfx: no player ${id} in ${a.play}`);
  const raw = new Float64Array(a.n * 2);
  for (let i = 0; i < a.n; i++) {
    const o = i * 8, both = 0.6 * clamp(p.feet[o + 3]) * clamp(p.feet[o + 7]);
    for (let k = 0; k < 2; k++) raw[i * 2 + k] = mix(p.hips[i * 3 + k], (p.feet[o + k] + p.feet[o + 4 + k]) / 2, both);
  }
  const sg = 0.11 * a.fps, R = Math.ceil(sg * 2.7), w: number[] = [];
  for (let j = -R; j <= R; j++) w.push(Math.exp((-0.5 * j * j) / (sg * sg)));
  g = new Float32Array(a.n * 2);
  for (let i = 0; i < a.n; i++) {
    let x = 0, y = 0, s = 0;
    for (let j = -R; j <= R; j++) { const q = clamp(i + j, 0, a.n - 1) * 2; x += raw[q] * w[j + R]; y += raw[q + 1] * w[j + R]; s += w[j + R]; }
    g[i * 2] = x / s;
    g[i * 2 + 1] = y / s;
  }
  m.set(id, g);
  return g;
};
export const groundAt = (a: Anim, id: string, t: number): V2 => {
  const g = groundTrack(a, id), f = clamp(t * a.fps, 0, a.n - 1), i = Math.min(a.n - 2, Math.floor(f)), u = f - i;
  return [mix(g[i * 2], g[i * 2 + 2], u), mix(g[i * 2 + 1], g[i * 2 + 3], u)];
};
export const speedAt = (a: Anim, id: string, t: number): V2 => { const p = groundAt(a, id, t - 0.05), q = groundAt(a, id, t + 0.05); return [(q[0] - p[0]) / 0.1, (q[1] - p[1]) / 0.1]; };
/** where the body really goes between two play times, one point about every 6 cm */
export const groundPath = (a: Anim, id: string, t0: number, t1: number): V2[] => {
  const out: V2[] = [groundAt(a, id, t0)], n = Math.max(2, Math.ceil((t1 - t0) * a.fps));
  for (let i = 1; i <= n; i++) { const q = groundAt(a, id, t0 + ((t1 - t0) * i) / n); if (dist(q, out[out.length - 1]) > 0.06 || i === n) out.push(q); }
  return out;
};

// ---------------------------------------------------------------- polylines
export const lengthOf = (p: V2[]) => p.reduce((s, q, i) => (i ? s + dist(q, p[i - 1]) : 0), 0);
/** part of a polyline between two distances (metres) */
export const cut = (p: V2[], s0: number, s1: number): V2[] => {
  const out: V2[] = [];
  let s = 0;
  for (let i = 1; i < p.length; i++) {
    const d = dist(p[i], p[i - 1]), at = (q: number) => lerp2(p[i - 1], p[i], d < 1e-9 ? 0 : (q - s) / d);
    if (s + d >= s0 && s <= s1) { if (!out.length) out.push(at(Math.max(s, s0))); out.push(at(Math.min(s + d, s1))); }
    s += d;
  }
  return out;
};
/** gentle bow between two points (bend = share of the length, + = to the left of a -> b) */
export const bow = (a: V2, b: V2, bend = 0.12, n = 24): V2[] => {
  const mx = (a[0] + b[0]) / 2 - (b[1] - a[1]) * bend, my = (a[1] + b[1]) / 2 + (b[0] - a[0]) * bend;
  return Array.from({length: n + 1}, (_, i) => { const u = i / n, v = 1 - u; return [v * v * a[0] + 2 * u * v * mx + u * u * b[0], v * v * a[1] + 2 * u * v * my + u * u * b[1]] as V2; });
};
export const hull = (pts: V2[]): V2[] => {
  const p = [...pts].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const half = (q: V2[]) => { const h: V2[] = []; for (const c of q) { while (h.length > 1 && (h[h.length - 1][0] - h[h.length - 2][0]) * (c[1] - h[h.length - 2][1]) - (h[h.length - 1][1] - h[h.length - 2][1]) * (c[0] - h[h.length - 2][0]) <= 0) h.pop(); h.push(c); } h.pop(); return h; };
  return p.length < 3 ? p : [...half(p), ...half(p.reverse())];
};
export const area = (p: V2[]) => Math.abs(p.reduce((s, a, i) => { const b = p[(i + 1) % p.length]; return s + a[0] * b[1] - a[1] * b[0]; }, 0)) / 2;
export const centre = (p: V2[]): V2 => [p.reduce((s, q) => s + q[0], 0) / p.length, p.reduce((s, q) => s + q[1], 0) / p.length];
/** distance from p to the segment a-b and the foot of the perpendicular */
export const toLine = (p: V2, a: V2, b: V2): {d: number; at: V2; u: number} => {
  const L2 = dist(a, b) ** 2 || 1e-9, u = clamp(((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L2), at = lerp2(a, b, u);
  return {d: dist(p, at), at, u};
};

// ---------------------------------------------------------------- the measures of tools/gev2/tactics (geo.py, intel.py): same formulas, live
const A = 6.0, V = 6.5, REACT = 0.25;
/** seconds a defender needs for d metres from closing speed v0 */
export const timeFor = (d: number, v0 = 0) => {
  if (d <= 0) return 0;
  const v = clamp(v0, 0, V), ta = (V - v) / A, da = v * ta + 0.5 * A * ta * ta;
  return d <= da ? (-v + Math.sqrt(v * v + 2 * A * d)) / A : ta + (d - da) / V;
};
/** horizontal reach of a standing defender at height z */
export const arm = (z: number) => 0.75 * (1 - clamp((z - 1.9) / 0.85));
export const passZ = (style: string, u: number, T: number, arc = 2.8) => (style === 'overhead' ? 2.05 - 0.65 * u + Math.max(0.25, arc - 1.725) * Math.sin(Math.PI * u) : 1.35 + 0.05 * u + 4.905 * T * T * u * (1 - u));
export type Window = {left: number[]; right: number[]; min: number; at: number; who: string | null};
/** free half width of a pass a -> b on both sides at n + 1 points: distance of a defender - his arms at ball height - the ground he covers after 0.25 s */
export const passWindow = (a: V2, b: V2, style: string, def: {id: string; p: V2; v: V2}[], n = 28, cap = 0.8): Window => {
  const L = dist(a, b) || 1e-6, T = L / (style === 'overhead' ? 10.5 : 9), nx = -(b[1] - a[1]) / L, ny = (b[0] - a[0]) / L, arc = L > 6 ? 3 : 2.8;
  const w: Window = {left: [], right: [], min: 9, at: 0, who: null};
  for (let i = 0; i <= n; i++) {
    const u = i / n, tb = u * T, q = lerp2(a, b, u), z = passZ(style, u, T, arc);
    let l = cap, r = cap;
    for (const d of def) {
      const e = Math.min(tb, REACT), x = q[0] - d.p[0] - d.v[0] * e, y = q[1] - d.p[1] - d.v[1] * e;
      const run = tb <= REACT || z >= 2.75 ? 0 : Math.min(1.6, 0.5 * A * (tb - REACT) ** 2), f = Math.hypot(x, y) - arm(z) - run;
      if (i > 0 && i < n && f < w.min) { w.min = f; w.at = u; w.who = d.id; }
      if (-(x * nx + y * ny) > 0) l = Math.min(l, f); else r = Math.min(r, f);
    }
    w.left.push(Math.max(0, l));
    w.right.push(Math.max(0, r));
  }
  return w;
};
/** seconds until the nearest defender can contest a player (inside 1 m), and who he is */
export const contest = (p: V2, def: {id: string; p: V2; v: V2}[], reach = 1) => {
  let best = {s: 9, id: '', d: 9};
  for (const d of def) { const L = dist(p, d.p) || 1e-6, s = timeFor(Math.max(0, L - reach), Math.max(0, ((p[0] - d.p[0]) * d.v[0] + (p[1] - d.p[1]) * d.v[1]) / L)); if (s < best.s) best = {s, id: d.id, d: L}; }
  return best;
};
/** which attacker is left when every defender takes one (smallest total distance): the free man of a numbers advantage */
export const pairs = (att: {id: string; p: V2}[], def: {id: string; p: V2}[]) => {
  const pool = def.flatMap((d) => att.map((o) => ({d: d.id, o: o.id, L: dist(d.p, o.p)}))).sort((x, y) => x.L - y.L), out: Record<string, string> = {}, used = new Set<string>();
  for (const q of pool) if (!out[q.d] && !used.has(q.o)) { out[q.d] = q.o; used.add(q.o); }
  return {of: out, free: att.filter((o) => !used.has(o.id)).map((o) => o.id)};
};
/** play second of a number, a mark ("roll.start") or a mark with an offset ("roll.start+0.2") */
export const markOf = (marks: Record<string, number> | undefined, m: number | string): number => {
  if (typeof m === 'number') return m;
  const q = /^(.+?)\s*([+-]\s*\d*\.?\d+)?$/.exec(m), v = marks?.[m] ?? marks?.[q?.[1] ?? ''];
  if (v === undefined) throw new Error(`gev2: mark "${m}" not in the play`);
  return marks?.[m] !== undefined ? v : v + (q![2] ? Number(q![2].replace(/\s/g, '')) : 0);
};
/** where a floor point stands in a 1080 x 1920 picture, sideways: -1 = left edge, 0 = middle, 1 = right edge */
export const acrossOf = (pos: number[], target: number[], fov: number) => {
  const f = [target[0] - pos[0], target[1] - pos[1], target[2] - pos[2]], L = Math.hypot(f[0], f[1], f[2]), h = Math.hypot(f[0], f[1]) || 1, T = Math.tan((fov * Math.PI) / 360) * 0.5625;
  return (p: V2) => { const x = p[0] - pos[0], y = p[1] - pos[1]; return (x * f[1] - y * f[0]) / h / (Math.max(0.1, (x * f[0] + y * f[1] - pos[2] * f[2]) / L) * T); };
};
