// E2A Learn LEG audit (2026-12-16, E2AL-006 V4, owner review "los jugadores tropiezan y caen", "giran sobre sí mismos").
// Measures the SOLVED V3.3 bodies (scene33.athleteV33: the same code path as the render) of every player of a play,
// frame by frame, and reports the lower-body defects a viewer sees in motion. Detects, never edits.
//   FALL    trunk (hips -> neck) tilted more than 40 deg off vertical, or the head lower than 72 % of the player's
//           standing head height (a body falling / lying on the floor)
//   CROSS   the ankles (or the knees) cross the body midline: the right ankle more than 6 cm LEFT of the left ankle in
//           the pelvis frame (legs crossed / tangled), outside explicit crossover steps
//   KNEEB / KNEEIN  the knee points backward (hyper-extended / inverted joint: knee more than 4 cm BEHIND the hip-ankle line
//           relative to the foot's forward direction) or collapses inward more than 14 cm
//   TWIST   a foot turned more than 95 deg from the pelvis, or the chest more than 75 deg from the pelvis
//   SINK    the pelvis more than 20 cm below the player's usual (P90) pelvis height (knees buckling / dragged down)
//   SPIN    the pelvis turns more than 300 deg within 1.2 s (spinning on the spot), or faster than 9 rad/s
//   SLIDE   a foot on the floor (toe and ankle down) sliding faster than 1.2 m/s (skating)
//   npx tsx learn/tools/leg_audit33.mts tactical/plays/a.json [...] [--from t0 --to t1] [--fps 30] [--json out.json]
//        [--windows windows.json]   windows.json = {playId: [[t0, t1], ...]} : audit only the play time shown in the video
//        [--trace X3:t0:t1]
import fs from 'node:fs';
import '../../src/t3d/rig.ts';
import '../../src/t3d/players/index.ts';
import type {V3} from '../../src/tactical/geometry.ts';
import {sample} from '../../src/tactical/play.ts';
import {fkHeads} from '../../src/t3d/realism-v3/athleteV3.ts';
import {PLAYER3D_V32} from '../../src/t3d/realism-v3-2/index.ts';
import {athleteV33} from '../../src/t3d/realism-v3-3/scene33.ts';
import {resetV33Caches} from '../../src/t3d/realism-v3-3/motion33.ts';

