// E2A INNOVATION LAB - ball (2026-12-20): per-frame FEET of the ball handler from the V3.3 solved bodies (athleteV33,
// the same code path as the render; idea ported from learn/tools/ball_state_audit33.mts on claude/project-thread-e0967w).
// Read-only: it changes no engine code. Output feeds tools/lab/ball/fiba_travel.py --feet (real foot plants instead of the
// centre-of-mass step heuristic).
//   node --experimental-strip-types tools/lab/ball/dump_feet33.mts template/tactical/plays/<id>.json out.json [fps=30] [--compile]
// out: {play, fps, frames:[{t, h, feet:{<holder>:[[gx,gy,planted0,support0],[gx,gy,planted1,support1]]}}]}
import fs from 'node:fs';
import '../../../template/src/t3d/rig.ts';
import '../../../template/src/t3d/players/index.ts';
import {sample} from '../../../template/src/tactical/play.ts';
import {PLAYER3D_V32} from '../../../template/src/t3d/realism-v3-2/index.ts';
import {athleteV33} from '../../../template/src/t3d/realism-v3-3/scene33.ts';
import {resetV33Caches} from '../../../template/src/t3d/realism-v3-3/motion33.ts';

const [inp, out, fpsArg] = process.argv.slice(2).filter((a) => !a.startsWith('--'));
const play = JSON.parse(fs.readFileSync(inp, 'utf8'));
// IN MEMORY ONLY (the play file is never written): compile V3.3 clips so the solved feet exist, as a v33 render would
if (process.argv.includes('--compile')) play.v33 = 'compile';
const fps = Number(fpsArg ?? 30);
resetV33Caches();
const team = (id: string) => play.players.find((p: {id: string; team: string}) => p.id === id)?.team === 'X' ? 'def' : 'off';
const r3 = (x: number) => Math.round(x * 1000) / 1000;
// players who ever hold the ball (feet of everyone else are not needed for travel)
const holders = [...new Set((play.ball as {type: string; player?: string}[]).filter((e) => e.type === 'hold').map((e) => e.player!))];
const frames = [];
for (let i = 0; i <= Math.round(play.duration * fps); i++) {
  const t = i / fps;
  const b = sample(play, t).ball;
  const lag = sample(play, Math.max(0, t - 0.2)).ball.pos;
  const feet: Record<string, number[][]> = {};
  for (const id of holders) {
    const a = athleteV33(play, id, t, PLAYER3D_V32[team(id)].rig, {holder: b.holder, pos: b.pos, lag});
    const fe = ((a.debug as {feet?: {g: number[]; planted: boolean; support: number}[]})?.feet) ?? [];
    feet[id] = fe.map((q) => [r3(q.g[0]), r3(q.g[1]), q.planted ? 1 : 0, r3(q.support)]);
  }
  frames.push({t: r3(t), h: b.holder ?? null, feet});
}
fs.writeFileSync(out, JSON.stringify({play: play.id, fps, source: 'athleteV33 debug.feet', v33: play.v33 ?? null, frames}));
console.log(`wrote ${out}: ${frames.length} frames, holders ${holders.join(',')}`);
