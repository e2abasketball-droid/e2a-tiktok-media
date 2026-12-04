// E2A Football — FOOTBALL MOTION SYSTEM v1 (FB body orientation production, 2026-12-04).
// Pure functions (no React, no three.js): used by the renderer AND by the QC (football/qa/qc_motion_bo.mjs), so the
// numbers that are checked are the numbers that are drawn.
//
// Modules in this file
//   Tactical scene      Scenario = actors with authored pelvis path, pelvis yaw (BODY ORIENTATION), torso offset,
//                       head targets (SCANNING), crouch (defensive stance) + ball contact events
//   Ball interaction    the ball only moves between CONTACT EVENTS: it rolls from contact to contact with constant
//                       grass deceleration; its direction changes only at a contact, never before
//   Locomotion          feet are PLANTED on the grass (world positions) and only move during a swing; steps are
//                       generated from the pelvis path (cadence from speed) and from orientation changes
//                       (adjusting steps); contacts force a support step beside the ball and a swing of the
//                       contact foot through the exact contact point -> no foot sliding by construction
//   Skeleton            two-bone leg IK (thigh 0.44, shin 0.43), knees towards the toes, pelvis lowered when a
//                       planted foot would over-stretch the leg; torso lean from speed/acceleration/crouch; arms
//                       counter-swing from the real foot positions; head yaw clamped to +-80 deg of the torso
//
// Units: metres, seconds, pitch frame (x = attack direction, y = left when facing +x, z up). Angles in radians
// internally; scenario keys are authored in degrees (0 = +x, 90 = +y).

export type V2 = [number, number];
export type V3 = [number, number, number];
export type Foot = 'L' | 'R';

export const BALL_R = 0.11;
export const LEG = {thigh: 0.44, shin: 0.43, ankle: 0.085, hipW: 0.1};
export const HIP_H = 0.93;
export const FOOT = {heel: 0.07, toe: 0.2, width: 0.095, height: 0.075}; // boot box relative to the ankle
const GRASS_DECEL = 1.0; // m/s^2, rolling resistance used for every pass/touch (documented in the QC report)

const D2R = Math.PI / 180;
export const clamp = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x));
export const smooth = (x: number) => {
  const u = clamp(x, 0, 1);
  return u * u * (3 - 2 * u);
};
export const wrap = (a: number) => {
  while (a > Math.PI) a -= 2 * Math.PI;
  while (a < -Math.PI) a += 2 * Math.PI;
  return a;
};
const add = (a: V2, b: V2): V2 => [a[0] + b[0], a[1] + b[1]];
const sub = (a: V2, b: V2): V2 => [a[0] - b[0], a[1] - b[1]];
const mul = (a: V2, k: number): V2 => [a[0] * k, a[1] * k];
const len = (a: V2) => Math.hypot(a[0], a[1]);
const dirv = (ang: number): V2 => [Math.cos(ang), Math.sin(ang)];
const leftOf = (ang: number): V2 => [-Math.sin(ang), Math.cos(ang)];
const lerp2 = (a: V2, b: V2, u: number): V2 => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u];

// ------------------------------------------------------------------ scenario types
export type PathKey = [number, number, number]; // t, x, y (pelvis ground position)
export type AngKey = [number, number]; // t, deg
export type HeadKey = {t: number; look: 'ball' | string | number; dt?: number}; // ball, actor id, or absolute deg
export type Contact = {
  t: number;
  by: string;
  foot: Foot;
  kind: 'pass' | 'receive' | 'touch';
  at: V2; // ball centre (ground projection) at the contact
  /** direction the ball leaves in (deg). For a 'receive' the inside of the foot faces between the incoming ball
   *  and this direction (cushion + orientation). */
  out: number;
  surface?: 'inside' | 'outside' | 'laces';
  note?: string;
};
export type Actor = {
  id: string;
  team: 'navy' | 'white';
  number: number;
  role: string;
  path: PathKey[];
  yaw: AngKey[]; // pelvis yaw (body orientation)
  torso?: AngKey[]; // torso yaw offset from the pelvis
  head?: HeadKey[];
  crouch?: AngKey[]; // [t, metres the pelvis drops] (defensive / receiving stance)
  arms?: AngKey[]; // [t, 0..1] balance/guard arms (abduction)
  skin: number;
};
export type Scenario = {
  id: string;
  title: string;
  duration: number;
  actors: Actor[];
  ballStart: V2;
  contacts: Contact[];
  /** speed (m/s) of the ball after the last contact if it is not stopped by another contact */
  lastSpeed?: number;
};

// ------------------------------------------------------------------ interpolation
/** cubic Hermite through time keys with Catmull-Rom (time-scaled) tangents; held before/after */
const hermiteAt = (keys: PathKey[], t: number): V2 => {
  const n = keys.length;
  if (t <= keys[0][0]) return [keys[0][1], keys[0][2]];
  if (t >= keys[n - 1][0]) {
    // keep moving with the last segment's velocity (the clip may end mid-run)
    const l = keys[n - 1];
    const q = keys[n - 2];
    const k = n > 1 ? (t - l[0]) / (l[0] - q[0]) : 0;
    return [l[1] + (l[1] - q[1]) * k, l[2] + (l[2] - q[2]) * k];
  }
  let i = 0;
  while (i < n - 2 && t > keys[i + 1][0]) i++;
  const k0 = keys[Math.max(0, i - 1)];
  const k1 = keys[i];
  const k2 = keys[i + 1];
  const k3 = keys[Math.min(n - 1, i + 2)];
  const h = k2[0] - k1[0];
  const u = (t - k1[0]) / h;
  const tan = (a: PathKey, b: PathKey, c: PathKey, j: number) => {
    // zero tangent at the ends and at a hold (two equal keys)
    if (a === b || b === c) return 0;
    if (Math.hypot(c[1] - a[1], c[2] - a[2]) < 1e-6) return 0;
    if (Math.hypot(b[1] - a[1], b[2] - a[2]) < 1e-6 || Math.hypot(c[1] - b[1], c[2] - b[2]) < 1e-6) return 0;
    return ((c[j] - a[j]) / (c[0] - a[0])) * h;
  };
  const out: V2 = [0, 0];
  for (const j of [1, 2]) {
    const m1 = i === 0 ? 0 : tan(k0, k1, k2, j);
    const m2 = i + 2 > n - 1 ? k2[j] - k1[j] : tan(k1, k2, k3, j);
    const p1 = k1[j];
    const p2 = k2[j];
    // hold segments stay exactly still
    const still = Math.abs(k2[1] - k1[1]) + Math.abs(k2[2] - k1[2]) < 1e-6;
    out[j - 1] = still ? p1 : (2 * u ** 3 - 3 * u ** 2 + 1) * p1 + (u ** 3 - 2 * u ** 2 + u) * m1 + (-2 * u ** 3 + 3 * u ** 2) * p2 + (u ** 3 - u ** 2) * m2;
  }
  return out;
};
/** the pelvis path actually used: Hermite through the keys, then smoothed in time with a Gaussian (sigma 0.12 s)
 *  so that starts, stops and turns have human accelerations (contacts are enforced on the FEET, not the pelvis) */
