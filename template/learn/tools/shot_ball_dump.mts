// E2A Learn - dump the V3.3 ball (the ball the render shows) during every shot / layup / miss of the given plays, for the
// SYS-9 shot-arc framing check (learn/tools/shot_arc_frame.py). 13 Dec 2026 (E2AL-050 V2, C-050-4).
//   npx tsx learn/tools/shot_ball_dump.mts tactical/plays/x.json [...] --out /tmp/shots.json
import fs from 'node:fs';
import {sample} from '../../src/tactical/play.ts';

const args = process.argv.slice(2);
const oi = args.indexOf('--out');
const files = args.filter((f, i) => f.endsWith('.json') && (oi < 0 || i !== oi + 1));
await import('../../src/t3d/rig.ts');
const {ballV33} = await import('../../src/t3d/realism-v3-3/motion33.ts');
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const at = (p: any, t: number) => (p.realism ?? 0) >= 2 ? ballV33(p, t) : sample(p, t).ball.pos;
const out: Record<string, number[][]> = {};
for (const f of files) {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const p: any = JSON.parse(fs.readFileSync(f, 'utf8'));
  const rows: number[][] = [];
  for (const e of p.ball) {
    if (!['shot', 'layup', 'miss', 'dunk'].includes(e.type)) continue;
    const t0 = e.t0 ?? e.from, t1 = Math.min(p.duration, (e.t1 ?? e.to ?? t0 + 1.6) + 0.1);
    for (let t = t0; t <= t1; t += 1 / 30) {
      const b = at(p, t);
      rows.push([+t.toFixed(3), +b[0].toFixed(3), +b[1].toFixed(3), +(b[2] ?? 0).toFixed(3)]);
    }
  }
  out[p.id] = rows;
}
fs.writeFileSync(args[oi + 1], JSON.stringify(out));
console.log(Object.keys(out).length, 'plays,', Object.values(out).reduce((a, r) => a + r.length, 0), 'samples');
