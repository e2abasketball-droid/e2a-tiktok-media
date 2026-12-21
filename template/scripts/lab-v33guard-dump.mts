// E2A Innovation Lab S2 (v33guard, 2026-12-21) — V3.3 solve dump / crash scan (read-only, no engine change).
// Runs the SAME pure functions the V3.3 renderer calls per frame (Scene.tsx: ballV33(play, t) and, per player,
// athleteV33(play, id, t, rig, ballCtx) -> bones/hips/scale/cloth) on a time grid and writes, per play, a sha256 of every
// output float (full precision) plus the first error. Used to prove the motion33 hand-off guard is crash-only:
// identical hashes before/after on every play that already solved.
//   npx tsx scripts/lab-v33guard-dump.mts --out o.json [--hz 30] [--athletes 10] [--ids a,b] [--all] [play.json ...]
//   --hz        ball + motionV33 grid (default 30 = the render frame rate), plus 120 Hz inside every hand-off window
//   --athletes  athleteV33 grid for the parity hash (default 10 Hz; 0 = skip, crash scan only)
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import '../src/t3d/rig.ts';
import '../src/t3d/players/index.ts';
import {sample} from '../src/tactical/play.ts';
import type {Play} from '../src/tactical/play.ts';
import {PLAYER3D_V33, athleteV33, ballV33, resetV33Caches} from '../src/t3d/realism-v3-3/index.ts';
import {motionV33} from '../src/t3d/realism-v3-3/motion33.ts';
import {source33} from '../src/t3d/realism-v3-3/clips33.ts';

const args = process.argv.slice(2);
const opt = (k: string, d: string) => (args.includes(k) ? args[args.indexOf(k) + 1] : d);
const out = opt('--out', '/tmp/lab/v33guard/dump.json');
const HZ = Number(opt('--hz', '30'));
const AHZ = Number(opt('--athletes', '10'));
const PLAYS = path.resolve(import.meta.dirname, '../tactical/plays');
let files = args.filter((a, i) => a.endsWith('.json') && args[i - 1] !== '--out');
if (args.includes('--all')) files = fs.readdirSync(PLAYS).filter((f) => f.endsWith('.json')).sort().map((f) => path.join(PLAYS, f));
const ids = opt('--ids', '');
if (ids) files = files.concat(ids.split(',').map((i) => path.join(PLAYS, `${i}.json`)));

type Ev = {type: string; style?: string; t0?: number; t1?: number; from?: string; to?: string};
const res: Record<string, unknown> = {};
const rigOf = (play: Play, id: string) => PLAYER3D_V33[play.players.find((p) => p.id === id)?.team === 'X' ? 'def' : 'off'].rig;
for (const f of files) {
  let play: Play;
  try {
    play = JSON.parse(fs.readFileSync(f, 'utf8'));
  } catch {
    continue;
  }
  if (!play || !Array.isArray((play as {ball?: unknown}).ball) || !play.tracks || !play.duration) continue;
  resetV33Caches();
  const h = crypto.createHash('sha256');
  const feed = (x: unknown) => h.update(JSON.stringify(x) + '\n');
  const ho = (play.ball as Ev[]).filter((e) => e.type === 'pass' && e.style === 'handoff');
  const ts = new Set<number>();
  for (let k = 0; k <= Math.round(play.duration * HZ); k++) ts.add(Math.min(play.duration, k / HZ));
  for (const e of ho) for (let t = Math.max(0, e.t0! - 0.6); t <= Math.min(play.duration, e.t1! + 0.3); t += 1 / 120) ts.add(Math.round(t * 1e6) / 1e6);
  const grid = [...ts].sort((a, z) => a - z);
  const rec: {sha?: string; err?: string; errT?: number; errStack?: string; handoffs: number; compiled: boolean; sources: Record<string, string>; ms?: number} = {
    handoffs: ho.length, compiled: (play as {v33?: string}).v33 === 'compile', sources: {},
  };
  const t0 = Date.now();
  let cur = -1;
  try {
    for (const p of play.players) rec.sources[p.id] = source33(play, p.id);
    for (const t of grid) {
      cur = t;
      feed(['b', t, ballV33(play, t)]);
      for (const p of play.players) {
        const m = motionV33(play, p.id, t, rigOf(play, p.id));
        feed(['m', p.id, t, m ? [m.ball ?? null, m.arms.tip, m.arms.palm, m.body.pelvis, m.held] : null]);
      }
    }
    if (AHZ > 0) {
      for (let k = 0; k <= Math.round(play.duration * AHZ); k++) {
        const t = Math.min(play.duration, k / AHZ);
        cur = t;
        const b = sample(play, t).ball;
        const bc = {holder: b.holder, pos: b.pos, lag: sample(play, Math.max(0, t - 0.2)).ball.pos};
        for (const p of play.players) {
          const a = athleteV33(play, p.id, t, rigOf(play, p.id), bc);
          feed(['a', p.id, t, a.sc, a.fr.hips, a.fr.bones, a.ball ?? null, a.source, a.cloth]);
        }
      }
    }
    rec.sha = h.digest('hex');
  } catch (e) {
    rec.err = String((e as Error).message ?? e);
    rec.errT = cur;
    rec.errStack = String((e as Error).stack ?? '').split('\n').slice(1, 3).map((s) => s.trim()).join(' | ');
  }
  rec.ms = Date.now() - t0;
  res[play.id] = rec;
  process.stderr.write(`${play.id} ${rec.err ? 'ERR ' + rec.err : 'ok ' + rec.sha} ${rec.ms}ms\n`);
}
fs.writeFileSync(out, JSON.stringify(res, null, 1));
console.log(`wrote ${out}: ${Object.keys(res).length} plays, ${Object.values(res).filter((r) => (r as {err?: string}).err).length} errors`);