const SIG = 0.12;
const tables = new WeakMap<PathKey[], {t0: number; dt: number; xs: Float64Array; ys: Float64Array}>();
const table = (keys: PathKey[]) => {
  let tb = tables.get(keys);
  if (tb) return tb;
  const dt = 1 / 240;
  const t0 = keys[0][0] - 1;
  const n = Math.ceil((keys[keys.length - 1][0] + 1 - t0) / dt) + 1;
  const rx = new Float64Array(n);
  const ry = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    const p = hermiteAt(keys, t0 + i * dt);
    rx[i] = p[0];
    ry[i] = p[1];
  }
  const r = Math.ceil((3 * SIG) / dt);
  const w: number[] = [];
  let ws = 0;
  for (let j = -r; j <= r; j++) {
    const v = Math.exp(-0.5 * ((j * dt) / SIG) ** 2);
    w.push(v);
    ws += v;
  }
  const xs = new Float64Array(n);
  const ys = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    let sx = 0;
    let sy = 0;
    for (let j = -r; j <= r; j++) {
      const k = clamp(i + j, 0, n - 1);
      sx += rx[k] * w[j + r];
      sy += ry[k] * w[j + r];
    }
    xs[i] = sx / ws;
    ys[i] = sy / ws;
  }
  tb = {t0, dt, xs, ys};
  tables.set(keys, tb);
  return tb;
};
export const pathAt = (keys: PathKey[], t: number): V2 => {
  const tb = table(keys);
  const f = clamp((t - tb.t0) / tb.dt, 0, tb.xs.length - 1.000001);
  const i = Math.floor(f);
  const u = f - i;
  return [tb.xs[i] + (tb.xs[i + 1] - tb.xs[i]) * u, tb.ys[i] + (tb.ys[i + 1] - tb.ys[i]) * u];
};
export const velAt = (keys: PathKey[], t: number, h = 1 / 120): V2 => mul(sub(pathAt(keys, t + h), pathAt(keys, t - h)), 1 / (2 * h));

/** eased angle keys (deg in, rad out), shortest way between keys */
export const angAt = (keys: AngKey[] | undefined, t: number, def = 0): number => {
  if (!keys || !keys.length) return def * D2R;
  if (t <= keys[0][0]) return keys[0][1] * D2R;
  for (let i = 0; i < keys.length - 1; i++) {
    const [a, va] = keys[i];
    const [b, vb] = keys[i + 1];
    if (t <= b) {
      const d = wrap((vb - va) * D2R);
      return va * D2R + d * smooth((t - a) / Math.max(1e-6, b - a));
    }
  }
  return keys[keys.length - 1][1] * D2R;
};
/** eased scalar keys */
export const valAt = (keys: AngKey[] | undefined, t: number, def = 0): number => {
  if (!keys || !keys.length) return def;
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [a, va] = keys[i];
    const [b, vb] = keys[i + 1];
    if (t <= b) return va + (vb - va) * smooth((t - a) / Math.max(1e-6, b - a));
  }
  return keys[keys.length - 1][1];
};

// ------------------------------------------------------------------ ball
export type BallSeg = {t0: number; t1: number; p0: V2; dir: number; v0: number; a: number; d: number; by?: string; kind?: string};
export type BallState = {pos: V3; vel: V2; speed: number; q: [number, number, number, number]};

/** ball segments from the contact events: constant deceleration between consecutive contacts */
export const ballSegments = (sc: Scenario): BallSeg[] => {
  const cs = [...sc.contacts].sort((a, b) => a.t - b.t);
  const segs: BallSeg[] = [];
  let p = sc.ballStart;
  let t = 0;
  for (let i = 0; i < cs.length; i++) {
    const c = cs[i];
    // before a contact the ball must already be where the contact happens
    if (len(sub(c.at, p)) > 1e-3 && i === 0) p = c.at;
    if (i === 0 && c.t > 0) segs.push({t0: 0, t1: c.t, p0: p, dir: 0, v0: 0, a: 0, d: 0});
    const next = cs[i + 1];
    if (next) {
      const D = len(sub(next.at, c.at));
      const T = next.t - c.t;
      // v0 = D/T + aT/2 with a = grass deceleration; if the ball would stop before the next contact, the
      // deceleration is reduced so that it arrives exactly with v = 0 (a soft touch that the player catches up)
      let a = GRASS_DECEL;
      if (D / T - (a * T) / 2 < 0) a = (2 * D) / (T * T);
      const v0 = D / T + (a * T) / 2;
      const dir = Math.atan2(next.at[1] - c.at[1], next.at[0] - c.at[0]);
      segs.push({t0: c.t, t1: next.t, p0: c.at, dir, v0, a, d: D, by: c.by, kind: c.kind});
      p = next.at;
      t = next.t;
    } else {
      const v0 = sc.lastSpeed ?? 0;
      const T = v0 / GRASS_DECEL;
      segs.push({t0: c.t, t1: c.t + Math.max(T, 0.001), p0: c.at, dir: c.out * D2R, v0, a: GRASS_DECEL, d: (v0 * T) / 2, by: c.by, kind: c.kind});
      t = c.t + T;
    }
  }
  if (!cs.length) segs.push({t0: 0, t1: 1e9, p0: p, dir: 0, v0: 0, a: 0, d: 0});
  return segs;
};

const segPos = (s: BallSeg, t: number): {p: V2; v: number; dist: number} => {
  const tt = clamp(t, s.t0, s.t1) - s.t0;
  const v = Math.max(0, s.v0 - s.a * tt);
  const dist = s.v0 * tt - 0.5 * s.a * tt * tt;
  const dd = Math.min(dist, s.d > 0 ? s.d : dist);
  return {p: add(s.p0, mul(dirv(s.dir), dd)), v: t > s.t1 ? 0 : v, dist: dd};
};

