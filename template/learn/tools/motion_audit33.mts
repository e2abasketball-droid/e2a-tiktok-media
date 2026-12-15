// E2A Learn motion audit (2026-12-15, E2AL-003 V4, owner review "errores visuales, tácticos y de animación").
// Measures the SOLVED V3.3 bodies (realism-v3-3/scene33.athleteV33 + ballV33: the same code path as the render) of every
// player of a play, frame by frame at the video rate, and reports the defects a coach sees at once. Detects, never edits.
//   FACE      an attacker with the ball (hold or live dribble) more than 4.5 m from the rim whose chest turns > 100 deg
//             away from the rim (back to the basket at the start of an action)
//   DRIFT     the body's pelvis more than 0.45 m off the play track (the body runs past a stop and is pulled back)
//   JUMP      the pelvis moves more than 0.30 m in one 30 fps frame (9 m/s: a teleport)
//   OVERSHOOT during a pass the ball travels more than 0.15 m PAST the receiver's leading palm (passer -> receiver axis)
//   PALM      the ball held (not in flight, not dribbled) more than 8 cm from the nearest palm
//   SPIN      the holder's chest turns faster than 7 rad/s, or more than 100 deg in total, from the catch to the release
//             of a shot (layup: to 0.25 s after the release: turning around under the basket)
//   CATCH     the ball more than 6 cm from the receiver's nearest palm at the catch
//   PLAN      a player of a V3.3 play drawn by a legacy skeletal take instead of his V3.3 body
//   npx tsx learn/tools/motion_audit33.mts tactical/plays/a.json [b.json ...] [--from t0 --to t1] [--json out.json]
//        [--fps 30] [--trace O5:t0:t1]
import fs from 'node:fs';
import '../../src/t3d/rig.ts';
import '../../src/t3d/players/index.ts';
import type {V3} from '../../src/tactical/geometry.ts';
import {FIBA} from '../../src/tactical/geometry.ts';
import {posAt, sample} from '../../src/tactical/play.ts';
import {fkHeads, palmWorld} from '../../src/t3d/realism-v3/athleteV3.ts';
import {PLAYER3D_V32} from '../../src/t3d/realism-v3-2/index.ts';
import {athleteV33} from '../../src/t3d/realism-v3-3/scene33.ts';
import {ballV33, resetV33Caches} from '../../src/t3d/realism-v3-3/motion33.ts';
import {planPlayers3d} from '../../src/t3d/player3d.ts';

