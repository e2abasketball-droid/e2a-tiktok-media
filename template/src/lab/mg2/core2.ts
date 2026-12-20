// E2A Motion Graphics Library 2 (Innovation Lab session 2, project 1.2, 2026-12-21). Shared helpers on top of ../mg/core.
// Everything here is PURE (no React, no Remotion hooks) so the selftest can check it frame by frame without rendering.
// Screen space: px in a 1080x1920 frame. Anchors can be static points, keyframed tracks or functions of time, so a graphic
// can follow a moving player (2D board, real video tracking data, or a 3D player projected with ../project3d.ts, see anchors3d.ts).
import {MG, SAFE} from '../mg/core';
import type {Pt} from '../mg/tactical';

export type {Pt};
export type Key = {t: number; p: Pt};
/** a screen anchor: fixed point, keyframes (sorted by t, linear in between, clamped at the ends) or a function of local seconds */
export type Track = Pt | Key[] | ((t: number) => Pt);

const isPt = (v: unknown): v is Pt => Array.isArray(v) && v.length === 2 && typeof v[0] === 'number' && typeof v[1] === 'number';
export const ptAt = (tr: Track, t: number): Pt => {
  if (typeof tr === 'function') return tr(t);
  if (isPt(tr)) return tr;
  const k = tr as Key[];
  if (!k.length) return [0, 0];
  if (t <= k[0].t) return k[0].p;
  if (t >= k[k.length - 1].t) return k[k.length - 1].p;
  let i = 1;
  while (i < k.length && k[i].t < t) i++;
  const a = k[i - 1], b = k[i], r = (t - a.t) / Math.max(1e-9, b.t - a.t);
  return [a.p[0] + (b.p[0] - a.p[0]) * r, a.p[1] + (b.p[1] - a.p[1]) * r];
};
/** sample any track into keyframes (to serialise a function track into JSON props) */
export const keysOf = (tr: Track, t0: number, t1: number, step = 1 / 15): Key[] => {
  const out: Key[] = [];
  for (let t = t0; t <= t1 + 1e-9; t += step) out.push({t: +t.toFixed(4), p: ptAt(tr, t)});
  return out;
};

export const dist = (a: Pt, b: Pt) => Math.hypot(a[0] - b[0], a[1] - b[1]);
/** distance from p to segment ab and the parameter (0..1) of the closest point */
export const segDist = (p: Pt, a: Pt, b: Pt): {d: number; u: number} => {
  const vx = b[0] - a[0], vy = b[1] - a[1];
  const L2 = vx * vx + vy * vy || 1e-9;
  const u = Math.max(0, Math.min(1, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2));
  return {d: Math.hypot(p[0] - (a[0] + vx * u), p[1] - (a[1] + vy * u)), u};
};
/** even-odd point in polygon */
export const inPolygon = (p: Pt, poly: Pt[]) => {
  let c = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if (yi > p[1] !== yj > p[1] && p[0] < ((xj - xi) * (p[1] - yi)) / (yj - yi || 1e-9) + xi) c = !c;
  }
  return c;
};

/** pass-lane check: a lane is CLEAR when no defender is inside the corridor of half-width `half` px (end caps excluded:
 *  defenders within 8 % of the passer/receiver do not count, they are guarding, not in the lane). */
export const laneCheck = (from: Pt, to: Pt, defenders: Pt[], half = 60) => {
  let minGap = Infinity, blocker = -1;
  defenders.forEach((d, i) => {
    const s = segDist(d, from, to);
    if (s.u < 0.08 || s.u > 0.92) return;
    if (s.d < minGap) { minGap = s.d; blocker = i; }
  });
  return {clear: !(minGap < half), minGap, blocker: minGap < half ? blocker : -1};
};

/** quadratic arc between two screen points lifted by `lift` px at the middle (a 2D stand-in for a ball flight) */
export const arcPoints2D = (a: Pt, b: Pt, lift: number, n = 40): Pt[] => {
  const c: Pt = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 2 * lift];
  const out: Pt[] = [];
  for (let i = 0; i <= n; i++) {
    const u = i / n, w = 1 - u;
    out.push([w * w * a[0] + 2 * w * u * c[0] + u * u * b[0], w * w * a[1] + 2 * w * u * c[1] + u * u * b[1]]);
  }
  return out;
};
export type V3 = [number, number, number];
/** true ballistic arc in COURT metres (x, y on the floor, z up) from a to b with apex height apexZ: project each point with
 *  ../project3d.ts makeProjector(cam).project to get a screen path for <BallTrajectory path={...}/> over Tactical3D */