/** ball centre at t + rolling rotation (quaternion, three.js frame) integrated from the travelled distance */
export const makeBall = (sc: Scenario) => {
  const segs = ballSegments(sc);
  // cumulative rolling quaternion at each segment start
  const qs: [number, number, number, number][] = [];
  let q: [number, number, number, number] = [0, 0, 0, 1];
  const qmul = (a: number[], b: number[]): [number, number, number, number] => [
    a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1],
    a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
    a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3],
    a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2],
  ];
  // rolling along pitch direction d: axis = z x d (pitch) -> three.js frame (x, y-up, -z)
  const roll = (dir: number, dist: number): [number, number, number, number] => {
    const ang = dist / BALL_R;
    const ax: V3 = [-Math.sin(dir), Math.cos(dir), 0]; // pitch frame
    const a3: V3 = [ax[0], ax[2], -ax[1]];
    const s = Math.sin(ang / 2);
    return [a3[0] * s, a3[1] * s, a3[2] * s, Math.cos(ang / 2)];
  };
  for (const s of segs) {
    qs.push(q);
    const e = segPos(s, s.t1);
    q = qmul(roll(s.dir, e.dist), q);
  }
  return (t: number): BallState => {
    let i = 0;
    while (i < segs.length - 1 && t >= segs[i + 1].t0) i++;
    const s = segs[i];
    const e = segPos(s, t);
    const qq = qmul(roll(s.dir, e.dist), qs[i]);
    return {pos: [e.p[0], e.p[1], BALL_R], vel: mul(dirv(s.dir), e.v), speed: e.v, q: qq};
  };
};

// ------------------------------------------------------------------ footsteps
export type Plant = {pos: V2; yaw: number};
export type Step = {
  foot: Foot;
  t0: number; // lift
  t1: number; // land
  from: Plant;
  to: Plant;
  via?: {t: number; pos: V2; yaw: number; h: number; back?: V2; n?: number; line?: V2; side?: V2; bulge?: number}; // contact point the swing passes through (n: face normal, line: ball's new direction)
  forced?: string; // contact id
  h: number; // arc height
};
const SIDE = {L: 1, R: -1} as const;

const medialYaw = (foot: Foot, normalAng: number) => (foot === 'R' ? normalAng - Math.PI / 2 : normalAng + Math.PI / 2);
/** ankle ground position that puts the inside (or outside) of the boot against the ball */
export const contactFoot = (c: Contact, inDir: number | null): {ankle: V2; yaw: number; normal: number} => {
  const out = c.out * D2R;
  // the boot face meets the ball along `normal` (points from the foot to the ball centre)
  let normal = out;
  if (c.kind === 'receive' && inDir !== null) {
    // cushion: the face points half-way between "against the incoming ball" and the new direction
    const against = inDir + Math.PI;
    const d = wrap(out - against);
    normal = against + d * 0.62;
  }
  const surf = c.surface ?? 'inside';
  const yaw = surf === 'inside' ? medialYaw(c.foot, normal) : surf === 'outside' ? medialYaw(c.foot === 'R' ? 'L' : 'R', normal) : normal;
  // ball centre at height R, boot face contact at ~0.05 m: horizontal gap ball-centre -> face = sqrt(R^2-0.06^2)
  const gap = surf === 'laces' ? FOOT.toe + BALL_R * 0.97 : Math.sqrt(BALL_R * BALL_R - 0.06 * 0.06) + FOOT.width / 2 + 0.017;
  const fwd = dirv(yaw);
  const ankle = surf === 'laces' ? sub(c.at, mul(dirv(normal), gap)) : sub(sub(c.at, mul(dirv(normal), gap)), mul(fwd, 0.065));
  return {ankle, yaw, normal};
};

export type ActorMotion = {
  actor: Actor;
  steps: Step[];
  footAt: (foot: Foot, t: number) => {pos: V3; yaw: number; pitch: number; planted: boolean};
  swingPhase: (foot: Foot, t: number) => number; // 0 when planted, 0..1 through a swing
};

const stepTime = (v: number) => (v < 0.5 ? 0.42 : clamp(0.5 - 0.034 * v, 0.27, 0.46));
// stance: walking ~0.6 s; running limited by leg geometry (the body may travel ~0.75 m over a planted foot)
const stanceDur = (v: number) => clamp(Math.min(0.62 - 0.075 * v, 0.75 / Math.max(v, 0.1)), 0.12, 0.62);
const landLead = (v: number) => Math.min(0.3, (v * stanceDur(v)) / 2);
const swingDur = (v: number) => (v < 0.5 ? 0.3 : clamp(2 * stepTime(v) - stanceDur(v), 0.26, 0.46));
const halfW = 0.12;

