// E2A Graphics Engine V2: bake the CURRENT body engine (Realism V3.3) of a play into the common animation format
// `e2a.anim/v1` (docs/graphics-engine-v2/CONTRACTS.md), so the old and the new motion engines can be measured, rendered
// and exported (WebGL, Blender) through exactly the same path. Read-only for the play file.
//   node --experimental-strip-types --no-warnings --import ../tools/lab/ball/json_hook.mjs scripts/gev2-bake-v33.mts \
//        tactical/plays/<id>.json <out.anim.json> [fps=60] [--set v33=compile] [--set kitSet=iqfull] ...
import fs from 'node:fs';
import {setBodies} from '../src/t3d/rig.ts';
import '../src/t3d/players/index.ts';
import {sample} from '../src/tactical/play.ts';
import type {PlayWithActions} from '../src/t3d/rig.ts';
import {PLAYER3D_V32} from '../src/t3d/realism-v3-2/index.ts';
import {athleteV33} from '../src/t3d/realism-v3-3/scene33.ts';
import {ballV33, resetV33Caches} from '../src/t3d/realism-v3-3/motion33.ts';

const argv = process.argv.slice(2);
const [file, outF] = argv;
const FPS = Number(argv[2] && !argv[2].startsWith('--') ? argv[2] : 60);
const play = JSON.parse(fs.readFileSync(file, 'utf8')) as PlayWithActions;
for (let i = 0; i < argv.length; i++) {
  if (argv[i] !== '--set') continue;
  const [k, v] = argv[i + 1].split('=');
  let val: unknown = v;
  try { val = JSON.parse(v); } catch { /* plain string */ }
  (play as unknown as Record<string, unknown>)[k] = val;
}
// --outside-hand: a finish without an authored `hand` uses the hand away from the defence: the left one on the left side of the basket (x > 0
// seen by the attack), the right one on the right side, in the middle the one far from the nearest defender
if (argv.includes('--outside-hand')) {
  for (const e of play.ball as {type: string; player?: string; t0: number; hand?: number; dunk?: boolean}[]) {
    if (e.type !== 'layup' || e.hand !== undefined || e.dunk || !e.player) continue;
    const P = sample(play, Math.max(0, e.t0 - 0.3)).players;
    const at = (id: string) => P[id].pos;
    const me = at(e.player);
    const team = play.players.find((p) => p.id === e.player)!.team;
    const foes = play.players.filter((p) => p.team !== team).map((p) => at(p.id)).sort((a, b) => Math.hypot(a[0] - me[0], a[1] - me[1]) - Math.hypot(b[0] - me[0], b[1] - me[1]));
    e.hand = Math.abs(me[0]) > 0.6 ? (me[0] > 0 ? -1 : 1) : foes[0][0] > me[0] ? 1 : -1;
    console.log(`finish of ${e.player}: ${e.hand > 0 ? 'right' : 'left'} hand (x ${me[0].toFixed(2)} m, nearest defender ${Math.abs(foes[0][0] - me[0]).toFixed(2)} m to his ${foes[0][0] > me[0] ? 'left' : 'right'})`);
  }
}
const N = Math.round(play.duration * FPS) + 1;
const b64 = (a: ArrayBufferView) => Buffer.from(a.buffer, a.byteOffset, a.byteLength).toString('base64');
resetV33Caches();
// opt-in (Zone Busters 17, 1 Jan 2027): `play.bodies = {X4: [1.88, 0.92]}` = [height m, build] per player id (rig.ts setBodies, as Scene.tsx does);
// without it the PLAYER_HEIGHTS / PLAYER_BUILD tables apply unchanged
setBodies((play as {bodies?: Record<string, [number, number]>}).bodies);
const players: Record<string, unknown> = {};
let names: string[] = [];
for (const p of play.players) {
  const rig = PLAYER3D_V32[p.team === 'X' ? 'def' : 'off'].rig;
  names = rig.bones.map((b) => b.name);
  const q = new Int16Array(N * names.length * 4);
  const hips = new Float32Array(N * 3);
  const feet = new Float32Array(N * 8); // per foot: anchor x, y, z, support (0..1)
  const morphNames: string[] = [];
  const morphs: number[][] = [];
  const cloth = new Float32Array(N * 12); // jersey sway xyz twist flutter phase | shorts same
  let sc = 1;
  let src = '';
  for (let f = 0; f < N; f++) {
    const t = Math.min(play.duration, f / FPS);
    const b = sample(play, t).ball;
    const a = athleteV33(play, p.id, t, rig, {holder: b.holder, pos: b.pos, lag: sample(play, Math.max(0, t - 0.2)).ball.pos});
    sc = a.sc;
    src = a.source;
    names.forEach((n, i) => { const v = a.fr.bones[n]; for (let k = 0; k < 4; k++) q[(f * names.length + i) * 4 + k] = Math.round(v[k] * 32767); });
    hips.set(a.fr.hips, f * 3);
    a.debug?.feet.forEach((g, i) => { feet.set([g.g[0], g.g[1], g.g[2], g.support], f * 8 + i * 4); });
    for (const m of Object.keys(a.fr.morph)) if (!morphNames.includes(m)) { morphNames.push(m); morphs.push(new Array(f).fill(0)); }
    morphNames.forEach((m, i) => { morphs[i][f] = a.fr.morph[m] ?? 0; });
    [a.cloth.jersey, a.cloth.shorts].forEach((c, i) => { if (c) cloth.set([...c.sway, c.twist, c.flutter, c.phase], f * 12 + i * 6); });
  }
  players[p.id] = {team: p.team, rig: p.team === 'X' ? 'e2a-def-v32' : 'e2a-off-v32', sc, source: src, q: b64(q), hips: b64(hips), feet: b64(feet),
    morphNames, morph: b64(new Float32Array(morphs.flat())), cloth: b64(cloth)};
}
const bp = new Float32Array(N * 3);
const holder: (string | null)[] = [];
const flight: (string | null)[] = [];
for (let f = 0; f < N; f++) {
  const t = Math.min(play.duration, f / FPS);
  bp.set(ballV33(play, t), f * 3);
  const s = sample(play, t).ball;
  holder.push(s.holder ?? null);
  flight.push((s.inFlight as string | undefined) ?? null);
}
const rle = (a: (string | null)[]) => a.reduce((o, v, i) => { if (!o.length || o[o.length - 1][1] !== v) o.push([i, v]); return o; }, [] as [number, string | null][]);
fs.writeFileSync(outF, JSON.stringify({schema: 'e2a.anim/v1', engine: 'v33', play: play.id, fps: FPS, n: N, duration: play.duration, bones: names, players,
  ball: {pos: b64(bp), holder: rle(holder), flight: rle(flight)}}));
console.log(`gev2-bake-v33 ${play.id}: ${N} frames at ${FPS} fps -> ${outF} (${(fs.statSync(outF).size / 1e6).toFixed(1)} MB)`);
