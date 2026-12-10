// EuroLeague new fouls V02 (2026-12-05): foul-contact QC on the SOLVED bones (same path as the render:
// realism-v3-3/scene33.athleteV33), no rendering. Project-local tool, reads only.
//   npx tsx scripts/nf-contact-qc.mts <play.json> <attacker> <target> <hand L|R> <t0> <t1> [--hz 60] [--json out.json]
// Per frame:
//   pen      deepest penetration (m) of ANY point of the attacker's two arms (shoulder->elbow->wrist->palm, tapered
//            radii of anat33) into the target's trunk ellipse (anat33 front/back/lateral) or the target's head / arms;
//            > 0.012 m = visible clipping (cloth thickness tolerance)
//   gap      contact-hand palm -> target trunk surface (m, negative = inside; FAIL below -0.008 = the palm sinks into the jersey)
//   local    contact palm in the target's CHEST BONE frame (rest axes): its drift while in contact = sliding on the jersey
//   elbow    attacker's contact-arm elbow flexion (deg), its per-frame change, and the change of that rate between two
//            frames (a discontinuity / snap if > 8 deg at 60 Hz; a sprint arm swing changes it smoothly)
//   body     trunk-to-trunk clearance (capsules 0.15 m), negative = bodies inside each other
//   lean     target's trunk tilt (deg from vertical) -> reaction onset vs the first contact frame
import fs from 'node:fs';
import '../src/t3d/rig.ts';
import '../src/t3d/players/index.ts';
import type {V3} from '../src/tactical/geometry.ts';
import {sample} from '../src/tactical/play.ts';
import type {PlayWithActions} from '../src/t3d/rig.ts';
import {fkHeads, palmWorld} from '../src/t3d/realism-v3/athleteV3.ts';
import {PLAYER3D_V32} from '../src/t3d/realism-v3-2/index.ts';
import {athleteV33} from '../src/t3d/realism-v3-3/scene33.ts';
import {resetV33Caches} from '../src/t3d/realism-v3-3/motion33.ts';
import {ANAT33} from '../src/t3d/realism-v3-3/anat33.ts';
import {qconj, qmul, qrot} from '../src/t3d/skelclip.ts';