export const planActor = (sc: Scenario, a: Actor, ball: (t: number) => BallState): ActorMotion => {
  const P = (t: number) => pathAt(a.path, t);
  const Y = (t: number) => angAt(a.yaw, t);
  const V = (t: number) => velAt(a.path, t);
  const toeOut = 7 * D2R;
  const ideal = (f: Foot, t: number, lead: number): Plant => {
    const y = Y(t);
    const p = add(add(P(t), mul(V(t), lead)), mul(leftOf(y), SIDE[f] * halfW));
    return {pos: p, yaw: y - SIDE[f] * toeOut};
  };
  // forced steps from contacts
  const forced: Step[] = [];
  const cs = [...sc.contacts].sort((x, y) => x.t - y.t);
  cs.forEach((c, ci) => {
    if (c.by !== a.id) return;
    const prev = cs[ci - 1];
    const inDir = prev ? Math.atan2(c.at[1] - prev.at[1], c.at[0] - prev.at[0]) : null;
    const cf = contactFoot(c, inDir);
    const sup: Foot = c.foot === 'R' ? 'L' : 'R';
    const outD = c.out * D2R;
    // support foot planted beside the ball, toes towards the action, a little behind it
    const faceD = c.kind === 'receive' ? Y(c.t) : outD;
    const supPos = add(add(c.at, mul(leftOf(faceD), SIDE[sup] * 0.27)), mul(dirv(faceD), c.kind === 'pass' ? -0.1 : -0.14));
    const vNow = len(V(c.t));
    const sw = c.kind === 'pass' ? 0.36 : c.kind === 'receive' ? 0.32 : clamp(0.3 - 0.015 * vNow, 0.2, 0.3);
    forced.push({foot: sup, t0: c.t - 0.06 - (c.kind === 'touch' ? swingDur(vNow) : sw), t1: c.t - 0.06, from: {pos: [0, 0], yaw: 0}, to: {pos: supPos, yaw: faceD - SIDE[sup] * toeOut}, forced: `${ci}s`, h: 0.07});
    // contact swing: (back-swing) -> contact point -> follow-through landing
    const follow = c.kind === 'pass' ? 0.42 : c.kind === 'touch' ? 0.34 + 0.05 * vNow : 0.2;
    const landYaw = c.kind === 'receive' ? Y(c.t + 0.2) - SIDE[c.foot] * toeOut : outD - SIDE[c.foot] * toeOut * 2;
    const swT = swingDur(vNow);
    const lift = c.t - (c.kind === 'pass' ? 0.3 : c.kind === 'receive' ? 0.26 : Math.max(0.2, swT * 0.6));
    const land = c.t + (c.kind === 'pass' ? 0.2 : c.kind === 'receive' ? (len(V(c.t + 0.22)) > 0.8 ? 0.22 : 0.14) : Math.max(0.12, swT * 0.4));
    // follow-through lands beside the ball's new line, never on it; when running it lands where the next stride needs it
    let landPos = add(add(cf.ankle, mul(dirv(outD), follow)), mul(dirv(cf.normal), -0.13));
    const vLand = len(V(land));
    if (vLand > 0.8) landPos = ideal(c.foot, land, landLead(vLand) / vLand).pos;
    {
      // keep >= 0.24 m from the ball's line
      const bl = dirv(outD);
      const rel = sub(landPos, c.at);
      const along = rel[0] * bl[0] + rel[1] * bl[1];
      const lat = sub(rel, mul(bl, along));
      // the kicking foot stays on its own side of the ball's line (opposite the face normal): it never crosses the ball
      const nn = mul(dirv(cf.normal), -1);
      let sideV = sub(nn, mul(bl, nn[0] * bl[0] + nn[1] * bl[1]));
      const sl = len(sideV);
      sideV = sl > 1e-6 ? mul(sideV, 1 / sl) : mul(leftOf(outD), SIDE[c.foot]);
      // (a pass is gone at 10+ m/s: only the distance to the line matters there)
      if (c.kind === 'pass' && len(lat) > 1e-6) sideV = mul(lat, 1 / len(lat));
      const latS = lat[0] * sideV[0] + lat[1] * sideV[1];
      // a rolling ball (touch, receive) has moved on when the foot lands: landing >= 0.3 m behind it is also safe
      const bL = ball(land).pos;
      const bAl = (bL[0] - c.at[0]) * bl[0] + (bL[1] - c.at[1]) * bl[1];
      const behindOK = c.kind !== 'pass' && along <= bAl - 0.42; // toe (0.2) + ball radius + margin
      if (along > -0.2 && latS < 0.3 && !behindOK) {
        if (c.kind !== 'pass' && bAl - 0.42 > 0.05) landPos = add(add(c.at, mul(bl, bAl - 0.42)), lat);
        else landPos = add(add(c.at, mul(bl, along)), mul(sideV, 0.31));
      }
    }
    forced.push({
      foot: c.foot,
      t0: lift,
      t1: land,
      from: {pos: [0, 0], yaw: 0},
      to: {pos: landPos, yaw: landYaw},
      via: {t: c.t, pos: cf.ankle, yaw: cf.yaw, h: 0.035, n: cf.normal, line: c.kind === 'pass' ? undefined : dirv(outD), side: mul(leftOf(outD), SIDE[c.foot]), back: c.kind === 'pass' ? sub(cf.ankle, mul(dirv(outD), 0.38)) : undefined},
      forced: `${ci}c`,
      h: 0.06,
    });
  });
  forced.sort((x, y) => x.t0 - y.t0);
  // simulation
  const steps: Step[] = [];
  const dt = 1 / 240;
  const y0 = Y(0);
  const st: Record<Foot, {plant: Plant; swing?: Step; landed: number}> = {
    L: {plant: {pos: add(P(0), mul(leftOf(y0), halfW)), yaw: y0 - toeOut}, landed: -1},
    R: {plant: {pos: add(P(0), mul(leftOf(y0), -halfW)), yaw: y0 + toeOut}, landed: -1},
  };
  let lastLift: Foot = 'R';
  let lastLiftT = -1;
  const fired = new Set<Step>();
  for (let t = 0; t <= sc.duration + 1e-9; t += dt) {
    // landings
    for (const f of ['L', 'R'] as Foot[]) {
      const s = st[f];
      if (s.swing && t >= s.swing.t1) {
        s.plant = s.swing.to;
        s.landed = s.swing.t1;
        s.swing = undefined;
      }
    }
    // forced lifts
    for (const fs of forced) {
      if (fs.t0 <= t + 1e-9 && !fired.has(fs)) {
        fired.add(fs);
        const s = st[fs.foot];
        if (s.swing) {
          // land the running step right now (shortened) so the forced step can start
          s.swing.t1 = t;
          s.swing.to = {pos: footPos(s.swing, t), yaw: s.swing.to.yaw};
          s.plant = s.swing.to;
          s.swing = undefined;
        }
        const step: Step = {...fs, from: s.plant};
        // the approach to a touch/receive must not go through the ball: arc out to the foot's own side if needed
        if (step.via && !step.via.back && step.via.side) {
          const v = step.via;
          v.bulge = 0;
          for (let it = 0; it < 10; it++) {
            let worst = 9;
            for (let j = 1; j <= 16; j++) {
              const tt = step.t0 + ((v.t - 0.1 - step.t0) * j) / 16;
              if (tt <= step.t0) continue;
              const fp = footPos(step, tt);
              const fw = dirv(v.yaw);
              worst = Math.min(worst, segDist([ball(tt).pos[0], ball(tt).pos[1]], sub(fp, mul(fw, FOOT.heel)), add(fp, mul(fw, FOOT.toe))));
            }
            if (worst >= BALL_R + FOOT.width / 2 + 0.04) break;
            v.bulge += 0.05;
          }
        }
        s.swing = step;
        steps.push(step);
        lastLift = fs.foot;
        lastLiftT = t;
      }
    }
    // automatic steps
    const inForced = (f: Foot) => forced.some((fs) => fs.foot === f && t > fs.t0 - 0.36 && t < fs.t1 + 0.04) || forced.some((fs) => t > fs.t0 - 0.12 && t < fs.t1 && fs.via);
    const v = len(V(t));
    const order: Foot[] = lastLift === 'L' ? ['R', 'L'] : ['L', 'R'];
    for (const f of order) {
      const s = st[f];
      const o = st[f === 'L' ? 'R' : 'L'];
      if (s.swing || inForced(f)) continue;
      const moving = v > 0.45;
      // walking: the other foot must be down; running: flight phases are allowed (alternation + cadence)
      const otherBusy = o.swing && (moving ? v < 2.2 && t < o.swing.t1 - 0.02 : true);
      if (otherBusy) continue;
      const sw = swingDur(v);
      const T = stepTime(v);
      let go = false;
      // running/walking: a foot leaves the grass when its stance is over (alternating feet, cadence floor)
      if (moving) {
        // a foot left behind (e.g. a touch landing behind the ball) lifts as soon as the body has passed over it
        const vd = mul(V(t), 1 / v);
        const rel = sub(s.plant.pos, P(t));
        const behind = -(rel[0] * vd[0] + rel[1] * vd[1]);
        const over = (behind > 0.3 || (behind > 0 && len(rel) > 0.5)) && t - s.landed > 0.08;
        go = lastLift !== f && (t - s.landed >= stanceDur(v) - 1e-6 || over) && (t - lastLiftT >= T * 0.75 || over);
      }
      else {
        const d = ideal(f, t, 0);
        const e = len(sub(s.plant.pos, d.pos));
        const ey = Math.abs(wrap(s.plant.yaw - d.yaw));
        go = (e > 0.16 || ey > 24 * D2R) && t - lastLiftT > 0.22;
      }
      if (!go) continue;
      const tl = t + sw;
      // the foot lands a little ahead of the pelvis; the body passes over it at mid-stance
      let land = ideal(f, tl, moving ? landLead(v) / Math.max(v, 0.1) : 0);
      // never plant a foot on the ball
      const bp = ball(tl).pos;
      const db = Math.hypot(land.pos[0] - bp[0], land.pos[1] - bp[1]);
      if (db < 0.3) {
        const u: V2 = db > 1e-6 ? [(land.pos[0] - bp[0]) / db, (land.pos[1] - bp[1]) / db] : leftOf(Y(tl));
        land = {pos: [bp[0] + u[0] * 0.3, bp[1] + u[1] * 0.3], yaw: land.yaw};
      }
      // ...and never swing the boot (heel to toe) through it: move the landing away from the ball until the whole
      // swing keeps BALL_R + half a boot + 3 cm of clearance
      for (let it = 0; it < 6; it++) {
        const trial: Step = {foot: f, t0: t, t1: tl, from: s.plant, to: land, h: 0.1};
        let worst = 9;
        let wb: V2 = [bp[0], bp[1]];
        let wp: V2 = land.pos;
        for (let j = 1; j <= 12; j++) {
          const tt = t + ((tl - t) * j) / 12;
          const fp = footPos(trial, tt);
          const yy = s.plant.yaw + wrap(land.yaw - s.plant.yaw) * smooth(j / 12);
          const fw = dirv(yy);
          const b2: V2 = [ball(tt).pos[0], ball(tt).pos[1]];
          const dd = segDist(b2, sub(fp, mul(fw, FOOT.heel)), add(fp, mul(fw, FOOT.toe)));
          if (dd < worst) {
            worst = dd;
            wb = b2;
            wp = fp;
          }
        }
        if (worst >= BALL_R + FOOT.width / 2 + 0.03) break;
        const away = sub(wp, wb);
        const al = len(away);
        const u: V2 = al > 1e-6 ? mul(away, 1 / al) : leftOf(Y(tl));
        land = {pos: add(land.pos, mul(u, 0.08)), yaw: land.yaw};
      }
      // running: the trailing leg folds high (heel recovery); walking: a low clearance arc
      const step: Step = {foot: f, t0: t, t1: tl, from: s.plant, to: land, h: moving ? clamp(0.04 + 0.075 * v, 0.06, 0.45) : 0.045};
      s.swing = step;
      steps.push(step);
      lastLift = f;
      lastLiftT = t;
      break;
    }
  }
  steps.sort((x, y) => x.t0 - y.t0);
  const init = {L: {pos: add(P(0), mul(leftOf(y0), halfW)), yaw: y0 - toeOut}, R: {pos: add(P(0), mul(leftOf(y0), -halfW)), yaw: y0 + toeOut}};
  const byFoot = {L: steps.filter((s) => s.foot === 'L'), R: steps.filter((s) => s.foot === 'R')};
  const footAt = (f: Foot, t: number) => {
    const list = byFoot[f];
    let plant: Plant = init[f];
    for (const s of list) {
      if (t < s.t0) break;
      if (t < s.t1) {
        const p = footPos(s, t);
        const u = (t - s.t0) / (s.t1 - s.t0);
        let yaw: number;
        if (s.via) {
          if (t <= s.via.t) yaw = s.from.yaw + wrap(s.via.yaw - s.from.yaw) * smooth((t - s.t0) / (s.via.t - s.t0) * 1.4);
          else yaw = s.via.yaw + wrap(s.to.yaw - s.via.yaw) * smooth((t - s.via.t) / (s.t1 - s.via.t));
        } else yaw = s.from.yaw + wrap(s.to.yaw - s.from.yaw) * smooth(u);
        const pitch = s.via ? 0 : Math.sin(Math.PI * u) * 0.35 * (s.h > 0.08 ? 1 : 0.5) - (u > 0.8 ? (u - 0.8) * 0.6 : 0);
        return {pos: [p[0], p[1], footH(s, t)] as V3, yaw, pitch, planted: false};
      }
      plant = s.to;
    }
    return {pos: [plant.pos[0], plant.pos[1], 0] as V3, yaw: plant.yaw, pitch: 0, planted: true};
  };
  const swingPhase = (f: Foot, t: number) => {
    for (const s of byFoot[f]) if (t >= s.t0 && t < s.t1) return (t - s.t0) / (s.t1 - s.t0);
    return 0;
  };
  return {actor: a, steps, footAt, swingPhase};
};

