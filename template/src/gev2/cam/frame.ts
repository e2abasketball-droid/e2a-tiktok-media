// E2A Graphics Engine V2, cameras: SMART FRAMING. Finds position, angle and lens so that the essential bodies, the ball and (when needed) the
// rim stay inside the safe area for the whole shot, as LARGE as possible, with few of them hidden and a calm camera.
//
// Why it cannot cut anybody off: for one camera angle, "point p is inside the safe area" is four half-spaces in the camera position. The
// tightest position for the points of the next and last `calm` seconds is computed in closed form for every frame; the path is an average of
// such positions over at most `calm` seconds, and every position in that average has the point of this moment inside, so the average
// has it inside too (half-spaces are convex). The look-ahead is also the dead zone: the camera does not move while the action stays in its box,
// and starts before the action leaves it, like a good operator.
import type {Cam3, CamKey3, Orbit, Path, V3} from './math.ts';
import {add, axes, bake, clamp, cruise, dot, mix, posOf, rad, timeAt, viewOf} from './math.ts';
import {toCam} from '../../t3d/camera3d.ts';
import type {Safe} from './rules.ts';
import {crossesLine, obstacle, PORTRAIT, references, SAFE, yawGap} from './rules.ts';
import type {Part, Stage} from './stage.ts';
import {BALL_R, HOOP, RIM} from './stage.ts';
import {unread} from './read.ts';

/** what must be visible at one play second */
/** `fixed` = never drop anybody to keep the bodies large; `keep` = so many of the first ones always stay (default 2) */
export type Need = {ids: string[]; part?: Part; ball?: boolean; rim?: boolean; points?: V3[]; fixed?: boolean; keep?: number};
export type FrameOpts = {
  /** essential players: fixed list, or a function of play time (then the framing changes with the action) */
  ids?: string[]; need?: (t: number) => Need; part?: Part; ball?: boolean; rim?: boolean; points?: V3[];
  /** play seconds [from, to] (1:1), or `seconds` + `time` (clip seconds -> play seconds, as in the spec) */
  window?: [number, number]; seconds?: number; time?: [number, number][]; fps?: number;
  aspect?: number; safe?: Partial<Safe>;
  /** a number fixes the value, [from, to] lets the solver choose */
  yaw?: number | [number, number]; pitch?: number | [number, number]; fov?: number | number[];
  /** wanted height of the essential players, limit for the largest, and floor: below it the less important ones are left out (share of the frame height) */
  goal?: number; max?: number; min?: number;
  /** look-ahead and dead zone in clip seconds; several values = the solver chooses */
  calm?: number | number[];
  /** acceleration (frame heights / s2) above which a path loses points */
  accel?: number;
  /** degrees per second the camera may walk around the action to keep it readable (0 = one angle for the whole shot) */
  roam?: number;
  /** slow orbit over the shot (degrees in total) and slow push (0.06 = 6 % closer at the end) */
  drift?: number; push?: number;
  /** preferred angle and how much it matters */
  like?: {yaw?: number; pitch?: number; k?: number};
  /** previous shot: stay on its side of the ball-rim line and at least 30 degrees away from it (or change the size clearly) */
  after?: {yaw: number; pitch: number; side?: boolean; /** height of the players at the end of that shot */ size?: number; /** degrees between the two views, default 33 */ min?: number};
  /** tactical: at least two court references */
  refs?: number;
  /** where the content sits when there is room: 0 top .. 1 bottom of the safe area */
  rest?: number;
  /** height of the middle of the essential bodies in the frame (0 top .. 1 bottom) when there is room; the safe area wins. Without it `rest` decides */
  aim?: number;
  /** camera height limits (m) */
  low?: number; high?: number;
  /** weight of the reading (read.ts `unread`): bodies in a column, basket hidden at the finish, distances seen along their own direction, a take-off from behind. 0 = as in V2 */
  read?: number;
};
export type Framing = {path: Path; keys: CamKey3[]; seconds: number; /** first and last angle */ yaw: [number, number]; pitch: [number, number]; fov: number; calm: number;
  /** measured on the path: smallest and mean height of the essential players, hidden share of their bodies, share of time the ball is hidden */
  smallest: number; mean: number; hidden: number; ballHidden: number; score: number; /** peak acceleration of the camera, frame heights / s2 */ accel: number; tried: number;
  /** who is essential at a clip second (after leaving out those who would make everybody small) */
  need: (clip: number) => Need;
  /** mean height of the essential players at the first and the last frame */
  ends: [number, number]};

