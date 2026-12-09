// E2A Learn / Tactical: BALL-THROUGH-BODY audit (reusable; detects, never edits).
// For every pass and shot flight, the ball path (the same sample() the validators and the render use) is checked
// against EVERY other player of BOTH teams (test-play.mts only checks the defenders of the passing team's
// opponents, so a defensive outlet through an attacker was never seen).
//   CONTACT   any player, ball within 0.45 m of the body axis below 2.1 m (torso 0.28 + ball 0.12 + jersey): through a body
//   INTERCEPT an OPPONENT of the passer/shooter within 0.75 m between 0.6 and 2.1 m: through his arms / hands, a real
//             player deflects it (the owner's 9 Dec E2AL-002 case: outlet 0.67 m from a back-pedalling attacker)
//             Not INTERCEPT (only NEAR): the passer's own on-ball defender (within 1.6 m of the passer at the release)
//             during the first 0.35 s (the ball is released past his side, as in every real pass), and balls below
//             0.95 m (bounce pass by the knees).
//   NEAR      within 0.75 m up to 2.5 m otherwise (over a hand, under a knee): look at it, usually fine
// The passer is ignored for the first 0.25 s, the receiver for the last 0.30 s (hands meet the ball there).
//   npx tsx learn/tools/ball_contact_audit.mts tactical/plays/x.json [...] [--json out.json] [--strict]
// Exit code 1 on any CONTACT (and on NEAR with --strict).
import fs from 'node:fs';
import {sample} from '../../src/tactical/play.ts';

const args = process.argv.slice(2);
const ji = args.indexOf('--json');
const out = ji >= 0 ? args[ji + 1] : undefined;
const strict = args.includes('--strict');
const files = args.filter((f, i) => f.endsWith('.json') && (ji < 0 || i !== ji + 1));
if (files.some((f) => (JSON.parse(fs.readFileSync(f, 'utf8')).realism ?? 0) >= 2)) await import('../../src/t3d/rig.ts');
const DT = 1 / 120;
const BODY_R = 0.45, BODY_H = 2.1, ARM_R = 0.75, ARM_Z0 = 0.95, REACH_H = 2.5;
type Hit = {play: string; event: string; t0: number; t1: number; level: 'CONTACT' | 'INTERCEPT' | 'NEAR'; player: string; at: number; dist: number; z: number};
const hits: Hit[] = [];
let nEv = 0;
for (const f of files) {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const p: any = JSON.parse(fs.readFileSync(f, 'utf8'));
  const ids: string[] = p.players.map((x: {id: string}) => x.id);
  const team: Record<string, string> = Object.fromEntries(p.players.map((x: {id: string; team: string}) => [x.id, x.team]));
  for (const e of p.ball) {
    if (e.type !== 'pass' && e.type !== 'shot') continue;
    nEv++;
    const from = e.type === 'pass' ? e.from : e.player;
    const to = e.type === 'pass' ? e.to : null;
    const name = e.type === 'pass' ? `pass ${from}→${to} (${e.style})` : `shot ${from}`;
    const best: Record<string, Hit> = {};
    const f0 = sample(p, e.t0);
    const onBall = new Set(ids.filter((id) => id !== from && Math.hypot(f0.players[id].pos[0] - f0.players[from].pos[0], f0.players[id].pos[1] - f0.players[from].pos[1]) < 1.6));
    for (let t = e.t0 + 0.02; t <= e.t1 - 0.02; t += DT) {
      const fr = sample(p, t);
      const b = fr.ball.pos;
      for (const id of ids) {
        if (id === from && t < e.t0 + 0.25) continue;
        if (id === to && t > e.t1 - 0.30) continue;
        if (e.type === 'shot' && id === from) continue;
        const q = fr.players[id].pos;
        const d = Math.hypot(b[0] - q[0], b[1] - q[1]);
        const z = b[2] ?? 1.2;
        let level: Hit['level'] | null = null;
        if (d < BODY_R && z < BODY_H) level = 'CONTACT';
        else if (team[id] !== team[from] && !(onBall.has(id) && t < e.t0 + 0.35) && d < ARM_R && z > ARM_Z0 && z < BODY_H) level = 'INTERCEPT';
        else if (d < ARM_R && z < REACH_H) level = 'NEAR';
        if (!level) continue;
        const prev = best[id];
        const rank = {CONTACT: 2, INTERCEPT: 1, NEAR: 0};
        if (!prev || rank[level] > rank[prev.level] || (level === prev.level && d < prev.dist))
          best[id] = {play: p.id, event: name, t0: e.t0, t1: e.t1, level, player: id, at: +t.toFixed(2), dist: +d.toFixed(2), z: +z.toFixed(2)};
      }
    }
    for (const h of Object.values(best)) {
      hits.push(h);
      console.log(`${h.level.padEnd(7)} [${h.play}] ${h.event} ${h.t0}-${h.t1}: ${h.player} at ${h.at}s, ${h.dist} m from the body axis, ball ${h.z} m high`);
    }
  }
}
const nc = hits.filter((h) => h.level !== 'NEAR').length, nn = hits.length - nc;
console.log(`${files.length} plays, ${nEv} passes/shots: ${nc} CONTACT/INTERCEPT, ${nn} NEAR`);
if (out) fs.writeFileSync(out, JSON.stringify({contact: nc, near: nn, hits}, null, 1));
process.exit(nc || (strict && nn) ? 1 : 0);
