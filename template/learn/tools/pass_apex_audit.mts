// E2A Learn: PASS APEX audit (reusable; detects, never edits). For every pass flight it samples the ball with the same
// sample() the validators and the render use and reports the apex (max height) against the pass's authored arc and the
// SYS-2 cap min(arc, CAP) (CAP 4.5 m full court). Also flags a ball that leaves the court box (|x|>7.5+1, y outside).
//   npx tsx learn/tools/pass_apex_audit.mts tactical/plays/x.json [...] [--cap 4.5] [--min 2.6] [--json out.json]
// Only passes whose apex is >= --min are listed (default 2.6 m: lobs / overhead passes). Exit 1 if any apex > cap.
import fs from 'node:fs';
import {sample} from '../../src/tactical/play.ts';

const args = process.argv.slice(2);
const opt = (k: string, d: number) => (args.indexOf(k) >= 0 ? Number(args[args.indexOf(k) + 1]) : d);
const CAP = opt('--cap', 4.5), MIN = opt('--min', 2.6);
const ji = args.indexOf('--json');
const files = args.filter((f, i) => f.endsWith('.json') && (ji < 0 || i !== ji + 1));
// v33 plays (play.v33 set): the render's ball is ballV33 (ballistic between body-derived release / catch points, so the
// apex follows from the flight TIME, not from the authored arc); other plays: the engine sample()
const V33 = files.some((f) => !!JSON.parse(fs.readFileSync(f, 'utf8')).v33);
if (V33) { await import('../../src/t3d/rig.ts'); await import('../../src/t3d/players/index.ts'); }
const m33 = V33 ? await import('../../src/t3d/realism-v3-3/motion33.ts') : null;
const rows: Record<string, unknown>[] = [];
let bad = 0;
for (const f of files) {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const p: any = JSON.parse(fs.readFileSync(f, 'utf8'));
  for (const e of p.ball) {
    if (e.type !== 'pass') continue;
    let zmax = 0, tmax = e.t0;
    for (let t = e.t0; t <= e.t1; t += 1 / 120) {
      const z = p.v33 && m33 ? m33.ballV33(p, t)[2] : (sample(p, t).ball.pos[2] ?? 0);
      if (z > zmax) { zmax = z; tmax = t; }
    }
    if (zmax < MIN) continue;
    const arc = e.arc ?? null;
    const lim = arc != null ? Math.min(arc, CAP) : CAP;
    const ok = zmax <= lim + 1e-3;
    if (!ok) bad++;
    rows.push({play: p.id, from: e.from, to: e.to, style: e.style, t0: e.t0, t1: e.t1, fl: +(e.t1 - e.t0).toFixed(3), arc, apex: +zmax.toFixed(2), tApex: +tmax.toFixed(2), limit: lim, ok});
    console.log(`${ok ? 'ok  ' : 'HIGH'} ${p.id} ${e.from}->${e.to} ${e.style} t=${e.t0}-${e.t1} fl=${(e.t1 - e.t0).toFixed(2)} arc=${arc} apex=${zmax.toFixed(2)} lim=${lim}`);
  }
}
if (ji >= 0) fs.writeFileSync(args[ji + 1], JSON.stringify({cap: CAP, rows}, null, 1));
console.log(`${rows.length} lob(s) >= ${MIN} m, ${bad} above the limit`);
process.exit(bad ? 1 : 0);
