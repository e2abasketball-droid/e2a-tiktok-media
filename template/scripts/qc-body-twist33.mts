// E2A QC (2026-12-06, Box Elevator V2) — body-orientation coherence on the render's own motion (motionV33).
// For every player, per frame: pelvis yaw vs the planted feet, chest vs pelvis, and heading turn rate.
//   twist      |pelvis - mean planted-foot yaw| > 45 deg while BOTH feet are planted (the hips turn over locked feet);
//              natural stances keep it < ~35 deg (defensive stance with open feet ~ 25-30 deg)
//   torso      |chest - pelvis| > 50 deg (spine torsion beyond a natural shoulder lead)
//   spin       heading rate > 7 rad/s for >= 3 frames on the ground (instant 90/180 deg turns)
//   npx tsx scripts/qc-body-twist33.mts <play.json> [--hz 30] [--json out.json] [--players O5,X3]
import fs from 'node:fs';
import '../src/t3d/rig.ts';
import '../src/t3d/players/index.ts';
import {PLAYER3D_V32} from '../src/t3d/realism-v3-2/index.ts';
import {motionV33} from '../src/t3d/realism-v3-3/motion33.ts';
const args = process.argv.slice(2);
const f = args[0];
const opt = (k: string) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : undefined; };
const hz = Number(opt('--hz') ?? 30);
const play = JSON.parse(fs.readFileSync(f, 'utf8'));
const only = opt('--players')?.split(',');
const W = (x: number) => Math.atan2(Math.sin(x), Math.cos(x));
const D = (x: number) => (x * 180) / Math.PI;
const res: Record<string, {twist: number; torso: number; spin: number; worst: [number, number][]; events: string[]}> = {};
for (const p of play.players) {
  if (only && !only.includes(p.id)) continue;
  const rig = PLAYER3D_V32[p.team === 'X' ? 'def' : 'off'].rig;
  const r = {twist: 0, torso: 0, spin: 0, worst: [] as [number, number][], events: [] as string[]};
  let prevH: number | null = null, spinRun = 0, tw0: number | null = null, twMax = 0;
  const N = Math.round(play.duration * hz);
  for (let i = 0; i <= N; i++) {
    const t = i / hz;
    const m = motionV33(play, p.id, t, rig);
    if (!m) continue;
    const b = m.body;
    const both = b.feet[0].planted && b.feet[1].planted && b.air <= 0.01;
    const fy = b.feet[0].yaw + W(b.feet[1].yaw - b.feet[0].yaw) / 2;
    const tw = Math.abs(D(W(b.hipYaw - fy)));
    const to = Math.abs(D(W(b.chestYaw - b.hipYaw)));
    if (both && tw > 45) { r.twist++; if (tw0 === null) tw0 = t; twMax = Math.max(twMax, tw); }
    else if (tw0 !== null) { r.events.push(`twist ${tw0.toFixed(2)}-${t.toFixed(2)} s max ${twMax.toFixed(0)} deg`); tw0 = null; twMax = 0; }
    if (to > 50) r.torso++;
    if (prevH !== null) {
      const rate = Math.abs(W(b.h - prevH)) * hz;
      spinRun = rate > 7 && b.air <= 0.01 ? spinRun + 1 : 0;
      if (spinRun === 3) r.events.push(`spin ${t.toFixed(2)} s ${rate.toFixed(1)} rad/s`);
      if (spinRun >= 3) r.spin++;
    }
    prevH = b.h;
  }
  if (tw0 !== null) r.events.push(`twist ${tw0.toFixed(2)}-end max ${twMax.toFixed(0)} deg`);
  res[p.id] = r;
}
let bad = 0;
for (const [id, r] of Object.entries(res)) {
  const ok = !r.twist && !r.spin && !r.torso;
  if (!ok) bad++;
  console.log(`${ok ? 'PASS' : 'FAIL'} ${id}: twist ${r.twist} fr, torso ${r.torso} fr, spin ${r.spin} fr${r.events.length ? '  | ' + r.events.join('; ') : ''}`);
}
const out = opt('--json');
if (out) fs.writeFileSync(out, JSON.stringify(res, null, 1));
console.log(bad ? `${bad} player(s) FAIL` : 'ALL PASS');
