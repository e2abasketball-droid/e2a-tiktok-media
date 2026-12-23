// E2A Tactical engine — a play is DATA: players, their timed waypoints, ball events and named
// moments ("marks"). Everything here is pure (no React) so the same code drives the render and the
// tactical-accuracy tests (scripts/test-tactical.mts).
import type {V2, V3} from './geometry.ts';
import {FIBA} from './geometry.ts';

export type Team = 'O' | 'X';

export type PlayerSpec = {
  id: string; // "O1".."O5", "X1".."X5"
  team: Team;
  role: string; // "Passer", "Shooter", ...
  /** id of the attacker this defender guards (defence only) */
  guards?: string;
};

/** [seconds, x, y] — the player is exactly there at that time. Two equal points = standing still. */
/** [t, x, y] — an optional 4th element 'fly' on the FIRST waypoint (2026-11-20, Double Drag in transition) makes the
 *  first run start already at speed (natural spline end, M = 0) instead of from rest: for plays whose clock starts
 *  mid-transition. Without it every run is clamped (rest at both ends), as before. */
export type Waypoint = [number, number, number] | [number, number, number, 'fly'];

export type BallEvent =
  /** pocket (2026-11-20, Pistol Fake Handoff): the held ball sits in front of the rig CHEST (simulated heading via
   *  setYawHook), not along the travel facing. present: a handoff offer (fake or real) — the ball travels `amt` m toward
   *  player `toward` (and `dz` m up/down) between `from` and `peak`, stays to `hold`, and comes back to the pocket by `to`. */
  | {type: 'hold'; player: string; from: number; to: number; dribble?: boolean; hand?: 1 | -1; cross?: number[]; pocket?: boolean;
     present?: {toward: string; from: number; peak: number; hold?: number; to: number; amt: number; dz?: number}}
  /** eyes (2026-11-19, Blind Pig): seconds before t0 the passer's eyes go to the receiver (default 0.6);
   *  lead: a lead pass caught in stride (test-play allows a faster receiver at the catch) */
  | {type: 'pass'; from: string; to: string; t0: number; t1: number; style?: 'chest' | 'bounce' | 'overhead' | 'handoff'; side?: number; eyes?: number; lead?: boolean; phased?: boolean; /** overhead only: peak height of the arc (m, default 2.4); 2026-11-23 1-3-1 skip over the zone */ arc?: number;
     /** (2026-11-27, Basketball IQ 02) opt-in: the vertical path is a true gravity parabola between release and catch
      *  (rise above the chord = g·T²/8), instead of the fixed sin bump. Chest and overhead passes. */
     ballistic?: boolean;
     /** (2026-11-27, Basketball IQ 02) opt-in: overhead load window in seconds (default 0.35): the ball rises above the
      *  head only during the last `load` s of the hold, so a freeze just before it still shows a triple-threat ball */
     load?: number}
  /** hit (2026-12-04, Rebound IQ, opt-in): where a MISSED shot meets the ring, metres along the shot direction from the
   *  rim centre (default 0.2 = back of the ring; negative = front rim) */
  | {type: 'shot'; player: string; t0: number; t1: number; make?: boolean; side?: 1 | -1; hit?: number; hitLat?: number;
     /** (2026-12-21, Lab shotarc, opt-in) OFFLINE rebound bake of a MISSED shot: keyed ball centre positions
      *  [dt, x, y, z] (dt = seconds after t1, first key dt 0 = the ring contact point), written by
      *  tools/lab/shotarc/rebound_bake.py. Replaces the analytic `missPos` kick while dt is inside the keys (linear
      *  between dense keys); after the last key the ball rests on the last key. Absent = unchanged engine. */
     missPath?: [number, number, number, number][]}
  /** reb (2026-12-04, Rebound IQ, opt-in): the ball comes OFF the ring at t0 (the end of the missed shot just before it)
   *  and flies under gravity into `player`'s hands at t1 (V3.3 aims at the body-derived overhead catch point; the
   *  engine fallback aims at `to`). `reach` = false: nobody catches it here (loose ball to `to`). */
  | {type: 'reb'; player: string; t0: number; t1: number; to?: [number, number, number];
     /** (2026-12-21, Lab rebchain, opt-in) CHAINED rebound bake: keyed ball centre positions [dt, x, y, z] (dt = seconds
      *  after t0, first key = the ring contact, last key = the catch point in the rebounder's hands at t1), written by
      *  tools/lab/shotarc/rebound_chain.py. The flight follows the keys (linear between dense keys) instead of the
      *  gravity lerp to `to`, and the following hold of the same player starts from the last key (REB_SECURE s blend
      *  down to the hand spot, no jump at the catch). Absent = unchanged engine. */
     path?: [number, number, number, number][]}
  /** dunk (2026-12-12, opt-in, Box Handoff into Back Screen): the layup event's ball goes from the hand ABOVE the ring
   *  (t0 = release at the top of the jump) straight DOWN through the ring by t1 (~0.14 s), no arc; the made ball leaves
   *  the net with the push's downward speed. V3.3: motion33 releases from the body-derived dunk hand point. */
  | {type: 'layup'; player: string; t0: number; t1: number; make?: boolean; dunk?: boolean};

export type Screen = {
  /** the screeners that close the gap */
  screeners: [string, string];
  /** the cutter that goes through the gap */
  cutter: string;
  /** the defender the screen is meant for */
  target: string;
  /** y of the screen line (metres) */
  lineY: number;
  closeFrom: number;
  closeTo: number;
};

export type Play = {
  id: string;
  title: string;
  duration: number;
  players: PlayerSpec[];
  tracks: Record<string, Waypoint[]>;
  ball: BallEvent[];
  screens?: Screen[];
  /** named moments in play-seconds, used by the edit ("doorsClosed", "catch", ...) */
  marks: Record<string, number>;
  notes?: string[];
  /** (2026-12-21, Lab shotarc, opt-in) 'gravity': JUMP SHOTS (type 'shot') fly a true g = 9.81 m/s^2 parabola between the
   *  SAME release point/time and the SAME rim aim/time (no retiming; apex = what gravity gives for that flight time)
   *  instead of the fixed 4.75 m apex quadratic. Layups and dunks are unchanged. Absent = byte-identical engine. */
  shotArc?: 'gravity';
};

/** (Lab shotarc) the opt-in gravity-true shot arc is on for this event */
const gravityShot = (play: Play, e: {type: string}) => e.type === 'shot' && (play as {shotArc?: string}).shotArc === 'gravity';
export const SHOT_G = 9.81;
/** (Lab shotarc) keyed bake lookup: [dt, x, y, z] keys, linear between keys, clamped to the last key */
export const bakedAt = (keys: [number, number, number, number][], dt: number): V3 => {
  if (dt <= keys[0][0]) return [keys[0][1], keys[0][2], keys[0][3]];
  let lo = 0, hi = keys.length - 1;
  if (dt >= keys[hi][0]) return [keys[hi][1], keys[hi][2], keys[hi][3]];
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (keys[m][0] <= dt) lo = m; else hi = m; }
  const a = keys[lo], b = keys[hi], w = (dt - a[0]) / Math.max(1e-9, b[0] - a[0]);
  return [a[1] + (b[1] - a[1]) * w, a[2] + (b[2] - a[2]) * w, a[3] + (b[3] - a[3]) * w];
};

type Run = {t: number[]; x: number[][]; m: number[][]}; // knots, values per axis, second derivatives per axis

const runCache = new WeakMap<Waypoint[], Run[]>();

/** Clamped cubic spline (C2: smooth speed AND acceleration) through each moving run of waypoints.
 *  A run starts and ends at rest; equal consecutive waypoints are a stop that splits runs. */
const clamped = (t: number[], y: number[], freeStart = false): number[] => {
  const n = t.length;
  if (n < 2) return [0];
  const h = t.slice(1).map((v, i) => v - t[i]);
  // tridiagonal system for second derivatives M with y'(t0) = y'(tn) = 0
  const a = new Array(n).fill(0);
  const b = new Array(n).fill(0);
  const c = new Array(n).fill(0);
  const d = new Array(n).fill(0);
  b[0] = freeStart ? 1 : 2 * h[0];
  c[0] = freeStart ? 0 : h[0];
  d[0] = freeStart ? 0 : 6 * ((y[1] - y[0]) / h[0]);
  for (let i = 1; i < n - 1; i++) {
    a[i] = h[i - 1];
    b[i] = 2 * (h[i - 1] + h[i]);
    c[i] = h[i];
    d[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1]);
  }
  a[n - 1] = h[n - 2];
  b[n - 1] = 2 * h[n - 2];
  d[n - 1] = 6 * (0 - (y[n - 1] - y[n - 2]) / h[n - 2]);
  for (let i = 1; i < n; i++) {
    const w = a[i] / b[i - 1];
    b[i] -= w * c[i - 1];
    d[i] -= w * d[i - 1];
  }
  const M = new Array(n).fill(0);
  M[n - 1] = d[n - 1] / b[n - 1];
  for (let i = n - 2; i >= 0; i--) M[i] = (d[i] - c[i] * M[i + 1]) / b[i];
  return M;
};

