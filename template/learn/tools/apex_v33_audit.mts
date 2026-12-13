// E2A Learn: PASS APEX audit (reusable; detects, never edits). Highest ball point of every pass flight, sampled with
// the same sample() the render uses (v33 = ballistic arc between body-derived release and catch points, so the apex
// comes from the FLIGHT TIME, not from the play's `arc`), plus whether the ball leaves the authored cap.
//   npx tsx learn/tools/apex_v33_audit.mts tactical/plays/x.json [...] [--cap 3.4] [--json out.json]
// Exit code 1 when any pass apex is above max(cap, its own arc + 0.05).
import fs from 'node:fs';
import {sample} from '../../src/tactical/play.ts';

const args = process.argv.slice(2);
const ji = args.indexOf('--json'), ci = args.indexOf('--cap');
const out = ji >= 0 ? args[ji + 1] : undefined;
const CAP = ci >= 0 ? Number(args[ci + 1]) : 3.4;
const files = args.filter((f, i) => f.endsWith('.json') && i !== ji + 1);
if (files.some((f) => (JSON.parse(fs.readFileSync(f, 'utf8')).realism ?? 0) >= 2)) await import('../../src/t3d/rig.ts');
const {flightAt33} = await import('../../src/t3d/realism-v3-3/motion33.ts');
const rows: {play: string; pass: string; t0: number; t1: number; fl: number; arc: number | null; apex: number; ok: boolean}[] = [];
for (const f of files) {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const p: any = JSON.parse(fs.readFileSync(f, 'utf8'));
  for (const e of p.ball) {
    if (e.type !== 'pass' || e.style === 'handoff') continue;
    let apex = 0;
    for (let t = e.t0; t <= e.t1; t += 1 / 120) apex = Math.max(apex, (p.athleteRenderer === 'v33' || (p.realism ?? 0) >= 3 ? flightAt33(p, t)?.p[2] : undefined) ?? sample(p, t).ball.pos[2]);
    const lim = Math.max(CAP, (e.arc ?? 0) + 0.05);
    rows.push({play: p.id, pass: `${e.from}→${e.to} ${e.style}`, t0: e.t0, t1: e.t1, fl: +(e.t1 - e.t0).toFixed(3), arc: e.arc ?? null, apex: +apex.toFixed(2), ok: apex <= lim});
  }
}
for (const r of rows.filter((r) => r.apex > 3.0).sort((a, b) => b.apex - a.apex))
  console.log(`${r.ok ? '  ' : '!!'} ${r.apex.toFixed(2)} m  fl ${r.fl.toFixed(2)} s  arc ${r.arc ?? '-'}  ${r.play}  ${r.pass} @${r.t0}`);
const bad = rows.filter((r) => !r.ok).length;
console.log(`${rows.length} passes, ${rows.filter((r) => r.apex > 3.0).length} above 3.0 m, ${bad} above cap (${CAP} or own arc)`);
if (out) fs.writeFileSync(out, JSON.stringify(rows, null, 1));
process.exit(bad ? 1 : 0);
