// E2A Graphics Engine V2 / ball: deterministic net and ring reaction, driven by the ball. Pure functions, no React, no three.js.
// Play space (metres): x across, y from the baseline, z up; hoop at (0, 1.575, 3.05). three.js position = (x, z, -y).
//
//   const ev = anim.extra.ball.events;                                   // written by tools/gev2/ball/refit.py
//   const r = netResponse(t, ballPosAt(t), ev);                          // parameters of this instant (any frame order)
//   const p = netPoint(row, strand, t, r);                               // row 0 (on the ring) .. NET.rows (bottom); whole rows = knots, between them = the cord
//   cords: knot (row, k) goes to (row + 1, k) and (row + 1, k - 1) when row is even, to (row + 1, k) and (row + 1, k + 1) when it is odd
//
// V2.1: twelve cords to a neck narrower than the ball. The ball opens it (cords tight from the ring to the ball, loose below), drags it down and leaves; then
// the hem is thrown up and out, falls back in and is still after 0.6 to 0.9 s, every row a little later than the one above it. How hard depends on the
// finish: netFinish() reads clean / bank / layup / rim / dunk from the events.
// The Python twin is tools/gev2/ball/net.py (same numbers, checked by tools/tests/test_gev2_ball.py).
export type V3 = [number, number, number];
/** entries of `extra.ball.events`: `make` = ball centre in the ring plane (v = velocity), `rim` / `board` = contacts (v = speed), `hang` = hands on the ring (t .. t1, v = metres the front gives) */
export type BallEvent = {k: string; t: number; v?: V3 | number; [key: string]: unknown};
export type NetFinish = 'clean' | 'bank' | 'layup' | 'rim' | 'dunk';
export type NetResponse = {
  /** depth of the ball centre under the ring plane (m) and radius the cords need there (0 = no ball in the net) */
  bulgeZ: number; bulgeR: number;
  /** 0..1 how much the ball is in the net: cords tight above it, loose below it */
  hold: number;
  /** sideways displacement of the net at the ball (m) */
  pull: [number, number];
  /** the throw after the ball: seconds since it left (-1 = no throw), size (m), rhythm (Hz), decay (1/s) */
  after: number; whip: number; hz: number; dec: number;
  /** pendulum swing of the bottom row (m) */
  swing: [number, number];
  /** lengthening of the net while the ball drags on it (share of the length) */
  stretch: number;
  /** ring displacement from a hit: x, y (m) and drop of the front of the ring (m) */
  rim: V3;
};
export const NET = {loops: 12, rows: 6, length: 0.45, rTop: 0.225, rNeck: 0.104, rBottom: 0.116, neck: 0.80, hoop: [0, 1.575, 3.05] as V3, ballR: 0.121, cord: 0.004};
export const REST: NetResponse = {bulgeZ: 0, bulgeR: 0, hold: 0, pull: [0, 0], after: -1, whip: 0, hz: 2, dec: 5, swing: [0, 0], stretch: 0, rim: [0, 0, 0]};
/** throw of the hem (m at 6 m/s), its rhythm (Hz), how fast it dies (1/s), drag on the way through */
export const FINISH: Record<NetFinish, {whip: number; hz: number; dec: number; drag: number}> = {
  clean: {whip: 0.150, hz: 2.3, dec: 4.6, drag: 0.10},
  bank: {whip: 0.130, hz: 2.1, dec: 4.8, drag: 0.09},
  layup: {whip: 0.150, hz: 1.9, dec: 5.0, drag: 0.09},
  rim: {whip: 0.120, hz: 1.9, dec: 5.0, drag: 0.08},
  dunk: {whip: 0.230, hz: 2.6, dec: 4.2, drag: 0.17},
};
const TAU = 2 * Math.PI;
const clamp = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x));
const smooth = (x: number) => { const u = clamp(x, 0, 1); return u * u * (3 - 2 * u); };
/** a fixed small number of a cord, -1 .. 1: no two hang the same */
const own = (k: number, n: number) => { const x = Math.sin(k * 12.9898 + n * 78.233) * 43758.5453; return 2 * (x - Math.floor(x)) - 1; };

