// E2A Innovation Lab S2 / research9 — physics engine bench for shot / rim / backboard / rebound realism.
// Compares Rapier (@dimforge/rapier3d-compat, Apache-2.0) and cannon-es (MIT) against the engine's ANALYTIC miss model
// (template/src/tactical/play.ts missPos: fixed kick 1.3 m/s back + 1.9 m/s side + 2.1 m/s up from the ring contact).
// Packages are NOT repo dependencies: pass --modules <dir>/node_modules of a throwaway install (see S2_TECH_RADAR.md).
// Court frame = engine frame: x across (-7.5..7.5), y from the endline, z up. Hoop centre (0, 1.575, 3.05).
// Usage: node tools/lab/research9/ball_physics_bench.mjs --modules /tmp/lab/research9/js/node_modules --out /tmp/lab/research9/phys
import {createRequire} from 'node:module';
import {createHash} from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';

const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const MOD = arg('--modules', '/tmp/lab/research9/js/node_modules');
const OUT = arg('--out', '/tmp/lab/research9/phys');
const QUICK = process.argv.includes('--quick');
fs.mkdirSync(OUT, {recursive: true});
const req = createRequire(path.join(MOD, 'x.js'));

// ---- FIBA geometry (Official Basketball Rules 2024 equipment: ring inner Ø 450-459 mm, rod Ø 16-20 mm,
// board 1.80 x 1.05 m, lower edge 2.90 m, ring 3.05 m, ring centre 0.15 m + board-to-ring-inner 0.151 m) ----
const HOOP = [0, 1.575, 3.05];
const RING_R = 0.225 + 0.009;       // tube centre-line radius
const TUBE = 0.009;                 // tube radius (rod Ø 18 mm)
const BOARD_Y = 1.2;                // front face of the board (engine: board plane 1.2 m from the endline)
const BALL_R = 0.121, BALL_M = 0.62;
const E = {floor: 0.82, rim: 0.60, board: 0.65};   // restitution (ball size 7 dropped 1.8 m -> 1.2-1.4 m: e ~ 0.82)
const MU = {floor: 0.6, rim: 0.4, board: 0.35};
const G = 9.81, RHO = 1.2, CD = 0.47, AREA = Math.PI * BALL_R * BALL_R;
const DT = 1 / 240;

// ---- launch solve with drag (RK2), so both engines start from the same state ----
const drag = (v) => { const s = Math.hypot(...v); const k = 0.5 * RHO * CD * AREA * s / BALL_M; return v.map((c) => -k * c); };
const flyTo = (p0, v0, zStop) => { // integrate until descending through zStop, return horizontal point
  let p = [...p0], v = [...v0];
  for (let i = 0; i < 2000; i++) {
    const a = drag(v); a[2] -= G;
    const vm = v.map((c, j) => c + a[j] * DT / 2); const am = drag(vm); am[2] -= G;
    const pn = p.map((c, j) => c + vm[j] * DT); const vn = v.map((c, j) => c + am[j] * DT);
    if (vn[2] < 0 && pn[2] <= zStop) return pn; p = pn; v = vn;
  }
  return p;
};
const solveLaunch = (p0, target, angleDeg) => {
  const dx = target[0] - p0[0], dy = target[1] - p0[1], d = Math.hypot(dx, dy), ux = dx / d, uy = dy / d;
  const th = angleDeg * Math.PI / 180;
  let s = Math.sqrt(G * d * d / (2 * Math.cos(th) ** 2 * (d * Math.tan(th) - (target[2] - p0[2]))));
  for (let it = 0; it < 30; it++) { // secant on speed for the drag-corrected range
    const v = [ux * s * Math.cos(th), uy * s * Math.cos(th), s * Math.sin(th)];
    const q = flyTo(p0, v, target[2]); const r = Math.hypot(q[0] - p0[0], q[1] - p0[1]);
    if (Math.abs(r - d) < 1e-4) break; s *= Math.sqrt(d / r);
  }
  return [ux * s * Math.cos(th), uy * s * Math.cos(th), s * Math.sin(th)];
};

