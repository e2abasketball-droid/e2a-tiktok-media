// Lab shotarc: catalogue-wide parity hash of the engine sampler (ball + player positions) for every play in
// template/tactical/plays at 30 Hz. Run before/after an engine edit and diff the outputs (one sha256 per play).
//   cd template && node --experimental-strip-types ../tools/lab/shotarc/parity_hash.mts out.json
import fs from 'node:fs';
import crypto from 'node:crypto';
import path from 'node:path';
import {sample} from '../../../template/src/tactical/play.ts';

const out = process.argv[2];
const dir = path.resolve(import.meta.dirname, '../../../template/tactical/plays');
const res: Record<string, string> = {};
for (const f of fs.readdirSync(dir).filter((x) => x.endsWith('.json')).sort()) {
  let play;
  try { play = JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8')); } catch { continue; }
  if (!play || !Array.isArray(play.ball) || !play.players || !play.duration) continue;
  const h = crypto.createHash('sha256');
  try {
    for (let i = 0; i <= Math.round(play.duration * 30); i++) {
      const s = sample(play, i / 30);
      h.update(JSON.stringify([s.ball.pos, s.ball.holder ?? null, s.ball.inFlight ?? null, Object.values(s.players).map((p) => p.pos)]));
    }
    res[f.slice(0, -5)] = h.digest('hex');
  } catch (e) { res[f.slice(0, -5)] = 'ERROR ' + String(e).slice(0, 80); }
}
fs.writeFileSync(out, JSON.stringify(res, null, 1));
console.log(`hashed ${Object.keys(res).length} plays -> ${out}`);