/** radius of the hanging net at depth share s (0 ring .. 1 bottom): in to the neck, a little out again at the hem */
export const netRestRadius = (s: number): number => {
  const u = clamp(s, 0, 1.2), a = clamp(u / NET.neck, 0, 1), b = clamp((u - NET.neck) / (1 - NET.neck), 0, 1);
  return NET.rNeck + (NET.rTop - NET.rNeck) * Math.pow(1 - a, 1.75) + (NET.rBottom - NET.rNeck) * b * b;
};

/** how the ball got in: from the events just before the make and its speed */
export const netFinish = (make: BallEvent, events: BallEvent[]): NetFinish => {
  const v = Array.isArray(make.v) ? make.v : [0, 0, -5], near = (k: string, a: number, b: number) => events.some((e) => e.k === k && e.t > make.t - a && e.t < make.t + b);
  if (near('hang', 0.1, 0.4)) return 'dunk';
  if (near('board', 0.6, 0.02)) return 'bank';
  if (near('rim', 0.6, -0.005)) return 'rim';
  return Math.hypot(v[0], v[1], v[2]) < 4.2 ? 'layup' : 'clean';
};

/** ring reaction: a spring-mounted ring drops a few mm at the front and rings for about 0.4 s; hands on it bend it down and let it snap back. hits = contacts before t */
export const rimShake = (t: number, events: BallEvent[]): V3 => {
  let x = 0, y = 0, z = 0;
  for (const e of events) {
    if (e.k === 'hang') {   // hands on the ring from t to t1: its front goes down by v metres, then the spring takes it back over the level and it rings out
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

/** seconds the ball needs from the ring plane until its middle is `len` metres lower: gravity against the cords (same law as free_ball() of tools/gev2/ball/shot.py) */
export const netCross = (vz: number, len: number): number => {
  let v = Math.max(0.8, Math.abs(vz)), d = 0, n = 0;
  while (d < len && n < 200) { v += (9.81 - 3.4 * Math.max(0, v - 2)) * 0.004; d += v * 0.004; n++; }
  return n * 0.004;
};

/** net parameters at time t. ball = ball centre at t (null when unknown) */
export const netResponse = (t: number, ball: V3 | null, events: BallEvent[]): NetResponse => {
  const out: NetResponse = {...REST, pull: [0, 0], swing: [0, 0], rim: rimShake(t, events)};
  for (const e of events) {
    if (e.k !== 'make') continue;
    const v = (Array.isArray(e.v) ? e.v : [0, 0, -5]) as V3, kind = netFinish(e, events), F = FINISH[kind];
    const hard = clamp(Math.hypot(v[0], v[1], v[2]) / 6, kind === 'dunk' ? 1 : 0.5, 1.25), tau = t - e.t;
    if (tau < -0.06 || tau > 1.6) continue;
    const len = NET.length * (1 + F.drag * hard);
    if (ball) {
      const d = NET.hoop[2] - ball[2];
      if (d > -NET.ballR && d < len + NET.ballR && Math.hypot(ball[0] - NET.hoop[0], ball[1] - NET.hoop[1]) < 0.3) {
        const out_ = smooth((len + NET.ballR - d) / 0.13);
        out.bulgeZ = d;
        out.bulgeR = NET.ballR + NET.cord;
        out.hold = smooth((d + 0.02) / 0.14) * out_;
        const inn = smooth((d + NET.ballR) / 0.16) * out_;
        out.pull = [(ball[0] - NET.hoop[0]) * inn, (ball[1] - NET.hoop[1]) * inn];
        // the neck holds the ball back: the net is longest with the ball in its neck
        out.stretch = F.drag * hard * smooth((d + 0.02) / (0.8 * NET.length)) * out_;
      }
    }
    // the ball is out: the hem flies up, falls back, settles; the whole net swings the way the ball was going
    const u = tau - netCross(v[2], len) - 0.01;
    if (u > 0) {
      const sw = 0.016 * Math.exp(-0.8 * F.dec * u) * Math.sin(TAU * 1.35 * u);
      Object.assign(out, {after: u, whip: F.whip * hard, hz: F.hz, dec: F.dec, swing: [sw * v[0], sw * v[1]]});
    }
  }
  return out;
};

/** point of the net: row 0..NET.rows (whole = knot, between = on a cord), turn = place on the ring in loops, m1 / m2 = what this cord does its own way (-1..1) */
export const netAt = (row: number, turn: number, t: number, r: NetResponse, m1: number, m2: number): V3 => {
  const s = row / NET.rows;
  // hangs by hand, not by compass: every cord a few millimetres its own way, the more the lower
  let d = s * NET.length * (1 + r.stretch * s) + 0.005 * s * m2, rad = netRestRadius(s) + 0.0035 * s * m1;
  if (r.bulgeR > 0) {
    // tight from the ring to the ball: a straight line to the circle where it touches; round the ball; loose and dragged in below it
    const q = d - r.bulgeZ, R = r.bulgeR, need = Math.sqrt(Math.max(0, R * R - q * q)), zc = r.bulgeZ - 0.35 * R, u = zc > 0.02 ? clamp(d / zc, 0, 1) : 1;
    if (d < zc) rad += 0.7 * r.hold * u * (NET.rTop + (Math.max(0.937 * R, netRestRadius(zc / (NET.length * (1 + r.stretch)))) - NET.rTop) * u - rad);
    else rad -= 0.014 * r.hold * s * Math.exp(-((q - R) * (q - R)) / 0.004);
    rad = Math.max(rad, need);
  }
  // the throw runs down the net, the hem last and most: up and out, then in under itself, then still
  let tw = 0;
  const u = r.after - 0.030 * (1 - s);
  if (u > 0 && r.whip > 0) {
    const w = r.whip * Math.exp(-r.dec * u) * Math.sin(TAU * r.hz * u) * Math.min(1, u / 0.03);
    d -= w * Math.pow(s, 2.2) * (1 + 0.22 * m1);
    rad += (w > 0 ? 0.42 : 0.16) * w * Math.pow(s, 1.4) * (1 + 0.35 * m2) + 0.45 * Math.max(0, w) * Math.pow(s, 2.2) * Math.sin(Math.PI * s);
    tw = 0.30 * w * s;
  }
  rad = Math.max(rad, 0.03);
  const a = (TAU * turn) / NET.loops + tw;
  // sideways: hangs from the ring, follows the ball where the ball is, swings at the bottom, a breath of idle movement
  const p = r.bulgeR > 0 ? clamp(d / Math.max(0.06, r.bulgeZ), 0, 1) : 0, idle = 0.0015 * s * s, e = Math.pow(s, 1.5);
  const cx = r.pull[0] * p + r.swing[0] * e + idle * Math.sin(TAU * 0.31 * t), cy = r.pull[1] * p + r.swing[1] * e + idle * Math.sin(TAU * 0.23 * t + 1);
  // ring tilt: hinged at the board, so the front of the ring moves most
  const x = NET.hoop[0] + cx + rad * Math.cos(a) + r.rim[0], y = NET.hoop[1] + cy + rad * Math.sin(a) + r.rim[1];
  return [x, y, NET.hoop[2] - d + r.rim[2] * clamp((y - 1.2) / 0.6, 0, 1)];
};
const m1 = (row: number, k: number) => own(k + 13 * row, 1), m2 = (row: number, k: number) => own(k + 13 * row, 2);
/** knot of the net: row 0..NET.rows, strand 0..NET.loops-1 (odd rows sit half a loop further round) */
export const netPoint = (row: number, strand: number, t: number, r: NetResponse = REST): V3 => netAt(row, strand + (row % 2 ? 0.5 : 0), t, r, m1(row, strand), m2(row, strand));

/** the way of every cord from its upper to its lower knot: `steps` pieces, a little rounder than a straight line (leaves the knot downwards), round the ball where it lies on it */
export const netPaths = (t: number, r: NetResponse = REST, steps = 4): V3[][] => {
  const out: V3[][] = [], L = NET.loops;
  for (let row = 0; row < NET.rows; row++) for (let k = 0; k < L; k++) for (const j of [0, row % 2 ? 1 : -1]) {
    const b = (k + j + L) % L, k0 = k + (row % 2 ? 0.5 : 0), k1 = k + j + (row % 2 ? 0 : 0.5), way: V3[] = [];
    for (let i = 0; i <= steps; i++) {
      const u = i / steps, w = 0.7 * u + 0.3 * smooth(u);
      way.push(netAt(row + u, k0 + (k1 - k0) * w, t, r, m1(row, k) * (1 - u) + m1(row + 1, b) * u, m2(row, k) * (1 - u) + m2(row + 1, b) * u));
    }
    out.push(way);
  }
  return out;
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