const args = process.argv.slice(2);
const [file, A, T, HS, t0s, t1s] = args;
const opt = (k: string, d: string) => (args.includes(k) ? args[args.indexOf(k) + 1] : d);
const HZ = Number(opt('--hz', '60'));
const play = JSON.parse(fs.readFileSync(file, 'utf8')) as PlayWithActions;
const rigOf = (id: string) => PLAYER3D_V32[play.players.find((p) => p.id === id)?.team === 'X' ? 'def' : 'off'].rig;
const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a: V3, k: number): V3 => [a[0] * k, a[1] * k, a[2] * k];
const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const len = (a: V3) => Math.hypot(a[0], a[1], a[2]);
const norm = (a: V3): V3 => mul(a, 1 / Math.max(1e-9, len(a)));
const ang = (a: V3, b: V3) => (Math.acos(Math.max(-1, Math.min(1, dot(norm(a), norm(b))))) * 180) / Math.PI;
type J = Record<string, V3>;
const chestRot = new Map<string, [number, number, number, number]>();
const joints = (id: string, t: number): J => {
  const rig = rigOf(id);
  const b = sample(play, t).ball;
  const a = athleteV33(play, id, t, rig, {holder: b.holder, pos: b.pos, lag: sample(play, Math.max(0, t - 0.2)).ball.pos});
  const at = fkHeads(rig, a.fr.bones, a.fr.hips, a.sc);
  const j: J = {pelvis: at('hips'), chest: at('chest'), neck: at('neck'), head: at('head')};
  const fb = rig.bones.find((x) => x.name === 'chest')!;
  chestRot.set(`${id}|${t.toFixed(5)}`, qmul(a.fr.bones.chest, qconj(fb.R)) as [number, number, number, number]);
  for (const s of ['L', 'R']) {
    j[`sh${s}`] = at(`upperarm.${s}`);
    j[`el${s}`] = at(`forearm.${s}`);
    j[`wr${s}`] = at(`hand.${s}`);
    j[`palm${s}`] = palmWorld(rig, a.fr.bones, a.fr.hips, a.sc, s as 'L' | 'R');
  }
  return j;
};
// trunk frame of the target
const frame = (j: J) => {
  const up = norm(sub(j.neck, j.pelvis));
  let lat = sub(j.shR, j.shL);
  lat = norm(sub(lat, mul(up, dot(lat, up))));
  return {up, lat, fw: norm(cross(up, lat))};
};
// penetration depth of a sphere (centre p, radius r) into the trunk ellipse; also the signed surface gap
const trunkDepth = (j: J, p: V3, r: number) => {
  const ax = sub(j.neck, j.pelvis);
  const u = dot(sub(p, j.pelvis), ax) / dot(ax, ax);
  if (u < -0.05 || u > 1.08) return {depth: -1, gap: 9, u};
  const c = add(j.pelvis, mul(ax, Math.max(0, Math.min(1, u))));
  const {lat, fw} = frame(j);
  const d = sub(p, c);
  const x = dot(d, lat), y = dot(d, fw);
  const L = Math.hypot(x, y);
  const ry = y >= 0 ? ANAT33.trunk.front : ANAT33.trunk.back;
  const re = L > 1e-6 ? 1 / Math.sqrt((x / L) ** 2 / ANAT33.trunk.lateral ** 2 + (y / L) ** 2 / ry ** 2) : ANAT33.trunk.back;
  return {depth: re + r - L, gap: L - re, u};
};
const capDepth = (p: V3, r: number, a: V3, b: V3, R: number) => {
  const ab = sub(b, a);
  const u = Math.max(0, Math.min(1, dot(sub(p, a), ab) / dot(ab, ab)));
  return R + r - len(sub(p, add(a, mul(ab, u))));
};
const armPoints = (j: J): [V3, number, string][] => {
  const pts: [V3, number, string][] = [];
  for (const s of ['L', 'R']) {
    for (let k = 0; k <= 4; k++) {
      const u = k / 4;
      pts.push([add(j[`sh${s}`], mul(sub(j[`el${s}`], j[`sh${s}`]), u)), ANAT33.upperarm[0] + (ANAT33.upperarm[1] - ANAT33.upperarm[0]) * u, `upperarm${s}`]);
      pts.push([add(j[`el${s}`], mul(sub(j[`wr${s}`], j[`el${s}`]), u)), ANAT33.forearm[0] + (ANAT33.forearm[1] - ANAT33.forearm[0]) * u, `forearm${s}`]);
    }
    pts.push([j[`palm${s}`], 0.025, `hand${s}`]);
  }
  return pts;
};