/** share of the look-ahead that is guaranteed by the closed form; the rest is allowed to use the margin of the safe area and is repaired afterwards */
const SOFT = 0.6;
type Row = {A: number; B: number; C: number; E: number; F: number; near: number; /** camera height that puts the middle of the bodies on `aim` (plus slope x forward position) */ G: number};
/** half-space bounds of one sample for one orientation */
const row = (s: Stage, n: Need, t: number, ax: ReturnType<typeof axes>, T: number, asp: number, safe: Safe, max: number, aim = 0.46): Row => {
  const sR = (1 - 2 * safe.r) * T * asp, sL = (2 * safe.l - 1) * T * asp, sT = (1 - 2 * safe.t) * T, sB = (2 * safe.b - 1) * T;
  const w = [Math.hypot(1, sR), Math.hypot(1, sL), Math.hypot(1, sT), Math.hypot(1, sB)], R: Row = {A: -1e9, B: 1e9, C: -1e9, E: 1e9, F: 1e9, near: 1e9, G: 0}, sA = (1 - 2 * aim) * T;
  const put = (p: V3, rad_: number) => {
    const a = dot(p, ax.r), b = dot(p, ax.u), d = dot(p, ax.f);
    R.A = Math.max(R.A, a - sR * d + rad_ * w[0]); R.B = Math.min(R.B, a - sL * d - rad_ * w[1]);
    R.C = Math.max(R.C, b - sT * d + rad_ * w[2]); R.E = Math.min(R.E, b - sB * d - rad_ * w[3]);
    R.near = Math.min(R.near, d);
  };
  for (const id of n.ids) {
    let lo = 1e9, hi = -1e9, d = 1e9;
    for (const p of s.points(id, t, n.part)) { put(p, 0.06); const u = dot(p, ax.u); lo = Math.min(lo, u); hi = Math.max(hi, u); }
    d = dot(s.body(id, t).hips, ax.f);
    R.F = Math.min(R.F, d - (hi - lo) / (2 * T * max));
    R.G += ((lo + hi) / 2 - sA * d) / n.ids.length;
  }
  if (!n.ids.length) R.G = dot(s.ball(t), ax.u) - sA * dot(s.ball(t), ax.f);
  if (n.ball) put(s.ball(t), BALL_R);
  if (n.rim) for (const p of HOOP.slice(0, 2)) put(p, 0.05);
  for (const p of n.points ?? []) put(p, 0.05);
  R.F = Math.min(R.F, R.near - 0.9);
  return R;
};
/** sliding extremes over +-k samples, then one camera position per sample (coordinates r, u, f) */
const tightest = (rows: Row[], k: number, ax: ReturnType<typeof axes>[], T: number, asp: number, safe: Safe, rest: number, aim?: number, /** how much of the wish, 0 = middle of the safe area */ much = 1): V3[] => {
  const sR = (1 - 2 * safe.r) * T * asp, sL = (2 * safe.l - 1) * T * asp, sT = (1 - 2 * safe.t) * T, sB = (2 * safe.b - 1) * T, n = rows.length;
  // the wish for the height changes slower than the look-ahead: the camera does not nod with every step
  const far = Math.max(3 * k, Math.ceil(n / 3)), wish = aim === undefined ? [] : rows.map((_, i) => { let g = 0, w = 0; for (let j = Math.max(0, i - far); j <= Math.min(n - 1, i + far); j++) { const u = 1 - Math.abs(j - i) / (far + 1); g += u * rows[j].G; w += u; } return g / w; });
  const cr: number[] = [], cu: number[] = [], cf: number[] = [], lo: number[] = [], hi: number[] = [];
  rows.forEach((_, i) => {
    let A = -1e9, B = 1e9, C = -1e9, E = 1e9, F = 1e9;
    for (let j = Math.max(0, i - k); j <= Math.min(n - 1, i + k); j++) { const q = rows[j]; A = Math.max(A, q.A); B = Math.min(B, q.B); C = Math.max(C, q.C); E = Math.min(E, q.E); F = Math.min(F, q.F); }
    const f = Math.min((B - A) / (sR - sL), (E - C) / (sT - sB), F), a = C + sT * f, b = E + sB * f;
    cf.push(f); cr.push((A + sR * f + B + sL * f) / 2); lo.push(Math.min(a, b)); hi.push(Math.max(a, b));
    cu.push(aim === undefined ? mix(b, a, clamp(rest, 0, 1)) : clamp(mix((a + b) / 2, wish[i] + (1 - 2 * aim) * T * f, much), lo[i], hi[i])); // content high in the frame = camera low
  });
  // the safe area pushes the wish aside now and then: walk there early and slowly instead of at the last moment (average, back inside the bounds, four times)
  if (aim !== undefined) for (let g = 0; g < 4; g++) {
    const c = [...cu];
    for (let i = 0; i < n; i++) { let v = 0, w = 0; for (let j = Math.max(0, i - 2 * k); j <= Math.min(n - 1, i + 2 * k); j++) { const u = 1 - Math.abs(j - i) / (2 * k + 1); v += u * c[j]; w += u; } cu[i] = clamp(v / w, lo[i], hi[i]); }
  }
  return rows.map((_, i) => { const a = ax[Math.min(i, ax.length - 1)]; return add(add(add([0, 0, 0], a.r, cr[i]), a.u, cu[i]), a.f, cf[i]); });
};
/** weights of three box filters in a row: smooth speed, bounded acceleration, support +-k samples */
const kernel = (k: number): number[] => {
  let w = [1];
  const m = Math.max(1, Math.floor((2 * k) / 3));
  for (let q = 0; q < 3; q++) { const o = new Array(w.length + m).fill(0); w.forEach((v, i) => { for (let j = 0; j <= m; j++) o[i + j] += v / (m + 1); }); w = o; }
  return w;
};
const smoothRow = <V extends number[]>(P: V[], w: number[]): V[] => {
  const h = (w.length - 1) / 2, n = P.length;
  return P.map((_, i) => P[0].map((__, c) => { let v = 0; for (let j = 0; j < w.length; j++) v += w[j] * P[clamp(i + j - Math.floor(h), 0, n - 1)][c]; return v; }) as V);
};

