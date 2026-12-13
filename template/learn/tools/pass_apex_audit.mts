// E2A pass-apex audit on the RENDERED v33 ball (2026-12-13, audit C-016-1 / SYS-2: half-court passes peak <= 3.4 m).
// Same path as the render (ballV33: ballistic arc between body-derived release and catch points), so the apex is the
// one the viewer sees. The `arc` field of an overhead pass is NOT used by v33: the apex comes from the flight time.
//   npx tsx learn/tools/pass_apex_audit.mts tactical/plays/x.json [...] [--max 3.4] [--json out.json]
import fs from 'node:fs';
import '../../src/t3d/rig.ts';
import '../../src/t3d/players/index.ts';
import type {PlayWithActions} from '../../src/t3d/rig.ts';
import {ballV33, resetV33Caches} from '../../src/t3d/realism-v3-3/motion33.ts';

const args = process.argv.slice(2);
const opt = (k: string) => {
  const i = args.indexOf(k);
  return i >= 0 ? args[i + 1] : undefined;
};
const MAX = Number(opt('--max') ?? 3.4);
const out = opt('--json');
const files = args.filter((f) => f.endsWith('.json') && f !== out);
type Ev = {type: string; from?: string; to?: string; t0: number; t1: number; style?: string};
const rows: {play: string; from: string; to: string; t0: number; t1: number; T: number; style: string; apex: number; ok: boolean}[] = [];
let bad = 0;
for (const f of files) {
  const play = JSON.parse(fs.readFileSync(f, 'utf8')) as PlayWithActions & {id: string; ball: Ev[]};
  resetV33Caches();
  for (const ev of play.ball) {
    if (ev.type !== 'pass' || ev.style === 'handoff') continue;
    let apex = 0;
    for (let t = ev.t0; t <= ev.t1; t += 1 / 120) apex = Math.max(apex, ballV33(play as never, t)[2]);
    const ok = apex <= MAX;
    if (!ok) bad++;
    rows.push({play: play.id, from: ev.from!, to: ev.to!, t0: ev.t0, t1: ev.t1, T: +(ev.t1 - ev.t0).toFixed(3), style: ev.style ?? 'chest', apex: +apex.toFixed(2), ok});
  }
}
for (const r of rows) console.log(`${r.ok ? '  ' : 'XX'} ${r.play.padEnd(24)} ${r.from}->${r.to} t0 ${r.t0.toFixed(2)} T ${r.T.toFixed(2)} ${r.style.padEnd(8)} apex ${r.apex.toFixed(2)} m`);
console.log(`${rows.length} passes, ${bad} with apex > ${MAX} m`);
if (out) fs.writeFileSync(out, JSON.stringify({max: MAX, bad, rows}, null, 1));
process.exit(bad ? 1 : 0);
