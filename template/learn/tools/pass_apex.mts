// E2A Learn - pass apex audit (13 Dec 2026, E2AL-001 V4 audit F-001: a 1.77 s skip pass peaked at 5.4 m and left the
// frame). Samples the engine ball (same sampler as ball_contact_audit, v33 rig loaded for realism >= 2) on every pass and
// prints the apex; exit 1 if any pass peaks above --cap (default 3.4 m).
//   npx tsx learn/tools/pass_apex.mts tactical/plays/x.json [...] [--cap 3.4] [--json out.json]
import fs from 'node:fs';
import {sample} from '../../src/tactical/play.ts';

const args = process.argv.slice(2);
const ci = args.indexOf('--cap'), ji = args.indexOf('--json');
const cap = ci >= 0 ? +args[ci + 1] : 3.4;
const files = args.filter((f, i) => f.endsWith('.json') && (ji < 0 || i !== ji + 1));
// the V3.3 athletes fly the ball as gravity arcs between body-derived release / catch points (motion33 ballV33): that
// is the ball the render shows (the engine sampler's fixed-arc fallback under-reads a long skip by ~1.8 m)
await import('../../src/t3d/rig.ts');
const {ballV33} = await import('../../src/t3d/realism-v3-3/motion33.ts');
const zAt = (p: any, t: number) => (p.realism ?? 0) >= 2 ? ballV33(p, t)[2] : (sample(p, t).ball.pos[2] ?? 0);
const rows: {play: string; pass: string; t0: number; t1: number; apex: number; at: number}[] = [];
for (const f of files) {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const p: any = JSON.parse(fs.readFileSync(f, 'utf8'));
  for (const e of p.ball) {
    if (e.type !== 'pass') continue;
    let apex = 0, at = e.t0;
    for (let t = e.t0; t <= e.t1; t += 1 / 120) {
      const z = zAt(p, t);
      if (z > apex) { apex = z; at = t; }
    }
    rows.push({play: p.id, pass: `${e.from}→${e.to} ${e.style}`, t0: e.t0, t1: e.t1, apex: +apex.toFixed(2), at: +at.toFixed(2)});
  }
}
const bad = rows.filter((r) => r.apex > cap);
for (const r of rows.filter((r) => r.apex > 2.6 || r.pass.includes('overhead'))) console.log(`${r.apex > cap ? 'FAIL' : 'ok  '} [${r.play}] ${r.pass} ${r.t0}-${r.t1}: apex ${r.apex} m at ${r.at}s`);
console.log(`${rows.length} passes, max apex ${Math.max(...rows.map((r) => r.apex)).toFixed(2)} m, ${bad.length} above ${cap} m`);
if (ji >= 0) fs.writeFileSync(args[ji + 1], JSON.stringify({cap, rows}, null, 1));
process.exit(bad.length ? 1 : 0);