const span = (v: number | [number, number] | undefined, d: [number, number], step: number): number[] => {
  if (typeof v === 'number') return [v];
  const [a, b] = v ?? d, n = Math.max(1, Math.round((b - a) / step));
  return Array.from({length: n + 1}, (_, i) => a + ((b - a) * i) / n);
};

/** height of the drawn part of a body on the screen */
const tall = (v: (p: V3) => {y: number}, P: V3[]) => { let lo = 1e9, hi = -1e9; for (const p of P) { const y = v(p).y; if (y < lo) lo = y; if (y > hi) hi = y; } return hi - lo; };

export const frameFor = (s: Stage, o: FrameOpts): Framing => {
  const fps = o.fps ?? 30, asp = o.aspect ?? PORTRAIT, safe: Safe = {...SAFE, ...(o.safe ?? {})}, goal = o.goal ?? 0.2, max = o.max ?? 0.26, floor = o.min ?? 0.75 * goal;
  const w0 = o.window ?? [0, s.duration], time: [number, number][] = o.time ?? [[0, w0[0]], [w0[1] - w0[0], w0[1]]];
  const seconds = o.seconds ?? time[time.length - 1][0];
  const yaws = span(o.yaw, [-60, 60], 7.5), pitches = span(o.pitch, [50, 64], 5), fovs = o.fov === undefined ? [30, 38] : Array.isArray(o.fov) ? o.fov : [o.fov];
  const calms = (Array.isArray(o.calm) ? o.calm : [o.calm ?? 0.8]).map((c) => Math.min(c, Math.max(0.2, seconds)));
  const drift = o.drift ?? 0, rest = o.rest ?? 0.5, roam = o.roam ?? 0, at = (c: number) => clamp(timeAt(time, c), 0, s.duration);
  const base = o.need ?? ((): Need => ({ids: o.ids ?? s.ids, part: o.part, ball: o.ball ?? true, rim: o.rim, points: o.points}));

  // path at frame rate for one sequence of angles
  const n = Math.max(2, Math.round(seconds * fps) + 1), ts = Array.from({length: n}, (_, i) => at(i / fps)), limit = o.accel ?? 0.9;
  const finish = (yaw: number[], pitch: number[], fov: number, calm: number) => {
    const T = Math.tan(rad(fov) / 2), k = Math.max(1, Math.round(calm * fps)), W = kernel(k), slow = kernel(Math.round(Math.min(1.1, seconds / 2) * fps));
    const up = (L: number[]) => (L.every((v) => v === L[0]) ? new Array(n).fill(L[0]) as number[] : smoothRow(Array.from({length: n}, (_, i) => { const x = clamp(i / fps / dt, 0, cn - 1), a = Math.min(cn - 2, Math.floor(x)); return [mix(L[a], L[a + 1], x - a)]; }), slow).map((q) => q[0]));
    const Y = up(yaw).map((y, i) => y + drift * (cruise(i / (n - 1), 0.35) - 0.5)), X = up(pitch), ax = Y.map((y, i) => axes(y, X[i]));
    const need = trimmer(s, base, {T, asp, safe, floor, yaws, pitch: pitch[0]}), N = ts.map(need), rows = ts.map((t, i) => row(s, N[i], t, ax[i], T, asp, safe, max, o.aim));
    const sR = (1 - 2 * safe.r) * T * asp, sL = (2 * safe.l - 1) * T * asp, sT = (1 - 2 * safe.t) * T, sB = (2 * safe.b - 1) * T;
    const walk = (much: number) => {
      let P = smoothRow(tightest(rows, Math.ceil(k * SOFT), ax, T, asp, safe, rest, o.aim, much), W);
      // an orbit bends the half-spaces a little: step back, smoothly, until everything is inside again
      for (let g = 0; g < 8; g++) {
        const out = P.map((p, i) => { const a = ax[i], q = rows[i], cr = dot(p, a.r), cu = dot(p, a.u), cf = dot(p, a.f); return Math.max(0, (q.A + sR * cf - cr) / sR, (cr - q.B - sL * cf) / -sL, (q.C + sT * cf - cu) / sT, (cu - q.E - sB * cf) / -sB); });
        if (Math.max(...out) < 0.05) break;
        const wide = out.map((_, i) => { let m = 0; for (let j = Math.max(0, i - k); j <= Math.min(n - 1, i + k); j++) m = Math.max(m, out[j]); return [m]; }), soft = smoothRow(wide, W);
        P = P.map((p, i) => add(p, ax[i].f, -soft[i][0] * 1.03));
      }
      // acceleration as the viewer feels it: frame heights per second squared at the distance of the action
      let accel = 0;
      for (let i = 4; i < n; i += 2) {
        const L = N[i].ids.map((id) => dot(s.body(id, ts[i]).hips, ax[i].f)), d = Math.max(0.8, (L.length ? L.reduce((a, b) => a + b, 0) / L.length : dot(s.ball(ts[i]), ax[i].f)) - dot(P[i], ax[i].f));
        accel = Math.max(accel, (Math.hypot(...[0, 1, 2].map((c) => P[i][c] - 2 * P[i - 2][c] + P[i - 4][c])) * (fps * fps) / 4) / (2 * T * d));
      }
      return {P, accel};
    };
    // the wished height must not cost calm: when the camera would have to hurry for it, it gives up a part of the wish
    let {P, accel} = walk(1);
    if (o.aim !== undefined && accel > limit) for (const much of [0.6, 0.3, 0]) { const q = walk(much); if (q.accel < 0.92 * accel || (accel > 1.5 * limit && q.accel <= 1.5 * limit)) ({P, accel} = q); if (accel <= limit) break; }
    return {P, N, ax, Y, X, W, accel};
  };
  let best: (ReturnType<typeof finish> & {fov: number; calm: number; q: number; h: number; hb: number}) | undefined, tried = 0;
  const cn = clamp(Math.ceil(seconds / 0.2) + 1, 3, 31), dt = seconds / (cn - 1), cs = Array.from({length: cn}, (_, i) => at(i * dt));
  for (const fov of fovs) {
    const T = Math.tan(rad(fov) / 2), need = trimmer(s, base, {T, asp, safe, floor, yaws, pitch: pitches[pitches.length >> 1]}), needs = cs.map(need);
    // everything that does not depend on the window
    const S = yaws.flatMap((yaw) => pitches.map((pitch) => ({yaw, pitch, ax: axes(yaw, pitch)}))), rows = S.map((c) => cs.map((t, i) => row(s, needs[i], t, c.ax, T, asp, safe, max, o.aim)));
    const hide = new Map<string, number>();
    for (const calm of calms) {
      const ck = Math.max(1, Math.round((calm * SOFT) / dt));
      tried += S.length;
      const P = rows.map((R, j) => tightest(R, ck, [S[j].ax], T, asp, safe, rest, o.aim));
      const lk = o.like ?? {}, k = lk.k ?? 1;
      const pre = P.map((L, j) => L.map((p, i) => {
        const v = viewOf({pos: p, target: add(p, S[j].ax.f, 5), up: S[j].ax.u, fov}, asp), H = needs[i].ids.map((id) => tall(v, s.points(id, cs[i], needs[i].part)));
        const small = H.length ? Math.min(...H) : goal, mean = H.length ? H.reduce((a, b) => a + b, 0) / H.length : goal;
        let q = 1.1 * Math.min(0.4, Math.log(mean / goal)) + 0.7 * Math.min(0.2, Math.log(small / goal));
        if (obstacle(p, s, cs[i]) || p[2] < (o.low ?? 0.25) || p[2] > (o.high ?? 17) || deckHit(p)) q -= 6;
        if (o.refs) q -= 0.8 * Math.max(0, o.refs - references(v).length);
        q -= 1.2 * clutter(s, v, cs[i], needs[i].ids, fov);
        if (lk.yaw !== undefined) q -= k * 0.16 * (yawGap(S[j].yaw, lk.yaw) / 30) ** 2;
        if (lk.pitch !== undefined) q -= k * 0.16 * ((S[j].pitch - lk.pitch) / 10) ** 2;
        if (o.after && i === 0) {
          const gap = angleGap(o.after, S[j]), ratio = o.after.size ? Math.max(mean / o.after.size, o.after.size / mean) : 1;
          const least = o.after.min ?? 33;
          if (gap < least && ratio < 1.7) q -= 0.3 * cn * (0.4 + (least - gap) / 10);
          if (gap > 115) q -= 0.15 * cn * (gap - 115) / 20;
          if (o.after.side !== false && crossesLine(o.after, S[j], s.ball(cs[0]), 0.28)) q -= 1.5 * cn;
        }
        return q;
      }));
      // who hides whom: only where the angle can still win
      const top = Array.from({length: cn}, (_, i) => Math.max(...pre.map((r) => r[i])));
      const full = pre.map((r, j) => r.map((q, i) => {
        if (q < top[i] - 2.2) return q - 1;
        const key = `${j}|${i}|${ck}`;
        let h = hide.get(key);
        if (h === undefined) { const L = needs[i].ids.map((id) => s.hidden(id, cs[i], P[j][i])); h = L.length ? 1.5 * (L.reduce((a, b) => a + b, 0) / L.length) + 0.7 * Math.max(...L) : 0; if (needs[i].ball && s.ballHidden(cs[i], P[j][i])) h += 0.5; if (o.read) { const c: Cam3 = {pos: P[j][i], target: add(P[j][i], S[j].ax.f, 5), up: S[j].ax.u, fov}; h += o.read * unread(s, needs[i].ids, cs[i], c, viewOf(c, asp), asp); } hide.set(key, h); }
        return q - h;
      }));
      // best sequence of angles: one angle for the whole shot, or a slow orbit (at most `roam` degrees per second)
      const J = S.length, hop = roam > 0 ? Math.max(1, Math.round(7.5 / (roam * dt))) : 1e9, cost: number[][] = [full.map((r) => r[0])], from: number[][] = [];
      const move = (a: number, b: number, i: number) => {
        const dy = Math.abs(S[a].yaw - S[b].yaw), dp = Math.abs(S[a].pitch - S[b].pitch), p = P[a][i - 1], q = P[b][i], step = Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]) / dt;
        if (a !== b && (i % hop || dy > 7.6 || dp > 5.1)) return 1e6;
        return 0.045 * (dy / 7.5) ** 1.5 + 0.045 * (dp / 5) ** 1.5 + 0.006 * step * step * dt; // a calm camera is worth something
      };
      for (let i = 1; i < cn; i++) {
        const c: number[] = [], f: number[] = [];
        for (let b = 0; b < J; b++) {
          let v = cost[i - 1][b] - move(b, b, i), w = b;
          if (roam > 0 && i % hop === 0) for (let a = 0; a < J; a++) if (a !== b) { const x = cost[i - 1][a] - move(a, b, i); if (x > v) { v = x; w = a; } }
          c.push(v + full[b][i]); f.push(w);
        }
        cost.push(c); from.push(f);
      }
      let j = cost[cn - 1].indexOf(Math.max(...cost[cn - 1]));
      const q = cost[cn - 1][j] / cn, way = [j];
      for (let i = cn - 2; i >= 0; i--) { j = from[i][j]; way.unshift(j); }
      const f = finish(way.map((w) => S[w].yaw), way.map((w) => S[w].pitch), fov, calm);
      const v = q - 0.12 * Math.max(0, f.accel / limit - 1) - 0.25 * Math.max(0, f.accel / (2 * limit) - 1);
      if (!best || v > best.q) {
        let h = 0, hb = 0;
        way.forEach((w, i) => { const L = needs[i].ids.map((id) => s.hidden(id, cs[i], P[w][i])); h += (L.reduce((x, y) => x + y, 0) / Math.max(1, L.length)) / cn; if (needs[i].ball && s.ballHidden(cs[i], P[w][i])) hb += 1 / cn; });
        best = {...f, fov, calm, q: v, h, hb};
      }
    }
  }
  const {fov, calm, N, ax, Y, X, W} = best!;
  let P = best!.P;
  // distance to the middle of what matters = the point of focus
  const D = smoothRow(ts.map((t, i) => { const L = N[i].ids.map((id) => dot(s.body(id, t).chest, ax[i].f)); return [L.length ? L.reduce((a, b) => a + b, 0) / L.length : dot(s.ball(t), ax[i].f)]; }), W);
  if (o.push) P = P.map((p, i) => add(p, ax[i].f, o.push! * (cruise(i / (n - 1), 0.35) - 1) * Math.max(1, D[i][0] - dot(p, ax[i].f)))); // starts further back, ends in the tight frame
  const orbit = P.map((p, i): Orbit => { const d = Math.max(0.6, D[i][0] - dot(p, ax[i].f)); return {target: add(p, ax[i].f, d), dist: d, pitch: X[i], yaw: Y[i], fov}; });
  const path: Path = (c) => { const x = clamp(c * fps, 0, n - 1), i = Math.min(n - 2, Math.floor(x)); return lerpOrbit(orbit[i], orbit[i + 1], x - i); };
  let smallest = 1, mean = 0, m = 0;
  const mean1 = (i: number) => { const v = viewOf(toCam(orbit[i]), asp), L = N[i].ids.map((id) => tall(v, s.points(id, ts[i], N[i].part))); return L.length ? L.reduce((a, b) => a + b, 0) / L.length : goal; };
  orbit.forEach((q, i) => { if (i % 3) return; const v = viewOf(toCam(q), asp); for (const id of N[i].ids) { const h = tall(v, s.points(id, ts[i], N[i].part)); smallest = Math.min(smallest, h); mean += h; m++; } });
  return {path, keys: bake(path, seconds, fps), seconds, yaw: [Y[0], Y[n - 1]], pitch: [X[0], X[n - 1]], fov, calm, smallest, mean: mean / Math.max(1, m), hidden: best!.h, ballHidden: best!.hb, score: best!.q, accel: best!.accel, tried, ends: [mean1(0), mean1(n - 1)], need: (c) => N[clamp(Math.round(c * fps), 0, n - 1)]};
};
/** Portrait frames are narrow: from the list of players that matter (strongest first) keep those who fit side by side, seen from ONE of the allowed angles, without
 *  making the bodies smaller than `floor`. The first `keep` always stay. */
