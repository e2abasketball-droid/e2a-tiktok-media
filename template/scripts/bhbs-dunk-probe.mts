// E2A dunk probe (2026-12-12, bhbs): where the V3.3 dunk releases the ball relative to the ring, where it crosses the
// ring plane (must be inside the opening: centre offset <= ring radius - ball radius) and the dunker's take-off/flight.
//   node --experimental-strip-types scripts/bhbs-dunk-probe.mts tactical/plays/bhbs.json
import fs from 'node:fs';
import '../src/t3d/rig.ts';
import '../src/t3d/players/index.ts';
import {ballV33} from '../src/t3d/realism-v3-3/motion33.ts';
import {FIBA} from '../src/tactical/geometry.ts';
const play = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const ev = play.ball.find((e: {type: string; dunk?: boolean}) => e.type === 'layup' && e.dunk);
const R = [FIBA.basket[0], FIBA.basket[1], FIBA.rimZ];
const out: Record<string, unknown> = {t0: ev.t0, t1: ev.t1};
const off = (p: number[]) => Math.hypot(p[0] - R[0], p[1] - R[1]);
const p0 = ballV33(play, ev.t0 + 1e-4);
out.release = {z: +p0[2].toFixed(3), offset: +off(p0).toFixed(3)};
let cross: number[] | null = null;
for (let t = ev.t0; t <= ev.t1 + 0.05; t += 0.002) {
  const p = ballV33(play, t);
  if (p[2] <= R[2] && !cross) cross = [t, off(p), p[2]];
}
out.crossRing = cross ? {t: +cross[0].toFixed(3), offset: +cross[1].toFixed(3), limit: +(0.225 - 0.12).toFixed(3)} : null;
const rows = [];
for (let t = ev.t0 - 0.9; t <= ev.t1 + 1.2; t += 0.1) {
  const p = ballV33(play, t);
  rows.push([+t.toFixed(2), ...p.map((v) => +v.toFixed(2))]);
}
out.ball = rows;
console.log(JSON.stringify(out));