/** horizontal position of a swinging foot */
function footPos(s: Step, t: number): V2 {
  if (s.via) {
    const v = s.via;
    if (t <= v.t) {
      if (v.back) {
        const tb = v.t - 0.12;
        if (t <= tb) return lerp2(s.from.pos, v.back, smooth((t - s.t0) / Math.max(1e-6, tb - s.t0)));
        // strike: accelerate through the ball (ease-in only, the foot is fastest at the contact)
        const u = (t - tb) / 0.12;
        return lerp2(v.back, v.pos, u * u * (2 - u) * 0.5 + u * 0.5);
      }
      const u = (t - s.t0) / Math.max(1e-6, v.t - s.t0);
      const p = lerp2(s.from.pos, v.pos, smooth(u));
      return v.side && v.bulge ? add(p, mul(v.side, v.bulge * Math.sin(Math.PI * Math.pow(u, 0.8)))) : p;
    }
    // after the contact the foot first moves sideways off the ball's line (to its own side), then forward to land:
    // lateral and along-the-line components are eased separately so the boot never overtakes the ball on its line
    const u = (t - v.t) / Math.max(1e-6, s.t1 - v.t);
    if (v.line) {
      const bl = v.line;
      const sd: V2 = [-bl[1], bl[0]];
      const d = sub(s.to.pos, v.pos);
      const al = d[0] * bl[0] + d[1] * bl[1];
      const la = d[0] * sd[0] + d[1] * sd[1];
      return add(v.pos, add(mul(bl, al * smooth(Math.pow(u, 1.5))), mul(sd, la * smooth(Math.min(1, u * 2.4)))));
    }
    const p = lerp2(v.pos, s.to.pos, smooth(Math.pow(u, 1.4)));
    return v.n === undefined ? p : add(p, mul(dirv(v.n), -0.12 * Math.sin(Math.PI * Math.min(1, u * 1.6))));
  }
  const u = (t - s.t0) / Math.max(1e-6, s.t1 - s.t0);
  return lerp2(s.from.pos, s.to.pos, s.h > 0.12 ? smooth(u) * 0.35 + smooth(Math.pow(u, 1.35)) * 0.65 : smooth(u));
}
/** ankle lift above its planted height */
function footH(s: Step, t: number): number {
  if (s.via) {
    const v = s.via;
    if (t <= v.t) {
      if (v.back) {
        const tb = v.t - 0.12;
        if (t <= tb) return 0.16 * Math.sin((Math.PI / 2) * smooth((t - s.t0) / Math.max(1e-6, tb - s.t0)));
        return 0.16 + (v.h - 0.16) * ((t - tb) / 0.12);
      }
      const u = (t - s.t0) / Math.max(1e-6, v.t - s.t0);
      return v.h * smooth(u) + 0.05 * Math.sin(Math.PI * u);
    }
    const u = (t - v.t) / Math.max(1e-6, s.t1 - v.t);
    return v.h * (1 - smooth(u)) + 0.05 * Math.sin(Math.PI * u);
  }
  const u = (t - s.t0) / Math.max(1e-6, s.t1 - s.t0);
  // high arcs peak early (the heel comes up behind the body, then the leg reaches forward to land)
  const q = s.h > 0.12 ? Math.pow(u, 0.72) : u;
  return s.h * Math.sin(Math.PI * q);
}

