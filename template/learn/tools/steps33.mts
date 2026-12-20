// Dump the V3.3 step plan (lift/land per foot) of one player in a time window, with root speed and planted-foot reach.
//   npx tsx learn/tools/steps33.mts play.json ID t0 t1
import fs from 'node:fs';
import '../../src/t3d/rig.ts';
import {clip33For} from '../../src/t3d/realism-v3-3/clips33.ts';
import {posAt} from '../../src/tactical/play.ts';
const [f, id, a, b] = process.argv.slice(2);
const play = JSON.parse(fs.readFileSync(f, 'utf8'));
const c = clip33For(play, id)!;
const t0 = +a, t1 = +b;
const sp = (t: number) => { const p = posAt(play.tracks[id], t - 0.02), q = posAt(play.tracks[id], t + 0.02); return Math.hypot(q[0] - p[0], q[1] - p[1]) / 0.04; };
for (const s of c.steps) if (s.land > t0 - 0.4 && s.lift < t1 + 0.4) console.log(`side ${s.s} lift ${s.lift.toFixed(3)} land ${s.land.toFixed(3)} f ${s.f?.toFixed?.(2)} l ${s.l?.toFixed?.(2)} sp@land ${sp(s.land).toFixed(2)}${s.air ? ' AIR' : ''}`);
console.log('pivots', JSON.stringify(c.pivots.filter((p) => p.t1 > t0 && p.t0 < t1)));
console.log('script', JSON.stringify((c as any).script?.filter?.((s: any) => (s.t1 ?? s.t ?? 0) > t0 - 1 && (s.t0 ?? s.t ?? 0) < t1 + 1)).slice(0, 1500));