const trimmer = (s: Stage, need: (t: number) => Need, o: {T: number; asp: number; safe: Safe; floor: number; yaws: number[]; pitch: number}) => (t: number): Need => {
  const n = need(t), m = n.keep ?? 2;
  if (n.ids.length <= m || n.fixed) return n;
  const H = 1.75 * Math.sin(rad(o.pitch)) + 0.35 * Math.cos(rad(o.pitch)), wide = (H / o.floor) * o.asp * (1 - o.safe.l - o.safe.r) - 0.55;
  const at = (id: string) => s.body(id, t).hips, base: V3[] = [...n.ids.slice(0, m).map(at), ...(n.ball ? [s.ball(t)] : []), ...(n.rim ? [RIM] : [])], keep = n.ids.slice(0, m);
  const width = (L: V3[]) => Math.min(...o.yaws.map((y) => { const c = Math.cos(rad(y)), d = Math.sin(rad(y)), v = L.map((p) => p[0] * c + p[1] * d); return Math.max(...v) - Math.min(...v); }));
  for (const id of n.ids.slice(m)) if (width([...base, at(id)]) <= wide) { base.push(at(id)); keep.push(id); }
  return {...n, ids: keep};
};
/** share of the picture that somebody who does not matter covers from close by (0 = nobody); `heads`: also when only his head and shoulders stand in the lower edge (validator) */
export const clutter = (s: Stage, v: (p: V3) => {x: number; y: number; d: number}, t: number, ids: string[], fov: number, heads = false) => {
  if (!ids.length) return 0;
  const deep = Math.min(...ids.map((id) => v(s.body(id, t).hips).d));
  let c = 0;
  for (const id of s.ids) { if (ids.includes(id)) continue; const b = s.body(id, t), q = v(b.chest), h = v(b.hips), e = q.d > 0.2 ? q : h; if (e.d < 0.2 || e.d > 0.62 * deep || e.x < -0.12 || e.x > 1.12 || Math.min(q.y, h.y, heads ? v(b.head).y : 9) > 1) continue; c += Math.min(1, 0.5 / (e.d * Math.tan(rad(fov) / 2) * 1.1)); }
  return c;
};
const deckHit = (p: V3) => p[2] > 10.6 && p[2] < 12.1 && (Math.abs(p[1] - 5.5) < 0.6 || Math.abs(p[1] - 14) < 0.6 || Math.abs(Math.abs(p[0]) - 9) < 0.6); // trusses
export const angleGap = (a: {yaw: number; pitch: number}, b: {yaw: number; pitch: number}) => { const d = dot(axes(a.yaw, a.pitch).f, axes(b.yaw, b.pitch).f); return (Math.acos(clamp(d, -1, 1)) * 180) / Math.PI; };
export const lerpOrbit = (a: Orbit, b: Orbit, u: number): Orbit => ({target: [0, 1, 2].map((k) => mix(a.target[k], b.target[k], u)) as V3, dist: mix(a.dist, b.dist, u), pitch: mix(a.pitch, b.pitch, u), yaw: mix(a.yaw, b.yaw, u), fov: mix(a.fov, b.fov, u), roll: mix(a.roll ?? 0, b.roll ?? 0, u)});