const runs = (wp: Waypoint[]): Run[] => {
  const hit = runCache.get(wp);
  if (hit) return hit;
  const out: Run[] = [];
  let cur: Waypoint[] = [wp[0]];
  const same = (p: Waypoint, q: Waypoint) => Math.abs(p[1] - q[1]) < 1e-6 && Math.abs(p[2] - q[2]) < 1e-6;
  const flush = () => {
    if (cur.length < 2) return;
    const t = cur.map((w) => w[0]);
    const x = [cur.map((w) => w[1]), cur.map((w) => w[2])];
    const fly = cur[0] === wp[0] && wp[0][3] === 'fly';
    out.push({t, x, m: x.map((col) => clamped(t, col, fly))});
  };
  for (let i = 1; i < wp.length; i++) {
    if (same(wp[i], wp[i - 1])) {
      flush();
      cur = [wp[i]];
    } else cur.push(wp[i]);
  }
  flush();
  runCache.set(wp, out);
  return out;
};

export const posAt = (wp: Waypoint[], t: number): V2 => {
  if (t <= wp[0][0]) return [wp[0][1], wp[0][2]];
  const last = wp[wp.length - 1];
  if (t >= last[0]) return [last[1], last[2]];
  const r = runs(wp).find((g) => t >= g.t[0] && t <= g.t[g.t.length - 1]);
  if (!r) {
    // standing still between runs
    const prev = [...wp].reverse().find((w) => w[0] <= t)!;
    return [prev[1], prev[2]];
  }
  let i = 0;
  while (i < r.t.length - 2 && t > r.t[i + 1]) i++;
  const h = r.t[i + 1] - r.t[i];
  const A = (r.t[i + 1] - t) / h;
  const B = (t - r.t[i]) / h;
  const ev = (k: number) => {
    const y = r.x[k];
    const M = r.m[k];
    return A * y[i] + B * y[i + 1] + ((A * A * A - A) * M[i] + (B * B * B - B) * M[i + 1]) * (h * h) / 6;
  };
  return [ev(0), ev(1)];
};

export const velAt = (wp: Waypoint[], t: number, dt = 1 / 120): V2 => {
  const a = posAt(wp, t - dt);
  const b = posAt(wp, t + dt);
  return [(b[0] - a[0]) / (2 * dt), (b[1] - a[1]) / (2 * dt)];
};

/** distance run since t=0 (drives the stride animation) */
export const distAt = (wp: Waypoint[], t: number): number => {
  let d = 0;
  let prev = posAt(wp, wp[0][0]);
  const step = 1 / 30;
  for (let x = wp[0][0] + step; x <= t; x += step) {
    const p = posAt(wp, x);
    d += Math.hypot(p[0] - prev[0], p[1] - prev[1]);
    prev = p;
  }
  return d;
};

export type PlayerState = {spec: PlayerSpec; pos: V2; vel: V2; speed: number; facing: number; stride: number};

export type BallState = {pos: V3; holder?: string; inFlight?: 'pass' | 'shot' | 'layup'; event?: BallEvent; progress?: number};

export type Frame = {t: number; players: Record<string, PlayerState>; ball: BallState};

const hand = (p: PlayerState, side = 1): V3 => {
  const a = p.facing;
  const fx = Math.cos(a);
  const fy = Math.sin(a);
  // ball held in front and slightly to the side of the body
  return [p.pos[0] + fx * 0.32 - fy * 0.18 * side, p.pos[1] + fy * 0.32 + fx * 0.18 * side, 1.15];
};

const release = (p: PlayerState, type: 'shot' | 'layup'): V3 => [p.pos[0] + Math.cos(p.facing) * 0.2, p.pos[1] + Math.sin(p.facing) * 0.2, type === 'shot' ? 2.6 : 2.5];

const RIM: V3 = [FIBA.basket[0], FIBA.basket[1], FIBA.rimZ];
/** dunk (opt-in): the ball ends the push this far BELOW the ring plane (inside the net) */
export const DUNK_DZ = 0.12;
/** engine (legacy) dunk hand point: 0.14 m in front of the ring centre on the dunker's side, 0.2 m over the ring */
const dunkR0 = (play: Play, id: string, t: number): V3 => {
  const q = posAt(play.tracks[id], t);
  const dx = q[0] - RIM[0], dy = q[1] - RIM[1], n = Math.max(1e-6, Math.hypot(dx, dy));
  return [RIM[0] + (dx / n) * 0.14, RIM[1] + (dy / n) * 0.14, RIM[2] + 0.2];
};

/** missed shot (2026-11-17): the ball meets the back of the ring, not the centre, then kicks out to the side
 *  (`side` +1/-1, seen from the shooter) and bounces on the floor. Made shots keep the original path. */
export const missHit = (r0: V3, off = 0.2, lat = 0): {hit: V3; dir: V2; perp: V2} => {
  const dx = RIM[0] - r0[0];
  const dy = RIM[1] - r0[1];
  const n = Math.hypot(dx, dy) || 1;
  const dir: V2 = [dx / n, dy / n];
  const perp: V2 = [-dir[1], dir[0]];
  return {hit: [RIM[0] + dir[0] * off + perp[0] * lat, RIM[1] + dir[1] * off + perp[1] * lat, RIM[2] + 0.13], dir, perp};
};
/** (2026-12-04, Rebound IQ) the ring contact point of a missed shot event (engine release point, `hit` offset) */
export const missHitOf = (play: Play, e: {player: string; t0: number; hit?: number; type: string}): V3 => missHit(release(stateOf(play, e.player, e.t0), 'shot'), e.hit ?? 0.2, (e as {hitLat?: number}).hitLat ?? 0).hit;
export const missPos = (r0: V3, side: number, dt: number, off = 0.2): V3 => {
  const {hit, dir, perp} = missHit(r0, off);
  const vx = -dir[0] * 1.3 + perp[0] * side * 1.9;
  const vy = -dir[1] * 1.3 + perp[1] * side * 1.9;
  let vz = 2.1;
  let z0 = hit[2];
  let t = dt;
  let x = hit[0];
  let y = hit[1];
  const R = 0.121;
  // piecewise parabolas, restitution 0.62 on the floor, horizontal speed bled 20 % per bounce
  let k = 1;
  for (let i = 0; i < 8; i++) {
    const tf = (vz + Math.sqrt(vz * vz + 2 * 9.8 * (z0 - R))) / 9.8;
    if (t <= tf) return [x + vx * k * t, y + vy * k * t, z0 + vz * t - 4.9 * t * t];
    x += vx * k * tf;
    y += vy * k * tf;
    t -= tf;
    z0 = R;
    vz = 0.62 * Math.abs(vz - 9.8 * tf);
    k *= 0.8;
    if (vz < 0.4) break;
  }
  return [x + vx * k * Math.min(t, 1.5) * 0.5, y + vy * k * Math.min(t, 1.5) * 0.5, R];
};

/** the ball sits in the hand of a body that turns smoothly: facing averaged over the last 0.15 s (a raw facing
 *  that snaps from "rest" to "running" swung the ball sideways at 15+ m/s). Used by holds AND pass ends, so a
 *  pass leaves from / arrives at exactly the hand the hold uses. */
/** dribble hand (2026-11-15, crossover): +1 = right hand, -1 = left. `hand` is the starting hand (default right) and
 *  every time in `cross` switches it; the switch is spread over ±0.12 s (the ball crosses low in front of the body). */
export const dribbleSide = (e: {hand?: 1 | -1; cross?: number[]}, t: number): number => {
  let s = e.hand ?? 1;
  for (const c of e.cross ?? []) {
    const u = Math.max(0, Math.min(1, (t - (c - 0.12)) / 0.24));
    const k = u * u * (3 - 2 * u);
    s = s * (1 - 2 * k);
  }
  return s;
};

/** Realism V2 (2026-11-21, opt-in `play.realism >= 2`): ONE body frame for the held ball. The hand spots of a held or
 *  dribbled ball follow the SIMULATED body heading of the rig (yawHook = the chest the hands belong to, face actions
 *  included), not the travel facing of play.ts. Without it a handler who faces the receiver while standing dribbled the
 *  ball BEHIND his own back, and the pick-up into the chest pocket swept the ball through his trunk (Chicago V2 baseline,
 *  qc-catch: 17.9 cm inside O1's trunk). Plays without the flag are unchanged. */
export const realismV2 = (play: Play) => ((play as {realism?: number}).realism ?? 0) >= 2;
/** Chicago V3 (2026-11-22): layup grip on the ball surface, garment3 apparel corrections, net snap; opt-in play.realism >= 3 */
export const realismV3 = (play: Play) => ((play as {realism?: number}).realism ?? 0) >= 3;
const avgFacing = (play: Play, id: string, t: number): number => {
  let cx = 0, cy = 0;
  const body = realismV2(play) && yawHook ? yawHook : undefined;
  for (let k = 0; k < 6; k++) {
    const x = Math.max(0, t - k * 0.03);
    const f = (body && body(play, id, x)) ?? stateOf(play, id, x).facing;
    cx += Math.cos(f);
    cy += Math.sin(f);
  }
  return Math.atan2(cy, cx);
};
const smoothHand = (play: Play, id: string, t: number): V3 => hand({...stateOf(play, id, t), facing: avgFacing(play, id, t)});

