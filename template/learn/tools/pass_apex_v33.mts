// E2A pass-apex audit on the REAL v33 render ball (2026-12-13, E2AL-011 V3, finding S-HIGHPASS / rule SYS-2).
// Samples ballV33 (what the render draws) through every pass flight and reports the apex. Detects, never edits.
//   FAIL apex above the SYS-2 cap: chest / bounce 2.4 m; overhead / lob min(ev.arc, 3.4) half court, min(ev.arc, 4.0)
//   full court (play.court === 'full'). --max X overrides every cap.
//   npx tsx learn/tools/pass_apex_v33.mts tactical/plays/x.json [...] [--max 3.0] [--json out.json] [--all]
import fs from 'node:fs';
import '../../src/t3d/rig.ts';
import '../../src/t3d/players/index.ts';
import {ballV33, resetV33Caches} from '../../src/t3d/realism-v3-3/motion33.ts';

const args = process.argv.slice(2);
const ji = args.indexOf('--json');
const out = ji >= 0 ? args[ji + 1] : undefined;
const mi = args.indexOf('--max');
const MAX = mi >= 0 ? +args[mi + 1] : NaN;
const all = args.includes('--all');
const files = args.filter((f) => f.endsWith('.json') && f !== out);
const rows: object[] = [];
let nf = 0, top = 0;
for (const f of files) {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const p: any = JSON.parse(fs.readFileSync(f, 'utf8'));
  resetV33Caches();
  for (const e of p.ball) {
    if (e.type !== 'pass' || e.style === 'handoff') continue;
    let apex = 0, at = e.t0;
    for (let t = e.t0; t <= e.t1; t += 1 / 60) {
      const z = ballV33(p, t)[2];
      if (z > apex) { apex = z; at = t; }
    }
    top = Math.max(top, apex);
    const cap = !Number.isNaN(MAX) ? MAX : e.style === 'overhead' ? Math.min(e.arc ?? 9, p.court === 'full' ? 4.0 : 3.4) : 2.4;
    const level = apex > cap + 0.005 ? 'FAIL' : 'ok';
    if (level === 'FAIL') nf++;
    rows.push({play: p.id, pass: `${e.from}->${e.to} ${e.style}`, t0: e.t0, t1: e.t1, apex: +apex.toFixed(2), at: +at.toFixed(2), level});
    if (level === 'FAIL' || all) console.log(`${level} [${p.id}] ${e.from}->${e.to} (${e.style}) ${e.t0}-${e.t1} (${(e.t1 - e.t0).toFixed(2)} s): apex ${apex.toFixed(2)} m at ${at.toFixed(2)} s`);
  }
}
console.log(`pass_apex_v33: ${files.length} plays, ${rows.length} passes, highest ${top.toFixed(2)} m, ${nf} FAIL (SYS-2 caps)`);
if (out) fs.writeFileSync(out, JSON.stringify(rows, null, 1));
process.exit(nf ? 1 : 0);