// ------------------------------------------------------------------ skeleton
export type Skeleton = {
  pelvis: V3;
  pelvisYaw: number;
  hips: {L: V3; R: V3};
  knees: {L: V3; R: V3};
  ankles: {L: V3; R: V3};
  feet: {L: {yaw: number; pitch: number; planted: boolean}; R: {yaw: number; pitch: number; planted: boolean}};
  chest: V3; // base of the neck
  torsoYaw: number;
  lean: number;
  shoulders: {L: V3; R: V3};
  elbows: {L: V3; R: V3};
  hands: {L: V3; R: V3};
  head: V3;
  headYaw: number; // world
  headPitch: number;
  stretch: number; // max hip-ankle / leg length (QC)
  speed: number;
};

const rotZ = (v: V3, a: number): V3 => [v[0] * Math.cos(a) - v[1] * Math.sin(a), v[0] * Math.sin(a) + v[1] * Math.cos(a), v[2]];
const add3 = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const sub3 = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const mul3 = (a: V3, k: number): V3 => [a[0] * k, a[1] * k, a[2] * k];
const len3 = (a: V3) => Math.hypot(a[0], a[1], a[2]);
const norm3 = (a: V3): V3 => mul3(a, 1 / Math.max(1e-9, len3(a)));
const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot3 = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

/** two-bone IK: knee position for hip H, ankle A, pole direction (where the knee points) */
const ik = (H: V3, A: V3, pole: V3): V3 => {
  const L1 = LEG.thigh;
  const L2 = LEG.shin;
  const d = sub3(A, H);
  const D = clamp(len3(d), 0.05, L1 + L2 - 1e-4);
  const n = norm3(d);
  const a = (L1 * L1 - L2 * L2 + D * D) / (2 * D);
  const h = Math.sqrt(Math.max(0, L1 * L1 - a * a));
  // pole projected perpendicular to the leg axis
  let pp = sub3(pole, mul3(n, dot3(pole, n)));
  if (len3(pp) < 1e-6) pp = [1, 0, 0];
  pp = norm3(pp);
  return add3(add3(H, mul3(n, a)), mul3(pp, h));
};

export type Pose = (t: number) => Skeleton;

