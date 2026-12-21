// Lab shotarc unit tests: opt-in play.shotArc = 'gravity' (template/src/tactical/play.ts) + missPath bake lookup.
//   cd template && node --experimental-strip-types ../tools/lab/shotarc/test_shot_arc.mts
import fs from 'node:fs';
import path from 'node:path';
import {sample, bakedAt, SHOT_G} from '../../../template/src/tactical/play.ts';
import type {Play} from '../../../template/src/tactical/play.ts';

const PLAYS = path.resolve(import.meta.dirname, '../../../template/tactical/plays');
const load = (id: string): Play => JSON.parse(fs.readFileSync(path.join(PLAYS, id + '.json'), 'utf8'));
let fails = 0, n = 0;
const ok = (name: string, cond: boolean, info = '') => { n++; if (!cond) fails++; console.log(`${cond ? 'PASS' : 'FAIL'} ${name}${info ? '  ' + info : ''}`); };
const near = (a: number, b: number, tol: number) => Math.abs(a - b) <= tol;
const RIM = [0, 1.575, 3.05];

const shotTest = (id: string) => {
  const base = load(id);
  const grav: Play = {...JSON.parse(JSON.stringify(base)), id: base.id + '-gtest', shotArc: 'gravity'};
  const e = base.ball.find((b) => b.type === 'shot') as {t0: number; t1: number; make?: boolean};
  const T = e.t1 - e.t0;
  const z = (p: Play, t: number) => sample(p, t).ball.pos;
  // same release (t0) and same arrival (t1, approached from inside the flight)
  const eps = 1e-6;
  const r0b = z(base, e.t0), r0g = z(grav, e.t0);
  const r1b = z(base, e.t1 - eps), r1g = z(grav, e.t1 - eps);
  ok(`${id}: release point identical at t0`, Math.hypot(r0b[0] - r0g[0], r0b[1] - r0g[1], r0b[2] - r0g[2]) < 1e-9);
  ok(`${id}: arrival point identical at t1`, Math.hypot(r1b[0] - r1g[0], r1b[1] - r1g[1], r1b[2] - r1g[2]) < 1e-4);
  // vertical acceleration by central differences, inside the flight
  const h = 1 / 240;
  const accG: number[] = [], accB: number[] = [];
  for (let t = e.t0 + 2 * h; t < e.t1 - 2 * h; t += h) {
    accG.push((z(grav, t + h)[2] - 2 * z(grav, t)[2] + z(grav, t - h)[2]) / (h * h));
    accB.push((z(base, t + h)[2] - 2 * z(base, t)[2] + z(base, t - h)[2]) / (h * h));
  }
  const mean = (a: number[]) => a.reduce((s, v) => s + v, 0) / a.length;
  ok(`${id}: gravity arc a_z = -9.81 (every sample)`, accG.every((a) => near(a, -SHOT_G, 0.02)), `mean ${mean(accG).toFixed(3)}  (engine legacy ${mean(accB).toFixed(2)})`);
  // horizontal motion unchanged (same x, y at every t)
  let dxy = 0;
  for (let t = e.t0; t < e.t1; t += h) { const a = z(base, t), b = z(grav, t); dxy = Math.max(dxy, Math.hypot(a[0] - b[0], a[1] - b[1])); }
  ok(`${id}: horizontal path unchanged`, dxy < 1e-9, `max ${dxy.toExponential(1)}`);
  // analytic apex and entry angle (same formula as tools/lab/research9/shot_arc.py)
  const d = Math.hypot(r1g[0] - r0g[0], r1g[1] - r0g[1]);
  const vz0 = (r1g[2] - r0g[2] + 0.5 * SHOT_G * T * T) / T;
  const apexA = r0g[2] + (vz0 * vz0) / (2 * SHOT_G);
  let apexM = 0;
  for (let t = e.t0; t < e.t1; t += 1 / 2000) apexM = Math.max(apexM, z(grav, t)[2]);
  ok(`${id}: apex matches analytic`, near(apexM, apexA, 0.002), `apex ${apexM.toFixed(3)} m (legacy fixed 4.75)`);
  const p1 = z(grav, e.t1 - h), p2 = z(grav, e.t1 - eps);
  const vz = (p2[2] - p1[2]) / (h - eps), vh = Math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / (h - eps);
  const entryM = (Math.atan2(-vz, vh) * 180) / Math.PI;
  const entryA = (Math.atan2(SHOT_G * T - vz0, d / T) * 180) / Math.PI;
  ok(`${id}: entry angle matches analytic`, near(entryM, entryA, 0.3), `entry ${entryM.toFixed(1)} deg (analytic ${entryA.toFixed(1)})`);
  ok(`${id}: entry angle realistic (30-55 deg)`, entryM > 30 && entryM < 55);
  // made shot: the after-basket drop starts at the rim with no jump and falls (continuity at t1)
  if (e.make !== false) {
    const a = z(grav, e.t1 + 1e-4);
    ok(`${id}: made drop continuous at t1`, Math.hypot(a[0] - RIM[0], a[1] - RIM[1], a[2] - (RIM[2] + 0.05)) < 0.01);
    const b1 = z(grav, e.t1 + 0.05);
    ok(`${id}: made drop goes down`, b1[2] < a[2]);
  }
  // everything outside the shot (and after the drop) is the same as the base play (players never change)
  let maxP = 0;
  for (let t = 0; t <= base.duration; t += 1 / 30) {
    const A = sample(base, t).players, B = sample(grav, t).players;
    for (const k of Object.keys(A)) maxP = Math.max(maxP, Math.hypot(A[k].pos[0] - B[k].pos[0], A[k].pos[1] - B[k].pos[1]));
  }
  ok(`${id}: players unchanged by the flag (1e-9: stateOf cache key rounds t to 1e-6)`, maxP < 1e-9, `max ${maxP.toExponential(2)}`);
  let maxBefore = 0;
  for (let t = 0; t < e.t0; t += 1 / 60) { const a = z(base, t), b = z(grav, t); maxBefore = Math.max(maxBefore, Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2])); }
  ok(`${id}: ball before the shot unchanged`, maxBefore === 0);
};

for (const id of ['spain-b-pop', 'stagger-a-trail', 'rules4-three', 'zone131-c-early-closeout']) shotTest(id);

// layups and dunks are NOT changed by the flag
for (const id of ['spain-a-roll', 'bhbs']) {
  const base = load(id), grav = {...JSON.parse(JSON.stringify(base)), shotArc: 'gravity'} as Play;
  let m = 0;
  for (let t = 0; t <= base.duration; t += 1 / 60) { const a = sample(base, t).ball.pos, b = sample(grav, t).ball.pos; m = Math.max(m, Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2])); }
  ok(`${id}: layup/dunk ball identical with the flag`, m === 0);
}

// missPath bake lookup
const keys: [number, number, number, number][] = [[0, 0, 1, 3], [0.1, 1, 1, 3.5], [0.2, 2, 1, 3]];
ok('bakedAt: first key at dt<=0', bakedAt(keys, -1).join() === '0,1,3');
ok('bakedAt: linear between keys', near(bakedAt(keys, 0.05)[0], 0.5, 1e-12) && near(bakedAt(keys, 0.15)[2], 3.25, 1e-12));
ok('bakedAt: clamps to the last key', bakedAt(keys, 9).join() === '2,1,3');
console.log(`\n${n - fails}/${n} PASS`);
process.exit(fails ? 1 : 0);
