// scratch: print player speed / accel profile and ball speed spikes for one play
import fs from 'node:fs';
import {sample} from '../src/tactical/play.ts';
if ((JSON.parse(fs.readFileSync(process.argv[2], 'utf8')).realism ?? 0) >= 2) await import('../src/t3d/rig.ts');
const [f, who, a, b] = process.argv.slice(2);
const p: any = JSON.parse(fs.readFileSync(f, 'utf8'));
const DT = 1 / 120;
let prevB = sample(p, 0).ball.pos;
for (let t = DT; t <= p.duration; t += DT) {
  const fr = sample(p, t);
  const v = Math.hypot(fr.ball.pos[0] - prevB[0], fr.ball.pos[1] - prevB[1]) / DT;
  if (v > 15) console.log('BALL', t.toFixed(3), v.toFixed(1), fr.ball.holder, fr.ball.inFlight, fr.ball.event);
  prevB = fr.ball.pos;
}
if (who) {
  const t0 = +a, t1 = +b;
  let pv: any = null, pp = sample(p, t0 - DT).players[who].pos;
  for (let t = t0; t <= t1; t += 0.02) {
    const q = sample(p, t).players[who].pos;
    const v = [(q[0] - pp[0]) / 0.02, (q[1] - pp[1]) / 0.02];
    const acc = pv ? Math.hypot(v[0] - pv[0], v[1] - pv[1]) / 0.02 : 0;
    console.log(who, t.toFixed(2), q[0].toFixed(2), q[1].toFixed(2), 'v', Math.hypot(v[0], v[1]).toFixed(2), 'a', acc.toFixed(1));
    pv = v; pp = q;
  }
}