export const makePose = (sc: Scenario, m: ActorMotion, ball: (t: number) => BallState, actorPos: (id: string, t: number) => V2): Pose => {
  const a = m.actor;
  const kicks = sc.contacts.filter((c) => c.by === a.id);
  return (t: number) => {
    const P = pathAt(a.path, t);
    const V = velAt(a.path, t);
    const v = len(V);
    const acc = (len(velAt(a.path, t + 0.05)) - len(velAt(a.path, t - 0.05))) / 0.1;
    const py = angAt(a.yaw, t);
    const crouch = valAt(a.crouch, t, 0);
    const fl = m.footAt('L', t);
    const fr = m.footAt('R', t);
    const ankL: V3 = [fl.pos[0], fl.pos[1], fl.pos[2] + LEG.ankle];
    const ankR: V3 = [fr.pos[0], fr.pos[1], fr.pos[2] + LEG.ankle];
    // pelvis over the feet: horizontal = authored path, shifted 30% towards the planted foot when single support
    let px = P[0];
    let pyy = P[1];
    // weight over the support foot while the other swings (continuous: sin of the swing phase), walking only
    for (const [sw, sp] of [[m.swingPhase('L', t), fr.pos], [m.swingPhase('R', t), fl.pos]] as [number, V3][]) {
      const k = 0.12 * Math.sin(Math.PI * sw) * (1 - smooth((v - 1.5) / 1.5));
      px += (sp[0] - P[0]) * k;
      pyy += (sp[1] - P[1]) * k;
    }
    // vertical: stance height, speed dip, crouch; lowered when a foot would over-stretch the leg
    const run = smooth((v - 1.5) / 3);
    let hz = HIP_H - crouch - 0.035 * run;
    // running bounce: lowest at mid-stance (feet close together under the body)
    const spread = len(sub([ankL[0], ankL[1]], [ankR[0], ankR[1]]));
    hz -= run * 0.03 * (1 - clamp(spread / 1.4, 0, 1));
    const hipOff = mul(leftOf(py), LEG.hipW);
    const hipL0: V3 = [px + hipOff[0], pyy + hipOff[1], hz];
    const hipR0: V3 = [px - hipOff[0], pyy - hipOff[1], hz];
    const Lmax = (LEG.thigh + LEG.shin) * 0.985;
    let drop = 0;
    for (const [H, A, pl] of [[hipL0, ankL, fl.planted], [hipR0, ankR, fr.planted]] as [V3, V3, boolean][]) {
      const dh = Math.hypot(H[0] - A[0], H[1] - A[1]);
      const need = Math.sqrt(Math.max(0, Lmax * Lmax - dh * dh));
      const over = H[2] - A[2] - need;
      if (over > 0 && (pl || A[2] < 0.12)) drop = Math.max(drop, over);
    }
    drop = Math.min(drop, 0.14);
    hz -= drop;
    const pelvis: V3 = [px, pyy, hz];
    const hipL: V3 = [hipL0[0], hipL0[1], hz];
    const hipR: V3 = [hipR0[0], hipR0[1], hz];
    // knees point along the toes (plus forward of the pelvis)
    const pole = (yaw: number): V3 => {
      const f = dirv(yaw);
      const fp = dirv(py);
      return [f[0] * 0.7 + fp[0] * 0.3, f[1] * 0.7 + fp[1] * 0.3, 0.15];
    };
    // toe-off: a planted foot behind the body rolls onto the ball of the foot (pivot fixed on the grass)
    const heel = {L: 0, R: 0};
    for (const [f, H, A, fs] of [['L', hipL, ankL, fl], ['R', hipR, ankR, fr]] as ['L' | 'R', V3, V3, typeof fl][]) {
      if (!fs.planted) continue;
      const Lm = LEG.thigh + LEG.shin - 1e-4;
      if (len3(sub3(A, H)) <= Lm) continue;
      const fw = dirv(fs.yaw);
      const B: V3 = [A[0] + fw[0] * 0.15, A[1] + fw[1] * 0.15, 0.01];
      let best = 0;
      let Ab = A;
      for (let ph = 0; ph <= 60 * D2R; ph += 1.5 * D2R) {
        const a1 = -0.15 * Math.cos(ph) + 0.075 * Math.sin(ph);
        const z = 0.15 * Math.sin(ph) + 0.075 * Math.cos(ph);
        const cand: V3 = [B[0] + fw[0] * a1, B[1] + fw[1] * a1, B[2] + z];
        best = ph;
        Ab = cand;
        if (len3(sub3(cand, H)) <= Lm) break;
      }
      heel[f] = best;
      A.splice(0, 3, ...Ab);
    }
    const reach = (H: V3, A: V3): V3 => {
      const d = sub3(A, H);
      const D = len3(d);
      const Lm = LEG.thigh + LEG.shin - 1e-4;
      return D > Lm ? add3(H, mul3(d, Lm / D)) : A;
    };
    // QC: only planted feet (and contacts) must be reached exactly; a swinging foot follows the leg
    const stretch = Math.max(fl.planted ? len3(sub3(ankL, hipL)) : 0, fr.planted ? len3(sub3(ankR, hipR)) : 0) / (LEG.thigh + LEG.shin);
    if (!fl.planted) ankL.splice(0, 3, ...reach(hipL, ankL));
    if (!fr.planted) ankR.splice(0, 3, ...reach(hipR, ankR));
    const kneeL = ik(hipL, ankL, pole(fl.yaw));
    const kneeR = ik(hipR, ankR, pole(fr.yaw));
    // torso: lean from speed, acceleration and crouch; yaw = pelvis + authored offset + counter-rotation
    const fwdP = dirv(py);
    const offL = (fl.pos[0] - px) * fwdP[0] + (fl.pos[1] - pyy) * fwdP[1];
    const offR = (fr.pos[0] - px) * fwdP[0] + (fr.pos[1] - pyy) * fwdP[1];
    const counter = clamp((offL - offR) * 0.16, -0.22, 0.22); // left foot forward -> right shoulder forward
    let ty = py + angAt(a.torso, t, 0) + counter;
    // kicking: the torso opens towards the target
    let kickW = 0;
    let kickDir = 0;
    for (const c of kicks) {
      const r = t - c.t;
      if (r > -0.4 && r < 0.4) {
        const w = smooth((r + 0.4) / 0.25) * (1 - smooth((r - 0.15) / 0.25));
        if (w > kickW) {
          kickW = w;
          kickDir = c.out * D2R;
        }
      }
    }
    // (a ball stopped dead or played back across the body does not twist the shoulders: only targets in front)
    if (kickW > 0 && Math.abs(wrap(kickDir - ty)) < 100 * D2R) ty = ty + wrap(kickDir - ty) * 0.35 * kickW;
    // lean: travel direction relative to facing decides forward vs sideways lean
    const vdir = v > 0.2 ? Math.atan2(V[1], V[0]) : py;
    const fwdComp = Math.cos(wrap(vdir - py));
    const lean = clamp(0.05 + (0.045 * v + 0.03 * clamp(acc, -4, 5)) * Math.max(0.2, fwdComp) + crouch * 1.4 + 0.1 * kickW, -0.15, 0.45);
    const tf = dirv(ty);
    const up: V3 = [tf[0] * Math.sin(lean), tf[1] * Math.sin(lean), Math.cos(lean)];
    const chest = add3(pelvis, mul3(up, 0.52));
    const sideT = leftOf(ty);
    const sh = (s: 1 | -1): V3 => add3(add3(chest, [sideT[0] * 0.19 * s, sideT[1] * 0.19 * s, 0]), mul3(up, -0.05));
    const shL = sh(1);
    const shR = sh(-1);
    // arms: swing against the legs (from the real foot offsets), elbows bent with speed; balance/guard abduction
    const guard = valAt(a.arms, t, 0);
    const bal = Math.max(guard, kickW * 0.8);
    const arm = (S: V3, s: 1 | -1, footOff: number) => {
      const swing = clamp(-footOff * 0.85, -0.9, 0.9) * (0.35 + 0.65 * smooth(v / 4));
      const ab = 0.12 + 0.45 * bal + 0.05 * run;
      // upper-arm direction in the torso frame: down, swung forward/back, abducted sideways
      const fw: V3 = [tf[0], tf[1], 0];
      const sd: V3 = [sideT[0] * s, sideT[1] * s, 0];
      const down = mul3(up, -1);
      let dir = add3(add3(mul3(down, Math.cos(swing) * Math.cos(ab)), mul3(fw, Math.sin(swing) * Math.cos(ab))), mul3(sd, Math.sin(ab)));
      dir = norm3(dir);
      const elbow = add3(S, mul3(dir, 0.29));
      const bend = 0.35 + 1.0 * run + 0.35 * guard;
      // forearm: rotate the upper-arm direction towards forward/up by the elbow bend
      const axis = norm3(cross(dir, fw));
      const fore = norm3(add3(mul3(dir, Math.cos(bend)), mul3(cross(axis, dir), Math.sin(bend))));
      const hand = add3(elbow, mul3(fore, 0.27));
      return {elbow, hand};
    };
    const aL = arm(shL, 1, offR - offL);
    const aR = arm(shR, -1, offL - offR);
    // head: authored targets (scan), eased, clamped to +-80 deg of the torso
    const headTarget = (k: HeadKey, tt: number): number => {
      if (typeof k.look === 'number') return k.look * D2R;
      const tgt = k.look === 'ball' ? [ball(tt).pos[0], ball(tt).pos[1]] : actorPos(k.look, tt);
      return Math.atan2(tgt[1] - pyy, tgt[0] - px);
    };
    const hk = a.head ?? [];
    // raw head direction relative to the torso at time tt (targets behind the shoulders fade to the front;
    // a ball right at the feet is watched by looking down, not by spinning the neck)
    const rawRel = (tt: number): [number, number] => {
      if (!hk.length) return [0, 0];
      let i = 0;
      while (i < hk.length - 1 && tt >= hk[i + 1].t) i++;
      const cur = hk[i];
      const prev = hk[Math.max(0, i - 1)];
      const u = i === 0 ? 1 : smooth((tt - cur.t) / (cur.dt ?? 0.22));
      const tyy = angAt(a.yaw, tt) + angAt(a.torso, tt, 0);
      const rel = (kk: HeadKey) => {
        let r = wrap(headTarget(kk, tt) - tyy);
        if (kk.look === 'ball') {
          const bp = ball(tt).pos;
          const pp = pathAt(a.path, tt);
          r *= smooth((Math.hypot(bp[0] - pp[0], bp[1] - pp[1]) - 0.5) / 1.3);
        }
        const behind = clamp((Math.PI - Math.abs(r)) / (70 * D2R), 0, 1);
        return clamp(r, -80 * D2R, 80 * D2R) * behind;
      };
      const r0 = rel(prev);
      const r1 = rel(cur);
      return [r0 + (r1 - r0) * u, (prev.look === 'ball' ? 1 - u : 0) + (cur.look === 'ball' ? u : 0)];
    };
    let hs = 0;
    let lookBall = 0;
    for (let j = 0; j < 5; j++) {
      const [r, lb] = rawRel(t - j * 0.03);
      hs += r / 5;
      lookBall += lb / 5;
    }
    // gaze stabilisation: the head target is held in the world frame; the authored torso yaw is the reference,
    // so counter-rotation and the kick opening of the shoulders do not shake the head (clamped to +-80 deg of the torso)
    const tyRef = py + angAt(a.torso, t, 0);
    const hy = ty + clamp(wrap(tyRef + hs - ty), -80 * D2R, 80 * D2R);
    const bp = ball(t).pos;
    const db = Math.hypot(bp[0] - px, bp[1] - pyy);
    const headPitch = lookBall * clamp(Math.atan2(1.55, Math.max(0.8, db)) - 0.15, 0, 0.75) + 0.08 * run;
    const head = add3(chest, mul3(up, 0.2));
    return {
      pelvis,
      pelvisYaw: py,
      hips: {L: hipL, R: hipR},
      knees: {L: kneeL, R: kneeR},
      ankles: {L: ankL, R: ankR},
      feet: {L: {yaw: fl.yaw, pitch: fl.pitch - heel.L, planted: fl.planted}, R: {yaw: fr.yaw, pitch: fr.pitch - heel.R, planted: fr.planted}},
      chest,
      torsoYaw: ty,
      lean,
      shoulders: {L: shL, R: shR},
      elbows: {L: aL.elbow, R: aR.elbow},
      hands: {L: aL.hand, R: aR.hand},
      head,
      headYaw: hy,
      headPitch,
      stretch,
      speed: v,
    };
  };
};

