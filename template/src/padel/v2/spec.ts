// E2A Padel Studio: a film as data. One play (baked by tools/padel), many shots; every number below is written by tools/padel/edit*.py.
import type {Side} from './court';

export type V2 = [number, number];
export type V3 = [number, number, number];
/** camera key at video second `at`; with `rel` (player id or 'ball') pos and tgt are offsets (x, y) from its smoothed place and absolute heights */
export type CamKey = {at: number; pos: V3; tgt: V3; fov: number; roll?: number; rel?: string; /** the target follows somebody else than the camera */ relTgt?: string; /** share of the height of `rel` added to the target (0..1) */ relZ?: number};
export type FocusKey = {at: number; on: string | V3; aperture: number; range?: number};
/** colour: 'orange' = the team that attacks and its ball, 'petrol' = the team that defends, 'white' = neutral. A solid line happened, a dashed one could happen.
 *  grow = [v0, v1] video seconds in which it is drawn; dim = video second from which it steps back behind the next one */
export type Gfx = {t0: number; t1: number; fadeIn?: number; fadeOut?: number; color?: string; alpha?: number; grow?: [number, number]; dim?: number} & (
  | {/** the flight of the ball between two play seconds, as far as the ball has come (or as far as `grow` says), with its foot line on the turf */ k: 'trail'; from: number; to: number; px?: number; tail?: number; full?: boolean; /** strength of the foot line, 0 = none */ ground?: number}
  | {/** a flight that is only possible: dashed, `h` = height of its top */ k: 'arc'; a: V3; b: V3; h: number; px?: number}
  | {/** first contact with the turf (or with the glass: `wall`) */ k: 'bounce'; at: number; p: V3; r?: number; wall?: boolean}
  | {/** racket meets ball */ k: 'hit'; at: number; p: V3; r?: number}
  | {/** area on the turf the ball is meant for */ k: 'zone'; c: V2; size: V2}
  | {/** circle under a player; `pulse` = he hesitates */ k: 'ring'; on: string; r?: number; pulse?: boolean}
  | {/** way a player really went between two play seconds */ k: 'move'; on: string; from: number; to: number}
  | {/** space between two players, measured every frame from where they are */ k: 'gap'; a: string; b: string; y: V2; margin?: number}
  | {/** angles open to a ball played from `at` (degrees, 0 = along +x), swept from a0 to a1 */ k: 'angle'; at: V2; a0: number; a1: number; r: number}
  | {/** both partners start for the ball and stop */ k: 'doubt'; a: string; b: string; to: V2}
  | {/** line on the turf */ k: 'line'; a: V2; b: V2; w?: number; dash?: boolean; head?: boolean}
  | {/** words painted on the turf, read by a camera that looks along `rot` (degrees, 90 = down the court) */ k: 'text'; p: V2; text: string; h: number; rot?: number});
export type Hide = Side | 'plates' | 'lines' | 'roof' | 'stands';
export type Shot = {
  id: string; from: number; to: number;
  /** video second -> play second */
  time: [number, number][];
  cam: CamKey[]; focus?: FocusKey[]; gfx?: Gfx[]; hide?: Hide[]; exposure?: number; /** size of the ball in pixels it never goes below */ ballPx?: number; /** motion blur sub-frames */ blur?: boolean | number; /** seconds over which a camera that follows somebody is smoothed (default 0.35) */ calm?: number;
};
export type Title = {t0: number; t1: number; text: string; sub?: string; size?: number; kind?: 'title' | 'hook' | 'key' | 'list' | 'close' | 'step'; /** video second from which a step tag steps back */ dim?: number; /** step tag beside the point (x < 0: on its left) and not above it, when the ball leaves upwards */ flat?: boolean; y?: number; x?: number; /** number in front of a list line or a tag */ index?: number; /** place on the court a tag stays on */ p?: V3};
export type Sub = {t0: number; t1: number; text: string};
export type Film = {
  id: string; anim: string; fps: number; width: number; height: number; duration: number; tier: 'DEVELOPMENT' | 'PRODUCTION' | 'ULTRA';
  shots: Shot[]; titles: Title[]; subs: Sub[]; /** seconds where the end card starts and the logo appears */ end?: {card: number; logo: number; credit: number};
  safe: {top: number; bottom: number; side: number}; subSize?: number; /** steps of a lesson, shown as a small progress line with the name of the present one */ chapters?: {t0: number; text: string}[]; overlay?: boolean; /** false = clothes without the simulated drape (tests) */ cloth?: boolean;
};
export const smooth = (a: number, b: number, x: number) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a || 1e-6))); return t * t * (3 - 2 * t); };
/** monotone cubic through keys [x, y...]: no overshoot */
export const curve = (X: number[], Y: number[], x: number): number => {
  const n = X.length;
  if (n === 1 || x <= X[0]) return Y[0];
  if (x >= X[n - 1]) return Y[n - 1];
  const d = X.slice(1).map((v, i) => (Y[i + 1] - Y[i]) / Math.max(1e-6, v - X[i]));
  const m = X.map((_, i) => (i === 0 ? d[0] : i === n - 1 ? d[n - 2] : d[i - 1] * d[i] <= 0 ? 0 : (2 * d[i - 1] * d[i]) / (d[i - 1] + d[i])));
  let i = 0;
  while (x > X[i + 1]) i++;
  const h = X[i + 1] - X[i], u = (x - X[i]) / h, u2 = u * u, u3 = u2 * u;
  return Y[i] * (2 * u3 - 3 * u2 + 1) + m[i] * h * (u3 - 2 * u2 + u) + Y[i + 1] * (3 * u2 - 2 * u3) + m[i + 1] * h * (u3 - u2);
};
export const playTime = (s: Shot, v: number) => {
  const K = s.time, n = K.length;
  if (n === 1) return K[0][1] + (v - K[0][0]);
  if (v <= K[0][0]) return K[0][1];
  return curve(K.map((k) => k[0]), K.map((k) => k[1]), v);
};
export const shotAt = (f: Film, v: number) => { let s = f.shots[0]; for (const q of f.shots) if (v >= q.from - 1e-6) s = q; return s; };
/** where a point of the court is in the picture (px); for shots whose camera does not follow a player */
export const project = (s: Shot, v: number, p: V3, W: number, H: number): V2 => {
  const X = s.cam.map((k) => k.at), c = (f: (k: CamKey) => number) => curve(X, s.cam.map(f), v), P = [0, 1, 2].map((j) => c((k) => k.pos[j])), T = [0, 1, 2].map((j) => c((k) => k.tgt[j]));
  const sub = (a: number[], b: number[]) => a.map((q, i) => q - b[i]), dot = (a: number[], b: number[]) => a.reduce((n, q, i) => n + q * b[i], 0), cross = (a: number[], b: number[]) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = (a: number[]) => { const l = Math.hypot(...a); return a.map((q) => q / l); };
  const f = unit(sub(T, P)), down = Math.hypot(f[0], f[1]) < 0.02, r = unit(cross(f, down ? [0, 1, 0] : [0, 0, 1])), u = cross(r, f), d = sub(p, P), z = dot(d, f), k = H / 2 / Math.tan((c((q) => q.fov) * Math.PI) / 360);
  return [W / 2 + (dot(d, r) / z) * k, H / 2 - (dot(d, u) / z) * k];
};
