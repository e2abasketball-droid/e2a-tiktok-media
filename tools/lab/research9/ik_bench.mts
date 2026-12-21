// research9: E2A analytic two-bone IK (template/src/t3d/rig.ts ik2) vs three.js CCDIKSolver (three/examples, MIT,
// already in node_modules: no install) on a leg chain (thigh 0.45 m, shin 0.43 m), 2000 random reachable targets and a
// smooth 4 s stride path. Metrics: end-effector error, knee on the pole side (no backward knees), knee frame-to-frame jump,
// microseconds per solve. Run from the repo root:
//   node --experimental-strip-types tools/lab/research9/ik_bench.mts [--out res.json]
import path from 'node:path';
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../../..');
const {ik2} = await import(pathToFileURL(path.join(ROOT, 'template/src/t3d/rig.ts')).href);
const THREE = await import(pathToFileURL(path.join(ROOT, 'template/node_modules/three/build/three.module.js')).href);
const {CCDIKSolver} = await import(pathToFileURL(path.join(ROOT, 'template/node_modules/three/examples/jsm/animation/CCDIKSolver.js')).href);
type V3 = [number, number, number];
const A = 0.45, B = 0.43, HIP: V3 = [0, 0, 0.95], POLE: V3 = [1, 0, 0]; // knee points forward (+x)
let seed = 7; const rnd = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);
const targets: V3[] = [];
while (targets.length < 2000) {
  const t: V3 = [rnd() * 1.2 - 0.6, rnd() * 0.8 - 0.4, rnd() * 0.9];
  const L = Math.hypot(t[0] - HIP[0], t[1] - HIP[1], t[2] - HIP[2]);
  if (L > 0.1 && L < (A + B) * 0.98) targets.push(t);
}
const path4: V3[] = Array.from({length: 240}, (_, i) => { const ph = (i / 60) * 2 * Math.PI * 1.6; return [0.25 * Math.sin(ph), 0.05, 0.08 + 0.1 * Math.max(0, Math.cos(ph))]; });

// three.js chain: root bone at the hip, knee, ankle (+ effector)
const mkChain = () => {
  const bones = [new THREE.Bone(), new THREE.Bone(), new THREE.Bone()];
  bones[0].position.set(...HIP); bones[1].position.set(0, 0, -A); bones[2].position.set(0, 0, -B);
  bones[0].add(bones[1]); bones[1].add(bones[2]);
  // slight forward pre-bend so CCD starts on the pole side
  bones[1].rotation.y = 0.05;
  const skel = new THREE.Skeleton(bones);
  const geom = new THREE.BufferGeometry(); geom.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0], 3));
  geom.setAttribute('skinIndex', new THREE.Uint16BufferAttribute([0, 0, 0, 0], 4)); geom.setAttribute('skinWeight', new THREE.Float32BufferAttribute([1, 0, 0, 0], 4));
  const mesh = new THREE.SkinnedMesh(geom, new THREE.MeshBasicMaterial());
  const tgt = new THREE.Bone(); skel.bones.push(tgt);
  mesh.add(bones[0]); mesh.add(tgt); mesh.bind(new THREE.Skeleton([...bones, tgt]));
  return {mesh, bones, tgt};
};
const runCCD = (iters: number, list: V3[], limitKnee: boolean) => {
  const {mesh, bones, tgt} = mkChain();
  const knee = limitKnee ? {index: 1, rotationMin: new THREE.Vector3(0, 0, 0), rotationMax: new THREE.Vector3(0, 2.6, 0)} : {index: 1};
  const solver = new CCDIKSolver(mesh, [{target: 3, effector: 2, links: [knee, {index: 0}], iteration: iters, minAngle: 0, maxAngle: 1}]);
  const out: {err: number; poleOk: boolean; knee: V3}[] = [];
  const v = new THREE.Vector3();
  const t0 = performance.now();
  for (const t of list) {
    tgt.position.set(...t); mesh.updateMatrixWorld(true);
    solver.update();
    bones[2].getWorldPosition(v); const e: V3 = [v.x, v.y, v.z];
    bones[1].getWorldPosition(v); const k: V3 = [v.x, v.y, v.z];
    out.push({err: Math.hypot(e[0] - t[0], e[1] - t[1], e[2] - t[2]), poleOk: k[0] - (HIP[0] + e[0]) / 2 > -1e-4, knee: k});
  }
  return {out, us: (performance.now() - t0) * 1000 / list.length};
};
const runIK2 = (list: V3[]) => {
  const out: {err: number; poleOk: boolean; knee: V3}[] = [];
  const t0 = performance.now();
  for (const t of list) { const {mid, end} = ik2(HIP, t, A, B, POLE); out.push({err: Math.hypot(end[0] - t[0], end[1] - t[1], end[2] - t[2]), poleOk: mid[0] - (HIP[0] + end[0]) / 2 > -1e-4, knee: mid}); }
  return {out, us: (performance.now() - t0) * 1000 / list.length};
};
const stats = (r: {out: {err: number; poleOk: boolean; knee: V3}[]; us: number}, smooth?: {out: {knee: V3}[]}) => {
  const e = r.out.map((o) => o.err * 1000).sort((x, y) => x - y);
  let jump = 0; if (smooth) for (let i = 1; i < smooth.out.length; i++) { const a = smooth.out[i - 1].knee, b = smooth.out[i].knee; jump = Math.max(jump, Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) * 1000); }
  return {err_mm_p50: +e[Math.floor(e.length * 0.5)].toFixed(3), err_mm_p99: +e[Math.floor(e.length * 0.99)].toFixed(3), knee_on_pole_side_pct: +(100 * r.out.filter((o) => o.poleOk).length / r.out.length).toFixed(1), us_per_solve: +r.us.toFixed(2), knee_max_jump_mm_stride: smooth ? +jump.toFixed(1) : null};
};
const res: Record<string, unknown> = {date: new Date().toISOString(), targets: targets.length, stride_frames: path4.length};
res['E2A ik2 (analytic)'] = stats(runIK2(targets), runIK2(path4));
for (const it of [1, 5, 20]) for (const lim of [false, true]) res[`three CCD it=${it}${lim ? ' +knee limit' : ''}`] = stats(runCCD(it, targets, lim), runCCD(it, path4, lim));
const i = process.argv.indexOf('--out'); if (i > 0) fs.writeFileSync(process.argv[i + 1], JSON.stringify(res, null, 1));
console.log(JSON.stringify(res, null, 1));
