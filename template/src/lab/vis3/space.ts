// E2A INNOVATION LAB S2 (2026-12-21) - TEAM B "vis3" Next Generation Visual Engine: SPACE-CONTROL FIELD (pure, no React).
//
// Open-space map computed from REAL player positions AND velocities at every frame (canonical sampler via viState):
//   arrival time of player i at cell c  = tau + run(|c - (p_i + v_i * tau)|)
//     tau  = reaction time (the player keeps his current velocity for tau s, then accelerates toward c)
//     run  = closed-form time from rest with constant acceleration up to a top speed
//   margin(c) = (fastest defender arrival) - (fastest attacker arrival), in SECONDS.
//   margin > 0  -> the offence gets there first (offence space); margin < 0 -> the defence controls it.
// It is a geometric reach model (a simplified "pitch control" without any probability): the numbers are seconds, never odds.
// Everything is deterministic and continuous in (positions, velocities), so the field itself never flickers; only the
// thresholded pockets use hysteresis (see vis3Timeline in layers.ts).
//
// Coordinates: engine metres, x -7.5..7.5, y = 0 at the endline, rim at (0, 1.575).
import type {V2, VIState} from '../vi/analytics.ts';
import {RIM, dist} from '../vi/analytics.ts';

export const SP = {
  react: 0.3,        // s reaction: velocity kept this long before re-directing
  accel: 4.0,        // m/s^2 (space control uses a conservative, game-speed acceleration)
  vmax: 7.0,         // m/s top speed
  cell: 0.25,        // m grid cell
  x0: -7.5, x1: 7.5, // court width
  y0: 0, y1: 10.5,   // endline -> a bit beyond the 3-point line (top of the arc is y = 8.33)
  openM: 0.3,        // s margin above which a cell is OPEN offence space (pockets)
  useR: 8.6,         // m only space within this distance of the rim is "useful" (inside / around the arc)
  minPocket: 1.5,    // m^2 smallest pocket worth showing
  gainM: 0.3,        // s a cell counts as GAINED (delta map) if it is now > gainM and was < 0 before
};

/** closed-form time to run distance d from rest (accel up to vmax) */
export const runTime = (d: number, a = SP.accel, vmax = SP.vmax): number => {
  if (d <= 0) return 0;
  const tA = vmax / a, dA = 0.5 * a * tA * tA;
  return d <= dA ? Math.sqrt((2 * d) / a) : tA + (d - dA) / vmax;
};
/** arrival time of a player at point c (reaction + velocity drift + run) */
export const arrival = (p: V2, v: V2, c: V2): number => {
  const q: V2 = [p[0] + v[0] * SP.react, p[1] + v[1] * SP.react];
  return SP.react + runTime(Math.hypot(c[0] - q[0], c[1] - q[1]));
};

export type SpaceField = {nx: number; ny: number; cell: number; x0: number; y0: number;
  /** margin (s) per cell, row-major [iy * nx + ix]: >0 offence first, <0 defence first */ m: Float32Array;
  /** index of the attacker who owns the cell (fastest attacker), -1 if none */ own: Int8Array; off: string[]};

export const cellCentre = (f: SpaceField, ix: number, iy: number): V2 => [f.x0 + (ix + 0.5) * f.cell, f.y0 + (iy + 0.5) * f.cell];

/** the space-control field of one instant (positions + velocities of all ten players). `exclude` = ids left out (e.g. to ask
 *  "what if this defender were not there"). Cost: nx*ny*10 closed-form evaluations (~25k), cheap per frame. */
