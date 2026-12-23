// E2A Graphics Engine V2, cameras: the rules a camera has to respect. Used by the framing (to choose) and by the validator (to judge).
import {FIBA} from '../../tactical/geometry.ts';
import type {Cam3, Orbit, Shot2, V3} from './math.ts';
import {cross, deg, dist, dot, segSeg, sub, unit, wrap} from './math.ts';
import type {Stage} from './stage.ts';
import {HOOP, RIM} from './stage.ts';

export type Safe = {t: number; b: number; l: number; r: number};
/** 9:16 reel: nothing essential in the top 12 % (account, title) or the bottom 20 % (caption, subtitles) */
export const SAFE: Safe = {t: 0.12, b: 0.2, l: 0.05, r: 0.05};
export const PORTRAIT = 9 / 16;

// ---------------------------------------------------------------- where a camera may stand
/** height of the lower deck of the arena bowls at a floor point (0 inside the court area), Arena.tsx bowl() */
export const deckAt = (x: number, y: number) => {
  const hx = 11.2, hy = 19.4, r = 6, ax = Math.abs(x), ay = Math.abs(y - 14), qx = ax - (hx - r), qy = ay - (hy - r);
  const d = (qx > 0 && qy > 0 ? Math.hypot(qx, qy) : Math.max(qx, qy)) - r;
  return d < -0.35 ? 0 : 0.55 + Math.max(0, d) * 0.5;
};
/** why this position is impossible (null = fine): floor, board and its support, LED boards, stands, bodies of the players */
export const obstacle = (p: V3, s?: Stage, t?: number, clear = 0.32): string | null => {
  const [x, y, z] = p;
  if (z < 0.22) return 'floor';
  if (Math.abs(x) < 1.2 && y > 0.85 && y < 1.55 && z > 2.6 && z < 4.25) return 'board';
  if (Math.abs(x) < 0.8 && y > -4.4 && y < 1.2 && z < 3.8 && z < 1.7 + (y + 4.4) * 0.45) return 'basket support';
  if (dist(p, RIM) < 0.5) return 'rim';
  if (z < 1.05 && y < -2.45 && y > -3.1 && Math.abs(x) < 7.9) return 'LED board';
  if (z < 1.05 && Math.abs(Math.abs(x) - 10.15) < 0.35) return 'LED board';
  const d = deckAt(x, y);
  if (d > 0 && z < d + 1.35) return 'stands';
  if (d > 5.95 && z < d + 3.6) return 'behind the LED ring';      // ring of Arena.tsx bowl(): 11.07 m behind the wall of the stand (deck 6.08 m), 6.76 to 7.71 m high, the upper stand above it: from there the back of the screen fills the picture
  if (s && t !== undefined) for (const id of s.ids) for (const [a, b, r] of s.capsules(id, t)) if (segSeg(p, p, a, b)[0] < r + clear) return `inside ${id}`;
  return null;
};

// ---------------------------------------------------------------- what tells the viewer where he is
const ARC: V3[] = Array.from({length: 19}, (_, i) => { const a = (-68 + (i * 136) / 18) * (Math.PI / 180); return [Math.sin(a) * FIBA.threeR, FIBA.basket[1] + Math.cos(a) * FIBA.threeR, 0] as V3; });
const CORNERS: V3[] = [-1, 1].flatMap((k) => [0.4, 1.4, 2.4].map((y) => [k * FIBA.cornerX, y, 0] as V3));
const LANE: V3[] = [-1, 1].flatMap((k) => [0, 2, 4, 5.8].map((y) => [k * FIBA.keyHalfW, y, 0] as V3));
const seen = (v: (p: V3) => Shot2, P: V3[], n: number, m = 0.01) => P.filter((p) => { const q = v(p); return q.d > 0.2 && q.x > m && q.x < 1 - m && q.y > m && q.y < 1 - m; }).length >= n;
/** court references inside the picture: rim, three-point line, paint */
export const references = (v: (p: V3) => Shot2): string[] => [
  ...(seen(v, [HOOP[0], HOOP[1]], 2) ? ['rim'] : []),
  ...(seen(v, [...ARC, ...CORNERS], 3) ? ['three-point line'] : []),
  ...(seen(v, LANE, 3) ? ['paint'] : []),
];

