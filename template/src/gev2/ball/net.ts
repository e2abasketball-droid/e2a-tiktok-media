// E2A Graphics Engine V2 / ball: deterministic net and rim reaction, driven by the ball. Pure functions, no React, no three.js.
// Play space (metres): x across, y from the baseline, z up; hoop at (0, 1.575, 3.05). three.js position = (x, z, -y).
//
//   const ev = anim.extra.ball.events;                                   // written by tools/gev2/ball/refit.py
//   const r = netResponse(t, ballPosAt(t), ev);                          // parameters of this instant (any frame order)
//   const p = netPoint(row, strand, t, r);                               // knot: row 0 (on the ring) .. NET.rows (bottom)
//   cords: knot (row, k) goes to (row + 1, k) and (row + 1, k - 1) when row is even, to (row + 1, k) and (row + 1, k + 1) when it is odd
// The Python twin is tools/gev2/ball/net.py (same numbers, checked by tools/tests/test_gev2_ball.py).
export type V3 = [number, number, number];
/** entries of `extra.ball.events`: `make` = ball centre in the ring plane (v = velocity), `rim` / `board` = contacts (v = speed), `hang` = hands on the ring (t .. t1, v = metres the front gives) */
export type BallEvent = {k: string; t: number; v?: V3 | number; [key: string]: unknown};
export type NetResponse = {
  /** depth of the ball centre under the ring plane (m) and radius the cords need there (0 = no ball in the net) */
  bulgeZ: number; bulgeR: number;
  /** sideways displacement of the net at the ball (m) */
  pull: [number, number];
  /** swish whip: lift of the bottom row (m, > 0 up), damped oscillation after the ball has left */
  whip: number;
  /** pendulum swing of the bottom row (m) */
  swing: [number, number];
  /** lengthening of the net while the ball drags on it (share of the length) */
  stretch: number;
  /** ring displacement from a hit: x, y (m) and drop of the front of the ring (m) */
  rim: V3;
};
export const NET = {loops: 12, rows: 6, length: 0.45, rTop: 0.225, rBottom: 0.15, hoop: [0, 1.575, 3.05] as V3, ballR: 0.121, cord: 0.006};
export const REST: NetResponse = {bulgeZ: 0, bulgeR: 0, pull: [0, 0], whip: 0, swing: [0, 0], stretch: 0, rim: [0, 0, 0]};
const TAU = 2 * Math.PI;
const clamp = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x));

/** radius of the hanging net at depth share s (0 ring .. 1 bottom) */
export const netRestRadius = (s: number): number => NET.rBottom + (NET.rTop - NET.rBottom) * Math.pow(1 - clamp(s, 0, 1), 1.6);

/** ring reaction: a spring-mounted ring drops a few mm at the front and rings for about 0.4 s. hits = contacts before t */
export const rimShake = (t: number, events: BallEvent[]): V3 => {
  let x = 0, y = 0, z = 0;
  for (const e of events) {
    if (e.k === 'hang') {   // hands on the ring from t to t1: its front goes down by v metres, then rings out
      const w = t - e.t, t1 = typeof e.t1 === 'number' ? e.t1 : e.t, d = typeof e.v === 'number' ? e.v : 0.03;
      const load = (x: number) => { const s = clamp(x / 0.1, 0, 1); return d * s * s * (3 - 2 * s) * (1 + 0.3 * Math.exp(-7 * x) * Math.sin(TAU * 4.5 * x)); };
      if (w > 0 && t < t1 + 1.2) z -= t <= t1 ? load(w) : load(t1 - e.t) * Math.exp(-6 * (t - t1)) * Math.cos(TAU * 5.5 * (t - t1));
      continue;
    }
    if (e.k !== 'rim' && e.k !== 'board') continue;
    const u = t - e.t;
    if (u < 0 || u > 0.9) continue;
    const v = typeof e.v === 'number' ? e.v : 4;
    const a = Math.min(0.014, (e.k === 'rim' ? 0.0022 : 0.0007) * v) * Math.exp(-6.5 * u);
    z -= a * Math.sin(TAU * 7.2 * u + 0.35);
    x += 0.25 * a * Math.sin(TAU * 9.1 * u);
    y += 0.15 * a * Math.sin(TAU * 8.3 * u);
  }
  return [x, y, z];
};

