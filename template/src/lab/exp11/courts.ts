// E2A INNOVATION LAB S2 (2026-12-21) - WAVE 2 "exp11" EXPERIMENT 4: SPORT-AGNOSTIC VISUAL SYSTEM (pure, no React).
//
// Proof that the floor-graphics + space-control + terrain stack is not tied to basketball: a court is DATA (CourtSpec:
// bounds, target, line primitives, a rules-aware "useful space" weight) and the same arrival-time model (vis3 space.ts
// `arrival`) + the same terrain (terrain.ts) run on it. Lab-only demo: NO football / futsal pipeline is touched or imported
// (owner rule 11: separate lines). Positions in the demo scenes are SYNTHETIC (hand-placed), not real matches.
//
// Frame: x across the court (metres, 0 = centre), y along the court from the attacked goal line (y = 0), like the
// basketball engine (endline y = 0). Line dimensions: IHF handball rules (6 m goal area, 9 m dashed free-throw line,
// 7 m line, 4 m keeper line, 3 m goal) and futsal Laws of the Game (6 m penalty area from the posts, 6 m / 10 m marks,
// 3 m goal, 3 m centre circle); NOT live-verified against the rule books in this session (DNS-blocked), from memory.
import type {V2} from '../vi/analytics.ts';
import type {SpaceField} from '../vis3/space.ts';
import {arrival} from '../vis3/space.ts';

export type Prim =
  | {k: 'seg'; a: V2; b: V2; dash?: number}
  | {k: 'arc'; c: V2; r: number; a0: number; a1: number; dash?: number}
  | {k: 'dot'; c: V2; r: number};
export type CourtSpec = {id: string; name: string; x0: number; x1: number; y0: number; y1: number;
  /** what the offence attacks (rim / goal centre) */ target: V2; goalW: number; floor: string; zone?: string;
  lines: Prim[];
  /** useful-space weight 0..1 (sport rules: e.g. handball attackers may not stand in the goal area) */ useful: (c: V2) => number;
};
// the reach model keeps the vis3 constants (SP.react / accel / vmax: human sprint values, sport-independent here)

const D2R = Math.PI / 180;
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
/** distance from a point to the segment between the goal posts (the "D" shape of handball / futsal areas) */
export const distToGoalLine = (c: V2, halfW: number): number => {
  const x = clamp(c[0], -halfW, halfW);
  return Math.hypot(c[0] - x, c[1]);
};
/** the D-shaped area line (two quarter circles r around the posts joined by a straight line at y = r) */
const dArea = (r: number, halfW: number, dash = 0, xMax = 10): Prim[] => {
  // arcs are cut by the sidelines (the handball 9 m line on a 20 m wide court ends on the sideline, not on the goal line)
  const aCut = Math.acos(Math.min(1, (xMax - halfW) / r));
  return [
    {k: 'arc', c: [-halfW, 0], r, a0: 90 * D2R, a1: Math.PI - aCut, dash},
    {k: 'seg', a: [-halfW, r], b: [halfW, r], dash},
    {k: 'arc', c: [halfW, 0], r, a0: aCut, a1: 90 * D2R, dash},
  ];
};
const box = (x0: number, x1: number, y0: number, y1: number): Prim[] => [
  {k: 'seg', a: [x0, y0], b: [x1, y0]}, {k: 'seg', a: [x1, y0], b: [x1, y1]}, {k: 'seg', a: [x1, y1], b: [x0, y1]}, {k: 'seg', a: [x0, y1], b: [x0, y0]}];

export const HANDBALL: CourtSpec = {
  id: 'handball', name: 'HANDBALL · 40 × 20 m (half)', x0: -10, x1: 10, y0: 0, y1: 20, target: [0, 0], goalW: 3, floor: '#2E62A8', zone: '#3F7BC4',
  lines: [...box(-10, 10, 0, 20), ...dArea(6, 1.5), ...dArea(9, 1.5, 0.3), {k: 'seg', a: [-0.5, 7], b: [0.5, 7]}, {k: 'seg', a: [-0.075, 4], b: [0.075, 4]}],
  // attackers may not use the goal area (< 6 m from the goal line segment); useful = within ~12 m of goal
  useful: (c) => (c[1] < 0 || Math.abs(c[0]) > 10 ? 0 : distToGoalLine(c, 1.5) < 6 ? 0 : clamp((12.5 - distToGoalLine(c, 1.5)) / 2)),
};
export const FUTSAL: CourtSpec = {
  id: 'futsal', name: 'FUTSAL · 40 × 20 m (half)', x0: -10, x1: 10, y0: 0, y1: 20, target: [0, 0], goalW: 3, floor: '#3A8060',
  lines: [...box(-10, 10, 0, 20), ...dArea(6, 1.58), {k: 'dot', c: [0, 6], r: 0.1}, {k: 'dot', c: [0, 10], r: 0.1},
    {k: 'arc', c: [0, 20], r: 3, a0: Math.PI, a1: 2 * Math.PI}, {k: 'dot', c: [0, 20], r: 0.1},
    {k: 'arc', c: [-10, 0], r: 0.25, a0: 0, a1: 90 * D2R}, {k: 'arc', c: [10, 0], r: 0.25, a0: 90 * D2R, a1: Math.PI}],
  // everything inside the court within ~14 m of goal is useful (no area restriction for field players)
  useful: (c) => (c[1] < 0.2 || Math.abs(c[0]) > 9.9 ? 0 : clamp((14 - distToGoalLine(c, 1.58)) / 2.5)),
};

