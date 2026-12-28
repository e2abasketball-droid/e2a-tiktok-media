// EuroLeague new fouls (2026-12-05): contact probe for the two foul plays, no rendering. For each frame around the
// contact: the attacker's contact hand tip, the target's chest / pelvis, the gap between the hand and the target's
// body capsule (trunk radius), and the root distance. Usage: npx tsx scripts/nf-contact-probe.mts <play.json> <attacker> <target> <hand 0|1> <t0> <t1>
import fs from 'node:fs';
import '../src/t3d/rig.ts';
import '../src/t3d/players/index.ts';
import type {V3} from '../src/tactical/geometry.ts';
import type {PlayWithActions} from '../src/t3d/rig.ts';
import {PLAYER3D_V32} from '../src/t3d/realism-v3-2/index.ts';
import {motionV33, resetV33Caches} from '../src/t3d/realism-v3-3/motion33.ts';
const [file, A, T, hs, t0s, t1s] = process.argv.slice(2);
const play = JSON.parse(fs.readFileSync(file, 'utf8')) as PlayWithActions;
const rigOf = (id: string) => PLAYER3D_V32[play.players.find((p) => p.id === id)?.team === 'X' ? 'def' : 'off'].rig;
resetV33Caches();
const hand = Number(hs);
const segD = (p: V3, a: V3, b: V3) => {
  const ab = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
  const ap = [p[0] - a[0], p[1] - a[1], p[2] - a[2]];
  const u = Math.max(0, Math.min(1, (ap[0] * ab[0] + ap[1] * ab[1] + ap[2] * ab[2]) / (ab[0] ** 2 + ab[1] ** 2 + ab[2] ** 2)));
  return Math.hypot(ap[0] - ab[0] * u, ap[1] - ab[1] * u, ap[2] - ab[2] * u);
};
for (let t = Number(t0s); t <= Number(t1s) + 1e-9; t += 1 / 30) {
  const a = motionV33(play, A, t, rigOf(A))!;
  const b = motionV33(play, T, t, rigOf(T))!;
  const tip = a.arms.tip[hand];
  const gap = segD(tip, b.body.pelvis, b.body.chest) - 0.15;
  const head = Math.hypot(tip[0] - b.body.head[0], tip[1] - b.body.head[1], tip[2] - b.body.head[2]) - 0.11;
  const rd = Math.hypot(a.body.root[0] - b.body.root[0], a.body.root[1] - b.body.root[1]);
  console.log(t.toFixed(3), 'gapTrunk', gap.toFixed(3), 'gapHead', head.toFixed(3), 'tipZ', tip[2].toFixed(2), 'chestZ', b.body.chest[2].toFixed(2), 'rootD', rd.toFixed(2), a.arms.contact ?? '');
}