const args = process.argv.slice(2);
const opt = (k: string, d: string) => (args.includes(k) ? args[args.indexOf(k) + 1] : d);
const files = args.filter((a, i) => a.endsWith('.json') && !['--json'].includes(args[i - 1]));
const FPS = +opt('--fps', '30');
const RIM: [number, number] = [FIBA.basket[0], FIBA.basket[1]];
const BALL_R = 0.121;
const r3 = (x: number) => Math.round(x * 1000) / 1000;
const wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
const trace = opt('--trace', '');
const all: Record<string, unknown> = {};
let total = 0;
for (const f of files) {
  const play = JSON.parse(fs.readFileSync(f, 'utf8'));
  resetV33Caches();
  const t0 = +opt('--from', '0'), t1 = Math.min(+opt('--to', '1e9'), play.duration);
  const rigOf = (id: string) => PLAYER3D_V32[play.players.find((p: {id: string; team: string}) => p.id === id)?.team === 'X' ? 'def' : 'off'].rig;
  const ev = play.ball as {type: string; player?: string; from?: number; to?: number; dribble?: boolean; t0?: number; t1?: number; to_?: string}[];
  type Fr = {t: number; pel: V3; head: number; palm: [V3, V3]};
  const frames: Record<string, Fr[]> = {};
  const balls: V3[] = [];
  const ts: number[] = [];
  for (let k = Math.ceil(t0 * FPS); k / FPS <= t1 + 1e-9; k++) ts.push(k / FPS);
  for (const t of ts) balls.push(ballV33(play, t) ?? (sample(play, t).ball.pos as V3));
  for (const p of play.players as {id: string}[]) {
    const rig = rigOf(p.id);
    frames[p.id] = ts.map((t) => {
      const b = sample(play, t).ball;
      const a = athleteV33(play, p.id, t, rig, {holder: b.holder, pos: b.pos, lag: sample(play, Math.max(0, t - 0.2)).ball.pos});
      const at = fkHeads(rig, a.fr.bones, a.fr.hips, a.sc);
      const sl = at('upperarm.L'), sr = at('upperarm.R');
      // chest forward = the shoulder line rotated -90 deg (checked on defenders in stance facing their man)
      const lr = [sr[0] - sl[0], sr[1] - sl[1]];
      const head = Math.atan2(lr[0], -lr[1]);
      return {t, pel: at('hips'), head, palm: [palmWorld(rig, a.fr.bones, a.fr.hips, a.sc, 'L'), palmWorld(rig, a.fr.bones, a.fr.hips, a.sc, 'R')] as [V3, V3]};
    });
  }
  const rows: {t: number; id: string; kind: string; v: number; note?: string}[] = [];
  // PLAN: in a V3.3 play a player drawn by a legacy skeletal take (Scene draws play.skel / auto clips before V3.3)
  const plan = planPlayers3d(play);
  for (const [id, pl] of Object.entries(plan)) if (pl.clip) rows.push({t: 0, id, kind: 'PLAN', v: 1, note: `legacy clip ${pl.clip} instead of the V3.3 body (set play.v33autoClip = false)`});
  const holdAt = (t: number) => ev.find((e) => e.type === 'hold' && t >= (e.from as number) && t < (e.to as number));
  const flightAt = (t: number) => ev.find((e) => e.type === 'pass' && t > (e.t0 as number) && t < (e.t1 as number));
  for (const p of play.players as {id: string; team: string}[]) {
    const F = frames[p.id];
    const tr = play.tracks[p.id];
    for (let i = 0; i < F.length; i++) {
      const fr = F[i];
      const q = posAt(tr, fr.t);
      const dr = Math.hypot(fr.pel[0] - q[0], fr.pel[1] - q[1]);
      if (dr > 0.45) rows.push({t: r3(fr.t), id: p.id, kind: 'DRIFT', v: r3(dr)});
      if (i) {
        const d = Math.hypot(fr.pel[0] - F[i - 1].pel[0], fr.pel[1] - F[i - 1].pel[1]);
        if (d > 0.3) rows.push({t: r3(fr.t), id: p.id, kind: 'JUMP', v: r3(d)});
      }
      const h = holdAt(fr.t);
      if (p.team === 'O' && h?.player === p.id) {
        const rd = Math.hypot(RIM[0] - fr.pel[0], RIM[1] - fr.pel[1]);
        const rimA = Math.atan2(RIM[1] - fr.pel[1], RIM[0] - fr.pel[0]);
        const off = Math.abs(wrap(fr.head - rimA));
        if (rd > 4.5 && off > (100 * Math.PI) / 180) rows.push({t: r3(fr.t), id: p.id, kind: 'FACE', v: r3((off * 180) / Math.PI)});
        if (!h.dribble) {
          const b = balls[i];
          const g = Math.min(...fr.palm.map((pm) => Math.hypot(pm[0] - b[0], pm[1] - b[1], pm[2] - b[2]))) - BALL_R;
          if (g > 0.08 && fr.t > (h.from as number) + 0.1 && fr.t < (h.to as number) - 0.06) rows.push({t: r3(fr.t), id: p.id, kind: 'PALM', v: r3(g)});
        }
      }
      if (trace) {
        const [tid, a, b] = trace.split(':');
        if (tid === p.id && fr.t >= +a && fr.t <= +b) console.error(p.id, fr.t.toFixed(3), 'pel', fr.pel.map((x) => x.toFixed(2)).join(','), 'trk', q.map((x: number) => x.toFixed(2)).join(','), 'head', ((fr.head * 180) / Math.PI).toFixed(0), 'ball', balls[i].map((x) => x.toFixed(2)).join(','));
      }
    }
  }
  // OVERSHOOT: ball past the receiver's chest along passer -> receiver
  for (const e of ev.filter((x) => x.type === 'pass')) {
    const from = (e as {from: string}).from, to = (e as {to: string}).to;
    if (!frames[to] || !frames[from]) continue;
    let worst = 0, wt = 0;
    for (let i = 0; i < ts.length; i++) {
      const t = ts[i];
      if (t < (e.t0 as number) || t > (e.t1 as number) + 0.25) continue;
      // measured against the receiver's LEADING palm (a catch is made with the hands out in front of the body)
      const pa = frames[from][i].pel, pr = frames[to][i].pel, b = balls[i];
      const ax = [pr[0] - pa[0], pr[1] - pa[1]];
      const L0 = Math.hypot(ax[0], ax[1]) || 1;
      const proj = (q: V3) => ((q[0] - pa[0]) * ax[0] + (q[1] - pa[1]) * ax[1]) / L0;
      const L = Math.max(L0, ...frames[to][i].palm.map(proj));
      const along = proj(b);
      const lat = Math.abs((b[0] - pa[0]) * ax[1] - (b[1] - pa[1]) * ax[0]) / L0;
      const past = along - L - BALL_R;
      if (lat < 1.2 && past > worst) [worst, wt] = [past, t];
    }
    if (worst > 0.15) rows.push({t: r3(wt), id: to, kind: 'OVERSHOOT', v: r3(worst), note: `${from}->${to} ${e.t0}-${e.t1}`});
    // CATCH: the ball reaches a palm at the catch (gap <= 6 cm within 2 frames of t1)
    const ic = ts.findIndex((t) => t >= (e.t1 as number) - 1e-6);
    if (ic >= 0 && to.startsWith('O')) {
      const g = Math.min(...[0, 1, 2].filter((k) => ic + k < ts.length).map((k) => Math.min(...frames[to][ic + k].palm.map((pm) => Math.hypot(pm[0] - balls[ic + k][0], pm[1] - balls[ic + k][1], pm[2] - balls[ic + k][2]))) - BALL_R));
      if (g > 0.06) rows.push({t: r3(ts[ic]), id: to, kind: 'CATCH', v: r3(g), note: `${from}->${to}`});
    }
  }
  // SPIN: catch -> release of a shot / layup
  for (const e of ev.filter((x) => x.type === 'shot' || x.type === 'layup')) {
    const id = e.player as string;
    const lastIn = Math.max(-1, ...ev.filter((x) => x.type === 'pass' && (x as {to: string}).to === id && (x.t1 as number) <= (e.t0 as number)).map((x) => x.t1 as number));
    if (lastIn < 0) continue;
    const F = frames[id].filter((fr) => fr.t >= lastIn && fr.t <= (e.t0 as number) + (e.type === 'layup' ? 0.25 : 0));
    let tot = 0, rate = 0, rt = 0;
    for (let i = 1; i < F.length; i++) {
      const d = wrap(F[i].head - F[i - 1].head);
      tot += d;
      if (Math.abs(d) * FPS > rate) [rate, rt] = [Math.abs(d) * FPS, F[i].t];
    }
    if (rate > 7 || Math.abs(tot) > (100 * Math.PI) / 180) rows.push({t: r3(rt), id, kind: 'SPIN', v: r3((tot * 180) / Math.PI), note: `max ${r3(rate)} rad/s, ${e.type} ${e.t0}`});
  }
  // collapse consecutive rows of the same kind/player into runs
  const runs: {id: string; kind: string; a: number; b: number; max: number; note?: string}[] = [];
  for (const r of rows.sort((x, y) => (x.id + x.kind).localeCompare(y.id + y.kind) || x.t - y.t)) {
    const last = runs[runs.length - 1];
    if (last && last.id === r.id && last.kind === r.kind && r.t - last.b <= 2.5 / FPS) {
      last.b = r.t;
      last.max = Math.max(last.max, Math.abs(r.v));
    } else runs.push({id: r.id, kind: r.kind, a: r.t, b: r.t, max: Math.abs(r.v), note: r.note});
  }
  total += runs.length;
  all[play.id] = runs;
  console.log(`${play.id}: ${runs.length} defect runs${runs.length ? '' : ' (clean)'}`);
  for (const r of runs) console.log(`  ${r.kind.padEnd(9)} ${r.id} ${r.a}-${r.b} s  max ${r.max}${r.note ? '  ' + r.note : ''}`);
}
if (args.includes('--json')) fs.writeFileSync(opt('--json', ''), JSON.stringify(all, null, 1));
console.log(`TOTAL ${total} defect runs`);
