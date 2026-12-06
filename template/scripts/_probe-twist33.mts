// E2A diagnosis probe (2026-12-06, Box Elevator V2): body-orientation layers of one player, from the SAME code path as
// the render (motionV33): travel direction, clip heading, pelvis (hipYaw), chest (chestYaw), both foot yaws + planted.
//   node --experimental-strip-types scripts/_probe-twist33.mts <play.json> <id> <t0> <t1> [hz=20]
import fs from 'node:fs';
import '../src/t3d/rig.ts';
import '../src/t3d/players/index.ts';
import {posAt} from '../src/tactical/play.ts';
import {PLAYER3D_V32} from '../src/t3d/realism-v3-2/index.ts';
import {motionV33} from '../src/t3d/realism-v3-3/motion33.ts';
const [f, id, a, z, hz] = process.argv.slice(2);
const play = JSON.parse(fs.readFileSync(f, 'utf8'));
const rig = PLAYER3D_V32[play.players.find((p: any) => p.id === id)?.team === 'X' ? 'def' : 'off'].rig;
const D = (x: number) => (x * 180) / Math.PI;
const W = (x: number) => Math.atan2(Math.sin(x), Math.cos(x));
const step = 1 / Number(hz ?? 20);
console.log('t      spd  travel  head   hip  chest  footL footR  plL plR  hip-feet chest-hip');
for (let t = +a; t <= +z + 1e-9; t += step) {
  const m = motionV33(play, id, t, rig)!;
  const p0 = posAt(play.tracks[id], t - 0.04), p1 = posAt(play.tracks[id], t + 0.04);
  const vx = (p1[0] - p0[0]) / 0.08, vy = (p1[1] - p0[1]) / 0.08;
  const b = m.body;
  const fy = (b.feet[0].yaw + W(b.feet[1].yaw - b.feet[0].yaw) / 2);
  console.log(t.toFixed(2).padStart(5), Math.hypot(vx, vy).toFixed(2).padStart(5), D(Math.atan2(vy, vx)).toFixed(0).padStart(6),
    D(W(b.h)).toFixed(0).padStart(6), D(W(b.hipYaw)).toFixed(0).padStart(5), D(W(b.chestYaw)).toFixed(0).padStart(6),
    D(W(b.feet[0].yaw)).toFixed(0).padStart(6), D(W(b.feet[1].yaw)).toFixed(0).padStart(5),
    b.feet[0].planted ? '  P' : '  -', b.feet[1].planted ? '  P' : '  -',
    D(W(b.hipYaw - fy)).toFixed(0).padStart(8), D(W(b.chestYaw - b.hipYaw)).toFixed(0).padStart(8));
}
