// node scripts: npm run is not needed -> see tests/run.mjs. Every line prints a measured value; the process fails if one rule fails.
import {acceleration, add, aim, bounce, fly, G, len, liftCoeff, PADEL_BALL as B, rpm, sub} from '../core/physics/ball';
import type {V3} from '../core/physics/ball';
import {COURT, netHeight, PADEL_COLLIDERS, playShot, SHOTS, SURFACES, wallSurface} from '../sports/padel/physics';
let bad = 0, n = 0;
const ok = (name: string, pass: boolean, val: unknown) => { n++; if (!pass) bad++; console.log(`${pass ? 'ok  ' : 'FAIL'} ${name}: ${typeof val === 'number' ? val.toFixed(4) : val}`); };
const floor = [{name: 'floor', sweep: PADEL_COLLIDERS[0].sweep}];
const hard = [{name: 'floor', sweep: (a: V3, b: V3, r: number) => { const h = PADEL_COLLIDERS[0].sweep(a, b, r); return h && {...h, surface: SURFACES.test}; }}];
{ // vacuum parabola against the closed form
  const vac = {...B, cd: 0}, r = fly(vac, [0, 0, 1], [3, 9, 6], [0, 0, 0], {until: 1}), p = r.samples[r.samples.length - 1].p; ok('flight without air equals the closed form (m)', len(sub(p, [3, 9, 1 + 6 - G / 2])) < 1e-9, len(sub(p, [3, 9, 1 + 6 - G / 2]))); }
{ // step size
  const a = fly(B, [0, 0, 1], [2, 11, 9], [200, 0, 60], {until: 1.6}), b = fly(B, [0, 0, 1], [2, 11, 9], [200, 0, 60], {until: 1.6, dt: 1 / 9600}), e = len(sub(a.samples.slice(-1)[0].p, b.samples.slice(-1)[0].p)); ok('error of a lob at 1/600 s against 1/9600 s (mm)', e * 1000 < 0.1, e * 1000); }
{ // ball test of the rules: 254 cm -> 135-145 cm (bottom of the ball)
  const r = fly(B, [0, 0, 2.54 + B.radius], [0, 0, 0], [0, 0, 0], {until: 1.6, colliders: hard}), t1 = r.hits[0].t, top = Math.max(...r.samples.filter((s) => s.t > t1).map((s) => s.p[2])) - B.radius; ok('rebound from 254 cm on the hard floor (m), rule 1.35-1.45', top >= 1.35 && top <= 1.45, top);
  const s = fly(B, [0, 0, 2.54 + B.radius], [0, 0, 0], [0, 0, 0], {until: 1.6, colliders: floor}), t2 = Math.max(...s.samples.filter((q) => q.t > s.hits[0].t).map((q) => q.p[2])) - B.radius; ok('the same on turf is lower', t2 < top, t2); }
{ ok('topspin pushes down', acceleration(B, [0, 20, 0], [-200, 0, 0])[2] < -G, acceleration(B, [0, 20, 0], [-200, 0, 0])[2]); ok('backspin lifts', acceleration(B, [0, 20, 0], [200, 0, 0])[2] > -G, acceleration(B, [0, 20, 0], [200, 0, 0])[2]); ok('lift coefficient stays below 0.5', liftCoeff(1, 100) < 0.5, liftCoeff(1, 100)); }
{ const E = (v: V3, w: V3) => 0.5 * B.mass * len(v) ** 2 + 0.5 * B.inertia * B.mass * B.radius ** 2 * len(w) ** 2; let worst = -1; for (let i = 0; i < 400; i++) { const v: V3 = [Math.sin(i) * 15, Math.cos(i * 1.7) * 25, -1 - (i % 17)], w: V3 = [Math.sin(i * 2.1) * 300, Math.cos(i * 0.7) * 300, Math.sin(i * 0.3) * 300]; for (const s of Object.values(SURFACES)) { const r = bounce(B, v, w, [0, 0, 1], s); worst = Math.max(worst, E(r.v, r.w) - E(v, w)); } } ok('no contact creates energy (J, 2400 cases)', worst <= 1e-9, worst); }
{ const a = bounce(B, [0, 12, -9], [0, 0, 0], [0, 0, 1], SURFACES.turf), t = bounce(B, [0, 12, -9], [-250, 0, 0], [0, 0, 1], SURFACES.turf), b = bounce(B, [0, 12, -9], [250, 0, 0], [0, 0, 1], SURFACES.turf); ok('topspin leaves the bounce faster than flat, flat faster than backspin (m/s)', t.v[1] > a.v[1] && a.v[1] > b.v[1], `${t.v[1].toFixed(2)} > ${a.v[1].toFixed(2)} > ${b.v[1].toFixed(2)}`); }
{ // no tunnelling at any speed
  let out = 0; for (let i = 0; i < 300; i++) { const v: V3 = [Math.sin(i * 1.3) * 60, Math.cos(i * 0.9) * 60, Math.sin(i * 0.37) * 8], r = fly(B, [0.3, 4, 1.2], v, [0, 0, 0], {until: 1.2, colliders: PADEL_COLLIDERS, dt: 1 / 240}); r.samples.forEach((s, j) => { if (s.p[2] < B.radius - 1e-4) out++; const q = r.samples[Math.max(0, j - 1)].p; for (const [ax, lim] of [[1, 0], [1, 20], [0, -5], [0, 5]] as const) if ((q[ax] - lim) * (s.p[ax] - lim) < 0) { const side = ax === 0, u = (lim - q[ax]) / (s.p[ax] - q[ax]), c = q.map((k, m) => k + (s.p[m] - k) * u), a = side ? c[1] : c[0]; if ((side ? a > 0 && a < 20 : Math.abs(a) < 5) && [[0, 0], [0.2, 0], [-0.2, 0], [0, 0.2], [0, -0.2]].every(([da, dz]) => wallSurface(side, Math.min(a + da, 20 - a - da), c[2] + dz))) out++; } }); } ok('samples under the floor or steps through a wall (20 cm away from its edges) in 300 shots at up to 216 km/h, 1/240 s', out === 0, out); }