// ---- shot grid ----
const SPOTS = [
  {id: 'rim-close', p: [0.9, 2.6], ang: 55},
  {id: 'free-throw', p: [0, 1.575 + 4.6], ang: 50},
  {id: 'elbow', p: [2.45, 6.0], ang: 50},
  {id: 'wing-3', p: [4.9, 6.6], ang: 47},
  {id: 'top-3', p: [0, 1.575 + 6.9], ang: 46},
  {id: 'corner-3', p: [6.6, 1.2], ang: 47},
];
const DEPTH = QUICK ? [-0.16, 0, 0.16] : [-0.24, -0.2, -0.16, -0.12, -0.08, -0.04, 0, 0.04, 0.08, 0.12, 0.16, 0.2, 0.24];
const LAT = QUICK ? [-0.1, 0.1] : [-0.16, -0.12, -0.08, -0.04, 0, 0.04, 0.08, 0.12, 0.16];
const shots = [];
for (const s of SPOTS) for (const dd of DEPTH) for (const dl of LAT) {
  const p0 = [s.p[0], s.p[1], 2.6];
  const dx = HOOP[0] - p0[0], dy = HOOP[1] - p0[1], n = Math.hypot(dx, dy), u = [dx / n, dy / n], w = [-u[1], u[0]];
  const target = [HOOP[0] + u[0] * dd + w[0] * dl, HOOP[1] + u[1] * dd + w[1] * dl, HOOP[2]];
  const v0 = solveLaunch(p0, target, s.ang);
  const spin = 2.5 * 2 * Math.PI; // backspin 2.5 rev/s about the axis w (right-hand: backspin = -w for a shot along u)
  shots.push({spot: s.id, dd, dl, p0, v0, w0: [-w[0] * spin, -w[1] * spin, 0], dist: n});
}

// ---- outcome classification from a sampled trajectory ----
const classify = (traj) => {
  let firstRim = null, board = false, floorHit = null, made = false;
  for (const f of traj) {
    const r = Math.hypot(f[1] - HOOP[0], f[2] - HOOP[1]);
    if (f[3] < HOOP[2] - 0.15 && f[3] > HOOP[2] - 0.6 && r < 0.2 && f[6] < 0) { made = true; break; }
    if (f[2] - BOARD_Y < BALL_R + 0.01 && f[3] > 2.9 - BALL_R && Math.abs(f[1]) < 0.9 + BALL_R) board = true;
    if (firstRim === null && Math.abs(Math.hypot(r - RING_R, f[3] - HOOP[2])) < BALL_R + TUBE + 0.006) firstRim = f[0];
    if (f[3] < BALL_R + 0.01) { floorHit = f; break; }
  }
  if (made) return {outcome: firstRim !== null || board ? 'made-contact' : 'made-clean', made: true, board};
  if (!floorHit) return {outcome: 'unresolved', made: false, board};
  const dx = floorHit[1] - HOOP[0], dy = floorHit[2] - HOOP[1];
  return {outcome: board ? 'miss-board' : firstRim !== null ? 'miss-rim' : 'airball', made: false, board,
    land: [floorHit[1], floorHit[2]], landDist: Math.hypot(dx, dy), tLand: floorHit[0]};
};

// ---- Rapier ----
async function runRapier() {
  const RAPIER = req('@dimforge/rapier3d-compat');
  await RAPIER.init();
  const build = () => {
    const world = new RAPIER.World({x: 0, y: 0, z: -G});
    world.timestep = DT;
    const fixed = (desc, e, mu) => { desc.setRestitution(e).setFriction(mu); world.createCollider(desc); };
    fixed(RAPIER.ColliderDesc.cuboid(20, 20, 0.5).setTranslation(0, 10, -0.5), E.floor, MU.floor);
    fixed(RAPIER.ColliderDesc.cuboid(0.9, 0.015, 0.525).setTranslation(0, BOARD_Y - 0.015, 2.9 + 0.525), E.board, MU.board);
    const N = 36;
    for (let i = 0; i < N; i++) {
      const a0 = (i / N) * 2 * Math.PI, a1 = ((i + 1) / N) * 2 * Math.PI, am = (a0 + a1) / 2;
      const half = RING_R * Math.sin(Math.PI / N);
      // capsule axis = local Y; rotate local Y onto the tangent (-sin am, cos am, 0): rotation about z by am
      const q = {x: 0, y: 0, z: Math.sin(am / 2), w: Math.cos(am / 2)};
      const c = RING_R * Math.cos(Math.PI / N);
      fixed(RAPIER.ColliderDesc.capsule(half, TUBE).setTranslation(HOOP[0] + c * Math.cos(am), HOOP[1] + c * Math.sin(am), HOOP[2]).setRotation(q), E.rim, MU.rim);
    }
    return world;
  };
  const sim = (s, world) => {
    const rb = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(...s.p0).setLinvel(...s.v0).setAngvel({x: s.w0[0], y: s.w0[1], z: s.w0[2]}).setCcdEnabled(true));
    const col = world.createCollider(RAPIER.ColliderDesc.ball(BALL_R).setMass(BALL_M).setRestitution(1).setFriction(1)
      .setRestitutionCombineRule(RAPIER.CoefficientCombineRule.Min).setFrictionCombineRule(RAPIER.CoefficientCombineRule.Min), rb);
    const traj = [];
    for (let i = 0; i <= 240 * 4; i++) {
      const t = rb.translation(), v = rb.linvel();
      traj.push([i * DT, t.x, t.y, t.z, v.x, v.y, v.z]);
      if (t.z < BALL_R + 0.005 && i > 10) { /* keep 0.6 s after first floor contact for the bounce */ if (!s._fl) s._fl = i; }
      if (s._fl && i - s._fl > 144) break;
      const vv = [v.x, v.y, v.z], a = drag(vv);
      rb.resetForces(true); rb.addForce({x: a[0] * BALL_M, y: a[1] * BALL_M, z: a[2] * BALL_M}, true);
      world.step();
    }
    world.removeCollider(col, false); world.removeRigidBody(rb); delete s._fl;
    return traj;
  };
  const world = build();
  const t0 = performance.now();
  const res = shots.map((s) => { const tr = sim(s, world); return {tr, ...classify(tr)}; });
  const ms = performance.now() - t0;
  // determinism: fresh world, same grid, compare a hash of every sample
  const h = (rs) => { const H = createHash('sha256'); for (const r of rs) for (const f of r.tr) H.update(Float64Array.from(f).buffer.slice(0) instanceof ArrayBuffer ? Buffer.from(Float64Array.from(f).buffer) : ''); return H.digest('hex'); };
  const world2 = build();
  const res2 = shots.map((s) => ({tr: sim(s, world2)}));
  return {res, ms, hash1: h(res), hash2: h(res2), version: RAPIER.version ? RAPIER.version() : 'n/a'};
}

