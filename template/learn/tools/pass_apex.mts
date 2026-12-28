// E2A Learn: pass apex audit (2026-12-13, E2AL-008 V3, audit finding S-HIGHPASS / SYS-2). Detects, never edits.
// Samples the rendered ball path (ballV33 = the v33 render's ballistic flights; sample() for legacy plays) of every pass
// and reports its apex and flight time. Half-court cap: apex <= 3.4 m (exit 1 above --cap).
//   npx tsx learn/tools/pass_apex.mts tactical/plays/x.json [...] [--cap 3.4]
import fs from 'node:fs';
import {sample} from '../../src/tactical/play.ts';
import {ballV33} from '../../src/t3d/realism-v3-3/motion33.ts';

const args = process.argv.slice(2);
const ci = args.indexOf('--cap');
const cap = ci >= 0 ? Number(args[ci + 1]) : 3.4;
const files = args.filter((f) => f.endsWith('.json'));
if (files.some((f) => (JSON.parse(fs.readFileSync(f, 'utf8')).realism ?? 0) >= 2)) await import('../../src/t3d/rig.ts');
let bad = 0, worst = 0;
for (const f of files) {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const p: any = JSON.parse(fs.readFileSync(f, 'utf8'));
  const v33 = !!p.v33 && (p.realism ?? 0) >= 2;
  for (const e of p.ball) {
    if (e.type !== 'pass') continue;
    let zmax = 0, tz = e.t0;
    for (let t = e.t0; t <= e.t1; t += 1 / 120) {
      const z = v33 ? ballV33(p, t)[2] : (sample(p, t).ball.pos[2] ?? 0);
      if (z > zmax) { zmax = z; tz = t; }
    }
    worst = Math.max(worst, zmax);
    const over = zmax > cap;
    bad += over ? 1 : 0;
    if (over || e.style === 'overhead' || zmax > 2.8)
      console.log(`${over ? 'OVER' : 'ok  '} ${p.id} pass ${e.from}->${e.to} ${e.style} ${e.t0}-${e.t1} (${(e.t1 - e.t0).toFixed(2)} s) apex ${zmax.toFixed(2)} m at ${tz.toFixed(2)}`);
  }
}
console.log(`${files.length} plays: ${bad} passes over ${cap} m, highest ${worst.toFixed(2)} m`);
process.exit(bad ? 1 : 0);