// ------------------------------------------------------------------ whole scenario
export type World = {
  sc: Scenario;
  ball: (t: number) => BallState;
  motions: Record<string, ActorMotion>;
  pose: Record<string, Pose>;
  pos: (id: string, t: number) => V2;
};
const cache = new Map<string, World>();
export const makeWorld = (sc: Scenario): World => {
  if (cache.has(sc.id)) return cache.get(sc.id)!;
  const ball = makeBall(sc);
  const pos = (id: string, t: number) => pathAt(sc.actors.find((x) => x.id === id)!.path, t);
  const motions: Record<string, ActorMotion> = {};
  const pose: Record<string, Pose> = {};
  for (const a of sc.actors) {
    motions[a.id] = planActor(sc, a, ball);
    pose[a.id] = makePose(sc, motions[a.id], ball, pos);
  }
  const w = {sc, ball, motions, pose, pos};
  cache.set(sc.id, w);
  return w;
};

// ------------------------------------------------------------------ tactical geometry (graphics + QC share it)
/** cover shadow of a defender as seen from the ball: the region behind him between the two tangents */
export const coverShadow = (from: V2, def: V2, bodyR = 0.55, length = 16): V2[] => {
  const d = sub(def, from);
  const D = len(d);
  const ang = Math.atan2(d[1], d[0]);
  const half = Math.asin(clamp(bodyR / Math.max(D, bodyR + 1e-3), 0, 1));
  const a1 = ang - half;
  const a2 = ang + half;
  const near1 = add(def, mul(leftOf(ang), -bodyR));
  const near2 = add(def, mul(leftOf(ang), bodyR));
  return [near1, add(from, mul(dirv(a1), D + length)), add(from, mul(dirv(a2), D + length)), near2];
};
export const pointInPoly = (p: V2, poly: V2[]) => {
  let c = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i];
    const [xj, yj] = poly[j];
    if (yi > p[1] !== yj > p[1] && p[0] < ((xj - xi) * (p[1] - yi)) / (yj - yi + 1e-12) + xi) c = !c;
  }
  return c;
};
/** shortest distance from a point to a segment */
export const segDist = (p: V2, a: V2, b: V2) => {
  const ab = sub(b, a);
  const u = clamp(((p[0] - a[0]) * ab[0] + (p[1] - a[1]) * ab[1]) / Math.max(1e-9, ab[0] ** 2 + ab[1] ** 2), 0, 1);
  return len(sub(p, add(a, mul(ab, u))));
};
export const deg = (r: number) => r / D2R;
export const rad = (d: number) => d * D2R;
