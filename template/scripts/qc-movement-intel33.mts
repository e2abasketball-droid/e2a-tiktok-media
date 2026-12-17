// E2A BASKETBALL MOVEMENT INTELLIGENCE — validator + FRAME-LEVEL PLAYER STATE LOG (2026-12-15, Triangle Offense V3 brief
// §93-98). Runs on the render's own motion (motionV33, the same code path as the frames), for any v33 play.
//   npx tsx scripts/qc-movement-intel33.mts <play.json> [--hz 30] [--log state.csv] [--json report.json] [--from s] [--to s]
// Per frame and player the log records: position, velocity, acceleration, travel direction, body heading, hip and chest
// yaw, foot contacts, the compiled script segment (stand / move mode), ball owner, role, assignment, nearest player.
// Checks (context-aware, not one angle for everything):
//   orient     travelling >= 1.2 m/s in a RUN segment with the body heading > 65 deg off the travel direction (a
//              run must face where it goes); any segment >= 0.7 m/s with > 115 deg off travel unless it is a backpedal (a
//              shuffle may go 130 deg: compile33 picks shuffle up to 125 deg, a lateral-backward slide)
//              (sideways shuffles and backpedals with the chest on the man / ball are legal)
//   slide      a planted foot (ground point) moving > 2.5 cm between two frames (skating)
//   spin       heading rate > 7 rad/s for >= 3 frames on the ground (chess-piece turns)
//   space      pelvis-to-pelvis distance < 0.55 m between two players (bodies inside each other); < 0.75 m = WARN
//              (close contact: legal in the post, but worth a look)
//   pass       at a pass release the passer's chest faces the receiver within 70 deg
//   shot       at a shot release the shooter's heading faces the rim within 35 deg
//   catch      0.25 s before a catch the receiver's chest faces the passer within 80 deg (catch anticipation)
import fs from 'node:fs';
import '../src/t3d/rig.ts';
import '../src/t3d/players/index.ts';
import {PLAYER3D_V32} from '../src/t3d/realism-v3-2/index.ts';
import {motionV33} from '../src/t3d/realism-v3-3/motion33.ts';
import {compilePlay33} from '../src/t3d/realism-v3-3/compile33.ts';
import {posAt} from '../src/tactical/play.ts';