/** where a held ball sits: in the dribbling hand for a handed dribble (crossover plays), else the classic hand spot */
const isHanded = (e: BallEvent): boolean => e.type === 'hold' && !!e.dribble && (e.hand !== undefined || !!e.cross?.length);
const handedSpot = (play: Play, e: Extract<BallEvent, {type: 'hold'}>, t: number, z = 1.15): V3 => {
  const st = stateOf(play, e.player, t);
  const fa = avgFacing(play, e.player, t);
  const fx = Math.cos(fa), fy = Math.sin(fa);
  const sd = dribbleSide(e, t);
  // Realism V2: the ball is dribbled a little wider and further ahead, outside the stride (at 0.27 / 0.30 m the
  // swinging thigh crossed it: 13-15 cm deep in qc-realism swept_ball)
  const v2 = realismV2(play);
  // and pushed further ahead with speed (+0.04 m per m/s, max +0.14 m: the knee reaches ~0.4 m ahead in a sprint)
  const pa = posAt(play.tracks[e.player], Math.max(0, t - 0.05)), pb = posAt(play.tracks[e.player], Math.min(play.duration, t + 0.05));
  const spd = v2 ? Math.hypot(pb[0] - pa[0], pb[1] - pa[1]) / 0.1 : 0;
  // V3 (realism 3): and a little wider with speed (+0.016 m per m/s, max +0.08 m): at 5 m/s in the Chicago V3 drive the
  // right thigh still swept 7 cm into the bounce at 0.34 m
  const v3w = realismV3(play) ? Math.min(0.08, 0.016 * spd) : 0;
  const lat = ((v2 ? 0.34 : 0.27) + v3w) * sd, fw = (v2 ? 0.36 + Math.min(0.14, 0.04 * spd) : 0.3) + 0.08 * (1 - Math.abs(sd));
  return [st.pos[0] + fx * fw + fy * lat, st.pos[1] + fy * fw - fx * lat, z];
};
/** (2026-11-27, Basketball IQ 02) physical bounce pass, mirrored by tools/court_geometry.py bounce_z (the validator). */
const G_ACC = 9.81;
export const ballisticBounceZ = (u: number, T: number, z0: number, z1: number, e = 0.78, r = 0.121): number => {
  const ratio = (k: number) => {
    const t1 = k * T, t2 = (1 - k) * T;
    return ((z1 - r) / t2 + (G_ACC * t2) / 2) / ((z0 - r) / t1 + (G_ACC * t1) / 2);
  };
  let lo = 0.15, hi = 0.85;
  for (let i = 0; i < 60; i++) {
    const mid = (lo + hi) / 2;
    if (ratio(mid) < e) lo = mid;
    else hi = mid;
  }
  const k = (lo + hi) / 2;
  if (u < k) {
    const s = u / k, t1 = k * T;
    return z0 + (r - z0) * s + 0.5 * G_ACC * t1 * t1 * s * (1 - s);
  }
  const s = (u - k) / (1 - k), t2 = (1 - k) * T;
  return r + (z1 - r) * s + 0.5 * G_ACC * t2 * t2 * s * (1 - s);
};

/** PHASED overhead throw (2026-11-20, Double Drag V2 pass fix; opt-in `phased: true` on an overhead pass loaded from a
 *  held ball). The old load lifted the ball straight up from the travel-frame hand spot to 2.05 m over 0.35 s (on the
 *  defender's side when the passer runs one way and throws the other, arms locked at full extension for 5 frames).
 *  Phases, in the PASS frame (unit vector passer -> receiver's spot at t1), both hands on the ball:
 *  gather (pick-up blend, then the chest pocket) -> load (ball just above the forehead, 1.81 m, elbows bent ~90 deg) over PH_LOAD s ->
 *  push (forward + up, accelerating) over PH_PUSH s -> release at phasedRelease(), where the flight starts. */
export const PH_LOAD = 0.13, PH_PUSH = 0.1;
const phDir = (play: Play, ev: {from: string; to: string; t1: number}, t: number): V2 => {
  const p = posAt(play.tracks[ev.from], t), q = posAt(play.tracks[ev.to], ev.t1);
  const n = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1;
  return [(q[0] - p[0]) / n, (q[1] - p[1]) / n];
};
const phPoint = (play: Play, ev: {from: string; to: string; t1: number}, t: number, fw: number, z: number): V3 => {
  const p = posAt(play.tracks[ev.from], t), d = phDir(play, ev, t);
  return [p[0] + d[0] * fw, p[1] + d[1] * fw, z];
};
export const phasedRelease = (play: Play, ev: {from: string; to: string; t0: number; t1: number}): V3 => phPoint(play, ev, ev.t0, 0.42, 2.0);
const phasedHold = (play: Play, ev: {from: string; to: string; t0: number; t1: number}, from: number, t: number, h: V3, h0: V3): V3 => {
  const sm = (x: number) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
  const tL = ev.t0 - PH_PUSH - PH_LOAD, tP = ev.t0 - PH_PUSH;
  // chest pocket in the pass frame (the chest has turned to the receiver: rig face action), reached at the end of
  // the pick-up (0.2 s); before that the pick-up path h (dribbling hand -> pocket, bowed round the trunk)
  // the pick-up rides in the BODY frame (rig heading): the ball keeps its angle/radius relative to the turning chest
  // at the pick-up and moves round the front to the pocket (angle 0, 0.34 m), so it never crosses the trunk
  const yawAt = (x: number) => yawHook?.(play, ev.from, x) ?? Math.atan2(phDir(play, ev, x)[1], phDir(play, ev, x)[0]);
  const p0 = posAt(play.tracks[ev.from], from), y0 = yawAt(from);
  const rx = h0[0] - p0[0], ry = h0[1] - p0[1];
  const a0 = Math.atan2(ry, rx) - y0, aRel = Math.atan2(Math.sin(a0), Math.cos(a0)), r0 = Math.max(0.36, Math.hypot(rx, ry));
  // the ball comes round to the front in 0.17 s (a rip from the dribbling side into both hands), rises to the pocket in 0.2 s
  const k = sm((t - from) / 0.2), ka = sm((t - from) / 0.17), pt = posAt(play.tracks[ev.from], t), yt = yawAt(t);
  const ang = yt + aRel * (1 - ka), rad = r0 + (0.34 - r0) * ka;
  let b: V3 = [pt[0] + Math.cos(ang) * rad, pt[1] + Math.sin(ang) * rad, h0[2] + (1.2 - h0[2]) * k];
  // continuity with the dribble at the pick-up frame: the 0.36 m radius floor is eased in over the first 0.05 s
  const c0 = 1 - sm((t - from) / 0.05);
  if (c0 > 0) b = [b[0] + (h[0] - b[0]) * c0, b[1] + (h[1] - b[1]) * c0, b[2] + (h[2] - b[2]) * c0];
  if (t > tL) {
    // the path bows 0.1 m forward so the ball goes up in front of the face, not through it (head ~0.05 m ahead of the
    // pelvis, centre 1.55 m: ball centre >= 0.28 m from it all the way up)
    const u0 = Math.min(1, (t - tL) / PH_LOAD), u = sm(u0), bow = 0.1 * Math.sin(Math.PI * u0), L = phPoint(play, ev, t, 0.15, 1.81), d = phDir(play, ev, t);
    b = [b[0] + (L[0] - b[0]) * u + d[0] * bow, b[1] + (L[1] - b[1]) * u + d[1] * bow, b[2] + (L[2] - b[2]) * u];
  }
  if (t > tP) {
    // accelerating push (cubic ease-in): ~9 m/s at the release, close to the flight's 11 m/s (no speed jump)
    const u = Math.min(1, (t - tP) / PH_PUSH), e = u * u * u, L = phPoint(play, ev, t, 0.15, 1.81), R = phPoint(play, ev, t, 0.42, 2.0);
    b = [L[0] + (R[0] - L[0]) * e, L[1] + (R[1] - L[1]) * e, L[2] + (R[2] - L[2]) * e];
  }
  return b;
};
/** chest pocket of a holder (hold.pocket): 0.42 m in front of the rig heading (the chest sits ahead of the pelvis), 1.15 m, plus the `present` offer */
const pocketSpot = (play: Play, e: Extract<BallEvent, {type: 'hold'}>, t: number): V3 => {
  const p = posAt(play.tracks[e.player], t);
  const y = yawHook?.(play, e.player, t) ?? stateOf(play, e.player, t).facing;
  let b: V3 = [p[0] + Math.cos(y) * 0.42, p[1] + Math.sin(y) * 0.42, 1.15];
  const pr = e.present;
  if (pr && t > pr.from && t < pr.to) {
    const sm = (x: number) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
    const hd = pr.hold ?? pr.peak;
    const w = t < pr.peak ? sm((t - pr.from) / (pr.peak - pr.from)) : t < hd ? 1 : 1 - sm((t - hd) / (pr.to - hd));
    const q = posAt(play.tracks[pr.toward], t);
    const dx = q[0] - b[0], dy = q[1] - b[1], n = Math.hypot(dx, dy) || 1;
    b = [b[0] + (dx / n) * pr.amt * w, b[1] + (dy / n) * pr.amt * w, b[2] + (pr.dz ?? 0) * w];
  }
  return b;
};
const heldPos = (play: Play, id: string, t: number): V3 => clearBall(play, t, heldPosRaw(play, id, t));
const heldPosRaw = (play: Play, id: string, t: number): V3 => {
  const e = play.ball.find((x) => x.type === 'hold' && x.player === id && t >= x.from - 1e-6 && t <= x.to + 1e-6);
  if (e && e.type === 'hold' && e.pocket) return pocketSpot(play, e, Math.min(Math.max(t, e.from), e.to));
  return e && e.type === 'hold' && isHanded(e) ? handedSpot(play, e, Math.min(Math.max(t, e.from), e.to)) : smoothHand(play, id, t);
};

