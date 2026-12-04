// E2A Football — QC of the body-orientation production (FB-20261204-body-orientation).
// Runs the SAME motion functions as the video (src/fbsys/motion.ts) on every scenario and checks, frame by frame
// at 120 Hz, the ball-foot contacts, planted-foot sliding, leg reach, rotation speeds, collisions, the ball
// passing through legs, speeds/accelerations and the tactical claims (blocked / available lanes).
// Bundled and run by qc_body_orientation.mjs. Prints PASS / FAIL lines and writes a JSON dump for the top view.
import fs from 'node:fs';
import {BALL_R, FOOT, LEG, contactFoot, coverShadow, deg, makeWorld, pointInPoly, segDist, wrap} from '../remotion/src/fbsys/motion';
import type {Scenario, V2, V3} from '../remotion/src/fbsys/motion';
import {GEOM, SCENARIOS} from '../remotion/src/fbsys/scenarios/bodyOrientation';

// tolerances (documented in the QC report; scale: players 1.80 m, ball r 0.11 m, boot 0.27 x 0.095 m)
export const TOL = {
  contactGap: 0.03, // |ball surface - boot surface| at the contact frame
  slide: 0.002, // planted foot displacement between frames
  stretch: 1.0, // hip-ankle / (thigh+shin): > 1 means the foot target was not reached
  pelvisYawRate: 540, // deg/s (fast real turns reach ~500-600 deg/s over a step)
  headYawRate: 720, // deg/s (scanning head turns)
  speed: 8.5, // m/s
  accel: 6.5, // m/s^2
  bodyGap: 0.7, // pelvis-pelvis minimum distance between two players
  ballLeg: 0.035, // ball-leg clearance for players not touching the ball
  groundPen: 0.005, // ankle under its planted height
};

const res: [string, string, string][] = [];
const add = (ok: boolean | 'NHR', name: string, detail: string) => res.push([ok === 'NHR' ? 'NEEDS HUMAN REVIEW' : ok ? 'PASS' : 'FAIL', name, detail]);
const f2 = (x: number) => x.toFixed(2);
const f3 = (x: number) => x.toFixed(3);

/** distance between the ball sphere and an oriented boot box (ankle = box origin) */
const ballBoot = (ball: V3, ankle: V3, yaw: number, pitch: number) => {
  // box in the foot frame: x forward (-heel..toe), y left (+-w/2), z (ankle-0.085 .. ankle-0.01)
  const dx = ball[0] - ankle[0];
  const dy = ball[1] - ankle[1];
  const dz = ball[2] - ankle[2];
  const c = Math.cos(-yaw);
  const s = Math.sin(-yaw);
  let lx = dx * c - dy * s;
  const ly = dx * s + dy * c;
  let lz = dz;
  // pitch about the lateral axis (toe up positive)
  const cp = Math.cos(-pitch);
  const sp = Math.sin(-pitch);
  const tx = lx * cp - lz * sp;
  lz = lx * sp + lz * cp;
  lx = tx;
  const qx = Math.max(-FOOT.heel - lx, 0, lx - FOOT.toe);
  const qy = Math.max(-FOOT.width / 2 - ly, 0, ly - FOOT.width / 2);
  const qz = Math.max(-0.085 - lz, 0, lz - -0.01);
  const out = Math.hypot(qx, qy, qz);
  if (out > 0) return out - BALL_R;
  // centre inside the box
  return -BALL_R - Math.min(lx + FOOT.heel, FOOT.toe - lx, ly + FOOT.width / 2, FOOT.width / 2 - ly);
};
const segPt = (p: V3, a: V3, b: V3) => {
  const ab = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
  const u = Math.max(0, Math.min(1, ((p[0] - a[0]) * ab[0] + (p[1] - a[1]) * ab[1] + (p[2] - a[2]) * ab[2]) / Math.max(1e-9, ab[0] ** 2 + ab[1] ** 2 + ab[2] ** 2)));
  return Math.hypot(p[0] - a[0] - ab[0] * u, p[1] - a[1] - ab[1] * u, p[2] - a[2] - ab[2] * u);
};

const dump: Record<string, unknown> = {};

