// E2A BALL STATE AUDIT (2026-12-19, Point Guard V002, owner Master Prompt V002 "Prioridad 0: manejo de balón y
// legalidad"). Evaluates the SOLVED V3.3 bodies and ball (athleteV33 + ballV33: the same code path as the render) frame
// by frame and writes a per-frame log of ball owner, ball state, dribbling hand, floor contacts and feet. Detects, never
// edits. FIBA references: art. 24 (dribble), art. 25 (travelling), art. 33.7 (screening).
// Ball states (one owner per frame):
//   FREE / CONTROLLED_DRIBBLE / HELD / LEGAL_PIVOT / GATHER / CATCH / PASS_FLIGHT / SHOT_FLIGHT
// Checks (FAIL unless noted):
//   CARRY     the ball held (not dribbled, not in the shot motion) while the holder takes more than 2 steps after the
//             gather (moving catch / pick-up of a dribble) or moves both feet off their spots after a standing catch
//             (no pivot foot): art. 25. A step = a foot that lands >= 0.15 m from where it lifted.
//   FLOOR     a dribble floor contact whose lowest ball centre is not floor + radius (+-1 cm), or a dribble with no
//             floor contact at all
//   FLOAT     a free ball of a live dribble (no palm within 6 cm of its surface, off the floor) whose height is not a
//             parabola with g = 9.81 +- 3.5 m/s2 (least squares at 120 Hz, residual <= 1 cm): sine-like floating ball, or a
//             ball pushed around by a body
//   SIDE      (WARN) the dribbled ball on the opposite side of the dribbling hand outside a crossover
//   PALM      a held ball more than 10 cm from the nearest palm (ball glued to nothing)
//   LOOSE     the ball touching the floor outside a live dribble (and outside bounce passes / the end of a shot)
//   CATCH     a pass whose ball arrives more than 18 cm from the receiver's nearest palm
//   SKATE     a planted foot (support > 0.9) that slides more than 4 cm in one frame or 8 cm over one stance (2.5-4 cm
//             single frames are counted as 'roll': the ground anchor moving while the foot rolls onto the ball of the foot)
//   COLLIDE   two players' pelvises closer than 0.40 m (bodies through each other)
//   SHOT      a shot flight whose apex is lower than 3.4 m (flat, no arc)
//   npx tsx learn/tools/ball_state_audit33.mts tactical/plays/a.json [...] [--log dir] [--json out.json] [--from t --to t]
// Exit code 1 on any FAIL.
import fs from 'node:fs';
import path from 'node:path';
import '../../src/t3d/rig.ts';
import '../../src/t3d/players/index.ts';
import type {V3} from '../../src/tactical/geometry.ts';
import {sample} from '../../src/tactical/play.ts';
import {PLAYER3D_V32} from '../../src/t3d/realism-v3-2/index.ts';
import {athleteV33} from '../../src/t3d/realism-v3-3/scene33.ts';
import {ballV33, motionV33, resetV33Caches} from '../../src/t3d/realism-v3-3/motion33.ts';

const args = process.argv.slice(2);
const opt = (k: string, d: string) => (args.includes(k) ? args[args.indexOf(k) + 1] : d);
const files = args.filter((a, i) => a.endsWith('.json') && !['--json'].includes(args[i - 1]));
const logDir = opt('--log', '');
const outJson = opt('--json', '');
// --fps: log resolution (default 30). The SKATE per-frame thresholds are calibrated at 30 fps: use other rates for logs only
const FPS = Number(opt('--fps', '30')), HZ = 120;
const BALL_R = 0.121, G = 9.81;
const r3 = (x: number) => Math.round(x * 1000) / 1000;
const d2 = (a: number[], b: number[]) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const d3 = (a: number[], b: number[]) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
type Ev = {type: string; player?: string; from?: number; to?: number; dribble?: boolean; hand?: number; cross?: number[]; t0?: number; t1?: number; style?: string; to_?: string} & Record<string, unknown>;
type Issue = {play: string; check: string; level: 'FAIL' | 'WARN'; who: string; t: number; t1?: number; info: string};
const issues: Issue[] = [];
const summary: Record<string, unknown> = {};