/** catch spot of a receiver on the move (2026-11-19, Blind Pig catch fix): the ball is met in front of the trunk and a
 *  little to the passer's side, in the run frame (the frame rig.ts renders the body in above 2.2 m/s), at chest height:
 *  outside the torso volume (ball centre >= 0.34 m ahead of the body axis), inside arm reach (< 0.45 m), no hand behind
 *  the body. Standing receivers keep the classic hand spot. Used for the END of the pass flight (the receiver's pose at
 *  catchTime, i.e. a lead pass to where he will be) and blended back into the hand spot over CATCH_SECURE s after the
 *  contact, so FLIGHT -> CONTACT -> SECURED has no position jump. */
export const CATCH_SECURE = 0.4;
/** opt-in per play (`"catchV2": true`, 2026-11-19): the catch model below (catch spot, SECURED blend, open-not-square
 *  catch facing, 0.3 s turn to the next receiver, grip IK in rig.ts). Plays without the flag keep the previous model
 *  unchanged (regression run over all plays). */
export const catchV2 = (play: Play) => !!(play as {catchV2?: boolean | number}).catchV2;
/** catch model version: 0 (off), 1 (`"catchV2": true`, 2026-11-19), 2 (`"catchV2": 2`, 2026-11-20: over-the-shoulder
 *  spot for passes from behind the run, see catchSpot) */
export const catchV2Level = (play: Play) => {
  const v = (play as {catchV2?: boolean | number}).catchV2;
  return v === true ? 1 : typeof v === 'number' ? v : 0;
};
export const catchSpot = (play: Play, id: string, t: number, passerAt: V2): V3 => {
  const st = stateOf(play, id, t);
  const h = smoothHand(play, id, t);
  // run direction and speed over the last 0.15 s (the instantaneous velocity of a decelerating track is noisy)
  const p0 = posAt(play.tracks[id], Math.max(0, t - 0.15));
  const vx = (st.pos[0] - p0[0]) / 0.15, vy = (st.pos[1] - p0[1]) / 0.15;
  const k = Math.max(0, Math.min(1, (Math.hypot(vx, vy) - 0.6) / 1.6));
  if (k <= 0) return h;
  const run = Math.atan2(vy, vx);
  const F: V2 = [Math.cos(run), Math.sin(run)];
  const L: V2 = [-F[1], F[0]];
  const side = Math.sign((passerAt[0] - st.pos[0]) * L[0] + (passerAt[1] - st.pos[1]) * L[1]) || 1;
  // catchV2 = 2 (2026-11-20, Slip vs Hedge): a pass that arrives from BEHIND the run (a slip / dive / backdoor away from
  // the passer) is met on the passer's side of the trunk, over the shoulder, not straight ahead of the chest: with the
  // v1 spot the last 0.05 s of the straight flight went THROUGH the runner's trunk (qc-catch ball_torso 12.8 cm on
  // slip-a-dive). `behind` = 0 (passer beside or ahead) .. 1 (passer straight behind); the spot moves from 0.38 ahead /
  // 0.12 aside to 0.24 ahead / 0.36 aside. Plays with catchV2 === true keep the 2026-11-19 spot (regression identical).
  let fw = 0.38, lat = 0.12;
  if (catchV2Level(play) >= 2) {
    const dx = passerAt[0] - st.pos[0], dy = passerAt[1] - st.pos[1], dl = Math.hypot(dx, dy) || 1;
    const behind = Math.max(0, Math.min(1, -(dx * F[0] + dy * F[1]) / dl / 0.8));
    fw = 0.38 - 0.14 * behind;
    lat = 0.12 + 0.24 * behind;
  }
  const c: V3 = [st.pos[0] + F[0] * fw + L[0] * lat * side, st.pos[1] + F[1] * fw + L[1] * lat * side, 1.12];
  return [h[0] + (c[0] - h[0]) * k, h[1] + (c[1] - h[1]) * k, h[2] + (c[2] - h[2]) * k];
};

export const CATCH_HOLD_MIN = 0.12;
/** (Lab rebchain) seconds for a chained rebound's ball to come down from the overhead catch point to the hand spot */
export const REB_SECURE = 0.4;
export const CATCH_CONTACT = 0.05;
export type BallPhaseName = 'OWNED_BY_PASSER' | 'RELEASED' | 'IN_FLIGHT' | 'CONTACT' | 'SECURED' | 'GATHER' | 'HELD' | 'SHOT' | 'LOOSE';
/** explicit ball phase machine (2026-11-19, catch fix), derived from the same events that drive ballAt, for QC and the
 *  debug overlay: OWNED_BY_PASSER (hold before a pass) -> RELEASED (first 0.05 s of the flight) -> IN_FLIGHT ->
 *  CONTACT (first CATCH_CONTACT s in the receiver's hands) -> SECURED (until CATCH_SECURE, or the gather) -> GATHER
 *  (rise to the release before a shot / layup) -> SHOT. One owner at most at any time. */
export const ballPhase = (play: Play, t: number): {phase: BallPhaseName; owner?: string} => {
  const ev = play.ball;
  const cur = ev.find((e) => (e.type === 'hold' ? t >= e.from && t <= e.to : t >= e.t0 && t <= e.t1));
  if (!cur) return {phase: 'LOOSE'};
  if (cur.type === 'pass' || cur.type === 'reb') return {phase: t - cur.t0 < 0.05 ? 'RELEASED' : 'IN_FLIGHT'};
  if (cur.type !== 'hold') return {phase: 'SHOT', owner: cur.player};
  const fromPass = !cur.dribble && ev.some((e) => e.type === 'pass' && e.to === cur.player && Math.abs(e.t1 - cur.from) < 1e-6);
  const next = ev.find((e) => (e.type === 'shot' || e.type === 'layup') && e.player === cur.player && Math.abs(e.t0 - cur.to) < 1e-6);
  const gw = next ? Math.max(0, Math.min(0.3, cur.to - cur.from - (fromPass && catchV2(play) ? CATCH_HOLD_MIN : 0))) : 0;
  if (fromPass && t - cur.from < CATCH_CONTACT) return {phase: 'CONTACT', owner: cur.player};
  if (next && t > cur.to - gw) return {phase: 'GATHER', owner: cur.player};
  if (fromPass && t - cur.from < CATCH_SECURE) return {phase: 'SECURED', owner: cur.player};
  const passNext = ev.some((e) => e.type === 'pass' && e.from === cur.player && Math.abs(e.t0 - cur.to) < 1e-6);
  return {phase: passNext ? 'OWNED_BY_PASSER' : 'HELD', owner: cur.player};
};

/** authored ball path (2026-11-18, choreo.ts): a play with `choreo` + `ballHolder` gets its ball from there.
 *  Registered by rig.ts (which owns the body dimensions) so play.ts stays free of the 3D rig. */
/** body-heading provider (2026-11-20, phased overhead throw): rig.ts registers its simulated heading so a phased pick-up
 *  carries the ball round the FRONT of a chest that turns 120 deg in 0.1 s (play.ts alone only knows the travel facing) */
let yawHook: ((play: Play, id: string, t: number) => number | undefined) | undefined;
export const setYawHook = (f: (play: Play, id: string, t: number) => number | undefined) => {
  yawHook = f;
};
/** Realism V2 trunk model (registered by rig.ts): trunk axis of a player at t (pelvis xy, heading, forward lean) */
export type Trunk = {p0: V3; p1: V3; yaw: number; a: number; w: number; head?: V3; hr?: number};
let trunkHook: ((play: Play, id: string, t: number) => Trunk | undefined) | undefined;
export const setTrunkHook = (f: (play: Play, id: string, t: number) => Trunk | undefined) => {
  trunkHook = f;
};
/** Realism V2 contact solver: a ball that is held, dribbled or handed off can never sit inside ANY player's trunk
 *  (elliptic cylinder pelvis -> chest, oriented by the simulated heading, leaning forward). The ball centre is pushed
 *  radially out to the ellipse grown by the ball radius + 5 cm, 3 passes (two bodies close together in a hand-off).
 *  Continuous (radial projection), pure function of (play, t). Passes in flight and shots are not touched: their paths
 *  are checked by qc-realism (swept collision) and fixed in the play. */
