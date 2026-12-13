// E2A pass-apex audit on the RENDERED v33 ball (2026-12-13, E2AL-005 V4, SYS-2 "passes too high"). The v33 ball flies a
// gravity arc between body-derived release and catch points, so the apex depends on the FLIGHT TIME, not on the play's
// `arc` field (apex ~ mean(z0, z1) + g T^2 / 8). Same path as the render (flightAt33). Detects, never edits.
//   HIGH   a pass (not a shot / rebound) whose ball centre rises above --cap metres (default 4.5)
//   npx tsx learn/tools/pass_apex_audit.mts tactical/plays/x.json [...] [--cap 4.5] [--json out.json]
import fs from 'node:fs';
import '../../src/t3d/rig.ts';
import '../../src/t3d/players/index.ts';
import type {PlayWithActions} from '../../src/t3d/rig.ts';
import {flightAt33, resetV33Caches} from '../../src/t3d/realism-v3-3/motion33.ts';

const args = process.argv.slice(2);
const ji = args.indexOf('--json'), ci = args.indexOf('--cap');
const out = ji >= 0 ? args[ji + 1] : undefined;
const CAP = ci >= 0 ? Number(args[ci + 1]) : 4.5;
const files = args.filter((f, i) => f.endsWith('.json') && (ji < 0 || i !== ji + 1));
type Ev = {type: string; from?: string; to?: string; t0?: number; t1?: number; style?: string};
const rows: Record<string, unknown>[] = [];
let high = 0;
for (const f of files) {
  const play = JSON.parse(fs.readFileSync(f, 'utf8')) as PlayWithActions & {id: string; ball: Ev[]};
  resetV33Caches();
  for (const e of play.ball) {
    if (e.type !== 'pass' || e.style === 'handoff') continue;
    let top = -1, tTop = 0, d = 0;
    for (let t = e.t0! + 1e-3; t < e.t1!; t += 1 / 120) {
      const s = flightAt33(play as never, t);
      if (s && s.type === 'pass' && s.p[2] > top) [top, tTop] = [s.p[2], t];
    }
    const a = flightAt33(play as never, e.t0! + 1e-3), b = flightAt33(play as never, e.t1! - 1e-3);
    if (a && b) d = Math.hypot(a.p[0] - b.p[0], a.p[1] - b.p[1]);
    const fl = e.t1! - e.t0!;
    const bad = top > CAP;
    if (bad) high++;
    rows.push({play: play.id, from: e.from, to: e.to, t0: e.t0, fl: +fl.toFixed(3), dist: +d.toFixed(2), speed: +(d / fl).toFixed(1), apex: +top.toFixed(2), tApex: +tTop.toFixed(2), style: e.style, high: bad});
    if (bad || process.env.ALL) console.log(`${bad ? 'HIGH' : 'ok  '} ${play.id} ${e.from}->${e.to} t0 ${e.t0} fl ${fl.toFixed(2)} s d ${d.toFixed(1)} m ${(d / fl).toFixed(1)} m/s apex ${top.toFixed(2)} m (${e.style})`);
  }
}
console.log(`pass_apex_audit: ${rows.length} passes, ${high} above ${CAP} m`);
if (out) fs.writeFileSync(out, JSON.stringify({cap: CAP, high, rows}, null, 1));