// ---- cannon-es ----
function runCannon() {
  const C = req('cannon-es');
  const build = () => {
    const world = new C.World({gravity: new C.Vec3(0, 0, -G)});
    world.broadphase = new C.NaiveBroadphase();
    world.solver.iterations = 20;
    const mBall = new C.Material('ball'), mF = new C.Material('floor'), mR = new C.Material('rim'), mB = new C.Material('board');
    world.addContactMaterial(new C.ContactMaterial(mBall, mF, {restitution: E.floor, friction: MU.floor}));
    world.addContactMaterial(new C.ContactMaterial(mBall, mR, {restitution: E.rim, friction: MU.rim}));
    world.addContactMaterial(new C.ContactMaterial(mBall, mB, {restitution: E.board, friction: MU.board}));
    const floor = new C.Body({mass: 0, material: mF}); floor.addShape(new C.Box(new C.Vec3(20, 20, 0.5))); floor.position.set(0, 10, -0.5); world.addBody(floor);
    const board = new C.Body({mass: 0, material: mB}); board.addShape(new C.Box(new C.Vec3(0.9, 0.015, 0.525))); board.position.set(0, BOARD_Y - 0.015, 3.425); world.addBody(board);
    const rim = new C.Body({mass: 0, material: mR}); const N = 96;
    for (let i = 0; i < N; i++) { const a = (i / N) * 2 * Math.PI; rim.addShape(new C.Sphere(TUBE), new C.Vec3(RING_R * Math.cos(a), RING_R * Math.sin(a), 0)); }
    rim.position.set(...HOOP); world.addBody(rim);
    return {world, mBall};
  };
  const {world, mBall} = build();
  const t0 = performance.now();
  const res = shots.map((s) => {
    const b = new C.Body({mass: BALL_M, material: mBall, shape: new C.Sphere(BALL_R)});
    b.position.set(...s.p0); b.velocity.set(...s.v0); b.angularVelocity.set(...s.w0); world.addBody(b);
    const tr = []; let fl = 0;
    for (let i = 0; i <= 240 * 4; i++) {
      tr.push([i * DT, b.position.x, b.position.y, b.position.z, b.velocity.x, b.velocity.y, b.velocity.z]);
      if (!fl && i > 10 && b.position.z < BALL_R + 0.005) fl = i; if (fl && i - fl > 144) break;
      const a = drag([b.velocity.x, b.velocity.y, b.velocity.z]);
      b.applyForce(new C.Vec3(a[0] * BALL_M, a[1] * BALL_M, a[2] * BALL_M));
      world.step(DT);
    }
    world.removeBody(b);
    return {tr, ...classify(tr)};
  });
  return {res, ms: performance.now() - t0};
}

