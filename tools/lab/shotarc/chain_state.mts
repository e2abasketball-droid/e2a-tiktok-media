// Lab rebchain: the V3.3 body-derived overhead CATCH POINT of each 'reb' event (the point the rebounder's hands close
// on at t1), read through the exported flightAt33 just before t1: the Rebound IQ arc, or the chained path (both end
// exactly at rebBallP(body(t1)); the path is kept because a body facing the ball depends on it). Read-only.
//   cd template && node --import ../tools/lab/ball/json_hook.mjs --experimental-strip-types ../tools/lab/shotarc/chain_state.mts <play.json>
// -> JSON [{i, player, t1, H, P1:[x,y,z]}]
import fs from 'node:fs';
import '../../../template/src/t3d/rig.ts';
import '../../../template/src/t3d/players/index.ts';
import {flightAt33, resetV33Caches} from '../../../template/src/t3d/realism-v3-3/motion33.ts';

const play = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
resetV33Caches();
const out = [];
play.ball.forEach((e: {type: string; player: string; t1: number; H?: number}, i: number) => {
  if (e.type !== 'reb') return;
  const f = flightAt33(play, e.t1 - 1e-7);
  out.push({i, player: e.player, t1: e.t1, H: e.H ?? 0.5, P1: f ? f.p : null});
});
console.log(JSON.stringify(out));

// --check: V3.3 continuity + hands at the catch of every reb event: max ball step (m per 1/240 s) over
// [t1 - 0.2, t1 + 0.5] and the rebounder's palm-to-ball-centre distances at t1 (both palms)
if (process.argv.includes('--check')) {
  const {ballV33, motionV33} = await import('../../../template/src/t3d/realism-v3-3/motion33.ts');
  const {PLAYER3D_V32} = await import('../../../template/src/t3d/realism-v3-2/index.ts');
  const full = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  resetV33Caches();
  const chk = [];
  for (const e of full.ball) {
    if (e.type !== 'reb') continue;
    const rig = PLAYER3D_V32[full.players.find((p: {id: string; team: string}) => p.id === e.player).team === 'X' ? 'def' : 'off'].rig;
    let step = 0, at = 0;
    for (let t = e.t1 - 0.2; t < e.t1 + 0.5; t += 1 / 240) {
      const a = ballV33(full, t), b = ballV33(full, t + 1 / 240);
      const d = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
      if (d > step) [step, at] = [d, t];
    }
    const m = motionV33(full, e.player, e.t1 + 1e-4, rig);
    const ball = ballV33(full, e.t1 + 1e-4);
    const palms = (m?.arms.palm ?? []).map((p: number[] | null) => (p ? Math.hypot(p[0] - ball[0], p[1] - ball[1], p[2] - ball[2]) : null));
    chk.push({player: e.player, t1: e.t1, maxStep240: step, maxStepAt: at, ballAtCatch: ball, palmDist: palms, pathEnd: e.path ? e.path[e.path.length - 1].slice(1) : null});
  }
  console.log(JSON.stringify(chk));
}