const args = process.argv.slice(2);
const opt = (k: string, d: string) => (args.includes(k) ? args[args.indexOf(k) + 1] : d);
const files = args.filter((a, i) => a.endsWith('.json') && !['--json', '--windows'].includes(args[i - 1]));
const FPS = +opt('--fps', '30');
const WIN: Record<string, [number, number][]> = args.includes('--windows') ? JSON.parse(fs.readFileSync(opt('--windows', ''), 'utf8')) : {};
const r3 = (x: number) => Math.round(x * 1000) / 1000;
const wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
const D = Math.PI / 180;
const trace = opt('--trace', '');
const all: Record<string, unknown> = {};
let total = 0;
const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot2 = (a: number[], b: number[]) => a[0] * b[0] + a[1] * b[1];
const n2 = (a: number[]) => { const l = Math.hypot(a[0], a[1]) || 1; return [a[0] / l, a[1] / l]; };
for (const f of files) {
  const play = JSON.parse(fs.readFileSync(f, 'utf8'));
  resetV33Caches();
  const t0 = +opt('--from', '0'), t1 = Math.min(+opt('--to', '1e9'), play.duration);
  const wins = WIN[play.id];
  const shown = (t: number) => !wins || wins.some(([a, b]) => t >= a - 1e-6 && t <= b + 1e-6);
  const rigOf = (id: string) => PLAYER3D_V32[play.players.find((p: {id: string; team: string}) => p.id === id)?.team === 'X' ? 'def' : 'off'].rig;
  const ts: number[] = [];
  for (let k = Math.ceil(t0 * FPS); k / FPS <= t1 + 1e-9; k++) ts.push(k / FPS);
  const rows: {t: number; id: string; kind: string; v: number}[] = [];
  for (const p of play.players as {id: string; team: string}[]) {
    const rig = rigOf(p.id);
    type Fr = {t: number; J: Record<string, V3>};
    const F: Fr[] = ts.map((t) => {
      const b = sample(play, t).ball;
      const a = athleteV33(play, p.id, t, rig, {holder: b.holder, pos: b.pos, lag: sample(play, Math.max(0, t - 0.2)).ball.pos});
      const at = fkHeads(rig, a.fr.bones, a.fr.hips, a.sc);
      const J: Record<string, V3> = {};
      for (const n of ['hips', 'neck', 'head', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R', 'foot.L', 'foot.R', 'toe.L', 'toe.R', 'upperarm.L', 'upperarm.R']) J[n] = at(n);
      return {t, J};
    });
    const hd = F.map((x) => x.J.head[2]).sort((a, b) => a - b);
    const headStand = hd[Math.floor(hd.length * 0.9)]; // P90 (a jump apex is not the standing height)
    const hz = F.map((x) => x.J.hips[2]).sort((a, b) => a - b);
    const hipsRef = hz[Math.floor(hz.length * 0.9)];
    const yaw: number[] = [];
    for (let i = 0; i < F.length; i++) {
      const {t, J} = F[i];
      // pelvis frame: lateral = hip joints L -> R, forward = lateral rotated +90 deg (z up)
      const lat = n2([J['thigh.R'][0] - J['thigh.L'][0], J['thigh.R'][1] - J['thigh.L'][1]]);
      const fwd = [-lat[1], lat[0]];
      // sign check: forward must agree with the chest forward (shoulder line rotated the same way)
      yaw.push(Math.atan2(fwd[1], fwd[0]));
      const tr = sub(J.neck, J.hips);
      const tilt = Math.acos(Math.min(1, tr[2] / Math.hypot(...tr)));
      const sh = (k: string) => shown(t) && rows.push({t: r3(t), id: p.id, kind: k, v: 0});
      if (tilt > 40 * D || J.head[2] < 0.72 * headStand) { sh('FALL'); rows[rows.length - 1] && (rows[rows.length - 1].v = r3(Math.max(tilt / D, 0))); }
      if (J.hips[2] < hipsRef - 0.2 && shown(t)) rows.push({t: r3(t), id: p.id, kind: 'SINK', v: r3(hipsRef - J.hips[2])});
      const ankL = J['foot.L'], ankR = J['foot.R'], knL = J['shin.L'], knR = J['shin.R'];
      const cross = dot2(sub(ankR, ankL), lat);
      if (cross < -0.06) { if (shown(t)) rows.push({t: r3(t), id: p.id, kind: 'CROSS', v: r3(cross)}); }
      else if (dot2(sub(knR, knL), lat) < -0.06) { if (shown(t)) rows.push({t: r3(t), id: p.id, kind: 'CROSS', v: r3(dot2(sub(knR, knL), lat))}); }
      for (const s of ['L', 'R'] as const) {
        const hp = J['thigh.' + s], kn = J['shin.' + s], an = J['foot.' + s], to = J['toe.' + s];
        const ff = n2([to[0] - an[0], to[1] - an[1]]);
        // knee offset from the hip-ankle segment (closest point), horizontal
        const ha = sub(an, hp), hk = sub(kn, hp);
        const L2 = ha[0] ** 2 + ha[1] ** 2 + ha[2] ** 2 || 1;
        const u = Math.max(0, Math.min(1, (hk[0] * ha[0] + hk[1] * ha[1] + hk[2] * ha[2]) / L2));
        const off = [kn[0] - (hp[0] + ha[0] * u), kn[1] - (hp[1] + ha[1] * u)];
        const back = dot2(off, ff);
        // medial side of THIS foot (knees track over the toes: a toe-out stance is not a collapse)
        const med = s === 'L' ? [ff[1], -ff[0]] : [-ff[1], ff[0]];
        const inward = dot2(off, med);
        const bent = Math.hypot(...off) > 0.03;
        if (bent && back < -0.04 && shown(t)) rows.push({t: r3(t), id: p.id, kind: 'KNEEB', v: r3(back)});
        else if (inward > 0.14 && shown(t)) rows.push({t: r3(t), id: p.id, kind: 'KNEEIN', v: r3(inward)});
        const fa = Math.abs(wrap(Math.atan2(ff[1], ff[0]) - Math.atan2(fwd[1], fwd[0])));
        if (fa > 95 * D && shown(t)) rows.push({t: r3(t), id: p.id, kind: 'TWIST', v: r3(fa / D)});
        if (i) {
          const pa = F[i - 1].J['foot.' + s], pt = F[i - 1].J['toe.' + s];
          const down = an[2] < 0.16 && to[2] < 0.06 && pa[2] < 0.16 && pt[2] < 0.06;
          const vf = Math.hypot(to[0] - pt[0], to[1] - pt[1]) * FPS;
          if (down && vf > 1.2 && shown(t)) rows.push({t: r3(t), id: p.id, kind: 'SLIDE', v: r3(vf)});
        }
      }
      const sl = J['upperarm.L'], sr = J['upperarm.R'];
      const clat = n2([sr[0] - sl[0], sr[1] - sl[1]]);
      const ct = Math.abs(wrap(Math.atan2(clat[1], clat[0]) - Math.atan2(lat[1], lat[0])));
      if (ct > 75 * D && shown(t)) rows.push({t: r3(t), id: p.id, kind: 'TWIST', v: r3(ct / D)});
      if (trace) {
        const [tid, a, b] = trace.split(':');
        if (tid === p.id && t >= +a && t <= +b) console.error(p.id, t.toFixed(3), 'tilt', (tilt / D).toFixed(0), 'head', J.head[2].toFixed(2), '/', headStand.toFixed(2), 'yaw', ((yaw[i] / D)).toFixed(0), 'cross', cross.toFixed(2), 'hips', J.hips.map((x) => x.toFixed(2)).join(','));
      }
    }
    // SPIN: pelvis yaw
    const N = Math.round(1.2 * FPS);
    for (let i = 1; i < F.length; i++) {
      const d = Math.abs(wrap(yaw[i] - yaw[i - 1])) * FPS;
      if (d > 9 && shown(F[i].t)) rows.push({t: r3(F[i].t), id: p.id, kind: 'SPIN', v: r3(d)});
      if (i >= N) {
        let acc = 0;
        for (let k = i - N + 1; k <= i; k++) acc += wrap(yaw[k] - yaw[k - 1]);
        if (Math.abs(acc) > 300 * D && shown(F[i].t)) rows.push({t: r3(F[i].t), id: p.id, kind: 'SPIN', v: r3(Math.abs(acc) / D)});
      }
    }
  }
  const runs: {id: string; kind: string; a: number; b: number; max: number}[] = [];
  for (const r of rows.sort((x, y) => (x.id + x.kind).localeCompare(y.id + y.kind) || x.t - y.t)) {
    const last = runs[runs.length - 1];
    if (last && last.id === r.id && last.kind === r.kind && r.t - last.b <= 2.5 / FPS) {
      last.b = r.t;
      last.max = Math.max(last.max, Math.abs(r.v));
    } else runs.push({id: r.id, kind: r.kind, a: r.t, b: r.t, max: Math.abs(r.v)});
  }
  total += runs.length;
  all[play.id] = runs;
  console.log(`${play.id}: ${runs.length} leg defect runs${runs.length ? '' : ' (clean)'}`);
  for (const r of runs) console.log(`  ${r.kind.padEnd(6)} ${r.id} ${r.a}-${r.b} s  max ${r.max}`);
}
if (args.includes('--json')) fs.writeFileSync(opt('--json', ''), JSON.stringify(all, null, 1));
console.log(`TOTAL ${total} leg defect runs`);