export const BALL_CLEAR = 0.05;
export const EVENT_BLEND = 0.15;
const clearBall = (play: Play, t: number, p: V3): V3 => {
  if (!trunkHook || !realismV2(play)) return p;
  const R = 0.121;
  const q: V3 = [p[0], p[1], p[2]];
  for (let it = 0; it < 3; it++) {
    let moved = false;
    for (const pl of play.players) {
      const pp = posAt(play.tracks[pl.id], Math.max(0, Math.min(play.duration, t)));
      if (Math.hypot(pp[0] - q[0], pp[1] - q[1]) > 1.2) continue;
      const tr = trunkHook(play, pl.id, t);
      if (!tr) continue;
      // head (a sphere over the neck): a ball lifted to the set point passes IN FRONT of the face. The push is along
      // the chest's forward (a held ball is always in front of the face, so it never jumps through the head)
      if (tr.head) {
        const hr = (tr.hr ?? 0.1) + R + BALL_CLEAR * 0.3;
        const fx = Math.cos(tr.yaw), fy = Math.sin(tr.yaw);
        const d: V3 = [q[0] - tr.head[0], q[1] - tr.head[1], q[2] - tr.head[2]];
        const dd = d[0] * d[0] + d[1] * d[1] + d[2] * d[2];
        const dn = d[0] * fx + d[1] * fy;
        if (dd < hr * hr && dn > 0) {
          const sP = -dn + Math.sqrt(Math.max(0, dn * dn - (dd - hr * hr)));
          q[0] += fx * sP; q[1] += fy * sP;
          moved = true;
        }
      }
      if (q[2] < tr.p0[2] - R || q[2] > tr.p1[2] + R * 0.5) continue;
      // the trunk axis at the ball height (pelvis -> chest: the lean moves it forward), oriented by the chest yaw
      const u = Math.max(0, Math.min(1, (q[2] - tr.p0[2]) / Math.max(0.1, tr.p1[2] - tr.p0[2])));
      const fx = Math.cos(tr.yaw), fy = Math.sin(tr.yaw);
      const cx = tr.p0[0] + (tr.p1[0] - tr.p0[0]) * u, cy = tr.p0[1] + (tr.p1[1] - tr.p0[1]) * u;
      const dx = q[0] - cx, dy = q[1] - cy;
      const f = dx * fx + dy * fy, l = -dx * fy + dy * fx;
      const A = tr.a + R + BALL_CLEAR, W = tr.w + R + BALL_CLEAR;
      const r = Math.hypot(f / A, l / W);
      if (r >= 1) continue;
      const k = r < 1e-4 ? 0 : 1 / r;
      const f2 = r < 1e-4 ? A : f * k, l2 = r < 1e-4 ? 0 : l * k;
      q[0] = cx + fx * f2 - fy * l2;
      q[1] = cy + fy * f2 + fx * l2;
      moved = true;
    }
    if (!moved) break;
  }
  return q;
};
let ballHook: ((play: Play, t: number) => BallState | undefined) | undefined;
export const setBallHook = (f: (play: Play, t: number) => BallState | undefined) => {
  ballHook = f;
};

