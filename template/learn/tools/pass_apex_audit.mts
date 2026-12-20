// E2A Learn pass-apex audit (SYS-2, 2026-12-13). Detects, never edits. For every pass, samples the rendered ball path
// (same sample() as the render) and reports the apex height and flight time, and the PHYSICAL apex a real ball with
// that flight time reaches (mean of release/catch heights + g*fl^2/8): a 1.5 s overhead pass drawn at 3.4 m floats;
// the audit (and SYS-2) measures the physical apex. Gate = max(drawn, physical).
//   npx tsx learn/tools/pass_apex_audit.mts tactical/plays/x.json [...] [--max 3.4] [--json out.json]
// Exit code 1 when any apex is above --max.
import fs from 'node:fs';
import {sample} from '../../src/tactical/play.ts';

const args = process.argv.slice(2);
const ji = args.indexOf('--json');
const mi = args.indexOf('--max');
const MAX = mi >= 0 ? Number(args[mi + 1]) : 3.4;
const files = args.filter((f, i) => f.endsWith('.json') && (ji < 0 || i !== ji + 1));
if (files.some((f) => (JSON.parse(fs.readFileSync(f, 'utf8')).realism ?? 0) >= 2)) await import('../../src/t3d/rig.ts');
const rows: {play: string; pass: string; style: string; arc?: number; t0: number; fl: number; drawn: number; apex: number}[] = [];
for (const f of files) {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const p: any = JSON.parse(fs.readFileSync(f, 'utf8'));
  for (const e of p.ball) {
    if (e.type !== 'pass' || e.style === 'handoff') continue;
    let apex = 0;
    for (let t = e.t0; t <= e.t1; t += 1 / 120) apex = Math.max(apex, sample(p, t).ball.pos[2] ?? 0);
    const fl = e.t1 - e.t0;
    const zm = ((sample(p, e.t0 + 1e-3).ball.pos[2] ?? 1.5) + (sample(p, e.t1 - 1e-3).ball.pos[2] ?? 1.5)) / 2;
    const phys = e.style === 'bounce' ? 0 : zm + (9.81 * fl * fl) / 8;
    rows.push({play: p.id, pass: `${e.from}->${e.to}`, style: e.style, arc: e.arc, t0: e.t0, fl: +fl.toFixed(3), drawn: +apex.toFixed(2), apex: +Math.max(apex, phys).toFixed(2)});
  }
}
const bad = rows.filter((r) => r.apex > MAX);
for (const r of rows.filter((r) => r.apex > 3.0)) console.log(`${r.apex > MAX ? 'HIGH' : 'ok  '} ${r.play.padEnd(20)} ${r.pass} ${r.style} arc=${r.arc ?? '-'} t0=${r.t0} fl=${r.fl} drawn=${r.drawn} physical-apex=${r.apex} m`);
console.log(`pass_apex: ${rows.length} passes, ${bad.length} above ${MAX} m, max ${Math.max(...rows.map((r) => r.apex)).toFixed(2)} m`);
if (ji >= 0) fs.writeFileSync(args[ji + 1], JSON.stringify({max: MAX, rows}, null, 1));
process.exit(bad.length ? 1 : 0);