const args = process.argv.slice(2);
const opt = (k: string) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : undefined; };
const play = JSON.parse(fs.readFileSync(args[0], 'utf8'));
const hz = Number(opt('--hz') ?? 30);
const T0 = Number(opt('--from') ?? 0), T1 = Number(opt('--to') ?? play.duration);
const W = (x: number) => Math.atan2(Math.sin(x), Math.cos(x));
const D = (x: number) => Math.abs((W(x) * 180) / Math.PI);
const RIM: [number, number] = [0, 1.575];
const comp = compilePlay33(play);
const ids: string[] = play.players.map((p: {id: string}) => p.id);
const team: Record<string, string> = Object.fromEntries(play.players.map((p: {id: string; team: string}) => [p.id, p.team]));
const guards: Record<string, string> = Object.fromEntries(play.players.map((p: {id: string; guards?: string}) => [p.id, p.guards ?? '']));
const segAt = (id: string, t: number) => {
  const s = comp[id].script.find((x) => (x.k === 'move' || x.k === 'stand') && t >= (x as {t0: number}).t0 - 1e-6 && t <= (x as {t1: number}).t1 + 1e-6) as {k: string; mode?: string; pose?: string} | undefined;
  return s ? (s.k === 'move' ? `move:${s.mode ?? 'run'}` : `stand:${s.pose ?? ''}`) : '-';
};
const owner = (t: number) => {
  for (const e of play.ball) {
    if (e.type === 'hold' && t >= e.from && t < e.to) return e.player + (e.dribble ? '(dribble)' : '');
    if (e.type === 'pass' && t >= e.t0 && t < e.t1) return `PASS ${e.from}->${e.to}`;
    if ((e.type === 'shot' || e.type === 'layup') && t >= e.t0 && t < (e.t1 ?? e.t0 + 1.2)) return `SHOT ${e.player}`;
  }
  return '-';
};
const pos = (id: string, t: number) => { const q = posAt(play.tracks[id], Math.max(0, Math.min(play.duration, t))); return [q[0], q[1]] as [number, number]; };
const vel = (id: string, t: number) => { const a = pos(id, t - 0.04), b = pos(id, t + 0.04); return [(b[0] - a[0]) / 0.08, (b[1] - a[1]) / 0.08] as [number, number]; };
type Iss = {t: number; id: string; kind: string; msg: string};
const issues: Iss[] = [];
const warns: Iss[] = [];
const rows: string[] = ['t,id,x,y,vx,vy,speed,accel,travel_deg,heading_deg,hip_deg,chest_deg,footL,footR,segment,ball,role,assignment,nearest,nearest_d'];
const prev: Record<string, {h: number; g: [number, number][]; v: number; spin: number}> = {};
const bodies: Record<string, {x: number; y: number}> = {};
const N0 = Math.round(T0 * hz), N1 = Math.round(T1 * hz);
for (let i = N0; i <= N1; i++) {
  const t = i / hz;
  const st: Record<string, {h: number; chest: number; hip: number; px: number; py: number; feet: {pl: boolean; g: [number, number]}[]; air: number}> = {};
  for (const id of ids) {
    const rig = PLAYER3D_V32[team[id] === 'X' ? 'def' : 'off'].rig;
    const m = motionV33(play, id, t, rig);
    if (!m) continue;
    const b = m.body;
    st[id] = {h: b.h, chest: b.chestYaw, hip: b.hipYaw, px: b.pelvis[0], py: b.pelvis[1], air: b.air,
      feet: b.feet.map((f) => ({pl: f.planted, g: [f.g[0], f.g[1]] as [number, number]}))};
    bodies[id] = {x: b.pelvis[0], y: b.pelvis[1]};
  }
  for (const id of ids) {
    const s = st[id];
    if (!s) continue;
    const v = vel(id, t), sp = Math.hypot(...v);
    const v2 = vel(id, t + 0.05), acc = (Math.hypot(...v2) - sp) / 0.05;
    const trav = Math.atan2(v[1], v[0]);
    const seg = segAt(id, t);
    // nearest
    let nn = '', nd = 99;
    for (const o of ids) if (o !== id && st[o]) { const d = Math.hypot(st[o].px - s.px, st[o].py - s.py); if (d < nd) { nd = d; nn = o; } }
    rows.push([t.toFixed(3), id, s.px.toFixed(3), s.py.toFixed(3), v[0].toFixed(2), v[1].toFixed(2), sp.toFixed(2), acc.toFixed(1),
      (trav * 180 / Math.PI).toFixed(0), (s.h * 180 / Math.PI).toFixed(0), (s.hip * 180 / Math.PI).toFixed(0), (s.chest * 180 / Math.PI).toFixed(0),
      s.feet[0].pl ? 'planted' : 'air', s.feet[1].pl ? 'planted' : 'air', seg, owner(t), team[id] === 'O' ? 'offence' : 'defence', guards[id], nn, nd.toFixed(2)].join(','));
    // orientation (context-aware)
    const off = D(s.h - trav);
    if (s.air <= 0.01) {
      if (sp >= 1.2 && seg === 'move:run' && off > 65) issues.push({t, id, kind: 'orient', msg: `runs ${sp.toFixed(1)} m/s with the body ${off.toFixed(0)} deg off the travel`});
      else if (sp >= 0.7 && off > (seg === 'move:shuffle' ? 130 : 115) && seg !== 'move:backpedal') issues.push({t, id, kind: 'orient', msg: `moves ${sp.toFixed(1)} m/s backwards (${off.toFixed(0)} deg) in ${seg}`});
    }
    // foot slide
    const p = prev[id];
    if (p) for (const k of [0, 1]) {
      // an explicit legal pivot (v33extra 'pivot') rotates the foot about the ball of the foot: not a slide
      const inPivot = (comp[id]?.script ?? []).some((q) => q.k === 'pivot' && q.side === k && t >= q.t0 - 0.05 && t <= q.t1 + 0.05);
      if (!inPivot && s.feet[k].pl && p.g[k] && (p as {pl?: boolean[]}).pl?.[k]) {
        const d = Math.hypot(s.feet[k].g[0] - p.g[k][0], s.feet[k].g[1] - p.g[k][1]);
        if (d > 0.025) issues.push({t, id, kind: 'slide', msg: `${k ? 'R' : 'L'} foot slides ${(d * 100).toFixed(1)} cm while planted`});
      }
    }
    // spin
    let spin = 0;
    if (p) { const rate = Math.abs(W(s.h - p.h)) * hz; spin = rate > 7 && s.air <= 0.01 ? p.spin + 1 : 0; if (spin === 3) issues.push({t, id, kind: 'spin', msg: `turns ${rate.toFixed(1)} rad/s on the ground`}); }
    prev[id] = {h: s.h, g: s.feet.map((f) => f.g), v: sp, spin, ...{pl: s.feet.map((f) => f.pl)}} as typeof prev[string];
  }
  // spacing
  for (let a = 0; a < ids.length; a++) for (let b2 = a + 1; b2 < ids.length; b2++) {
    const A = st[ids[a]], B = st[ids[b2]];
    if (!A || !B) continue;
    const d = Math.hypot(A.px - B.px, A.py - B.py);
    if (d < 0.55) issues.push({t, id: `${ids[a]}-${ids[b2]}`, kind: 'space', msg: `pelvis distance ${d.toFixed(2)} m (bodies overlap)`});
    else if (d < 0.75) warns.push({t, id: `${ids[a]}-${ids[b2]}`, kind: 'space', msg: `pelvis distance ${d.toFixed(2)} m`});
  }
}
// event checks
const at = (id: string, t: number) => motionV33(play, id, t, PLAYER3D_V32[team[id] === 'X' ? 'def' : 'off'].rig)!.body;
for (const e of play.ball) {
  if (e.type === 'pass' && e.t0 >= T0 && e.t0 <= T1) {
    const b = at(e.from, e.t0), r = pos(e.to, e.t1), q = pos(e.from, e.t0);
    const off = D(b.chestYaw - Math.atan2(r[1] - q[1], r[0] - q[0]));
    if (off > 70) issues.push({t: e.t0, id: e.from, kind: 'pass', msg: `passes to ${e.to} with the chest ${off.toFixed(0)} deg away`});
    const tc = e.t1 - 0.25, bc = at(e.to, tc), q2 = pos(e.to, tc), pp = pos(e.from, e.t0);
    const off2 = D(bc.chestYaw - Math.atan2(pp[1] - q2[1], pp[0] - q2[0]));
    if (off2 > 80) issues.push({t: tc, id: e.to, kind: 'catch', msg: `0.25 s before the catch the chest is ${off2.toFixed(0)} deg away from the passer ${e.from}`});
  }
  if (e.type === 'shot' && e.t0 >= T0 && e.t0 <= T1) {
    const b = at(e.player, e.t0), q = pos(e.player, e.t0);
    const off = D(b.h - Math.atan2(RIM[1] - q[1], RIM[0] - q[0]));
    if (off > 35) issues.push({t: e.t0, id: e.player, kind: 'shot', msg: `shoots with the body ${off.toFixed(0)} deg off the rim`});
  }
}
// collapse consecutive frames into events
const collapse = (L: Iss[]) => {
  const out: {id: string; kind: string; t0: number; t1: number; n: number; msg: string}[] = [];
  for (const x of L) {
    const last = out.find((o) => o.id === x.id && o.kind === x.kind && x.t - o.t1 <= 2 / hz + 1e-6);
    if (last) { last.t1 = x.t; last.n++; } else out.push({id: x.id, kind: x.kind, t0: x.t, t1: x.t, n: 1, msg: x.msg});
  }
  return out;
};
const ev = collapse(issues), wv = collapse(warns);
const kinds = ['orient', 'slide', 'spin', 'space', 'pass', 'shot', 'catch'];
for (const k of kinds) {
  const L = ev.filter((e) => e.kind === k);
  console.log(`${L.length ? 'FAIL' : 'PASS'}  ${k.padEnd(6)} ${L.length} event(s)${L.length ? ': ' + L.slice(0, 6).map((e) => `${e.id} ${e.t0.toFixed(2)}-${e.t1.toFixed(2)} s ${e.msg}`).join(' | ') : ''}`);
}
console.log(`WARN  close  ${wv.length} event(s)${wv.length ? ': ' + wv.slice(0, 6).map((e) => `${e.id} ${e.t0.toFixed(2)}-${e.t1.toFixed(2)} s ${e.msg}`).join(' | ') : ''}`);
const lg = opt('--log');
if (lg) fs.writeFileSync(lg, rows.join('\n'));
const js = opt('--json');
if (js) fs.writeFileSync(js, JSON.stringify({play: play.id, hz, fail: ev, warn: wv}, null, 1));
console.log(ev.length ? `${ev.length} FAIL event(s)` : 'ALL PASS');