// ---- analytic engine miss (copied formula of play.ts missPos, for comparison only) ----
const analyticLand = (s) => {
  const r0 = [s.p0[0], s.p0[1], 2.6];
  const dx = HOOP[0] - r0[0], dy = HOOP[1] - r0[1], n = Math.hypot(dx, dy) || 1, dir = [dx / n, dy / n], perp = [-dir[1], dir[0]];
  const hit = [HOOP[0] + dir[0] * 0.2, HOOP[1] + dir[1] * 0.2, HOOP[2] + 0.13];
  const side = 1, vx = -dir[0] * 1.3 + perp[0] * side * 1.9, vy = -dir[1] * 1.3 + perp[1] * side * 1.9, vz = 2.1;
  const tf = (vz + Math.sqrt(vz * vz + 2 * 9.8 * (hit[2] - BALL_R))) / 9.8;
  return Math.hypot(hit[0] + vx * tf - HOOP[0], hit[1] + vy * tf - HOOP[1]);
};

const q = (a, p) => { if (!a.length) return null; const b = [...a].sort((x, y) => x - y); return +b[Math.min(b.length - 1, Math.floor(p * (b.length - 1) + 0.5))].toFixed(2); };
const summarise = (res) => {
  const bySpot = {};
  shots.forEach((s, i) => { (bySpot[s.spot] ??= []).push(res[i]); });
  const out = {};
  for (const [k, rs] of Object.entries(bySpot)) {
    const miss = rs.filter((r) => !r.made && r.landDist != null);
    out[k] = {n: rs.length, made: rs.filter((r) => r.made).length, madeClean: rs.filter((r) => r.outcome === 'made-clean').length,
      missRim: rs.filter((r) => r.outcome === 'miss-rim').length, missBoard: rs.filter((r) => r.outcome === 'miss-board').length,
      airball: rs.filter((r) => r.outcome === 'airball').length, unresolved: rs.filter((r) => r.outcome === 'unresolved').length,
      landDist: {p10: q(miss.map((r) => r.landDist), 0.1), p50: q(miss.map((r) => r.landDist), 0.5), p90: q(miss.map((r) => r.landDist), 0.9)},
      analyticLandDist: +analyticLand(shots.find((s) => s.spot === k)).toFixed(2)};
  }
  return out;
};

const rap = await runRapier();
const can = runCannon();
const agree = rap.res.filter((r, i) => r.made === can.res[i].made).length;
const report = {
  date: new Date().toISOString(), shots: shots.length, dt: DT, restitution: E, drag: {CD, RHO}, backspin_rev_s: 2.5,
  rapier: {version: rap.version, ms_total: Math.round(rap.ms), ms_per_shot: +(rap.ms / shots.length).toFixed(2), deterministic: rap.hash1 === rap.hash2, hash: rap.hash1.slice(0, 16), bySpot: summarise(rap.res)},
  cannon: {ms_total: Math.round(can.ms), ms_per_shot: +(can.ms / shots.length).toFixed(2), bySpot: summarise(can.res)},
  agreement_made_vs_miss: +(agree / shots.length).toFixed(3),
};
fs.writeFileSync(path.join(OUT, 'physics_report.json'), JSON.stringify(report, null, 1));
// a few baked trajectories (60 Hz) for the side-view plot and as a sample of a future opt-in `ballPath` bake
const pick = (spot, dd, dl) => shots.findIndex((s) => s.spot === spot && Math.abs(s.dd - dd) < 1e-9 && Math.abs(s.dl - dl) < 1e-9);
const bake = {};
for (const [spot, dd, dl] of [['free-throw', 0, 0], ['free-throw', 0.2, 0], ['free-throw', -0.2, 0], ['top-3', 0.24, 0.04], ['corner-3', -0.16, 0.12], ['wing-3', 0.16, -0.08]]) {
  const i = pick(spot, dd, dl); if (i < 0) continue;
  bake[`${spot}|${dd}|${dl}`] = {outcome: rap.res[i].outcome, cannon: can.res[i].outcome, p0: shots[i].p0, v0: shots[i].v0.map((x) => +x.toFixed(4)),
    rapier: rap.res[i].tr.filter((_, j) => j % 4 === 0).map((f) => f.slice(0, 4).map((x) => +x.toFixed(4))),
    cannonTr: can.res[i].tr.filter((_, j) => j % 4 === 0).map((f) => f.slice(0, 4).map((x) => +x.toFixed(4)))};
}
fs.writeFileSync(path.join(OUT, 'baked_samples.json'), JSON.stringify(bake));
console.log(JSON.stringify(report, null, 1));