export type Body = {id: string; team: 'O' | 'X'; p: V2; v: V2; gk?: boolean};

/** the vis3 space-control field on ANY court: margin(c) = fastest defender arrival - fastest attacker arrival (s) */
export const fieldOn = (spec: CourtSpec, bodies: Body[], cell = 0.25): SpaceField => {
  const nx = Math.round((spec.x1 - spec.x0) / cell), ny = Math.round((spec.y1 - spec.y0) / cell);
  const m = new Float32Array(nx * ny), own = new Int8Array(nx * ny);
  const O = bodies.filter((b) => b.team === 'O'), D = bodies.filter((b) => b.team === 'X');
  for (let iy = 0; iy < ny; iy++) for (let ix = 0; ix < nx; ix++) {
    const c: V2 = [spec.x0 + (ix + 0.5) * cell, spec.y0 + (iy + 0.5) * cell];
    let tO = Infinity, tD = Infinity, io = -1;
    O.forEach((b, k) => { const t = arrival(b.p, b.v, c); if (t < tO) { tO = t; io = k; } });
    for (const b of D) { const t = arrival(b.p, b.v, c); if (t < tD) tD = t; }
    const i = iy * nx + ix;
    m[i] = Math.max(-3, Math.min(3, (tD === Infinity ? 3 : tD) - (tO === Infinity ? 3 + tD : tO)));
    own[i] = io;
  }
  return {nx, ny, cell, x0: spec.x0, y0: spec.y0, m, own, off: O.map((b) => b.id)};
};

/** polyline points of a primitive (for the renderer and for the bounds test) */
export const primPoints = (p: Prim, step = 0.1): V2[] => {
  if (p.k === 'seg') return [p.a, p.b];
  if (p.k === 'dot') return [p.c];
  const n = Math.max(2, Math.ceil((Math.abs(p.a1 - p.a0) * p.r) / step));
  return Array.from({length: n + 1}, (_, i) => { const a = p.a0 + ((p.a1 - p.a0) * i) / n; return [p.c[0] + Math.cos(a) * p.r, p.c[1] + Math.sin(a) * p.r] as V2; });
};

// ---------------------------------------------------------------- synthetic demo scenes (hand-placed, not real matches)
const arcPos = (r: number, deg: number, halfW = 1.5): V2 => { const a = deg * D2R; const side = deg > 90 ? -halfW : halfW; return [side + Math.cos(a) * r, Math.sin(a) * r]; };
/** handball 6-0 zone, centre back crossing into the gap between the two central defenders, who both step to him */
export const HANDBALL_SCENE: Body[] = [
  {id: 'X0', team: 'X', p: [0, 0.8], v: [0, 0], gk: true},
  {id: 'X1', team: 'X', p: arcPos(6.4, 170), v: [0, 0]}, {id: 'X2', team: 'X', p: arcPos(6.6, 140), v: [0.4, 0.6]},
  {id: 'X3', team: 'X', p: [-1.2, 6.7], v: [0.9, 1.6]}, {id: 'X4', team: 'X', p: [1.2, 6.7], v: [-0.9, 1.6]},
  {id: 'X5', team: 'X', p: arcPos(6.6, 40), v: [-0.3, 0.4]}, {id: 'X6', team: 'X', p: arcPos(6.4, 10), v: [0, 0]},
  {id: 'O1', team: 'O', p: [-9.2, 1.2], v: [0, 0.8]}, {id: 'O2', team: 'O', p: [-6.5, 10.2], v: [0.8, -1.2]},
  {id: 'O3', team: 'O', p: [0.3, 9.8], v: [0, -3.2]}, {id: 'O4', team: 'O', p: [6.4, 10.4], v: [-0.6, -1.4]},
  {id: 'O5', team: 'O', p: [9.2, 1.4], v: [0, 0.6]}, {id: 'O6', team: 'O', p: [-3.6, 6.3], v: [0.4, 0]},
];
/** futsal 4v4 (+ defending keeper): attacking 3-1 (pivot), the pivot spins off his marker toward the back post */
export const FUTSAL_SCENE: Body[] = [
  {id: 'X0', team: 'X', p: [0, 0.6], v: [0, 0], gk: true},
  {id: 'X1', team: 'X', p: [0.4, 12.6], v: [0, -0.5]}, {id: 'X2', team: 'X', p: [-5.0, 9.6], v: [0, -0.4]},
  {id: 'X3', team: 'X', p: [4.6, 9.2], v: [0, -0.4]}, {id: 'X4', team: 'X', p: [0.9, 5.6], v: [0.4, 0.4]},
  {id: 'O1', team: 'O', p: [0, 15.0], v: [0, 0]}, {id: 'O2', team: 'O', p: [-6.6, 10.4], v: [0, -0.8]},
  {id: 'O3', team: 'O', p: [6.4, 9.8], v: [0, -0.6]}, {id: 'O4', team: 'O', p: [0.2, 6.2], v: [-2.6, -1.4]},
];
export const SCENES: Record<string, {spec: CourtSpec; bodies: Body[]; note: string}> = {
  handball: {spec: HANDBALL, bodies: HANDBALL_SCENE, note: 'synthetic 6-0 · centre back attacks the central gap'},
  futsal: {spec: FUTSAL, bodies: FUTSAL_SCENE, note: 'synthetic 3-1 · pivot spins to the back post'},
};