for (const [k, s] of Object.entries(SHOTS)) {
  const r = playShot(s), f = r.hits.find((h) => h.kind === 'floor'), miss = f ? Math.hypot(f.p[0] - s.to[0], f.p[1] - s.to[1]) : 9, over = (() => { for (let i = 1; i < r.samples.length; i++) { const a = r.samples[i - 1].p, b = r.samples[i].p; if ((a[1] - 10) * (b[1] - 10) <= 0 && a[1] !== b[1]) return b[2] - B.radius - netHeight(b[0]); } return -1; })();
  ok(`${k}: lands on its target, ${(len(r.v0) * 3.6).toFixed(0)} km/h, ${rpm(r.w0).toFixed(0)} rpm, over the net by ${(over * 100).toFixed(0)} cm`, miss < 0.01 && over > 0 && r.hits[0].kind === 'floor' && Math.abs(s.to[0]) < COURT.W / 2 && s.to[1] < COURT.L, miss);
}
{ const a = JSON.stringify(playShot(SHOTS.vibora)), b = JSON.stringify(playShot(SHOTS.vibora)); ok('the same stroke twice is identical to the last bit', a === b, a.length); }
{ const v = aim(B, [0, 0, 1], [0, 0, 0], [3, 14], 1); const p = fly(B, [0, 0, 1], v, [0, 0, 0], {until: 1}).samples.slice(-1)[0].p; ok('aim: error at the target (m)', len(sub(p, add([3, 14, B.radius], [0, 0, 0]))) < 1e-4, len(sub(p, [3, 14, B.radius]))); }
console.log(`${n - bad} of ${n} rules pass`);
if (bad) process.exit(1);