const ballAt = (play: Play, t: number, ps: Record<string, PlayerState>): BallState => {
  const b = ballAtRaw(play, t, ps);
  if (!realismV2(play)) return b;
  // ball event continuity (Realism V2): at the start of an event (hold, pass, hand-off) the ball continues from where the
  // previous event left it; a residual offset between the two models (catch "give", pocket vs dribbling hand, ...) is
  // eased out over EVENT_BLEND s instead of jumping in one frame (Chicago V2 baseline: 8.4 cm in 1/120 s at the
  // pocket -> dribble switch). Shots/layups and the ball after them are left alone (release and rim are their own events).
  const e = b.event;
  if (e && e.type !== 'shot' && e.type !== 'layup') {
    const tb = e.type === 'hold' ? e.from : e.t0;
    const prev = play.ball.find((x) => (x.type === 'hold' ? x.to : x.t1) === tb && x !== e);
    if (tb > 0 && t >= tb && t - tb < EVENT_BLEND && prev && prev.type !== 'shot' && prev.type !== 'layup') {
      const a = rawBallAt(play, tb - 1e-5).pos, z = rawBallAt(play, tb + 1e-5).pos;
      const u = (t - tb) / EVENT_BLEND, w = 1 - u * u * (3 - 2 * u);
      b.pos = [b.pos[0] + (a[0] - z[0]) * w, b.pos[1] + (a[1] - z[1]) * w, b.pos[2] + (a[2] - z[2]) * w];
    }
  }
  if (b.inFlight === 'shot' || b.inFlight === 'layup' || (b.inFlight === 'pass' && (b.event as {style?: string} | undefined)?.style !== 'handoff')) return b;
  if (!b.holder && b.inFlight !== 'pass') return b;
  return {...b, pos: clearBall(play, t, b.pos)};
};
/** the ball BEFORE the Realism V2 contact solver (rig.ts uses it as the pose hint of the trunk model) */
export const rawBallAt = (play: Play, t: number): BallState => {
  const tt = Math.max(0, Math.min(play.duration, t));
  const players: Record<string, PlayerState> = {};
  play.players.forEach((p) => (players[p.id] = stateOf(play, p.id, tt)));
  return ballAtRaw(play, tt, players);
};
const ballAtRaw = (play: Play, t: number, ps: Record<string, PlayerState>): BallState => {
  const hooked = ballHook?.(play, t);
  if (hooked) return hooked;
  const ev = play.ball;
  const cur = ev.find((e) => (e.type === 'hold' ? t >= e.from && t <= e.to : t >= e.t0 && t <= e.t1));
  if (cur) {
    if (cur.type === 'hold') {
      // the ball sits in the hand of a body that turns smoothly: average the facing over the last 0.15 s
      // (a raw facing that snaps from "rest" to "running" swung the ball sideways at 15+ m/s)
      let h = cur.pocket ? pocketSpot(play, cur, t) : isHanded(cur) ? handedSpot(play, cur, t) : smoothHand(play, cur.player, t);
      // pick-up after a handed dribble (2026-11-20, Double Drag): the ball comes from the dribbling hand to the
      // two-hand spot in front of the chest over the first 0.2 s of the hold (was a 0.3 m jump in one frame)
      if (!cur.dribble) {
        const prev = play.ball.find((e): e is Extract<BallEvent, {type: 'hold'}> => e.type === 'hold' && e.player === cur.player && isHanded(e) && Math.abs(e.to - cur.from) < 1e-6);
        const pw = prev ? Math.min(0.2, (cur.to - cur.from) * 0.85) : 0;
        if (prev && t - cur.from < pw) {
          const s0 = handedSpot(play, prev, prev.to);
          const u3 = (t - cur.from) / pw;
          const w = u3 * u3 * (3 - 2 * u3);
          // the path bows forward (+0.1 m at mid-way) so the ball goes round the front of the trunk, not through it
          const fa = stateOf(play, cur.player, t).facing, bow = 0.1 * Math.sin(Math.PI * u3);
          h = [s0[0] + (h[0] - s0[0]) * w + Math.cos(fa) * bow, s0[1] + (h[1] - s0[1]) * w + Math.sin(fa) * bow, s0[2] + (h[2] - s0[2]) * w];
        }
      }
      // (Lab rebchain, opt-in) after a CHAINED rebound (reb.path) the ball comes down from the catch point (the path's
      // last key, overhead) to the hand spot over REB_SECURE s: no jump at the catch frame
      const rbIn = !cur.dribble ? play.ball.find((e): e is Extract<BallEvent, {type: 'reb'}> => e.type === 'reb' && e.player === cur.player && !!e.path?.length && Math.abs(e.t1 - cur.from) < 1e-6) : undefined;
      if (rbIn && t - cur.from < REB_SECURE) {
        const k = rbIn.path![rbIn.path!.length - 1], u = (t - cur.from) / REB_SECURE, w = u * u * (3 - 2 * u);
        h = [k[1] + (h[0] - k[1]) * w, k[2] + (h[1] - k[2]) * w, k[3] + (h[2] - k[3]) * w];
      }
      // catch (2026-11-17 V3): both hands give on contact, the ball comes back toward the chest and a little down
      const inPass = !cur.dribble ? (play.ball.find((e) => e.type === 'pass' && e.to === cur.player && Math.abs(e.t1 - cur.from) < 1e-6) as Extract<BallEvent, {type: 'pass'}> | undefined) : undefined;
      const fromPass = !!inPass;
      // SECURED: from the catch spot (where the flight ended) back into the hand spot, no jump at the contact
      if (inPass && catchV2(play) && t - cur.from < CATCH_SECURE && !(cur.pocket && inPass.style === 'handoff')) {
        const c = catchSpot(play, cur.player, t, heldPos(play, inPass.from, inPass.t0) as unknown as V2);
        const u2 = (t - cur.from) / CATCH_SECURE;
        const w = u2 * u2 * (3 - 2 * u2);
        h = [c[0] + (h[0] - c[0]) * w, c[1] + (h[1] - c[1]) * w, c[2] + (h[2] - c[2]) * w];
      }
      const gu = (t - cur.from) / 0.34;
      if (fromPass && gu > 0 && gu < 1) {
        const g = Math.sin(Math.PI * gu) * (1 - 0.3 * gu);
        const fa = stateOf(play, cur.player, t).facing;
        h = [h[0] - Math.cos(fa) * 0.1 * g, h[1] - Math.sin(fa) * 0.1 * g, h[2] - 0.06 * g];
      }
      // gather: the ball rises into the shooting pocket before a shot or layup
      const next = play.ball.find((e): e is Extract<BallEvent, {type: 'shot' | 'layup'}> => (e.type === 'shot' || e.type === 'layup') && e.player === cur.player && Math.abs(e.t0 - cur.to) < 1e-6);
      // gather window never longer than the hold itself (2026-11-15: a 0.25 s catch-and-finish started the
      // gather at 17 % on the catch frame, a 23 m/s jump); a dribble ends (pick-up) where the gather starts
      // (2026-11-19) after a catch the ball is SECURED for >= CATCH_HOLD_MIN s before the gather starts
      const gw = next ? Math.max(0, Math.min(0.3, cur.to - cur.from - (fromPass && catchV2(play) ? CATCH_HOLD_MIN : 0))) : 0;
      if (next && t > cur.to - gw) {
        const g = Math.min(1, (t - (cur.to - gw)) / gw);
        const e = g * g * (3 - 2 * g);
        const r = next.type === 'layup' && next.dunk ? dunkR0(play, cur.player, next.t0) : release(ps[cur.player], next.type);
        return {pos: [h[0] + (r[0] - h[0]) * e, h[1] + (r[1] - h[1]) * e, h[2] + (r[2] - h[2]) * e], holder: cur.player, event: cur};
      }
      // an overhead pass is loaded above the head during the last 0.35 s of the hold
      const ohp = play.ball.find((e): e is Extract<BallEvent, {type: 'pass'}> => e.type === 'pass' && e.from === cur.player && e.style === 'overhead' && Math.abs(e.t0 - cur.to) < 1e-6);
      if (ohp && ohp.phased && !cur.dribble) {
        const pv = play.ball.find((e): e is Extract<BallEvent, {type: 'hold'}> => e.type === 'hold' && e.player === cur.player && !!e.dribble && Math.abs(e.to - cur.from) < 1e-6);
        const h0 = pv ? (isHanded(pv) ? handedSpot(play, pv, pv.to) : smoothHand(play, cur.player, cur.from)) : smoothHand(play, cur.player, cur.from);
        return {pos: phasedHold(play, ohp, cur.from, t, h, h0), holder: cur.player, event: cur};
      }
      const ohW = Math.min(ohp?.load ?? 0.35, cur.to - cur.from);
      if (ohp && !cur.dribble && t > cur.to - ohW) {
        const g = Math.min(1, (t - (cur.to - ohW)) / ohW);
        const e = g * g * (3 - 2 * g);
        return {pos: [h[0], h[1], h[2] + (2.05 - h[2]) * e], holder: cur.player, event: cur};
      }
      if (cur.dribble && cur.to - gw > cur.from) {
        const dTo = cur.to - gw; // the dribble ends in the hand at the pick-up, before the gather
        // live dribble (2026-11-13): cadence and height follow the handler's speed (faster + lower when he
        // attacks, slower + higher when he probes), the ball is pushed ahead of the body at the floor contact,
        // and the bounce count is rounded so the ball is back in the hand exactly when the dribble ends.
        const wp = play.tracks[cur.player];
        const spd = (x: number) => {
          const a = posAt(wp, x - 1 / 120);
          const b = posAt(wp, x + 1 / 120);
          return Math.hypot(b[0] - a[0], b[1] - a[1]) * 60;
        };
        const rate = (x: number) => 1.75 + 0.6 * Math.min(1, spd(x) / 5) + 0.1 * Math.sin(1.3 * (x - cur.from));
        const step = 1 / 60;
        const integ = (x1: number) => {
          let c = 0;
          for (let x = cur.from; x < x1 - 1e-9; x += step) c += rate(Math.min(x1, x + step / 2)) * Math.min(step, x1 - x);
          return c;
        };
        const total = integ(dTo);
        const n = Math.max(1, Math.round(total));
        const c = (integ(t) * n) / total;
        const sp = Math.min(1, spd(t) / 5);
        let hz = 1.05 - 0.17 * sp + 0.04 * Math.sin(0.9 * (t - cur.from) + 1);
        const endW = Math.max(0, Math.min(1, (t - (dTo - 0.2)) / 0.2));
        hz += (h[2] - hz) * endW;
        // ...and starts from the hand height of a held ball (catch -> first dribble without a jump)
        const startW = 1 - Math.max(0, Math.min(1, (t - cur.from) / 0.2));
        hz += (h[2] - hz) * startW;
        // (2026-11-20) a dribble that starts from a chest-POCKET hold leaves from where that ball was (no jump to the
        // dribbling hand's spot): the xy follows the pocket -> hand path over the first 0.2 s
        const pkPrev = play.ball.find((e): e is Extract<BallEvent, {type: 'hold'}> => e.type === 'hold' && e.player === cur.player && !!e.pocket && Math.abs(e.to - cur.from) < 1e-6);
        const pk = (q: V3): V3 => {
          if (!pkPrev || startW <= 0) return q;
          const s0 = pocketSpot(play, pkPrev, Math.min(t, pkPrev.to)), w2 = startW * startW * (3 - 2 * startW);
          // bowed 0.1 m forward (body heading) so the ball goes from the chest to the dribbling hand in FRONT of the trunk
          const yw = yawHook?.(play, cur.player, t) ?? stateOf(play, cur.player, t).facing, bw = 0.1 * Math.sin(Math.PI * w2);
          return [q[0] + (s0[0] - q[0]) * w2 + Math.cos(yw) * bw, q[1] + (s0[1] - q[1]) * w2 + Math.sin(yw) * bw, q[2]];
        };
        let down = Math.abs(Math.cos(Math.PI * c)); // 1 = in the hand, 0 = on the floor
        const push = 0.12 * sp * (1 - down);
        const v = velAt(wp, t);
        const vl = Math.hypot(v[0], v[1]) || 1;
        if (cur.hand !== undefined || cur.cross?.length) {
          // handed dribble (crossover): the ball is beside the dribbling hand, and each crossover is a low bounce
          // in front of the body that hits the floor at the switch time
          for (const x of cur.cross ?? []) down = Math.min(down, Math.min(1, Math.abs(t - x) / 0.14));
          const hs = handedSpot(play, cur, t);
          const px = hs[0] + (v[0] / vl) * push;
          const py = hs[1] + (v[1] / vl) * push;
          return {pos: pk([px, py, 0.12 + (hz - 0.12) * down]), holder: cur.player, event: cur};
        }
        return {pos: pk([h[0] + (v[0] / vl) * push, h[1] + (v[1] / vl) * push, 0.12 + (hz - 0.12) * down]), holder: cur.player, event: cur};
      }
      return {pos: h, holder: cur.player, event: cur};
    }
    const u = (t - cur.t0) / (cur.t1 - cur.t0);
    if (cur.type === 'pass') {
      const a = hand(ps[cur.from]);
      // the passer's release follows him at t0, the catch point follows the receiver at t1
      const a0 = heldPos(play, cur.from, cur.t0);
      const loaded = cur.style === 'overhead' && play.ball.some((e) => e.type === 'hold' && e.player === cur.from && !e.dribble && Math.abs(e.to - cur.t0) < 1e-6);
      if (loaded) a0[2] = 2.05;
      const a0p = loaded && cur.phased ? phasedRelease(play, cur) : a0;
      if (a0p !== a0) [a0[0], a0[1], a0[2]] = a0p;
      // IN_FLIGHT ends at the receiver's catch spot at catchTime (= t1), computed from his pose THEN (lead pass)
      // (2026-11-20) a hand-off into a chest-POCKET hold ends in that pocket (heldPos), where the receiver's hands grip it
      const toPocket = cur.style === 'handoff' && play.ball.some((e) => e.type === 'hold' && e.player === cur.to && !!e.pocket && Math.abs(e.from - cur.t1) < 1e-6);
      const rxHold = toPocket ? play.ball.find((e): e is Extract<BallEvent, {type: 'hold'}> => e.type === 'hold' && e.player === cur.to && !!e.pocket && Math.abs(e.from - cur.t1) < 1e-6) : undefined;
      // the target MOVES with the receiver (his pocket at t, not at t1): at the contact the ball already travels with him
      const b1 = rxHold ? pocketSpot(play, rxHold, t) : cur.style === 'handoff' || !catchV2(play) ? smoothHand(play, cur.to, cur.t1) : catchSpot(play, cur.to, cur.t1, [a0[0], a0[1]]);
      void a;
      const x = a0[0] + (b1[0] - a0[0]) * u;
      const y = a0[1] + (b1[1] - a0[1]) * u;
      let z: number;
      if (cur.style === 'bounce' && cur.ballistic) {
        // (2026-11-27, IQ 02) physical bounce pass: two gravity parabolas, release -> floor (ball radius) -> catch, the
        // floor contact placed so that the vertical speed after the bounce is 0.78 x the speed before it (hardwood COR)
        z = ballisticBounceZ(u, cur.t1 - cur.t0, a0[2], b1[2]);
      } else if (cur.style === 'bounce') {
        // straight down to a bounce at 62 % of the way, then up into the hands
        const k = 0.62;
        z = u < k ? a0[2] * (1 - u / k) ** 1.15 + 0.12 * (u / k) : 0.12 + (b1[2] - 0.12) * Math.sin(((u - k) / (1 - k)) * Math.PI * 0.5);
      } else if (cur.style === 'overhead') {
        // continuous from wherever the ball is at the release (above the head when the pass was loaded,
        // 2026-11-13; the old fixed 2.1 m start teleported the ball up out of a dribble), arcing to ~2.4 m
        const z0 = a0[2];
        z = cur.ballistic ? z0 + (b1[2] - z0) * u + 0.5 * 9.81 * (cur.t1 - cur.t0) ** 2 * u * (1 - u)
          : z0 + (b1[2] - z0) * u + Math.max(0.25, (cur.arc ?? 2.4) - (z0 + b1[2]) / 2) * Math.sin(Math.PI * u);
      } else if (cur.style === 'handoff') {
        // 2026-11-15 dribble hand-off: the ball never flies. It goes hand to hand at hip height along the
        // straight line between the passer's hand at t0 and the receiver's hand at t1 (eased, no arc), so both
        // pairs of hands meet the same ball (rig.ts keeps the passer's hands on it until the release)
        const e = u * u * (3 - 2 * u);
        return {pos: [a0[0] + (b1[0] - a0[0]) * e, a0[1] + (b1[1] - a0[1]) * e, a0[2] + (b1[2] - a0[2]) * e - 0.06 * Math.sin(Math.PI * u)], inFlight: 'pass', event: cur, progress: u};
      } else {
        z = a0[2] + (b1[2] - a0[2]) * u + (cur.ballistic ? 0.5 * 9.81 * (cur.t1 - cur.t0) ** 2 * u * (1 - u) : 0.35 * Math.sin(Math.PI * u));
      }
      return {pos: [x, y, z], inFlight: 'pass', event: cur, progress: u};
    }
    if (cur.type === 'reb') {
      // (Lab rebchain, opt-in) chained bake: the simulated free ball, ending in the rebounder's hands at t1
      if (cur.path?.length) return {pos: bakedAt(cur.path, t - cur.t0), inFlight: 'shot', event: cur, progress: Math.min(1, Math.max(0, (t - cur.t0) / Math.max(1e-3, cur.t1 - cur.t0)))};
      // (2026-12-04, Rebound IQ) off the ring under gravity into the rebounder's hands (engine fallback path)
      const sh = [...ev].reverse().find((e): e is Extract<BallEvent, {type: 'shot'}> => e.type === 'shot' && e.t1 <= cur.t0 + 1e-6);
      const P0: V3 = sh ? missHitOf(play, sh) : [RIM[0], RIM[1], RIM[2] + 0.13];
      const q = ps[cur.player];
      const P1: V3 = cur.to ?? [q.pos[0] + Math.cos(q.facing) * 0.2, q.pos[1] + Math.sin(q.facing) * 0.2, 2.75];
      const T = Math.max(1e-3, cur.t1 - cur.t0), tau = Math.min(T, Math.max(0, t - cur.t0));
      const w = tau / T;
      return {pos: [P0[0] + (P1[0] - P0[0]) * w, P0[1] + (P1[1] - P0[1]) * w, P0[2] + (P1[2] - P0[2]) * w + 0.5 * 9.81 * tau * (T - tau)], inFlight: 'shot', event: cur, progress: w};
    }
    // (opt-in) dunk: from the hand over the ring straight down through it, no arc
    if (cur.type === 'layup' && cur.dunk) {
      const d0 = dunkR0(play, cur.player, cur.t0);
      const h = 1 - (1 - u) ** 3, e = u * u;
      return {pos: [d0[0] + (RIM[0] - d0[0]) * h, d0[1] + (RIM[1] - d0[1]) * h, d0[2] + (RIM[2] - DUNK_DZ - d0[2]) * e], inFlight: 'layup', event: cur, progress: u};
    }
    // shot or layup: release above the head, parabola into the rim
    const r0 = release(stateOf(play, cur.player, cur.t0), cur.type);
    const apex = cur.type === 'shot' ? 4.75 : 3.45;
    const aim: V3 = cur.make === false ? missHit(r0, (cur as {hit?: number}).hit ?? 0.2, (cur as {hitLat?: number}).hitLat ?? 0).hit : [RIM[0], RIM[1], RIM[2] + 0.05];
    const x = r0[0] + (aim[0] - r0[0]) * u;
    const y = r0[1] + (aim[1] - r0[1]) * u;
    // quadratic through r0 (u=0), apex-ish (u~0.55), rim (u=1)
    const zLin = r0[2] + (aim[2] - r0[2]) * u;
    // (Lab shotarc, opt-in play.shotArc 'gravity') true gravity parabola with the same end points and flight time
    if (gravityShot(play, cur)) { const T = cur.t1 - cur.t0, tau = u * T; return {pos: [x, y, zLin + 0.5 * SHOT_G * tau * (T - tau)], inFlight: cur.type, event: cur, progress: u}; }
    const bump = (apex - (r0[2] + RIM[2]) / 2) * 4 * u * (1 - u);
    return {pos: [x, y, zLin + bump], inFlight: cur.type, event: cur, progress: u};
  }
  // between events: after a made basket the ball drops through the net and bounces under it
  const done = [...ev].reverse().find((e) => (e.type === 'hold' ? e.to : e.t1) <= t);
  if (done && (done.type === 'shot' || done.type === 'layup') && done.make === false) {
    const mp = done.type === 'shot' ? done.missPath : undefined;
    if (mp && mp.length) return {pos: bakedAt(mp, t - done.t1), event: done};
    const r0 = release(stateOf(play, done.player, done.t0), done.type);
    return {pos: missPos(r0, done.type === 'shot' ? done.side ?? 1 : 1, t - done.t1, (done as {hit?: number}).hit ?? 0.2), event: done};
  }
  if (done && done.type === 'layup' && done.dunk) {
    // (opt-in) dunk: leaves the net with the push's downward speed (braked by the net), drops and bounces under the rim
    // the push carries the ball AWAY from the dunker (his run direction): it drifts on under the board, never back
    // into the landing dunker's legs
    const dt = t - done.t1;
    const q = posAt(play.tracks[done.player], done.t0);
    const dx = RIM[0] - q[0], dy = RIM[1] - q[1], n = Math.max(1e-6, Math.hypot(dx, dy));
    const ux = dx / n, uy = dy / n;
    const z0 = RIM[2] - DUNK_DZ, v0 = -2.4, vh = 0.55;
    const fall = z0 + v0 * dt - 0.5 * 9.8 * dt * dt;
    const tb = (v0 + Math.sqrt(v0 * v0 + 2 * 9.8 * (z0 - 0.12))) / 9.8;
    const h = Math.max(0, vh * 0.4 * Math.min(dt, tb) + vh * Math.max(0, dt - tb));
    if (fall > 0.12) return {pos: [RIM[0] + ux * h, RIM[1] + uy * h, fall], event: done};
    const after = dt - tb;
    const bounce = 0.12 + Math.max(0, 1.9 * Math.abs(Math.sin(after * 3.0)) * Math.exp(-after * 2.0));
    return {pos: [RIM[0] + ux * h, Math.max(0.35, RIM[1] + uy * h), bounce], event: done};
  }
  if (done && (done.type === 'shot' || done.type === 'layup')) {
    const dt = t - done.t1;
    // V2: the ball leaves the rim with the arc's own downward speed, braked by the net (no stop-and-drop jump)
    const r0 = release(stateOf(play, done.player, done.t0), done.type);
    const apex = done.type === 'shot' ? 4.75 : 3.45;
    const vArc = gravityShot(play, done) ? (RIM[2] + 0.05 - r0[2]) / (done.t1 - done.t0) - 0.5 * SHOT_G * (done.t1 - done.t0)
      : (RIM[2] + 0.05 - r0[2] - 4 * (apex - (r0[2] + RIM[2]) / 2)) / (done.t1 - done.t0);
    const v0 = 0.35 * Math.min(0, vArc);
    const z0 = RIM[2] + 0.05;
    const drift = RIM[1] + 0.05 * Math.min(1, dt / 0.15);
    const fall = z0 + v0 * dt - 0.5 * 9.8 * dt * dt;
    if (fall > 0.12) return {pos: [RIM[0], drift, fall], event: done};
    const tb = (v0 + Math.sqrt(v0 * v0 + 2 * 9.8 * (z0 - 0.12))) / 9.8;
    const after = dt - tb;
    const bounce = 0.12 + Math.max(0, 1.6 * Math.abs(Math.sin(after * 3.2)) * Math.exp(-after * 2.2));
    return {pos: [RIM[0], RIM[1] + 0.05 + after * 0.4, bounce], event: done};
  }
  if (done && done.type === 'hold') return {pos: smoothHand(play, done.player, t), holder: done.player};
  if (done && done.type === 'pass') return {pos: smoothHand(play, done.to, t), holder: done.to};
  const first = ev[0];
  const holder = first.type === 'hold' ? first.player : first.type === 'pass' ? first.from : first.player;
  return {pos: hand(ps[holder]), holder};
};