export const spaceField = (s: VIState, cell = SP.cell, exclude: string[] = []): SpaceField => {
  const nx = Math.round((SP.x1 - SP.x0) / cell), ny = Math.round((SP.y1 - SP.y0) / cell);
  const m = new Float32Array(nx * ny), own = new Int8Array(nx * ny);
  const off = s.off.filter((id) => !exclude.includes(id)), def = s.def.filter((id) => !exclude.includes(id));
  const O = off.map((id) => [s.pos[id], s.vel[id]] as [V2, V2]), D = def.map((id) => [s.pos[id], s.vel[id]] as [V2, V2]);
  for (let iy = 0; iy < ny; iy++) for (let ix = 0; ix < nx; ix++) {
    const c: V2 = [SP.x0 + (ix + 0.5) * cell, SP.y0 + (iy + 0.5) * cell];
    let tO = Infinity, tD = Infinity, io = -1;
    for (let k = 0; k < O.length; k++) { const t = arrival(O[k][0], O[k][1], c); if (t < tO) { tO = t; io = k; } }
    for (const [p, v] of D) { const t = arrival(p, v, c); if (t < tD) tD = t; }
    const i = iy * nx + ix;
    m[i] = Math.max(-3, Math.min(3, (tD === Infinity ? 3 : tD) - (tO === Infinity ? 3 + tD : tO)));
    own[i] = io;
  }
  return {nx, ny, cell, x0: SP.x0, y0: SP.y0, m, own, off};
};

/** bilinear sample of the margin at a court point (outside the grid: clamped) */
export const marginAt = (f: SpaceField, p: V2): number => {
  const gx = Math.max(0, Math.min(f.nx - 1.001, (p[0] - f.x0) / f.cell - 0.5)), gy = Math.max(0, Math.min(f.ny - 1.001, (p[1] - f.y0) / f.cell - 0.5));
  const ix = Math.floor(gx), iy = Math.floor(gy), u = gx - ix, v = gy - iy;
  const g = (a: number, b: number) => f.m[Math.min(f.ny - 1, b) * f.nx + Math.min(f.nx - 1, a)];
  return (g(ix, iy) * (1 - u) + g(ix + 1, iy) * u) * (1 - v) + (g(ix, iy + 1) * (1 - u) + g(ix + 1, iy + 1) * u) * v;
};

/** is a cell "useful" space: inside the court and within useR of the rim, not behind the backboard */
export const useful = (c: V2) => c[1] > 0.35 && Math.abs(c[0]) < 7.35 && dist(c, RIM) <= SP.useR;

export type Pocket = {cells: number; area: number; centroid: V2; owner: string | null; peak: number;
  /** stable key from the court zone of the centroid (for hysteresis): e.g. pocket:R wing */ key: string};

/** connected regions (4-neighbour) of useful OPEN offence space (margin > openM), sorted by area (largest first) */
export const pockets = (f: SpaceField, thr = SP.openM, zoneName: (p: V2) => string = zone6): Pocket[] => {
  const seen = new Uint8Array(f.nx * f.ny), out: Pocket[] = [];
  const ok = (i: number) => f.m[i] > thr && useful(cellCentre(f, i % f.nx, Math.floor(i / f.nx)));
  for (let i0 = 0; i0 < f.nx * f.ny; i0++) {
    if (seen[i0] || !ok(i0)) continue;
    const st = [i0]; seen[i0] = 1;
    let n = 0, sx = 0, sy = 0, sw = 0, peak = -Infinity;
    const votes = new Map<number, number>();
    while (st.length) {
      const i = st.pop()!;
      const ix = i % f.nx, iy = Math.floor(i / f.nx), c = cellCentre(f, ix, iy), w = f.m[i];
      n++; sx += c[0] * w; sy += c[1] * w; sw += w; peak = Math.max(peak, w);
      votes.set(f.own[i], (votes.get(f.own[i]) ?? 0) + 1);
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const jx = ix + dx, jy = iy + dy;
        if (jx < 0 || jy < 0 || jx >= f.nx || jy >= f.ny) continue;
        const j = jy * f.nx + jx;
        if (!seen[j] && ok(j)) { seen[j] = 1; st.push(j); }
      }
    }
    const area = n * f.cell * f.cell;
    if (area < SP.minPocket) continue;
    let ownK = -1, best = -1;
    for (const [k, v] of votes) if (v > best || (v === best && k < ownK)) { best = v; ownK = k; }
    const centroid: V2 = [sx / sw, sy / sw];
    out.push({cells: n, area: Math.round(area * 10) / 10, centroid, owner: ownK >= 0 ? f.off[ownK] : null, peak: Math.round(peak * 100) / 100, key: `pocket:${zoneName(centroid)}`});
  }
  return out.sort((a, b) => b.area - a.area || a.key.localeCompare(b.key));
};

