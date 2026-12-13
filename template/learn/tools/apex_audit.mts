// E2A Learn: PASS APEX audit (2026-12-13, E2AL-013 audit C-013-2 / SYS-2). Detects, never edits.
// The v33 render flies every pass on a pure gravity arc between the body-derived release and catch points, so a long
// author flight time (fl) floats the ball far above the players (fl 2.0 s -> 6.5 m). For every pass the highest ball
// point is sampled with the same sample() the render and the other audits use.
//   npx tsx learn/tools/apex_audit.mts tactical/plays/x.json [...] [--max 3.4]
// Exit code 1 when any pass apex is above --max (default 3.4 m).
import fs from 'node:fs';
import {sample} from '../../src/tactical/play.ts';

const args = process.argv.slice(2);
const mi = args.indexOf('--max');
const MAX = mi >= 0 ? Number(args[mi + 1]) : 3.4;
const files = args.filter((f) => f.endsWith('.json'));
if (files.some((f) => (JSON.parse(fs.readFileSync(f, 'utf8')).realism ?? 0) >= 2)) await import('../../src/t3d/rig.ts');
const {flightAt33} = await import('../../src/t3d/realism-v3-3/motion33.ts');
let bad = 0, n = 0;
for (const f of files) {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const p: any = JSON.parse(fs.readFileSync(f, 'utf8'));
  for (const e of p.ball) {
    if (e.type !== 'pass') continue;
    n++;
    let top = -1, at = e.t0;
    for (let t = e.t0; t <= e.t1; t += 1 / 120) {
      const z = (p.v33 ? flightAt33(p, t)?.p[2] : undefined) ?? sample(p, t).ball.pos[2] ?? 0;   // v33 = the render's ballistic arc
      if (z > top) { top = z; at = t; }
    }
    const ok = top <= MAX + 1e-6;
    if (!ok) bad++;
    console.log(`${ok ? 'ok  ' : 'FAIL'} ${p.id.padEnd(22)} ${e.from}->${e.to} ${(e.style ?? 'chest').padEnd(8)} t ${e.t0}-${e.t1} (${(e.t1 - e.t0).toFixed(2)} s)  apex ${top.toFixed(2)} m @ ${at.toFixed(2)}`);
  }
}
console.log(`apex audit: ${n - bad}/${n} passes <= ${MAX} m`);
process.exit(bad ? 1 : 0);
