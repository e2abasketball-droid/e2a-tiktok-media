// Lab shotarc: OPTIONAL Rapier cross-check for rebound_bake.py (same FIBA geometry / coefficients as
// tools/lab/research9/ball_physics_bench.mjs). Rapier (@dimforge/rapier3d-compat, Apache-2.0) is NOT a repo dependency:
// pass --modules <dir>/node_modules of a throwaway install. Reads {p0, v0, T, hz} JSON on stdin, prints [[t,x,y,z],...].
//   echo '{"p0":[0,1.4,3.18],"v0":[0,-5,-6],"T":1.2,"hz":120}' | node tools/lab/shotarc/rapier_sim.mjs --modules /tmp/x/node_modules
import {createRequire} from 'node:module';
import path from 'node:path';
import fs from 'node:fs';

const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const req = createRequire(path.join(arg('--modules', '.'), 'x.js'));
const P = JSON.parse(fs.readFileSync(0, 'utf8'));
const C = P.const;  // geometry + coefficients come from rebound_bake.py so both models share them exactly
const RAPIER = req('@dimforge/rapier3d-compat');
await RAPIER.init();
const DT = 1 / 240;
const world = new RAPIER.World({x: 0, y: 0, z: -C.G});
world.timestep = DT;
const fixed = (desc, e, mu) => { desc.setRestitution(e).setFriction(mu); world.createCollider(desc); };
fixed(RAPIER.ColliderDesc.cuboid(20, 20, 0.5).setTranslation(0, 10, -0.5), C.E.floor, C.MU.floor);
fixed(RAPIER.ColliderDesc.cuboid(0.9, C.BOARD_T / 2, 0.525).setTranslation(0, C.BOARD_Y - C.BOARD_T / 2, 2.9 + 0.525), C.E.board, C.MU.board);
const N = 36;
for (let i = 0; i < N; i++) {
  const am = ((i + 0.5) / N) * 2 * Math.PI;
  const half = C.RING_R * Math.sin(Math.PI / N), c = C.RING_R * Math.cos(Math.PI / N);
  const q = {x: 0, y: 0, z: Math.sin(am / 2), w: Math.cos(am / 2)};
  fixed(RAPIER.ColliderDesc.capsule(half, C.TUBE).setTranslation(C.HOOP[0] + c * Math.cos(am), C.HOOP[1] + c * Math.sin(am), C.HOOP[2]).setRotation(q), C.E.rim, C.MU.rim);
}
const rb = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(...P.p0).setLinvel(...P.v0).setCcdEnabled(true));
world.createCollider(RAPIER.ColliderDesc.ball(C.BALL_R).setMass(C.BALL_M).setRestitution(1).setFriction(1)
  .setRestitutionCombineRule(RAPIER.CoefficientCombineRule.Min).setFrictionCombineRule(RAPIER.CoefficientCombineRule.Min), rb);
const out = [];
const every = Math.round(240 / P.hz);
for (let i = 0; i * DT <= P.T + 1e-9; i++) {
  const t = rb.translation(), v = rb.linvel();
  if (i % every === 0) out.push([+(i * DT).toFixed(6), t.x, t.y, t.z]);
  const s = Math.hypot(v.x, v.y, v.z), k = (0.5 * C.RHO * C.CD * Math.PI * C.BALL_R ** 2 * s) / C.BALL_M;
  rb.resetForces(true);
  rb.addForce({x: -k * v.x * C.BALL_M, y: -k * v.y * C.BALL_M, z: -k * v.z * C.BALL_M}, true);
  world.step();
}
console.log(JSON.stringify(out));
