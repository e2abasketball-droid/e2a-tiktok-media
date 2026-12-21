// research9: restitution calibration of Rapier vs cannon-es (floor drop from 1.8 m; expected apex = r + e^2 (h - r)).
// node tools/lab/research9/ball_physics_calib.mjs --modules /tmp/lab/research9/js/node_modules
import {createRequire} from 'node:module'; import path from 'node:path';
const i = process.argv.indexOf('--modules'); const req = createRequire(path.join(i > 0 ? process.argv[i + 1] : '/tmp/lab/research9/js/node_modules', 'x.js'));
const R = 0.121, H = 1.8, DT = 1 / 240, out = {};
for (const e of [0.62, 0.82]) {
  const want = R + e * e * (H - R);
  const RAPIER = req('@dimforge/rapier3d-compat'); await RAPIER.init();
  const w = new RAPIER.World({x: 0, y: 0, z: -9.81}); w.timestep = DT;
  w.createCollider(RAPIER.ColliderDesc.cuboid(5, 5, 0.5).setTranslation(0, 0, -0.5).setRestitution(e));
  const rb = w.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(0, 0, H).setCcdEnabled(true));
  w.createCollider(RAPIER.ColliderDesc.ball(R).setRestitution(1).setRestitutionCombineRule(RAPIER.CoefficientCombineRule.Min), rb);
  let bounced = false, apexR = 0;
  for (let k = 0; k < 600; k++) { w.step(); const v = rb.linvel().z, z = rb.translation().z; if (v > 0) bounced = true; if (bounced) apexR = Math.max(apexR, z); if (bounced && v < 0) break; }
  const C = req('cannon-es'); const cw = new C.World({gravity: new C.Vec3(0, 0, -9.81)});
  const mb = new C.Material(), mf = new C.Material(); cw.addContactMaterial(new C.ContactMaterial(mb, mf, {restitution: e, friction: 0.5}));
  const f = new C.Body({mass: 0, material: mf, shape: new C.Box(new C.Vec3(5, 5, 0.5))}); f.position.set(0, 0, -0.5); cw.addBody(f);
  const b = new C.Body({mass: 0.62, material: mb, shape: new C.Sphere(R)}); b.position.set(0, 0, H); cw.addBody(b);
  let bc = false, apexC = 0;
  for (let k = 0; k < 600; k++) { cw.step(DT); const v = b.velocity.z; if (v > 0) bc = true; if (bc) apexC = Math.max(apexC, b.position.z); if (bc && v < 0) break; }
  out[`e=${e}`] = {expected_apex: +want.toFixed(3), rapier: +apexR.toFixed(3), cannon: +apexC.toFixed(3), rapier_err_pct: +(100 * (apexR - want) / want).toFixed(1), cannon_err_pct: +(100 * (apexC - want) / want).toFixed(1)};
}
console.log(JSON.stringify(out, null, 1));