const stateCache = new Map<string, PlayerState>();

export const stateOf = (play: Play, id: string, t: number): PlayerState => {
  // (2026-11-21, zone 2-3) 6 decimals: a frame time (10/30 = 0.333333) and an event time written to 4 decimals
  // (0.3333) shared one cache key, so the passer's pose AFTER the release was reused as his pose AT the release
  // (the ball jumped ~0.45 m on the release frame)
  const key = `${play.id}|${id}|${t.toFixed(6)}`;
  const hit = stateCache.get(key);
  if (hit) return hit;
  const spec = play.players.find((p) => p.id === id)!;
  const wp = play.tracks[id];
  const pos = posAt(wp, t);
  const vel = velAt(wp, t);
  const speed = Math.hypot(vel[0], vel[1]);
  // facing: direction of travel when moving, otherwise toward the ball holder (offence) or the man guarded
  let facing: number;
  const look = (q: V2) => Math.atan2(q[1] - pos[1], q[0] - pos[0]);
  // the ball handler himself faces the basket (looking at "the ball holder" = his own spot gave atan2(0,0) = +x)
  const bh = spec.team === 'O' ? ballHolderPos(play, t) : undefined;
  const ownBall = bh !== undefined && Math.hypot(bh[0] - pos[0], bh[1] - pos[1]) < 0.05;
  // ...unless he is about to pass: then he squares up to the receiver
  const nextPass = ownBall ? (play.ball.find((e) => e.type === 'pass' && e.from === id && e.t0 >= t - 0.05 && e.t0 - t < 0.8) as Extract<BallEvent, {type: 'pass'}> | undefined) : undefined;
  // 2026-11-15: the square-up to the receiver is eased in over 0.4 s (it used to snap at t0 - 0.8 s, which moved
  // the held ball 8 cm in one 240 Hz step through the smoothed hand = a 20 m/s jump)
  const baseLook = look(spec.team === 'O' && bh && !ownBall ? bh : FIBA.basket);
  let rest: number;
  if (spec.team === 'X' && spec.guards) rest = look(posAt(play.tracks[spec.guards], t));
  else if (nextPass) {
    let k = Math.max(0, Math.min(1, (0.8 - (nextPass.t0 - t)) / 0.4));
    // (2026-11-19) a player who has JUST caught the ball turns to his next receiver over 0.3 s from the catch: the
    // ownership flip used to snap the facing (baseLook -> blended look) on the catch frame, a jump of the hand spot
    // (the held ball moved 10-13 cm in 1/120 s) and a ~1000 deg/s body turn of the high-post passer in Blind Pig
    const hs = (play.ball.find((e) => e.type === 'hold' && e.player === id && t >= e.from && t <= e.to) as Extract<BallEvent, {type: 'hold'}> | undefined)?.from;
    if (hs !== undefined && catchV2(play)) k *= Math.max(0, Math.min(1, (t - hs) / 0.3));
    rest = blendAngle(baseLook, look(posAt(play.tracks[nextPass.to], nextPass.t1)), k * k * (3 - 2 * k));
  } else rest = baseLook;
  if (speed > 0.6) {
    const mv = Math.atan2(vel[1], vel[0]);
    const w = Math.min(1, (speed - 0.6) / 1.4);
    facing = blendAngle(rest, mv, w);
  } else facing = rest;
  // a receiver squares up to the passer while the ball is on its way (V2: the ball arrives in the hands he offers)
  const inc = play.ball.find((e) => e.type === 'pass' && e.to === id && t >= e.t1 - 0.55 && t <= e.t1 + 0.4) as Extract<BallEvent, {type: 'pass'}> | undefined;
  if (inc && (play as {squareUp?: boolean}).squareUp) {
    const ss = (x: number) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
    const wq = Math.min(ss((t - (inc.t1 - 0.55)) / 0.3), 1 - ss((t - (inc.t1 + 0.05)) / 0.35));
    // the turn toward a passer BEHIND the receiver is ~180 deg: its direction is fixed once per catch (the side the
    // passer is on relative to the receiver's run into the catch), else it flips sides frame to frame
    const pa = posAt(play.tracks[id], Math.max(0, inc.t1 - 0.55)), pb = posAt(play.tracks[id], inc.t1);
    const pp = posAt(play.tracks[inc.from], inc.t0);
    const side = Math.sign((pb[0] - pa[0]) * (pp[1] - pb[1]) - (pb[1] - pa[1]) * (pp[0] - pb[0])) || 1;
    // shot-ready catch (2026-12-09, E2AL-003 V2, opt-in `play.shotReady`): a catch-and-shoot receiver (his hold after this
    // pass ends in a shot) meets the ball with his feet and chest already turned to the rim, opening only to the passer
    // (80 % rim, 20 % passer). Without it the pop shooter caught square to the passer / with his back to the rim and
    // turned while rising (owner review, 2:26).
    let toP = look(pp);
    if ((play as {shotReady?: boolean}).shotReady) {
      const i = play.ball.indexOf(inc);
      let j = i + 1;
      while (j < play.ball.length && play.ball[j].type === 'hold' && (play.ball[j] as {player?: string}).player === id && !(play.ball[j] as {dribble?: boolean}).dribble) j++;
      const nx = play.ball[j];
      if (j > i + 1 && nx && nx.type === 'shot' && nx.player === id) toP = blendAngle(look(FIBA.basket), toP, 0.2);
    }
    facing = catchV2(play) ? facing + (catchFacing(facing, toP, speed, side) - facing) * wq : blendAngle(facing, toP, wq);
  }
  const st: PlayerState = {spec, pos, vel, speed, facing, stride: distAt(wp, t)};
  if (stateCache.size > 20000) stateCache.clear();
  stateCache.set(key, st);
  return st;
};