// ---------------------------------------------------------------- who matters now
/** essential players at a play second, from the ball and the tactical events: holder (or passer and receiver), the next receiver, his defender,
 *  screeners and the defenders they hit, helpers. `most` = at most so many (the strongest events first). */
export const whoMatters = (s: Stage, t: number, o: {lead?: number; tail?: number; most?: number; defender?: boolean} = {}): string[] => {
  const lead = o.lead ?? 0.45, tail = o.tail ?? 0.3, most = o.most ?? 5, L: [string, number][] = [];
  const put = (id: string | undefined | null, k: number) => { if (id && s.ids.includes(id)) L.push([id, k]); };
  const near = (id: string) => { const me = s.body(id, t).hips; let b = '', d = 1e9; for (const x of s.ids) if (s.team(x) !== s.team(id)) { const q = s.body(x, t).hips, e = Math.hypot(q[0] - me[0], q[1] - me[1]); if (e < d) { d = e; b = x; } } return d < 3 ? b : null; };
  const h = s.holder(t);
  put(h, 10);
  for (const f of s.flights) {
    if (t > f.t0 - lead && t < f.t1 + 0.1) put(f.to, 9.5);
    if (t >= f.t0 && t < f.t0 + (f.type === 'pass' ? tail : f.t1 - f.t0 + 0.4)) put(f.from, 9);
  }
  if (h && o.defender !== false) put(near(h), 8);
  const lastFlight = [...s.flights].reverse().find((f) => f.t1 <= t);
  if (!h && !s.flight(t) && lastFlight) put(lastFlight.from, 9);
  for (const e of s.events()) {
    if (t < e.t0 - lead || t > Math.min(e.t1, e.t0 + 1.2) + tail) continue;
    const k = 5 + 2 * e.score;
    if (e.type === 'screen_impact') { put(e.players[0], k + 1.5); put(e.players[1], k + 1); put(e.players[2], k + 1); }
    if (e.type === 'help_commit') put(e.players[0], k);
    if (e.type === 'advantage') { put(e.players[0], k); put(e.players[1], k - 1); }
    if (e.type === 'closeout' || e.type === 'open_shooter' || e.type === 'contested_catch') { put(e.players[0], k); put(e.players[1], k - 1.5); }
    if (e.type === 'double_team') for (const p of e.players) put(p, k - 0.5);
  }
  const best = new Map<string, number>();
  for (const [id, k] of L) best.set(id, Math.max(best.get(id) ?? 0, k));
  return [...best].sort((a, b) => b[1] - a[1]).slice(0, most).map(([id]) => id);
};
/** players who will be free within `lead` seconds: the receiver of a pass that comes, the man whose defender leaves him, the open shooter. They have to be in the picture BEFORE it
 *  happens, otherwise the viewer is told about a man he has never seen (V2, Tactical Pro: "HELP" on the screen, the open man outside). One entry per player and moment, strongest first:
 *  `t` = when he is free, `used` = the ball goes to him within 1.6 s (only then his absence is an error; the others are shown when there is room) */