const check = (key: string, sc: Scenario) => {
  const w = makeWorld(sc);
  const dt = 1 / 120;
  const N = Math.floor(sc.duration / dt);
  const ids = sc.actors.map((a) => a.id);
  const tag = (s: string) => `${key}: ${s}`;
  // 1 contacts
  const cs = [...sc.contacts].sort((a, b) => a.t - b.t);
  let worst = 0;
  const cinfo: string[] = [];
  const contactsOut: unknown[] = [];
  cs.forEach((c, i) => {
    const P = w.pose[c.by](c.t);
    const f = c.foot;
    const b = w.ball(c.t);
    const g = ballBoot(b.pos, P.ankles[f], P.feet[f].yaw, P.feet[f].pitch);
    worst = Math.max(worst, Math.abs(g));
    const prev = cs[i - 1];
    const vin = prev ? w.ball(c.t - 0.01).speed : 0;
    const vout = w.ball(c.t + 0.01).speed;
    const sup = f === 'R' ? 'L' : 'R';
    const supD = Math.hypot(P.ankles[sup][0] - b.pos[0], P.ankles[sup][1] - b.pos[1]);
    cinfo.push(`${c.by}@${f2(c.t)} ${c.kind} ${f} gap ${(g * 100).toFixed(1)} cm, in ${f2(vin)} -> out ${f2(vout)} m/s, support foot ${f2(supD)} m from ball (${P.feet[sup].planted ? 'planted' : 'NOT planted'})`);
    contactsOut.push({t: c.t, by: c.by, foot: f, kind: c.kind, surface: c.surface ?? 'inside', ball: b.pos, ankle: P.ankles[f], footYawDeg: deg(P.feet[f].yaw), vin, vout, outDeg: c.out, supportFoot: sup, supportDist: supD, supportPlanted: P.feet[sup].planted, gap: g, note: c.note ?? ''});
    if (!P.feet[sup].planted && c.kind !== 'touch') worst = Math.max(worst, 1);
  });
  add(worst <= TOL.contactGap, tag('ball-foot contact at every contact event'), `${cs.length} contacts, worst |gap| ${(worst * 100).toFixed(1)} cm (tol ${TOL.contactGap * 100} cm). ` + cinfo.join('; '));
  // 2 ball direction changes only at contacts
  let badTurn = 0;
  let prevV: V2 | null = null;
  for (let n = 1; n < N; n++) {
    const t = n * dt;
    const b = w.ball(t);
    if (b.speed > 0.2 && prevV) {
      const a1 = Math.atan2(prevV[1], prevV[0]);
      const a2 = Math.atan2(b.vel[1], b.vel[0]);
      const nearC = cs.some((c) => Math.abs(c.t - t) < dt * 1.5);
      if (Math.abs(wrap(a2 - a1)) > 0.02 && !nearC) badTurn++;
    }
    prevV = b.speed > 0.2 ? b.vel : null;
  }
  add(badTurn === 0, tag('ball changes direction only at a contact'), `${badTurn} frames with a turn away from a contact`);
  // per actor checks
  let slide = 0;
  let pen = 0;
  let stretch = 0;
  let stretchWho = '';
  let yawRate = 0;
  let yawWho = '';
  let headRate = 0;
  let headWho = '';
  let vmax = 0;
  let amax = 0;
  let aWho = '';
  const prev: Record<string, {L: V3; R: V3; pl: {L: boolean; R: boolean}; yaw: number; head: number; v: number}> = {};
  let minGap = 99;
  let gapWho = '';
  let ballLeg = 99;
  let ballLegWho = '';
  const traj: Record<string, unknown[]> = {};
  for (const id of ids) traj[id] = [];
  const ballTraj: number[][] = [];
  for (let n = 0; n <= N; n++) {
    const t = n * dt;
    const b = w.ball(t);
    if (n % 6 === 0) ballTraj.push([+f3(t), +f3(b.pos[0]), +f3(b.pos[1])]);
    const P: Record<string, ReturnType<(typeof w.pose)[string]>> = {};
    for (const id of ids) P[id] = w.pose[id](t);
    for (const id of ids) {
      const p = P[id];
      if (n % 6 === 0) traj[id].push([+f3(t), +f3(p.pelvis[0]), +f3(p.pelvis[1]), +f2(deg(p.pelvisYaw)), +f2(deg(p.headYaw)), +f3(p.ankles.L[0]), +f3(p.ankles.L[1]), +f3(p.ankles.R[0]), +f3(p.ankles.R[1]), p.feet.L.planted ? 1 : 0, p.feet.R.planted ? 1 : 0, +f2(deg(p.torsoYaw))]);
      const q = prev[id];
      for (const f of ['L', 'R'] as const) {
        if (p.ankles[f][2] < LEG.ankle - TOL.groundPen) pen++;
        if (q && q.pl[f] && p.feet[f].planted) {
          // the grass contact point of a planted foot (heel or, on toe-off, the ball of the foot) must not move
          const g0 = w.motions[id].footAt(f, t - dt).pos;
          const g1 = w.motions[id].footAt(f, t).pos;
          slide = Math.max(slide, Math.hypot(g1[0] - g0[0], g1[1] - g0[1]));
        }
      }
      if (p.stretch > stretch) {
        stretch = p.stretch;
        stretchWho = `${id}@${f2(t)}`;
      }
      if (q) {
        const yr = Math.abs(deg(wrap(p.pelvisYaw - q.yaw))) / dt;
        if (yr > yawRate) {
          yawRate = yr;
          yawWho = `${id}@${f2(t)}`;
        }
        const hr = Math.abs(deg(wrap(p.headYaw - q.head))) / dt;
        if (hr > headRate) {
          headRate = hr;
          headWho = `${id}@${f2(t)}`;
        }
        const a = Math.abs(p.speed - q.v) / dt;
        if (a > amax && n > 2) {
          amax = a;
          aWho = `${id}@${f2(t)}`;
        }
      }
      vmax = Math.max(vmax, p.speed);
      prev[id] = {L: p.ankles.L, R: p.ankles.R, pl: {L: p.feet.L.planted, R: p.feet.R.planted}, yaw: p.pelvisYaw, head: p.headYaw, v: p.speed};
      // ball vs legs
      const touching = cs.some((c) => c.by === id && Math.abs(c.t - t) < 0.1);
      if (!touching) {
        for (const f of ['L', 'R'] as const) {
          const d = Math.min(segPt(b.pos, p.hips[f], p.knees[f]) - 0.075, segPt(b.pos, p.knees[f], p.ankles[f]) - 0.058, ballBoot(b.pos, p.ankles[f], p.feet[f].yaw, p.feet[f].pitch) + BALL_R) - BALL_R;
          if (d < ballLeg) {
            ballLeg = d;
            ballLegWho = `${id}.${f}@${f2(t)}`;
          }
        }
      }
    }
    for (let i = 0; i < ids.length; i++)
      for (let j = i + 1; j < ids.length; j++) {
        const a = P[ids[i]].pelvis;
        const c = P[ids[j]].pelvis;
        const d = Math.hypot(a[0] - c[0], a[1] - c[1]);
        if (d < minGap) {
          minGap = d;
          gapWho = `${ids[i]}-${ids[j]}@${f2(t)}`;
        }
      }
  }
  add(slide <= TOL.slide, tag('no foot sliding while planted'), `max planted-foot displacement ${(slide * 1000).toFixed(2)} mm per frame (tol ${TOL.slide * 1000} mm)`);
  add(pen === 0, tag('feet never under the grass'), `${pen} ankle samples below the planted height`);
  add(stretch <= TOL.stretch + 1e-6, tag('legs reach every foot target (IK)'), `max hip-ankle / leg length ${f3(stretch)} (${stretchWho})`);
  add(yawRate <= TOL.pelvisYawRate, tag('no instantaneous pelvis rotation'), `max pelvis yaw rate ${yawRate.toFixed(0)} deg/s (${yawWho}; tol ${TOL.pelvisYawRate})`);
  add(headRate <= TOL.headYawRate, tag('head turns are human-speed'), `max head yaw rate ${headRate.toFixed(0)} deg/s (${headWho}; tol ${TOL.headYawRate})`);
  add(vmax <= TOL.speed && amax <= TOL.accel, tag('speeds and accelerations within human limits'), `max ${f2(vmax)} m/s, max |dv/dt| ${f2(amax)} m/s2 (${aWho}; tol ${TOL.speed} / ${TOL.accel})`);
  add(minGap >= TOL.bodyGap, tag('players never overlap'), `min pelvis distance ${f2(minGap)} m (${gapWho}; tol ${TOL.bodyGap})`);
  add(ballLeg >= TOL.ballLeg, tag('ball never passes through a leg'), `min ball-leg clearance ${(ballLeg * 100).toFixed(1)} cm away from contacts (${ballLegWho})`);
  dump[key] = {id: sc.id, title: sc.title, contacts: contactsOut, traj, ball: ballTraj, steps: Object.fromEntries(ids.map((id) => [id, w.motions[id].steps.map((s) => ({foot: s.foot, t0: +f3(s.t0), t1: +f3(s.t1), to: s.to.pos.map((x) => +f3(x)), via: s.via ? s.via.pos.map((x) => +f3(x)) : null}))]))};
  return w;
};