for (const f of files) {
  const play = JSON.parse(fs.readFileSync(f, 'utf8'));
  resetV33Caches();
  const pid = play.id ?? path.basename(f, '.json');
  const T0 = +opt('--from', '0'), T1 = Math.min(+opt('--to', '1e9'), play.duration);
  const ev = play.ball as Ev[];
  const rigOf = (id: string) => PLAYER3D_V32[play.players.find((p: {id: string; team: string}) => p.id === id)?.team === 'X' ? 'def' : 'off'].rig;
  const add = (check: string, who: string, t: number, info: string, level: 'FAIL' | 'WARN' = 'FAIL', t1?: number) =>
    issues.push({play: pid, check, level, who, t: r3(t), ...(t1 !== undefined ? {t1: r3(t1)} : {}), info});
  const ath = (id: string, t: number) => {
    const b = sample(play, t).ball;
    return athleteV33(play, id, t, rigOf(id), {holder: b.holder, pos: b.pos, lag: sample(play, Math.max(0, t - 0.2)).ball.pos});
  };
  const holdAt = (t: number) => ev.find((e) => e.type === 'hold' && t >= e.from! && t < e.to!);
  const flightAt = (t: number) => ev.find((e) => (e.type === 'pass' || e.type === 'shot') && t >= e.t0! && t < e.t1!);
  const dribbleOf = (h: Ev | undefined) => !!h && !!h.dribble;
  // ------------------------------------------------------------ per-frame log (30 fps)
  const rows: Record<string, unknown>[] = [];
  const frames: number[] = [];
  for (let k = Math.ceil(T0 * FPS); k / FPS <= T1 + 1e-9; k++) frames.push(k / FPS);
  const prevFeet: Record<string, {g: V3; planted: boolean; support: number}[]> = {};
  for (const t of frames) {
    const ball = ballV33(play, t) ?? (sample(play, t).ball.pos as V3);
    const h = holdAt(t), fl = flightAt(t);
    const owner = h ? h.player! : fl ? 'flight' : null;
    let state = 'FREE', hand = '', feet = '', palmD = NaN;
    if (fl) state = fl.type === 'shot' ? 'SHOT_FLIGHT' : 'PASS_FLIGHT';
    if (h) {
      const a = ath(h.player!, t);
      const st = (a.debug as {state?: string})?.state ?? 'SECURED';
      const dbg = a.debug as {palm?: (V3 | null)[]; feet?: {g: V3; planted: boolean; support: number}[]; hands?: string[]};
      const palms = (dbg.palm ?? []).filter(Boolean) as V3[];
      palmD = palms.length ? Math.min(...palms.map((p) => d3(p, ball))) : NaN;
      feet = (dbg.feet ?? []).map((q) => (q.planted ? 'P' : '-')).join('');
      hand = (dbg.hands ?? []).join('');
      state = st === 'DRIBBLE' || (h.dribble && st !== 'FIRST_CONTACT') ? 'CONTROLLED_DRIBBLE' : st === 'FIRST_CONTACT' || st === 'INCOMING' ? 'CATCH' : st === 'SHOOT_PREP' || st === 'RELEASE' ? 'GATHER' : (sample(play, t).players[h.player!]?.speed ?? 0) < 0.5 ? 'LEGAL_PIVOT' : 'HELD';
    }
    rows.push({t: r3(t), frame: Math.round(t * FPS), owner, state, hand, ball: ball.map(r3), floor: ball[2] <= BALL_R + 0.012 ? 1 : 0, feet, palmD: Number.isFinite(palmD) ? r3(palmD) : null});
  }
  // ------------------------------------------------------------ dribble physics at 120 Hz
  let nFloor = 0, nDrib = 0;
  for (const e of ev.filter((x) => x.type === 'hold' && x.dribble)) {
    nDrib++;
    const a = Math.max(T0, e.from!), b = Math.min(T1, e.to!);
    if (b - a < 0.2) continue;
    const zs: {t: number; p: V3; free: boolean}[] = [];
    for (let k = Math.ceil(a * HZ); k / HZ < b; k++) {
      const t = k / HZ;
      const p = ballV33(play, t);
      const at = ath(e.player!, t);
      const palms = ((at.debug as {palm?: (V3 | null)[]}).palm ?? []).filter(Boolean) as V3[];
      const free = !palms.length || Math.min(...palms.map((q) => d3(q, p))) > BALL_R + 0.06; // palm targets are on the ball surface
      zs.push({t, p, free});
    }
    let contacts = 0;
    for (let i = 1; i + 1 < zs.length; i++) {
      const z = zs[i].p[2];
      if (z <= zs[i - 1].p[2] && z < zs[i + 1].p[2] && z < 0.4) {
        contacts++;
        // refine the lowest point at 4 kHz (at 6 m/s the ball moves 5 cm between 120 Hz samples)
        let zm = z;
        for (let q = zs[i - 1].t; q <= zs[i + 1].t; q += 1 / 4000) zm = Math.min(zm, ballV33(play, q)[2]);
        zs[i].p = [zs[i].p[0], zs[i].p[1], zm];
        if (Math.abs(zm - BALL_R) > 0.01) add('FLOOR', e.player!, zs[i].t, `floor contact at ball centre ${r3(zm)} m (radius ${BALL_R})`);
      }
    }
    nFloor += contacts;
    if (!contacts) add('FLOOR', e.player!, a, `dribble ${r3(e.from!)}-${r3(e.to!)} s has no floor contact`, 'FAIL', b);
    // FLOAT: every run of FREE samples (no palm on the ball, not at the floor) must be a parabola with g = 9.81:
    // least-squares quadratic fit, |2a + g| <= 3.5 m/s2 and residual <= 1 cm
    let i0 = -1;
    const flush = (i1: number) => {
      const seg = zs.slice(i0, i1).filter((q) => q.p[2] > BALL_R + 0.03);
      if (seg.length < 6) return;
      const tm = seg[0].t;
      // normal equations for z = c0 + c1 u + c2 u^2
      let S0 = 0, S1 = 0, S2 = 0, S3 = 0, S4 = 0, Z0 = 0, Z1 = 0, Z2 = 0;
      for (const q of seg) {
        const u = q.t - tm, z = q.p[2];
        S0 += 1; S1 += u; S2 += u * u; S3 += u * u * u; S4 += u * u * u * u; Z0 += z; Z1 += z * u; Z2 += z * u * u;
      }
      const det = (m: number[][]) => m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0]) + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]);
      const A = [[S0, S1, S2], [S1, S2, S3], [S2, S3, S4]], Z = [Z0, Z1, Z2];
      const D0 = det(A);
      if (Math.abs(D0) < 1e-12) return;
      const col = (k: number) => A.map((r, i) => r.map((v, j) => (j === k ? Z[i] : v)));
      const c0 = det(col(0)) / D0, c1 = det(col(1)) / D0, c2 = det(col(2)) / D0;
      let res = 0;
      for (const q of seg) {
        const u = q.t - tm;
        res = Math.max(res, Math.abs(c0 + c1 * u + c2 * u * u - q.p[2]));
      }
      if (Math.abs(2 * c2 + G) > 3.5 || res > 0.01) add('FLOAT', e.player!, tm, `free ball ${r3(seg[0].t)}-${r3(seg[seg.length - 1].t)} s: fitted g ${r3(-2 * c2)} m/s2, residual ${r3(res * 100)} cm (gravity 9.81, <= 1 cm)`);
    };
    for (let i = 0; i < zs.length; i++) {
      const free = zs[i].free && zs[i].p[2] > BALL_R + 0.03;
      if (free && i0 < 0) i0 = i;
      if (!free && i0 >= 0) {
        flush(i);
        i0 = -1;
      }
    }
    if (i0 >= 0) flush(zs.length);
    // SIDE: ball lateral offset vs the dribbling hand (outside crossovers)
    let wrong = 0, firstWrong = -1;
    for (let k = Math.ceil(a * FPS); k / FPS < b; k++) {
      const t = k / FPS;
      if ((e.cross ?? []).some((c) => Math.abs(t - c) < 0.45)) continue;
      const at = ath(e.player!, t);
      const hands = (at.debug as {hands?: string[]}).hands ?? [];
      if (hands.length !== 1) continue;
      const m = motionV33(play, e.player!, t, rigOf(e.player!));
      if (!m) continue;
      const [sL, sR] = m.body.shoulders;
      const p = ballV33(play, t);
      // anatomical side: the ball nearer the dribbling hand's shoulder (no assumption about the engine's axis handedness)
      const side = d2(p, sL) - d2(p, sR); // > 0 = nearer the RIGHT shoulder
      if ((hands[0] === 'R' ? 1 : -1) * side < -0.02) {
        wrong++;
        if (firstWrong < 0) firstWrong = t;
      }
    }
    if (wrong >= 4) add('SIDE', e.player!, firstWrong, `${wrong} frames: ball on the other side of the dribbling hand`, 'WARN');
  }
  // ------------------------------------------------------------ CARRY (art. 25) on held segments
  const held: {player: string; a: number; b: number; after: string}[] = [];
  for (let i = 0; i < ev.length; i++) {
    const e = ev[i];
    if (e.type !== 'hold' || e.dribble) continue;
    let j = i;
    while (j + 1 < ev.length && ev[j + 1].type === 'hold' && !ev[j + 1].dribble && ev[j + 1].player === e.player) j++;
    const prev = ev[i - 1];
    const after = !prev ? 'start' : prev.type === 'hold' && prev.dribble && prev.player === e.player ? 'dribble' : prev.type === 'pass' ? 'catch' : 'other';
    held.push({player: e.player!, a: e.from!, b: ev[j].to!, after});
    i = j;
  }
  for (const s of held) {
    const shot = ev.find((x) => x.type === 'shot' && x.player === s.player && x.t0! >= s.b - 0.05 && x.t0! < s.b + 0.3);
    const end = Math.min(s.b, T1);
    if (end <= Math.max(s.a, T0)) continue;
    const lift: (V3 | null)[] = [null, null];
    let steps = 0;
    const moved = [false, false];
    let wasPl: boolean[] | null = null;
    // moving catch / pick-up: gather + 2 steps; standing catch: pivot only
    const v0 = (() => {
      const A = sample(play, Math.max(0, s.a - 0.1)).players[s.player], B = sample(play, s.a).players[s.player];
      const pa = (A as unknown as {pos: number[]}).pos, pb = (B as unknown as {pos: number[]}).pos;
      return pa && pb ? d2(pa, pb) / 0.1 : 0;
    })();
    const moving = s.after === 'dribble' || v0 > 1.2;
    const t0 = s.a + (moving ? 0.0 : 0.0);
    for (let k = Math.ceil(Math.max(t0, T0) * FPS); k / FPS <= end - (shot ? 0.45 : 0) + 1e-9; k++) {
      const t = k / FPS;
      const fe = ((ath(s.player, t).debug as {feet?: {g: V3; planted: boolean; support: number}[]}).feet) ?? [];
      const pl = fe.map((q) => q.planted && q.support > 0.5);
      if (wasPl) {
        for (const i of [0, 1]) {
          if (wasPl[i] && !pl[i]) lift[i] = fe[i].g;
          if (!wasPl[i] && pl[i] && lift[i]) {
            if (d2(fe[i].g, lift[i]!) >= 0.15) {
              steps++;
              moved[i] = true;
            }
            lift[i] = null;
          }
        }
      }
      wasPl = pl;
    }
    // first landing after a moving catch / pick-up is the gather step (FIBA 25.2.1: the foot on the floor when the
    // ball is gathered does not count): allow 2 counted steps + the gather step
    const allow = moving ? 3 : 1;
    if (moving && steps > allow) add('CARRY', s.player, s.a, `${steps} steps with the ball after the gather (${s.after}, legal ${allow - 1} + gather)`, 'FAIL', end);
    if (!moving && moved[0] && moved[1]) add('CARRY', s.player, s.a, `standing catch: both feet left their spots (no pivot foot), ${steps} steps`, 'FAIL', end);
    s['steps' as never] = steps as never;
  }
  // ------------------------------------------------------------ PALM / LOOSE / CATCH / SHOT
  for (const r of rows) {
    const t = r.t as number;
    if ((r.state === 'HELD' || r.state === 'LEGAL_PIVOT') && r.palmD !== null && (r.palmD as number) > 0.1 + BALL_R) add('PALM', String(r.owner), t, `held ball ${r.palmD} m from the nearest palm`);
    if (r.floor && r.state !== 'CONTROLLED_DRIBBLE') {
      const fl = flightAt(t) ?? ev.find((x) => (x.type === 'pass' || x.type === 'shot') && Math.abs(t - x.t1!) < 0.05);
      const bounce = fl && (fl.style === 'bounce' || fl.type === 'shot');
      if (!bounce && !(fl === undefined && rows.find((q) => q.t === t)?.owner === null)) add('LOOSE', String(r.owner), t, `ball on the floor in state ${r.state}`);
    }
  }
  for (const p of ev.filter((x) => x.type === 'pass' && x.t1! >= T0 && x.t1! <= T1)) {
    const t = p.t1! - 1e-3;
    const ball = ballV33(play, t);
    const rec = String(p.to);
    const a = ath(rec, p.t1! + 1 / FPS);
    const palms = ((a.debug as {palm?: (V3 | null)[]}).palm ?? []).filter(Boolean) as V3[];
    const d = palms.length ? Math.min(...palms.map((q) => d3(q, ball))) : 9;
    if (d > 0.18 + BALL_R) add('CATCH', rec, p.t1!, `ball arrives ${r3(d)} m from ${rec}'s nearest palm`);
  }
  for (const s of ev.filter((x) => x.type === 'shot' && x.t0! >= T0 && x.t0! <= T1)) {
    let apex = 0;
    for (let t = s.t0!; t < s.t1!; t += 1 / HZ) apex = Math.max(apex, ballV33(play, t)[2]);
    if (apex < 3.4) add('SHOT', s.player!, s.t0!, `shot apex ${r3(apex)} m (flat)`);
  }
  // ------------------------------------------------------------ SKATE / COLLIDE (all players)
  const ids = (play.players as {id: string}[]).map((p) => p.id);
  let skate = 0, coll = 0, roll = 0;
  const stance: Record<string, number> = {}, flagged: Record<string, boolean> = {};
  for (const t of frames) {
    const pel: Record<string, V3> = {};
    for (const id of ids) {
      const a = ath(id, t);
      const fe = ((a.debug as {feet?: {g: V3; planted: boolean; support: number}[]}).feet) ?? [];
      const pf = prevFeet[id];
      if (pf) for (const i of [0, 1]) {
        const k = `${id}${i}`;
        if (fe[i] && pf[i] && fe[i].planted && pf[i].planted && fe[i].support > 0.9 && pf[i].support > 0.9) {
          const dd = d2(fe[i].g, pf[i].g);
          stance[k] = (stance[k] ?? 0) + dd;
          if (dd > 0.04 || (stance[k] > 0.08 && !flagged[k])) {
            skate++;
            flagged[k] = true;
            if (skate <= 20) add('SKATE', id, t, `planted ${i ? 'R' : 'L'} foot slides ${r3(dd)} m in one frame (${r3(stance[k])} m this stance)`);
          } else if (dd > 0.025) {
            roll++;
          }
        } else {
          stance[k] = 0;
          flagged[k] = false;
        }
      }
      prevFeet[id] = fe.map((q) => ({g: q.g, planted: q.planted, support: q.support}));
      pel[id] = fe.length ? [(fe[0].g[0] + fe[1].g[0]) / 2, (fe[0].g[1] + fe[1].g[1]) / 2, 0] : [0, 0, 0];
    }
    for (let i = 0; i < ids.length; i++) for (let j = i + 1; j < ids.length; j++) {
      const d = d2(pel[ids[i]], pel[ids[j]]);
      if (d < 0.4) {
        coll++;
        if (coll <= 20) add('COLLIDE', `${ids[i]}/${ids[j]}`, t, `feet centres ${r3(d)} m apart`);
      }
    }
  }
  summary[pid] = {frames: rows.length, dribbles: nDrib, floorContacts: nFloor, held: held.map((h) => ({...h, a: r3(h.a), b: r3(h.b)})), skateFrames: skate, rollFrames: roll, collideFrames: coll};
  if (logDir) {
    fs.mkdirSync(logDir, {recursive: true});
    const head = 'frame,t,owner,state,hand,ball_x,ball_y,ball_z,floor,feet,palm_d';
    const csv = [head, ...rows.map((r) => [r.frame, r.t, r.owner ?? '', r.state, r.hand, ...(r.ball as number[]), r.floor, r.feet, r.palmD ?? ''].join(','))].join('\n');
    fs.writeFileSync(path.join(logDir, `${pid}.frames.csv`), csv + '\n');
  }
}
const fails = issues.filter((i) => i.level === 'FAIL');
const byCheck: Record<string, number> = {};
for (const i of issues) byCheck[`${i.check}/${i.level}`] = (byCheck[`${i.check}/${i.level}`] ?? 0) + 1;
for (const i of issues) console.log(`${i.level.padEnd(4)} ${i.check.padEnd(7)} [${i.play}] ${i.who} ${i.t}${i.t1 !== undefined ? `-${i.t1}` : ''} s: ${i.info}`);
console.log(`${files.length} plays: ${fails.length} FAIL, ${issues.length - fails.length} WARN ${JSON.stringify(byCheck)}`);
for (const [k, v] of Object.entries(summary)) {
  const s = v as {frames: number; dribbles: number; floorContacts: number; skateFrames: number; collideFrames: number};
  console.log(`  ${k}: ${s.frames} frames, ${s.dribbles} dribbles, ${s.floorContacts} floor contacts, skate ${s.skateFrames}, roll ${(s as unknown as {rollFrames: number}).rollFrames}, collide ${s.collideFrames}`);
}
if (outJson) fs.writeFileSync(outJson, JSON.stringify({issues, summary}, null, 1));
process.exit(fails.length ? 1 : 0);