export const freeSoon = (s: Stage, t: number, lead = 0.8): {id: string; t: number; k: number; used: boolean}[] => {
  const L: {id: string; t: number; k: number; used: boolean}[] = [], gets = (id: string, at: number) => s.flights.some((f) => f.type === 'pass' && f.to === id && f.t0 > at - 0.1 && f.t0 < at + 1.6);
  const put = (id: string | undefined, at: number, until: number, k: number, used?: boolean) => { if (id && s.ids.includes(id) && t >= at - lead && t <= until) { const u = used ?? gets(id, at); L.push({id, t: at, k: u ? k : 0.5 * k, used: u}); } };
  for (const f of s.flights) if (f.type === 'pass') put(f.to, f.t0, f.t1, 9, true);
  for (const e of s.events()) {
    if (e.type === 'help_commit') put(e.players[2], e.t0, e.t0 + 0.5, 8 * e.score);       // the help leaves his man (players: helper, ball, his man)
    if (e.type === 'open_shooter') put(e.players[0], e.t0, e.t0 + 0.2, 9 * e.score, true);
    if (e.type === 'free_space') put(e.players[0], e.t0, e.t1, 7);
  }
  return L.sort((a, b) => b.k - a.k);
};
/** the rim matters: a shot is near or in the air */
export const rimMatters = (s: Stage, t: number, lead = 0.6, tail = 0.6) => s.flights.some((f) => f.type !== 'pass' && t > f.t0 - lead && t < f.t1 + tail);
export {posOf, RIM};