/** net parameters at time t. ball = ball centre at t (null when unknown) */
export const netResponse = (t: number, ball: V3 | null, events: BallEvent[]): NetResponse => {
  const rim = rimShake(t, events);
  const out: NetResponse = {bulgeZ: 0, bulgeR: 0, pull: [0, 0], whip: 0, swing: [0, 0], stretch: 0, rim};
  for (const e of events) {
    if (e.k !== 'make') continue;
    const v = (Array.isArray(e.v) ? e.v : [0, 0, -5]) as V3;
    const speed = Math.hypot(v[0], v[1], v[2]);
    const tau = t - e.t;
    if (tau < -0.06 || tau > 2.2) continue;
    // time the ball needs to cross the net (it is braked to about 0.8 of its entry speed)
    const cross = NET.length / Math.max(2.4, 0.8 * Math.abs(v[2]));
    if (ball && tau >= -0.06) {
      const d = NET.hoop[2] - ball[2];
      if (d > -NET.ballR && d < NET.length + NET.ballR && Math.hypot(ball[0] - NET.hoop[0], ball[1] - NET.hoop[1]) < 0.3) {
        const inn = clamp((d + NET.ballR) / 0.1, 0, 1) * clamp((NET.length + NET.ballR - d) / 0.06, 0, 1);
        out.bulgeZ = d;
        out.bulgeR = NET.ballR + NET.cord;
        out.pull = [(ball[0] - NET.hoop[0]) * inn, (ball[1] - NET.hoop[1]) * inn];
        out.stretch = 0.09 * inn * clamp(speed / 6, 0.3, 1.2);
      }
    }
    // after the ball: the bottom flips up, falls back and settles; the whole net swings the way the ball was going
    const u = tau - cross;
    if (u > 0) {
      const amp = 0.15 * clamp(speed / 6, 0.3, 1.25), dec = Math.exp(-3.6 * u);
      out.whip += amp * dec * Math.sin(TAU * 2.1 * u) * Math.min(1, u / 0.04);
      const sw = 0.02 * dec * Math.sin(TAU * 1.25 * u);
      out.swing = [out.swing[0] + sw * v[0], out.swing[1] + sw * v[1]];
    }
  }
  return out;
};

/** knot of the net: row 0..NET.rows, strand 0..NET.loops-1 (odd rows sit half a loop further round) */
export const netPoint = (row: number, strand: number, t: number, r: NetResponse = REST): V3 => {
  const s = row / NET.rows;
  let d = s * NET.length * (1 + r.stretch * s);
  let rad = netRestRadius(s);
  // the cords wrap the ball: never less than the sphere needs at this depth; just above and below it they close in on it
  if (r.bulgeR > 0) {
    const q = d - r.bulgeZ;
    const need = Math.sqrt(Math.max(0, r.bulgeR * r.bulgeR - q * q));
    const near = Math.exp(-(q * q) / (0.13 * 0.13)) * s;
    rad = Math.max(rad - 0.02 * near, need);
  }
  // whip: the lower rows ride up, spread while going up, close when they fall back
  const w = s * s * r.whip;
  d -= w;
  rad += 0.35 * w;
  const a = (TAU * (strand + (row % 2 ? 0.5 : 0))) / NET.loops;
  // sideways: hangs from the ring, follows the ball where the ball is, swings at the bottom, a breath of idle movement
  const p = r.bulgeR > 0 ? clamp(d / Math.max(0.06, r.bulgeZ), 0, 1) : 0;
  const idle = 0.0015 * s * s;
  const e = Math.pow(s, 1.5);
  const cx = r.pull[0] * p + r.swing[0] * e + idle * Math.sin(TAU * 0.31 * t);
  const cy = r.pull[1] * p + r.swing[1] * e + idle * Math.sin(TAU * 0.23 * t + 1);
  // ring tilt: hinged at the board, so the front of the ring moves most
  const x = NET.hoop[0] + cx + rad * Math.cos(a) + r.rim[0];
  const y = NET.hoop[1] + cy + rad * Math.sin(a) + r.rim[1];
  const hinge = clamp((y - 1.2) / 0.6, 0, 1);
  return [x, y, NET.hoop[2] - d + r.rim[2] * hinge];
};

/** all cords of the net as index pairs into knots[row * loops + strand] (row 0..rows) */
export const netCords = (): [number, number][] => {
  const out: [number, number][] = [];
  const L = NET.loops;
  for (let row = 0; row < NET.rows; row++) for (let k = 0; k < L; k++) {
    const a = row * L + k, b = (row + 1) * L;
    out.push([a, b + k], [a, b + ((k + (row % 2 ? 1 : L - 1)) % L)]);
  }
  return out;
};
/** every knot at time t, row-major */
export const netKnots = (t: number, r: NetResponse = REST): V3[] => {
  const out: V3[] = [];
  for (let row = 0; row <= NET.rows; row++) for (let k = 0; k < NET.loops; k++) out.push(netPoint(row, k, t, r));
  return out;
};