/** coarse 6-zone name used for stable pocket keys */
export const zone6 = (p: V2): string => {
  const d = dist(p, RIM);
  const side = p[0] < -1.8 ? 'L' : p[0] > 1.8 ? 'R' : 'C';
  if (d < 3.2) return 'paint';
  if (p[1] < 3.0 && side !== 'C') return `${side} corner`;
  if (d < 6.0) return side === 'C' ? 'high post' : `${side} short`;
  return side === 'C' ? 'top' : `${side} wing`;
};

/** total useful offence area (m^2) above a margin threshold: one number for "how much space the offence has" */
export const openArea = (f: SpaceField, thr = SP.openM): number => {
  let n = 0;
  for (let i = 0; i < f.nx * f.ny; i++) if (f.m[i] > thr && useful(cellCentre(f, i % f.nx, Math.floor(i / f.nx)))) n++;
  return Math.round(n * f.cell * f.cell * 10) / 10;
};

/** DELTA map between two fields of the same grid: +1 cell GAINED by the offence (now > gainM, before < 0),
 *  -1 LOST (now < 0, before > gainM), 0 otherwise. Useful cells only. */
export const spaceDelta = (before: SpaceField, now: SpaceField, gain = SP.gainM): {d: Int8Array; gained: number; lost: number} => {
  const d = new Int8Array(now.nx * now.ny);
  let g = 0, l = 0;
  for (let i = 0; i < now.nx * now.ny; i++) {
    if (!useful(cellCentre(now, i % now.nx, Math.floor(i / now.nx)))) continue;
    if (now.m[i] > gain && before.m[i] < 0) { d[i] = 1; g++; } else if (now.m[i] < 0 && before.m[i] > gain) { d[i] = -1; l++; }
  }
  const a = now.cell * now.cell;
  return {d, gained: Math.round(g * a * 10) / 10, lost: Math.round(l * a * 10) / 10};
};

/** marching squares iso-lines of the margin at level `lv` -> list of segments (court metres). Deterministic case table,
 *  saddle cases resolved by the cell-centre average. Only segments whose midpoint is useful space are kept. */
export const contours = (f: SpaceField, lv: number, usefulOnly = true): [V2, V2][] => {
  const out: [V2, V2][] = [];
  const val = (ix: number, iy: number) => f.m[iy * f.nx + ix] - lv;
  const P = (ix: number, iy: number): V2 => cellCentre(f, ix, iy);
  const lerpE = (a: V2, b: V2, va: number, vb: number): V2 => { const u = va / (va - vb); return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u]; };
  for (let iy = 0; iy < f.ny - 1; iy++) for (let ix = 0; ix < f.nx - 1; ix++) {
    const v0 = val(ix, iy), v1 = val(ix + 1, iy), v2 = val(ix + 1, iy + 1), v3 = val(ix, iy + 1);
    const c = (v0 > 0 ? 1 : 0) | (v1 > 0 ? 2 : 0) | (v2 > 0 ? 4 : 0) | (v3 > 0 ? 8 : 0);
    if (c === 0 || c === 15) continue;
    const p0 = P(ix, iy), p1 = P(ix + 1, iy), p2 = P(ix + 1, iy + 1), p3 = P(ix, iy + 1);
    const e = [lerpE(p0, p1, v0, v1), lerpE(p1, p2, v1, v2), lerpE(p2, p3, v2, v3), lerpE(p3, p0, v3, v0)]; // bottom right top left
    const segs: [number, number][] = [];
    switch (c) {
      case 1: case 14: segs.push([3, 0]); break;
      case 2: case 13: segs.push([0, 1]); break;
      case 3: case 12: segs.push([3, 1]); break;
      case 4: case 11: segs.push([1, 2]); break;
      case 6: case 9: segs.push([0, 2]); break;
      case 7: case 8: segs.push([3, 2]); break;
      case 5: case 10: {
        const centre = (v0 + v1 + v2 + v3) / 4 > 0;
        if ((c === 5) === centre) segs.push([3, 2], [0, 1]); else segs.push([3, 0], [1, 2]);
        break;
      }
    }
    for (const [a, b] of segs) {
      const mid: V2 = [(e[a][0] + e[b][0]) / 2, (e[a][1] + e[b][1]) / 2];
      if (!usefulOnly || useful(mid)) out.push([e[a], e[b]]);
    }
  }
  return out;
};
