// E2A INNOVATION LAB S2 (2026-12-21) - WAVE 2 "exp11" EXPERIMENT 1: VOLUMETRIC PRESSURE TERRAIN (pure, no React).
//
// The vis3 open-space field (space.ts: arrival-time margin in SECONDS, offence minus defence) extruded into 3D:
//   height(c) = H * ease(margin(c) / mSat) * usefulWeight(c)     (only where the offence gets there first: margin > 0)
// so a "hill" rises where the offence owns space and the floor stays flat where the defence controls it. Read as a
// topographic map: stacked iso-contour rings at fixed margins (0.3 / 0.6 / 0.9 / 1.2 s) lifted to their own height, plus
// one light column per open pocket (height from area x peak margin). Units stay honest: the rings ARE seconds of
// advantage, never probabilities. Deterministic, continuous in the positions/velocities -> no flicker when animated.
import type {V2} from '../vi/analytics.ts';
import {RIM, dist} from '../vi/analytics.ts';
import type {Pocket, SpaceField} from '../vis3/space.ts';
import {SP, cellCentre, contours, marginAt, pockets} from '../vis3/space.ts';

export const TR = {
  hMax: 1.25,        // m: the highest hill stays at hip height so the athletes are never buried
  mSat: 1.2,         // s: margin that reaches hMax
  levels: [0.3, 0.6, 0.9, 1.2], // s: contour rings (0.3 = the vis3 "open" threshold)
  stride: 2,         // field cells per terrain cell (0.25 m -> 0.5 m mesh)
  colMax: 3.2,       // m: tallest light column
  colK: 0.55,        // column height per sqrt(m^2) * s
};

const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
/** smooth "useful space" weight: 1 inside the arc, 0 beyond SP.useR, 0 behind the backboard / out of bounds */
export const usefulW = (c: V2): number => {
  if (c[1] < 0.35 || Math.abs(c[0]) > 7.35) return 0;
  const d = dist(c, RIM);
  return clamp((SP.useR - d) / 1.2);
};
/** margin (s) -> terrain height (m). Concave ease: small advantages are visible, big ones saturate. */
export const heightOf = (m: number, w = 1): number => (m <= 0 ? 0 : TR.hMax * w * (1 - Math.pow(1 - clamp(m / TR.mSat), 2)));

export type Terrain = {nx: number; ny: number; cell: number; x0: number; y0: number; h: Float32Array;
  /** offence-owned volume (m^3) and the summit */ volume: number; peak: {at: V2; h: number}};

/** terrain heights on a coarse grid (vertex grid, (nx+1) x (ny+1) vertices covering the field). `grow` 0..1 scales
 *  the whole relief (build-up animation). The vertex sample is the bilinear margin, so the mesh is C0-continuous. */
export const terrainOf = (f: SpaceField, grow = 1, w: (c: V2) => number = usefulW, stride = TR.stride): Terrain => {
  const cell = f.cell * stride;
  const nx = Math.round((f.nx * f.cell) / cell), ny = Math.round((f.ny * f.cell) / cell);
  const h = new Float32Array((nx + 1) * (ny + 1));
  let vol = 0, best = {at: [0, 0] as V2, h: 0};
  for (let iy = 0; iy <= ny; iy++) for (let ix = 0; ix <= nx; ix++) {
    const c: V2 = [f.x0 + ix * cell, f.y0 + iy * cell];
    const v = heightOf(marginAt(f, c), w(c)) * clamp(grow);
    h[iy * (nx + 1) + ix] = v;
    vol += v * cell * cell;
    if (v > best.h + 1e-9) best = {at: c, h: v};
  }
  return {nx, ny, cell, x0: f.x0, y0: f.y0, h, volume: Math.round(vol * 100) / 100, peak: {at: best.at, h: Math.round(best.h * 1000) / 1000}};
};