const tact = () => {
  const {R, T_RECV} = GEOM;
  // OUTSIDE: at the reception the winger's cover shadow (from the ball) contains the RW: outside pass blocked
  const wo = makeWorld(SCENARIOS.OUTSIDE);
  const lw = wo.pos('LW', T_RECV);
  const rw = wo.pos('RW', T_RECV);
  const sh = coverShadow(R, lw);
  add(pointInPoly(rw, sh), 'OUTSIDE: winger blocks the outside pass (RW inside his cover shadow at the reception)', `LW at ${lw.map(f2)}; RW at ${rw.map(f2)}; shadow apex ${f2(Math.hypot(lw[0] - R[0], lw[1] - R[1]))} m from the ball`);
  // inside lane really free: the drive path (ball) keeps >= 1.0 m from every opponent
  let worst = 99;
  let who = '';
  for (let t = T_RECV; t <= 5.0; t += 0.02) {
    const b = wo.ball(t).pos;
    for (const id of ['LW', 'ST', 'CM']) {
      const p = wo.pos(id, t);
      const d = Math.hypot(b[0] - p[0], b[1] - p[1]);
      if (d < worst) {
        worst = d;
        who = `${id}@${f2(t)}`;
      }
    }
  }
  add(worst >= 1.0, 'OUTSIDE: the inside space is really available (ball keeps >= 1 m from every opponent)', `closest opponent to the ball during the drive ${f2(worst)} m (${who})`);
  // INSIDE: the inside lane (45 deg) is inside the winger's shadow, the RW lane is not
  const wi = makeWorld(SCENARIOS.INSIDE_PASS);
  const lwi = wi.pos('LW', T_RECV);
  const shi = coverShadow(R, lwi);
  const inPt: V2 = [R[0] + Math.cos(Math.PI / 4) * 6, R[1] + Math.sin(Math.PI / 4) * 6];
  add(pointInPoly(inPt, shi), 'INSIDE: winger blocks the inside lane (45 deg lane inside his cover shadow)', `LW at ${lwi.map(f2)}`);
  const rwi = wi.pos('RW', T_RECV);
  add(!pointInPoly(rwi, shi), 'INSIDE: the outside pass is open (RW not in the shadow)', `RW at ${rwi.map(f2)}`);
  // pass line clearance during the pass
  const pc = SCENARIOS.INSIDE_PASS.contacts.find((c) => c.kind === 'pass' && c.by === 'RB')!;
  const rc = SCENARIOS.INSIDE_PASS.contacts.find((c) => c.by === 'RW')!;
  let wl = 99;
  for (let t = pc.t; t <= rc.t; t += 0.02) for (const id of ['LW', 'ST', 'CM']) wl = Math.min(wl, segDist(wi.pos(id, t), pc.at, rc.at));
  add(wl >= 1.2, 'INSIDE A: the pass to the RW has a clear line (>= 1.2 m from every opponent while the ball travels)', `min opponent distance to the pass line ${f2(wl)} m`);
  const rwD = Math.hypot(rc.at[0] - pc.at[0], rc.at[1] - pc.at[1]);
  add(rwD < 25, 'INSIDE A: the receiver is reachable with a ground pass', `${f2(rwD)} m, ${f2(rc.t - pc.t)} s`);
  // INSIDE B: the drive down the line keeps >= 1 m from opponents
  const wd = makeWorld(SCENARIOS.INSIDE_DRIVE);
  let wdd = 99;
  let wdw = '';
  for (let t = T_RECV; t <= 4.6; t += 0.02) {
    const b = wd.ball(t).pos;
    for (const id of ['LW', 'ST', 'CM']) {
      const d = Math.hypot(b[0] - wd.pos(id, t)[0], b[1] - wd.pos(id, t)[1]);
      if (d < wdd) {
        wdd = d;
        wdw = `${id}@${f2(t)}`;
      }
    }
  }
  add(wdd >= 1.0, 'INSIDE B: the space down the line is really available (ball >= 1 m from opponents)', `closest ${f2(wdd)} m (${wdw})`);
  // the RB stays inside the pitch
  let out = 0;
  for (const sc of Object.values(SCENARIOS)) {
    const w = makeWorld(sc);
    for (let t = 0; t <= sc.duration; t += 0.05) for (const a of sc.actors) if (Math.abs(w.pos(a.id, t)[1]) > 33.6) out++;
  }
  add(out === 0, 'every player stays on the pitch', `${out} samples outside the lines`);
  // comparison validity: same pass, same start positions in all variants
  const keys = Object.keys(SCENARIOS) as (keyof typeof SCENARIOS)[];
  const ref = SCENARIOS.CLOSED;
  let diff = 0;
  for (const kk of keys) {
    const sc = SCENARIOS[kk];
    const p = sc.contacts.find((c) => c.by === 'CB')!;
    const r = sc.contacts.find((c) => c.by === 'RB' && c.kind === 'receive')!;
    if (p.t !== ref.contacts[0].t || r.t !== T_RECV || Math.hypot(r.at[0] - R[0], r.at[1] - R[1]) > 1e-6) diff++;
    for (const a of sc.actors) {
      const b = ref.actors.find((x) => x.id === a.id)!;
      if (Math.hypot(a.path[0][1] - b.path[0][1], a.path[0][2] - b.path[0][2]) > 1e-6) diff++;
    }
  }
  add(diff === 0, 'comparisons are valid: same start positions, same pass (time, line, speed) in every variant', `${diff} differences`);
  // closed vs open: winger distance when the RB is ready to play forward
  const wc = makeWorld(SCENARIOS.CLOSED);
  const wop = makeWorld(SCENARIOS.OPEN);
  const tc = SCENARIOS.CLOSED.contacts[2].t;
  const dC = Math.hypot(wc.pos('LW', tc)[0] - wc.ball(tc).pos[0], wc.pos('LW', tc)[1] - wc.ball(tc).pos[1]);
  const to = SCENARIOS.OPEN.contacts[1].t;
  const dO = Math.hypot(wop.pos('LW', T_RECV)[0] - wop.ball(T_RECV + 0.01).pos[0], wop.pos('LW', T_RECV)[1] - wop.ball(T_RECV).pos[1]);
  add(dC < dO, 'closed shape costs time: the winger is closer when the closed RB can play forward', `closed: ${f2(dC)} m at play ${f2(tc)} s (second touch); open: ${f2(dO)} m at the first touch (${f2(T_RECV)} s), next touch ${f2(to)} s`);
  const yc = deg(wc.pose.RB(T_RECV).pelvisYaw);
  const yo = deg(wop.pose.RB(T_RECV).pelvisYaw);
  add(Math.abs(yc - yo) > 45, 'closed vs open: hip orientation clearly different at the reception', `pelvis yaw closed ${yc.toFixed(0)} deg (towards the CB), open ${yo.toFixed(0)} deg (between the passer and the pitch)`);
};

for (const [k, sc] of Object.entries(SCENARIOS)) check(k, sc);
tact();
const out = process.env.QC_JSON;
if (out) fs.writeFileSync(out, JSON.stringify({tolerances: TOL, geometry: GEOM, results: res, scenarios: dump}, null, 1));
for (const [s, n, d] of res) console.log(`${s.padEnd(5)} ${n}: ${d}`);
const pass = res.filter((r) => r[0] === 'PASS').length;
console.log(`${pass}/${res.length} PASS, ${res.filter((r) => r[0] === 'FAIL').length} FAIL`);