const ballHolderPos = (play: Play, t: number): V2 | undefined => {
  const e = play.ball.find((x) => x.type === 'hold' && t >= x.from && t <= x.to) as Extract<BallEvent, {type: 'hold'}> | undefined;
  return e ? posAt(play.tracks[e.player], t) : undefined;
};

/** catch frame of a receiver (2026-11-19, Blind Pig catch fix). A receiver standing still squares up to the passer.
 *  A receiver on the move (a cutter catching in stride) keeps his hips on his run line and only OPENS toward the
 *  passer, at most CATCH_OPEN rad when he runs >= 2.2 m/s (the rig's sprint threshold: above it rig.ts points the
 *  body where it runs). Before this fix the facing swung up to ~130 deg toward a passer behind the cutter while the
 *  rendered body kept running forward, so the catch / hold point (hand(), built from this facing) sat BEHIND the
 *  torso: arms reaching back and the ball crossing the trunk into the gather (Blind Pig V1, 0:18.8).
 *  `run` is the facing before the square-up (= direction of travel when moving), `toPasser` the look at the passer. */
export const CATCH_OPEN = 0.55;
export const catchFacing = (run: number, toPasser: number, speed: number, side?: number): number => {
  const k = Math.max(0, Math.min(1, (speed - 0.6) / 1.6)); // 0 standing -> 1 at >= 2.2 m/s
  const maxOpen = Math.PI * (1 - k) + CATCH_OPEN * k;
  let d = toPasser - run;
  while (d > Math.PI) d -= 2 * Math.PI;
  while (d < -Math.PI) d += 2 * Math.PI;
  // turn on the given side (+1 left / -1 right) when the passer is more than ~120 deg away (no side flip near 180)
  if (side && Math.abs(d) > 2.1 && Math.sign(d) !== side) d += side * 2 * Math.PI;
  return run + Math.max(-maxOpen, Math.min(maxOpen, d));
};

export const blendAngle = (a: number, b: number, w: number) => {
  let d = b - a;
  while (d > Math.PI) d -= 2 * Math.PI;
  while (d < -Math.PI) d += 2 * Math.PI;
  return a + d * w;
};

export const sample = (play: Play, t: number): Frame => {
  const tt = Math.max(0, Math.min(play.duration, t));
  const players: Record<string, PlayerState> = {};
  play.players.forEach((p) => (players[p.id] = stateOf(play, p.id, tt)));
  return {t: tt, players, ball: ballAt(play, tt, players)};
};

/** route of a player between two play times, as floor points (for animated arrows) */
export const routeOf = (play: Play, id: string, t0: number, t1: number, step = 1 / 20): V2[] => {
  const out: V2[] = [];
  for (let t = t0; t < t1; t += step) out.push(posAt(play.tracks[id], t));
  out.push(posAt(play.tracks[id], t1));
  return out;
};

export const mark = (play: Play, m: string | number): number => {
  if (typeof m === 'number') return m;
  const v = play.marks[m];
  if (v === undefined) throw new Error(`play ${play.id}: unknown mark "${m}"`);
  return v;
};