/** terrain height at a court point (bilinear on the vertex grid) */
export const terrainAt = (t: Terrain, p: V2): number => {
  const gx = clamp((p[0] - t.x0) / t.cell, 0, t.nx - 1e-6), gy = clamp((p[1] - t.y0) / t.cell, 0, t.ny - 1e-6);
  const ix = Math.floor(gx), iy = Math.floor(gy), u = gx - ix, v = gy - iy, W = t.nx + 1;
  const g = (a: number, b: number) => t.h[b * W + a];
  return (g(ix, iy) * (1 - u) + g(ix + 1, iy) * u) * (1 - v) + (g(ix, iy + 1) * (1 - u) + g(ix + 1, iy + 1) * u) * v;
};

export type Ring = {level: number; z: number; segs: [V2, V2][]};
/** iso-contour rings at TR.levels, each lifted to the height of its own margin (a stacked topographic map). Segments
 *  where the useful weight is ~0 are dropped (no rings behind the backboard). */
export const terrainRings = (f: SpaceField, grow = 1, levels = TR.levels, w: (c: V2) => number = usefulW): Ring[] =>
  levels.map((lv) => {
    const segs = contours(f, lv, false).filter(([a, b]) => w([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]) > 0.05);
    return {level: lv, z: heightOf(lv) * clamp(grow), segs};
  }).filter((r) => r.segs.length > 0);

export type Column = {key: string; at: V2; h: number; r: number; area: number; peak: number; owner: string | null};
/** one light column per open pocket: height ~ sqrt(area) x peak margin (capped), radius ~ sqrt(area). Stable keys
 *  (pocket zone) so React reuses the meshes while the action plays. */
export const terrainColumns = (f: SpaceField, grow = 1, max = 3): Column[] => {
  const seen = new Set<string>();
  return pockets(f).filter((p: Pocket) => (seen.has(p.key) ? false : (seen.add(p.key), true))).slice(0, max).map((p) => ({
    key: p.key, at: p.centroid, area: p.area, peak: p.peak, owner: p.owner,
    h: Math.min(TR.colMax, TR.colK * Math.sqrt(p.area) * Math.min(3, p.peak)) * clamp(grow),
    r: Math.max(0.18, Math.min(0.55, 0.16 * Math.sqrt(p.area))),
  }));
};

/** RGBA vertex colour of a terrain vertex: transparent at 0, warm gold rising with height (no rainbow) */
export const terrainColour = (h: number): [number, number, number, number] => {
  const u = clamp(h / TR.hMax);
  return [0.62 + 0.33 * u, 0.47 + 0.33 * u, 0.14 + 0.24 * u, u <= 0.001 ? 0 : 0.2 + 0.55 * Math.sqrt(u)];
};

/** lambert shade (0.55..1) of a terrain vertex from its gradient: light from the half-court side, so slopes read as relief */
export const terrainShade = (t: Terrain, ix: number, iy: number): number => {
  const W = t.nx + 1, g = (a: number, b: number) => t.h[Math.max(0, Math.min(t.ny, b)) * W + Math.max(0, Math.min(t.nx, a))];
  const dx = (g(ix + 1, iy) - g(ix - 1, iy)) / (2 * t.cell), dy = (g(ix, iy + 1) - g(ix, iy - 1)) / (2 * t.cell);
  const n = [-dx, -dy, 1], L = [-0.45, 0.55, 0.7], nl = Math.hypot(n[0], n[1], n[2]), ll = Math.hypot(L[0], L[1], L[2]);
  return 0.55 + 0.45 * Math.max(0, (n[0] * L[0] + n[1] * L[1] + n[2] * L[2]) / (nl * ll));
};

/** offence-owned volume time series (m^3) at the given times: one number per instant for a "pressure" curve */
export const volumeSeries = (fieldAt: (t: number) => SpaceField, ts: number[]): number[] => ts.map((t) => terrainOf(fieldAt(t)).volume);
// `w` (weight of "useful" space) is the only sport-specific input of the terrain: courts.ts passes its own (exp 4).

export {cellCentre};
