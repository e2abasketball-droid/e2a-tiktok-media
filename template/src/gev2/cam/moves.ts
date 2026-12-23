// E2A Graphics Engine V2, cameras: MOVES. A move takes a path (clip second -> orbit) and returns a path, so they stack: a framing that
// follows the play + a slow push + the breath of an operator. Every ease starts and ends with zero speed and zero acceleration and never
// overshoots. Data form for JSON: {"move": "pushIn", "k": 0.08, "t0": 0, "t1": 4}.
import type {Orbit, Path, V3} from './math.ts';
import {add, axes, clamp, cruise, ease, mix, posOf, wrap} from './math.ts';
import {blendOrbit, fromPosTarget} from '../../t3d/camera3d.ts';
import type {Stage} from './stage.ts';

export type MoveArgs = {t0?: number; t1?: number; /** soft = eased over the whole move (default), cruise = constant middle part */ style?: 'soft' | 'cruise';
  /** metres (dolly, truck, crane, rise), degrees (orbit), share (pushIn, pullBack), strength (handheld) */
  by?: number; k?: number; to?: Partial<Orbit>; on?: string; amount?: number};
export type MoveSpec = MoveArgs & {move: keyof typeof MOVES};
type Move = (p: Path, seconds: number, a: MoveArgs, s?: Stage) => Path;

const prog = (a: MoveArgs, seconds: number) => { const t0 = a.t0 ?? 0, t1 = a.t1 ?? seconds; return (c: number) => (a.style === 'cruise' ? cruise((c - t0) / Math.max(1e-3, t1 - t0)) : ease((c - t0) / Math.max(1e-3, t1 - t0))); };
const shift = (o: Orbit, d: V3): Orbit => ({...o, target: add(o.target, d)});
/** move the camera, keep looking at the same point */
const moveEye = (o: Orbit, d: V3): Orbit => ({...fromPosTarget(add(posOf(o), d), o.target, o.fov, o.roll ?? 0)});

/** where a player (or the ball) is, with the weight of a camera: average over a window of play time */
export const anchor = (s: Stage, on: string, t: number, w = 0.5): V3 => {
  const v: V3 = [0, 0, 0], n = 9;
  for (let i = 0; i < n; i++) { const x = clamp(t - w / 2 + (w * i) / (n - 1), 0, s.duration), p = on === 'ball' ? s.ball(x) : s.body(on, x).hips; for (let k = 0; k < 3; k++) v[k] += p[k] / n; }
  return v;
};
export const MOVES = {
  /** the whole rig travels forward along the floor (+ = towards what it looks at) */
  dolly: (p, S, a) => { const g = prog(a, S); return (c) => { const o = p(c), f = axes(o.yaw, 90).f; return shift(o, [f[0] * (a.by ?? 1) * g(c), f[1] * (a.by ?? 1) * g(c), 0]); }; },
  /** the whole rig travels sideways (+ = to the right of the picture) */
  truck: (p, S, a) => { const g = prog(a, S); return (c) => { const o = p(c), r = axes(o.yaw, 90).r; return shift(o, [r[0] * (a.by ?? 1) * g(c), r[1] * (a.by ?? 1) * g(c), 0]); }; },
  /** the whole rig goes up (+) or down */
  rise: (p, S, a) => { const g = prog(a, S); return (c) => shift(p(c), [0, 0, (a.by ?? 0.6) * g(c)]); },
  /** the camera goes up (+) or down on its arm and keeps looking at the same point */
  crane: (p, S, a) => { const g = prog(a, S); return (c) => moveEye(p(c), [0, 0, (a.by ?? 2) * g(c)]); },
  /** walk around the target, degrees */
  orbit: (p, S, a) => { const g = prog(a, S); return (c) => { const o = p(c); return {...o, yaw: o.yaw + (a.by ?? 20) * g(c)}; }; },
  /** closer by a share of the distance (0.1 = 10 %) */
  pushIn: (p, S, a) => { const g = prog(a, S); return (c) => { const o = p(c); return {...o, dist: o.dist * Math.pow(1 - (a.k ?? 0.1), g(c))}; }; },
  pullBack: (p, S, a) => { const g = prog(a, S); return (c) => { const o = p(c); return {...o, dist: o.dist * Math.pow(1 + (a.k ?? 0.15), g(c))}; }; },
  /** follow a player or the ball with the weight of a camera (amount 1 = fully); needs the stage and the play time in `time` of the shot */
  tracking: (p, _S, a, s) => (s && a.on ? (c) => { const t = (a as {at?: (c: number) => number}).at?.(c) ?? c, q = anchor(s, a.on!, t, 0.9), z = anchor(s, a.on!, (a as {at?: (c: number) => number}).at?.(0) ?? 0, 0.9), k = a.amount ?? 1; return shift(p(c), [(q[0] - z[0]) * k, (q[1] - z[1]) * k, 0]); } : p),
  /** breath of a hand-held camera: a few hundredths of a degree and millimetres, four slow waves that never repeat together */
  handheld: (p, _S, a) => { const k = a.amount ?? 1; return (c) => { const o = p(c), w = (f: number, q: number) => Math.sin(2 * Math.PI * f * c + q); return {...o, yaw: o.yaw + k * (0.10 * w(0.31, 0.4) + 0.05 * w(0.73, 2.1)), pitch: o.pitch + k * (0.08 * w(0.27, 1.3) + 0.04 * w(0.61, 4.0)), target: add(o.target, [0.004 * k * w(0.23, 0.9), 0.004 * k * w(0.37, 2.7), 0.005 * k * w(0.44, 5.1)])}; }; },
  /** very fast turn to another framing (0.25-0.4 s): only as a transition, never while something is being explained */
  whip: (p, S, a) => { const t1 = a.t1 ?? S, t0 = a.t0 ?? t1 - 0.32; return (c) => { const o = p(c), to: Orbit = {...o, ...(a.to ?? {yaw: o.yaw + (a.by ?? 70)})} as Orbit; return blendOrbit(o, to, ease((c - t0) / (t1 - t0)), true); }; },
} satisfies Record<string, Move>;