// ---------------------------------------------------------------- cuts
/** direction the camera looks, on the floor (unit vector) */
const flat = (o: {yaw: number}) => [Math.sin((o.yaw * Math.PI) / 180), -Math.cos((o.yaw * Math.PI) / 180)];
/** side of the line of action (ball to rim) on which a camera stands: -1..1, sine of the angle; near 0 = on the axis (neutral) */
export const sideOf = (o: {yaw: number}, ball: V3): number => {
  let a = [RIM[0] - ball[0], RIM[1] - ball[1]];
  const L = Math.hypot(a[0], a[1]);
  a = L < 1.2 ? [0, -1] : [a[0] / L, a[1] / L]; // ball at the rim: the long axis of the court
  const f = flat(o);
  return a[0] * f[1] - a[1] * f[0];
};
/** a cut crosses the line when the attack changes its direction on the screen: both cameras clearly off the axis, on different sides */
export const crossesLine = (a: {yaw: number}, b: {yaw: number}, ball: V3, neutral = 0.34) => { const p = sideOf(a, ball), q = sideOf(b, ball); return p * q < 0 && Math.min(Math.abs(p), Math.abs(q)) > neutral; };
/** the attack in the picture: direction from the ball to the basket on the screen (unit vector, x right, y down; by the axes of the camera, so it also works from above and when
 *  one of them is outside), and the place of the ring when it is in the picture */
export const RIM_LINE = (c: Cam3, ball: V3, v: (p: V3) => Shot2): {dir: [number, number]; rim: Shot2 | null} => {
  const f = unit(sub(c.target, c.pos)), r = unit(cross(f, c.up)), u = cross(r, f), a = [RIM[0] - ball[0], RIM[1] - ball[1]], far = Math.hypot(a[0], a[1]) < 1.2, d: V3 = far ? [0, -1, 0] : [a[0], a[1], 0], x = dot(d, r), y = -dot(d, u), L = Math.hypot(d[0], d[1]) || 1, q = v(RIM);
  return {dir: [x / L, y / L], rim: q.d > 0.2 && q.x > 0 && q.x < 1 && q.y > 0 && q.y < 1 ? q : null};
};
/** angle between two views (degrees) */
export const viewAngle = (a: Cam3, b: Cam3) => deg(Math.acos(Math.max(-1, Math.min(1, dot(unit(sub(a.target, a.pos)), unit(sub(b.target, b.pos)))))));
export const yawGap = (a: number, b: number) => Math.abs(wrap(a - b));
/** a cut may happen here: no pass in the air, no contact that is being explained; otherwise the reason */
export const badCut = (s: Stage, t: number, hold = 0.45): string | null => {
  const f = s.flight(t);
  if (f && f.type === 'pass') return `pass ${f.from}-${f.to} in flight`;
  if (f) return `${f.type} in flight`;
  for (const e of s.events('screen_impact')) if (t > e.t0 - 0.12 && t < e.t0 + hold) return `contact ${e.players[0]}-${e.players[1]}`;
  return null;
};
/** nearest play time where a cut is allowed (inside [a, b]); the last picture of the shot before is one frame earlier: it has to be fine too */
export const goodCut = (s: Stage, t: number, a = 0, b = s.duration): number => {
  const bad = (x: number) => badCut(s, x) ?? badCut(s, x - 0.04);
  if (!bad(t)) return t;
  for (let d = 0.02; d < b - a; d += 0.02) for (const k of [-1, 1]) { const x = t + k * d; if (x >= a && x <= b && !bad(x)) return Math.round(x * 100) / 100; }
  return t;
};
export type {Orbit};
