// E2A Sports Engine · core/physics: flight, spin and contact of a ball. Pure and deterministic: fixed step, no clock, no random numbers. Used three ways:
// tests, trajectories computed once before the first frame, and what-if flights of the tactical graphics.
// Play metres: x across, y along, z up. omega in rad/s. WHAT IS MEASURED AND WHAT IS NOT is written at every number and in SPORTS_PHYSICS.md.
export type V3 = [number, number, number];
export const add = (a: V3, b: V3, k = 1): V3 => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
export const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
export const mul = (a: V3, k: number): V3 => [a[0] * k, a[1] * k, a[2] * k];
export const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const len = (a: V3) => Math.hypot(a[0], a[1], a[2]);
export const unit = (a: V3): V3 => { const l = len(a) || 1; return mul(a, 1 / l); };

export type BallSpec = {radius: number; mass: number; /** drag coefficient without spin */ cd: number; /** share of m r^2 */ inertia: number; /** rpm lost per second in the air, as a rate 1/s */ spinDecay: number};
export type Surface = {name: string; /** normal restitution at low speed and its loss per m/s of impact speed */ e: number; eDrop: number; /** friction */ mu: number};
export type Hit = {t: number; kind: string; surface: string; p: V3; n: V3; vIn: V3; vOut: V3; wIn: V3; wOut: V3; /** did the ball grip (rolling) or slide */ grip: boolean};
export type Sample = {t: number; p: V3; v: V3; w: V3};
/** a place the ball can touch: signed distance of its centre to the contact plane along the way a -> b. Continuous: the crossing itself is found, however fast the ball */
export type Collider = {name: string; /** returns the share 0..1 of the way at which the ball touches, with the normal towards the ball */ sweep: (a: V3, b: V3, r: number) => {u: number; n: V3; surface: Surface; stop?: number} | null};

