// E2A ball-in-hands audit on the RENDERED v33 bodies (2026-12-09, owner review E2A Learn 001-012: "the ball escapes
// the hands on the catch", "ball stuck to the hand", "unnatural hand changes"). Same path as the render
// (athleteV33 + ballV33), so it sees what the viewer sees. Detects, never edits.
//   LOOSE      a held (not dribbled) ball more than 10 cm from BOTH palms for >= 0.05 s (escapes the hands), outside the
//              first 0.12 s after a catch and the last 0.08 s before a pass / shot / layup
//   SNAP       a held ball moving > 7 m/s relative to the holder's chest (the ball jumps between grips); the last 0.3 s
//              before a pass / shot (the throw itself) is not checked
//   SIDE       a live dribble whose ball sits on the side opposite to the dribbling hand (> 12 cm across the body axis)
//              for >= 0.1 s, outside the crossover bounces (the hand and the ball disagree: reads as a hand swap)
//   STUCK      a live dribble whose ball never comes within 0.35 m of the floor for > 0.9 s (carried, not bounced)
//   npx tsx learn/tools/ballgrip_audit.mts tactical/plays/x.json [...] [--json out.json]
import fs from 'node:fs';
import '../../src/t3d/rig.ts';
import '../../src/t3d/players/index.ts';
import type {V3} from '../../src/tactical/geometry.ts';
import {sample} from '../../src/tactical/play.ts';
import type {PlayWithActions} from '../../src/t3d/rig.ts';
import {fkHeads, palmWorld} from '../../src/t3d/realism-v3/athleteV3.ts';
import {PLAYER3D_V32} from '../../src/t3d/realism-v3-2/index.ts';
import {athleteV33} from '../../src/t3d/realism-v3-3/scene33.ts';
import {ballV33, resetV33Caches} from '../../src/t3d/realism-v3-3/motion33.ts';

const args = process.argv.slice(2);
const ji = args.indexOf('--json');
const out = ji >= 0 ? args[ji + 1] : undefined;
const files = args.filter((f, i) => f.endsWith('.json') && (ji < 0 || i !== ji + 1));
const HZ = 60, R = 0.121;
const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const len = (a: V3) => Math.hypot(a[0], a[1], a[2]);
const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const norm = (a: V3): V3 => {
  const l = len(a) || 1;
  return [a[0] / l, a[1] / l, a[2] / l];
};
type Ev = {type: string; player?: string; from?: number; to?: number; dribble?: boolean; hand?: number; cross?: number[]; t0?: number; t1?: number};
const res: Record<string, string[][]> = {};
let total = 0;
for (const f of files) {
  const play = JSON.parse(fs.readFileSync(f, 'utf8')) as PlayWithActions & {id: string; ball: Ev[]};
  resetV33Caches();
  const rigOf = (id: string) => PLAYER3D_V32[play.players.find((p) => p.id === id)?.team === 'X' ? 'def' : 'off'].rig;
  const issues: string[][] = [];
  const holds = play.ball.filter((e) => e.type === 'hold');
  for (const h of holds) {
    const id = h.player!;
    const rig = rigOf(id);
    const isDrib = !!h.dribble;
    // trim windows around the catch / release
    const prev = play.ball[play.ball.indexOf(h) - 1];
    const next = play.ball[play.ball.indexOf(h) + 1];
    const caught = prev && prev.type === 'pass';
    const a0 = h.from! + (caught ? 0.12 : 0.02), a1 = h.to! - (next && next.type !== 'hold' ? 0.08 : 0.02);
    let run = 0, runS = 0, runFloor = 0, lastBall: V3 | null = null, lastChest: V3 | null = null;
    const flag = (k: string, t: number, msg: string) => {
      if (!issues.some((x) => x[0] === k && x[1] === id && Math.abs(Number(x[2]) - t) < 0.5)) issues.push([k, id, t.toFixed(2), msg]);
    };
    for (let t = a0; t <= a1; t += 1 / HZ) {
      const b = sample(play, t).ball;
      const at = athleteV33(play, id, t, rig, {holder: b.holder, pos: b.pos, lag: b.pos});
      const fk = fkHeads(rig, at.fr.bones, at.fr.hips, at.sc);
      const chest = fk('chest');
      const ball = ballV33(play, t);
      const pl = palmWorld(rig, at.fr.bones, at.fr.hips, at.sc, 'L'), pr = palmWorld(rig, at.fr.bones, at.fr.hips, at.sc, 'R');
      const gap = Math.min(len(sub(pl, ball)), len(sub(pr, ball))) - R;
      if (!isDrib) {
        run = gap > 0.1 ? run + 1 : 0;
        if (run >= Math.round(0.05 * HZ)) flag('LOOSE', t, `ball ${(gap * 100).toFixed(0)} cm off both palms`);
        // the last 0.3 s before a pass / shot is the throwing motion itself (ball accelerates out of the pocket)
        if (lastBall && lastChest && !(next && next.type !== 'hold' && t > h.to! - 0.3)) {
          const rel = len(sub(sub(ball, lastBall), sub(chest, lastChest))) * HZ;
          if (rel > 7) flag('SNAP', t, `held ball jumps ${rel.toFixed(1)} m/s relative to the body`);
        }
      } else {
        const side = norm(sub(fk('upperarm.L'), fk('upperarm.R'))); // + = left
        const lat = dot(sub(ball, chest), side);
        let hand = h.hand ?? 1;
        let nearCross = false;
        for (const c of h.cross ?? []) {
          if (t >= c) hand = -hand;
          if (Math.abs(t - c) < 0.55) nearCross = true;
        }
        // hand +1 right = negative lateral (left axis)
        const wrong = hand * -lat < -0.12;
        runS = wrong && !nearCross ? runS + 1 : 0;
        if (runS >= Math.round(0.1 * HZ)) flag('SIDE', t, `ball on the ${lat > 0 ? 'left' : 'right'} side, dribbling hand ${hand > 0 ? 'right' : 'left'}`);
        runFloor = ball[2] > 0.35 ? runFloor + 1 : 0;
        if (runFloor >= Math.round(0.9 * HZ)) flag('STUCK', t, 'live dribble without a bounce for 0.9 s (carried)');
      }
      lastBall = ball;
      lastChest = chest;
    }
  }
  res[play.id] = issues;
  total += issues.length;
  for (const x of issues) console.log(`${play.id.padEnd(24)} ${x[0].padEnd(6)} ${x[1]} ${x[2]}s  ${x[3]}`);
}
console.log(`${total} issues in ${files.length} plays`);
if (out) fs.writeFileSync(out, JSON.stringify(res, null, 1));