export const arcPoints3D = (a: V3, b: V3, apexZ: number, n = 40): V3[] => {
  const top = Math.max(apexZ, a[2], b[2]);
  const out: V3[] = [];
  for (let i = 0; i <= n; i++) {
    const u = i / n;
    // parabola z(u) through z(0)=a, z(1)=b with max `top`: solve with the standard 3-point form at the vertex u*
    const za = a[2], zb = b[2];
    const s1 = Math.sqrt(Math.max(0, top - za)), s2 = Math.sqrt(Math.max(0, top - zb));
    const us = s1 + s2 > 0 ? s1 / (s1 + s2) : 0.5;
    const k = us > 0 ? (top - za) / (us * us) : 0;
    const z = top - k * (u - us) * (u - us);
    out.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, z]);
  }
  return out;
};

/** polyline length + point at fraction k of the length */
export const polyLen = (p: Pt[]) => p.reduce((s, q, i) => (i ? s + dist(q, p[i - 1]) : 0), 0);
export const polyAt = (p: Pt[], k: number): Pt => {
  if (p.length < 2) return p[0] ?? [0, 0];
  const L = polyLen(p) * Math.max(0, Math.min(1, k));
  let acc = 0;
  for (let i = 1; i < p.length; i++) {
    const s = dist(p[i], p[i - 1]);
    if (acc + s >= L) { const r = (L - acc) / (s || 1e-9); return [p[i - 1][0] + (p[i][0] - p[i - 1][0]) * r, p[i - 1][1] + (p[i][1] - p[i - 1][1]) * r]; }
    acc += s;
  }
  return p[p.length - 1];
};
/** sub-polyline from 0 to fraction k */
export const polyUpTo = (p: Pt[], k: number): Pt[] => {
  if (p.length < 2 || k <= 0) return p.slice(0, 1);
  const L = polyLen(p) * Math.min(1, k);
  const out: Pt[] = [p[0]];
  let acc = 0;
  for (let i = 1; i < p.length; i++) {
    const s = dist(p[i], p[i - 1]);
    if (acc + s >= L) { out.push(polyAt(p, k)); return out; }
    out.push(p[i]); acc += s;
  }
  return out;
};

/** controlled tactical zoom: scale capped at ZOOM_MAX, translation clamped so the scaled plate ALWAYS covers the frame
 *  (no edge ever shows) and the focus is pulled towards the centre of the safe area. Transform = translate(tx,ty) scale(s), origin 0 0. */
export const ZOOM_MAX = 1.6;
export const zoomTransform = (focus: Pt, scale: number, W = 1080, H = 1920) => {
  const s = Math.max(1, Math.min(ZOOM_MAX, scale));
  const cx = (SAFE.left + SAFE.right) / 2 * (W / 1080), cy = (SAFE.top + SAFE.bottom) / 2 * (H / 1920);
  let tx = cx - focus[0] * s, ty = cy - focus[1] * s;
  tx = Math.min(0, Math.max(W - W * s, tx));
  ty = Math.min(0, Math.max(H - H * s, ty));
  return {s, tx, ty};
};
/** screen position of a plate point after zoomTransform */
export const zoomed = (p: Pt, z: {s: number; tx: number; ty: number}): Pt => [p[0] * z.s + z.tx, p[1] * z.s + z.ty];

/** colours by role. Owner rule: red ONLY for defensive errors. */
export type Team = 'O' | 'X';
export const roleColour = (team: Team = 'O', error = false) => (error ? MG.red : team === 'O' ? MG.gold : MG.white);

/** label side that keeps a chip of width w inside the safe area (right of the anchor unless it would cross SAFE.right) */
export const tagSide = (p: Pt, w: number, gap = 40): 'left' | 'right' => (p[0] + gap + w > SAFE.right ? 'left' : 'right');

/** decaying pulse level 0..1 for beats at the given seconds */
export const pulseLevel = (t: number, beats: number[], decay = 0.45) =>
  beats.reduce((m, b) => (t >= b ? Math.max(m, Math.exp(-((t - b) / decay) * 3)) : m), 0);

/** mulberry32: deterministic particles (same seed -> same frame, every render) */
export const rng = (seed: number) => {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let x = Math.imul(a ^ (a >>> 15), 1 | a);
    x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x;
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };
};

/** score at time t from an event list ({t, pts}) */
export const scoreAt = (start: number, events: {t: number; pts: number}[], t: number) =>
  events.reduce((s, e) => (t >= e.t ? s + e.pts : s), start);
/** broadcast clock: m:ss above one minute, ss.s below */
export const clockText = (s: number) => {
  const v = Math.max(0, s);
  if (v < 60) return v.toFixed(1);
  const m = Math.floor(v / 60), r = Math.floor(v % 60);
  return `${m}:${String(r).padStart(2, '0')}`;
};

/** advantage value (-2..+2) at t, eased from `from` to `to` over [at, at+move] */
export const advantageAt = (t: number, from: number, to: number, at: number, move: number) => {
  const k = Math.max(0, Math.min(1, (t - at) / Math.max(1e-6, move)));
  const e = 1 - Math.pow(1 - k, 3);
  return Math.max(-2, Math.min(2, from + (to - from) * e));
};