export const withMoves = (p: Path, seconds: number, list: MoveSpec[] | undefined, s?: Stage, at?: (c: number) => number): Path => (list ?? []).reduce((q, m) => { const f = MOVES[m.move] as Move | undefined; if (!f) throw new Error(`gev2 camera: unknown move "${m.move}" (known: ${Object.keys(MOVES).join(', ')})`); return f(q, seconds, {...m, ...(at ? {at} : {})} as MoveArgs, s); }, p);
/** from one path into another, without a jump in position, speed or acceleration */
export const blendPath = (a: Path, b: Path, t0: number, t1: number): Path => (c) => { const u = cruise((c - t0) / Math.max(1e-3, t1 - t0), 0.42); if (u <= 0) return a(c); if (u >= 1) return b(c); const o = a(c), q = b(c); return blendOrbit({...o, yaw: q.yaw + wrap(o.yaw - q.yaw)}, q, u, true); };
/** SPEED LIMIT of a travelling camera. A camera that turns faster than about 35 degrees per second is read as a row of still pictures when there is no motion blur (V2, Tactical Pro: 71 degrees
 *  per second, 61 px per frame). The same way is spread over more time: the path is averaged over a window that grows until the turn is slow enough. Start and end stay where they are when
 *  there is room, nothing overshoots; a path that is slow already comes back unchanged. `short` = the shot is too short for this way: cut, or put the camera nearer to its goal */
export const limitTurn = (p: Path, seconds: number, max = 35, fps = 30): {path: Path; peak: number; before: number; short: boolean} => {
  const n = Math.max(2, Math.round(seconds * fps) + 1), raw = Array.from({length: n}, (_, i) => p(i / fps));
  for (let i = 1; i < n; i++) raw[i] = {...raw[i], yaw: raw[i - 1].yaw + wrap(raw[i].yaw - raw[i - 1].yaw)};
  const row = (o: Orbit) => [...o.target, Math.log(o.dist), o.pitch, o.yaw, o.fov, o.roll ?? 0], w = Math.max(1, Math.round(0.2 * fps));
  const peakOf = (L: Orbit[]) => { let m = 0; for (let i = w; i < L.length; i++) { const a = axes(L[i - w].yaw, L[i - w].pitch).f, b = axes(L[i].yaw, L[i].pitch).f; m = Math.max(m, (Math.acos(clamp(a[0] * b[0] + a[1] * b[1] + a[2] * b[2], -1, 1)) * 180) / Math.PI / (w / fps)); } return m; };
  const before = peakOf(raw), rows = raw.map(row);
  let out = raw, peak = before;
  // triangular average; the window is mirrored in value at both ends, so the first and the last picture keep their place
  for (let k = 2; peak > max && k < n; k = Math.ceil(k * 1.18)) {
    const soft = rows.map((_, i) => rows[0].map((__, c) => { let v = 0, g = 0; for (let j = -k; j <= k; j++) { const u = k + 1 - Math.abs(j), x = i + j, q = x < 0 ? 2 * rows[0][c] - rows[Math.min(n - 1, -x)][c] : x > n - 1 ? 2 * rows[n - 1][c] - rows[Math.max(0, 2 * (n - 1) - x)][c] : rows[x][c]; v += u * q; g += u; } return v / g; }));
    out = soft.map((q) => ({target: [q[0], q[1], q[2]] as V3, dist: Math.exp(q[3]), pitch: q[4], yaw: q[5], fov: q[6], ...(q[7] ? {roll: q[7]} : {})}));
    peak = peakOf(out);
  }
  const at = (c: number): Orbit => { const x = clamp(c * fps, 0, n - 1), i = Math.min(n - 2, Math.floor(x)); return blendOrbit(out[i], out[i + 1], x - i, true); };
  return {path: peak === before ? p : at, peak, before, short: peak > max};
};
export {mix};
