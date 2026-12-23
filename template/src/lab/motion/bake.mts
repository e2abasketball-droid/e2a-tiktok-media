// E2A Lab — bake Motion Constraints V5 into a NEW play file (never overwrites template/tactical/plays/*).
//   node --experimental-strip-types src/lab/motion/bake.mts <in.json> <out.json> [--report r.json] [--id newId] [--revert O1:0.75,X2:0.2] [--no-yaw]
import fs from 'node:fs';
import {applyMotionV5} from './motionV5.ts';

const args = process.argv.slice(2);
const opt = (k: string) => (args.includes(k) ? args[args.indexOf(k) + 1] : undefined);
const [inp, out] = args.filter((a, i) => !a.startsWith('--') && !['--report', '--id', '--revert'].includes(args[i - 1]));
if (!inp || !out) throw new Error('usage: bake.mts in.json out.json [--report r.json] [--id id]');
if (/tactical\/plays\//.test(out)) throw new Error('refusing to write into tactical/plays/ (new ids go elsewhere)');
const play = JSON.parse(fs.readFileSync(inp, 'utf8'));
const revert: Record<string, number[]> = {};
for (const it of (opt('--revert') ?? '').split(',').filter(Boolean)) { const [id, t] = it.split(':'); (revert[id] ??= []).push(+t); }
const {play: np, report} = applyMotionV5(play, {revert, yaw: !args.includes('--no-yaw')});
np.id = opt('--id') ?? `${play.id}--mv5`;
fs.writeFileSync(out, JSON.stringify(np));
if (opt('--report')) fs.writeFileSync(opt('--report')!, JSON.stringify(report, null, 1));
console.log(JSON.stringify({id: np.id, changed: report.changed, kept: report.kept, maxEventDev: report.maxEventDev,
  maxAccScale: Math.max(1, ...report.runs.map((r) => r.accScale)), added: report.addedActions.length}));
