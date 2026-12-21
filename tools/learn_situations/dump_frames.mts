// E2A Learn V005 situations: sample engine plays for the 2D player (same sample() as the 3D engine; no rig hooks).
//   node --experimental-strip-types tools/learn_situations/dump_frames.mts OUT.json FPS play1.json [play2.json ...]
// Output: {playId: {duration, fps, ids:[...], P:[[x,y,...10 players in ids order] per frame], B:[[x,y,z,holderIndex|-1]]}}
// Coordinates are COACH frame (sx = -engine x), metres, 2 decimals.
import fs from 'node:fs';
import {sample} from '../../template/src/tactical/play.ts';

const [out, fpsS, ...files] = process.argv.slice(2);
const fps = Number(fpsS);
const res: Record<string, unknown> = {};
for (const f of files) {
  const p = JSON.parse(fs.readFileSync(f, 'utf8'));
  const ids: string[] = p.players.map((x: {id: string}) => x.id);
  const P: number[][] = [], B: number[][] = [];
  const n = Math.floor(p.duration * fps + 1e-6);
  for (let i = 0; i <= n; i++) {
    const fr = sample(p, Math.min(p.duration, i / fps));
    const row: number[] = [];
    for (const id of ids) { const q = fr.players[id].pos; row.push(Math.round(-q[0] * 100) / 100, Math.round(q[1] * 100) / 100); }
    P.push(row);
    const b = fr.ball;
    B.push([Math.round(-b.pos[0] * 100) / 100, Math.round(b.pos[1] * 100) / 100, Math.round((b.pos[2] ?? 1) * 100) / 100, b.holder ? ids.indexOf(b.holder) : -1]);
  }
  const events = p.ball.map((e: Record<string, unknown>) => ({type: e.type, p: e.player ?? e.from, to: e.type === 'pass' ? e.to : undefined, t0: e.type === 'hold' ? e.from : e.t0, t1: e.type === 'hold' ? e.to : e.t1, dribble: e.dribble ? 1 : undefined, make: e.make, intercept: e.intercept ? 1 : undefined}));
  res[p.id] = {duration: p.duration, fps, ids, P, B, events, court: p.court === 'full' ? 'full' : 'half', title: p.title};
}
fs.writeFileSync(out, JSON.stringify(res));
console.log(`frames: ${Object.keys(res).length} plays -> ${out}`);