export const G = 9.81;            // m/s2, exact enough
export const RHO = 1.20;          // kg/m3, air at 20 C, sea level
export const PADEL_BALL: BallSpec = {radius: 0.0327, mass: 0.0577, cd: 0.55, inertia: 0.55, spinDecay: 0.12};   // size and mass: middle of the FIP range (6.35-6.77 cm, 56.0-59.4 g). cd: published for tennis balls, taken over. inertia: hollow sphere, 2/3 thin, 0.55 with felt and a thick wall
/** lift by spin (Magnus): CL = 1 / (2 + v / (r w)), a fit published for tennis balls (Stepanek 1988), taken over for padel */
export const liftCoeff = (v: number, rw: number) => (rw < 1e-6 ? 0 : 1 / (2 + v / rw));
export const acceleration = (b: BallSpec, v: V3, w: V3): V3 => {
  const s = len(v), A = Math.PI * b.radius ** 2, k = (0.5 * RHO * A) / b.mass;
  if (s < 1e-6) return [0, 0, -G];
  const along = dot(w, v) / s, perp = sub(w, mul(v, along / s)), wp = len(perp), rw = b.radius * wp, cl = liftCoeff(s, rw), cd = b.cd + (rw > 0 ? 1 / (22.5 + 4.2 * (s / rw) ** 2.5) ** 0.4 : 0);      // drag grows a little with spin (same source)
  let a: V3 = add([0, 0, -G], v, -k * cd * s);
  if (wp > 1e-6) a = add(a, unit(cross(w, v)), k * cl * s * s);
  return a;
};
/** fourth order Runge-Kutta: at 1/600 s the error of a whole lob is below a tenth of a millimetre (tests/physics.test.ts) */
export const flightStep = (b: BallSpec, p: V3, v: V3, w: V3, dt: number): {p: V3; v: V3; w: V3} => {
  const f = (q: V3) => acceleration(b, q, w), k1 = f(v), v2 = add(v, k1, dt / 2), k2 = f(v2), v3 = add(v, k2, dt / 2), k3 = f(v3), v4 = add(v, k3, dt), k4 = f(v4);
  const P = [0, 1, 2].map((i) => p[i] + (dt / 6) * (v[i] + 2 * v2[i] + 2 * v3[i] + v4[i])) as V3, V = [0, 1, 2].map((i) => v[i] + (dt / 6) * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i])) as V3;
  return {p: P, v: V, w: mul(w, Math.exp(-b.spinDecay * dt))};
};
/** impulse contact with a hard surface: normal restitution, then Coulomb friction that acts until the contact point grips. Exchanges speed and spin both ways */
export const bounce = (b: BallSpec, v: V3, w: V3, n: V3, s: Surface): {v: V3; w: V3; grip: boolean} => {
  const vn = dot(v, n);
  if (vn >= 0) return {v, w, grip: true};
  const e = Math.max(0.2, s.e - s.eDrop * -vn), Jn = -(1 + e) * vn, r = mul(n, -b.radius), slip = sub(add(v, cross(w, r)), mul(n, vn)), sl = len(slip);
  let V = add(v, n, Jn), W = w, grip = true;
  if (sl > 1e-9) {
    const d = mul(slip, -1 / sl), need = sl / (1 + 1 / b.inertia), Jt = Math.min(s.mu * Jn, need);
    grip = need <= s.mu * Jn; V = add(V, d, Jt); W = add(w, cross(r, d), Jt / (b.inertia * b.radius ** 2));
  }
  return {v: V, w: W, grip};
};
export type FlyOptions = {dt?: number; until: number; colliders?: Collider[]; /** ends at the n-th contact of this kind */ stopAt?: {kind: string; n: number}; substeps?: number};
export const fly = (b: BallSpec, p0: V3, v0: V3, w0: V3, o: FlyOptions): {samples: Sample[]; hits: Hit[]} => {
  const dt = o.dt ?? 1 / 600; let p = p0, v = v0, w = w0, t = 0;
  const samples: Sample[] = [{t, p, v, w}], hits: Hit[] = [], count: Record<string, number> = {};
  const N = Math.round(o.until / dt);
  for (let i = 0; i < N; i++) {
    let left = dt, guard = 0;
    while (left > 1e-9 && guard++ < 6) {
      const q = flightStep(b, p, v, w, left); let best: {u: number; n: V3; surface: Surface; stop?: number; name: string} | null = null;
      for (const c of o.colliders ?? []) { const h = c.sweep(p, q.p, b.radius); if (h && dot(sub(q.p, p), h.n) < 0 && (!best || h.u < best.u)) best = {...h, name: c.name}; }
      if (!best) { p = q.p; v = q.v; w = q.w; left = 0; break; }
      const u = Math.max(0, Math.min(1, best.u)), m = flightStep(b, p, v, w, left * u), at = m.p, r = bounce(b, m.v, m.w, best.n, best.surface);
      const vo = best.stop === undefined ? r.v : mul(r.v, best.stop);
      hits.push({t: t + (dt - left) + left * u, kind: best.name, surface: best.surface.name, p: at, n: best.n, vIn: m.v, vOut: vo, wIn: m.w, wOut: r.w, grip: r.grip});
      count[best.name] = (count[best.name] ?? 0) + 1;
      p = add(at, best.n, 1e-6); v = vo; w = r.w; left *= 1 - u;
      if (o.stopAt && o.stopAt.kind === best.name && count[best.name] >= o.stopAt.n) { samples.push({t: hits[hits.length - 1].t, p, v, w}); return {samples, hits}; }
    }
    t += dt; samples.push({t, p, v, w});
  }
  return {samples, hits};
};
/** launch velocity so that the ball touches the ground at `to` after `T` seconds with the given spin (Newton on the real flight) */
export const aim = (b: BallSpec, p0: V3, w0: V3, to: [number, number], T: number, dt = 1 / 600): V3 => {
  const end = (v0: V3) => { let p = p0, v = v0, w = w0; const n = Math.round(T / dt), h = T / n; for (let i = 0; i < n; i++) { const q = flightStep(b, p, v, w, h); p = q.p; v = q.v; w = q.w; } return p; }, goal: V3 = [to[0], to[1], b.radius];
  let v: V3 = [(to[0] - p0[0]) / T, (to[1] - p0[1]) / T, (b.radius - p0[2]) / T + 0.5 * G * T];
  for (let k = 0; k < 30; k++) {
    const e = sub(end(v), goal);
    if (len(e) < 1e-6) return v;
    const J = [0, 1, 2].map((j) => { const q = [...v] as V3; q[j] += 1e-3; return mul(sub(sub(end(q), goal), e), 1000); }), D = dot(J[0], cross(J[1], J[2]));
    v = sub(v, [dot(e, cross(J[1], J[2])) / D, dot(J[0], cross(e, J[2])) / D, dot(J[0], cross(J[1], e)) / D]);
  }
  return v;
};
export const rpm = (w: V3) => (len(w) * 60) / (2 * Math.PI);
export const sampleAt = (s: Sample[], t: number): Sample => { if (t <= s[0].t) return s[0]; const n = s.length; if (t >= s[n - 1].t) return s[n - 1]; let a = 0, b = n - 1; while (b - a > 1) { const m = (a + b) >> 1; if (s[m].t <= t) a = m; else b = m; } const u = (t - s[a].t) / Math.max(1e-9, s[b].t - s[a].t), L = (x: V3, y: V3) => add(x, sub(y, x), u); return {t, p: L(s[a].p, s[b].p), v: L(s[a].v, s[b].v), w: L(s[a].w, s[b].w)}; };