resetV33Caches();
const t0 = Number(t0s), t1 = Number(t1s);
const rows: Record<string, number | string>[] = [];
let first: number | null = null;
let lean0: number | null = null;
let onset: number | null = null;
let prevEl: number | null = null;
let prevD: number | null = null;
let maxJerk = 0, maxJerkAt = 0;
let minPalmGap = 9;
let maxPen = -1, maxPenAt = 0, maxPenWhere = '', maxSnap = 0, maxSnapAt = 0, minBody = 9;
const local: V3[] = [];
for (let t = t0; t <= t1 + 1e-9; t += 1 / HZ) {
  const a = joints(A, t), b = joints(T, t);
  // arms of A vs target trunk / head / arms
  let pen = -1, where = '';
  for (const [p, r, nm] of armPoints(a)) {
    if (nm === `hand${HS}`) continue; // the contact palm is judged by its surface gap (palmGap) below
    const td = trunkDepth(b, p, r).depth;
    if (td > pen) { pen = td; where = `${nm}->trunk`; }
    const hd = capDepth(p, r, b.neck, add(b.head, [0, 0, 0.08]), ANAT33.head);
    if (hd > pen) { pen = hd; where = `${nm}->head`; }
    for (const s of ['L', 'R']) {
      const ad = Math.max(capDepth(p, r, b[`sh${s}`], b[`el${s}`], ANAT33.upperarm[0]), capDepth(p, r, b[`el${s}`], b[`wr${s}`], ANAT33.forearm[0]));
      if (ad > pen) { pen = ad; where = `${nm}->arm${s}`; }
    }
  }
  const palm = a[`palm${HS}`];
  const tdp = trunkDepth(b, palm, 0);
  const g = tdp.gap;
  const fr = frame(b);
  // the palm in the target's CHEST BONE frame (rigid with the upper trunk / jersey), rest-pose axes
  const D = chestRot.get(`${T}|${t.toFixed(5)}`)!;
  const loc = qrot(qconj(D) as never, sub(palm, b.chest)) as V3;
  const inContact = g < 0.02 && g > -0.03;
  if (inContact) { if (first === null) first = t; local.push(loc); }
  minPalmGap = Math.min(minPalmGap, g);
  const el = 180 - ang(sub(a[`sh${HS}`], a[`el${HS}`]), sub(a[`wr${HS}`], a[`el${HS}`]));
  const dEl = prevEl === null ? 0 : el - prevEl;
  const snap = Math.abs(dEl);
  // discontinuity: change of the elbow's angular velocity between two frames (a smooth swing changes it gradually)
  const jerk = prevD === null || prevEl === null ? 0 : Math.abs(dEl - prevD);
  if (prevEl !== null) prevD = dEl;
  prevEl = el;
  if (jerk > maxJerk) { maxJerk = jerk; maxJerkAt = t; }
  const lean = ang(sub(b.neck, b.pelvis), [0, 0, 1]);
  if (first === null) lean0 = lean;
  else if (onset === null && lean0 !== null && Math.abs(lean - lean0) > 1.5) onset = t;
  // body clearance: trunk capsules
  const segSeg = (() => {
    let m = 9;
    for (let k = 0; k <= 6; k++) {
      const p = add(a.pelvis, mul(sub(a.neck, a.pelvis), k / 6));
      m = Math.min(m, -capDepth(p, 0.15, b.pelvis, b.neck, 0.15));
    }
    return m;
  })();
  if (pen > maxPen) { maxPen = pen; maxPenAt = t; maxPenWhere = where; }
  if (snap > maxSnap) { maxSnap = snap; maxSnapAt = t; }
  minBody = Math.min(minBody, segSeg);
  rows.push({t: +t.toFixed(3), pen: +pen.toFixed(3), where, gap: +g.toFixed(3), elbow: +el.toFixed(1), snap: +snap.toFixed(1), jerk: +jerk.toFixed(1), body: +segSeg.toFixed(3), lean: +lean.toFixed(1), contact: inContact ? 1 : 0, u: +tdp.u.toFixed(2), loc: loc.map((v) => v.toFixed(3)).join(' ')});
}
let drift = 0;
for (const l of local) drift = Math.max(drift, len(sub(l, local[0])));
const summary = {
  play: play.id, attacker: A, target: T, hand: HS, hz: HZ,
  firstContact: first, contactFrames: local.length, contactDriftCm: +(drift * 100).toFixed(1),
  reactionOnset: onset, reactionDelayMs: first !== null && onset !== null ? Math.round((onset - first) * 1000) : null,
  minPalmGapM: +minPalmGap.toFixed(3), maxArmPenetrationM: +maxPen.toFixed(3), at: +maxPenAt.toFixed(3), where: maxPenWhere,
  maxElbowStepDeg: +maxSnap.toFixed(1), snapAt: +maxSnapAt.toFixed(3), maxElbowVelChangeDeg: +maxJerk.toFixed(1), velChangeAt: +maxJerkAt.toFixed(3), minBodyClearanceM: +minBody.toFixed(3),
  verdict: {
    clipping: maxPen > 0.012 || minPalmGap < -0.008 ? 'FAIL' : 'PASS',
    elbowSnap: maxJerk > 8 ? 'FAIL' : 'PASS',
    bodies: minBody < -0.02 ? 'FAIL' : 'PASS',
    contactSlide: drift > 0.04 ? 'FAIL' : 'PASS',
    reactionAfterContact: first !== null && onset !== null && onset >= first ? 'PASS' : onset === null ? 'NO-REACTION' : 'FAIL',
  },
};
if (args.includes('--rows')) for (const r of rows) console.log(JSON.stringify(r));
console.log(JSON.stringify(summary, null, 1));
if (args.includes('--json')) fs.writeFileSync(opt('--json', ''), JSON.stringify({summary, rows}, null, 1));
