// E2A_RulesQualityAudit + E2A_ContactAnalysis (2026-12-01, Cylinder Principle rules episode).
// Measures the REAL 3D poses (rig.ts poseAt -> choreo.ts, the same function the renderer uses) and answers, per play:
//   contact    first frame where any O1 body part touches any X1 body part (capsule surfaces <= 1 cm), which parts,
//              where (world point, used by the ContactAnalysis marker), max interpenetration afterwards
//   legalPos   X1 has an initial legal guarding position before the contact: both feet planted, facing O1 (< 35 deg),
//              for at least 0.4 s (art. 33.3)
//   vertical   X1 pelvis horizontal drift between his take-off and the contact (legal play: <= 3 cm), hands inside his
//              own cylinder at the contact (art. 33.2 / 33.3)
//   outside    X1's hand at the contact is outside his own cylinder (illegal play: the reach)
//   semicircle X1's feet stay outside the no-charge semi-circle (>= 1.25 m + 0.3 m margin from the basket centre)
//   held       the ball touches an O1 hand until the release
//   order      legal: O1 was airborne and moving toward X1 at the contact (O1 left his vertical space)
//   --solve-reach  (illegal play) writes tactical/specs/_cylinder-reach.json: the X1 right-wrist target, in his chest
//              frame, (LEFT arm, hands['0']) that puts his palm on O1's right forearm at marks.contactIllegal
//   node --experimental-strip-types scripts/qc-cylinder.mts tactical/plays/cyl-legal.json [--out contacts.json]
import fs from 'node:fs';
import {poseAt} from '../src/t3d/rig.ts';
import {footAt} from '../src/t3d/choreo.ts';
import {sample} from '../src/tactical/play.ts';
import {FIBA} from '../src/tactical/geometry.ts';

type V3 = [number, number, number];
const file = process.argv[2];
const play = JSON.parse(fs.readFileSync(file, 'utf8'));
const arg = (k: string) => {
  const i = process.argv.indexOf(k);
  return i > 0 ? process.argv[i + 1] : undefined;
};
const RIM: V3 = [FIBA.basket[0], FIBA.basket[1], FIBA.rimZ];
const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a: V3, s: number): V3 => [a[0] * s, a[1] * s, a[2] * s];
const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const len = (a: V3) => Math.hypot(a[0], a[1], a[2]);
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const fwd = (h: number): V3 => [Math.cos(h), Math.sin(h), 0];
const right = (h: number): V3 => [Math.sin(h), -Math.cos(h), 0];

/** closest points between segments p1-q1 and p2-q2 */
const segSeg = (p1: V3, q1: V3, p2: V3, q2: V3): [V3, V3] => {
  const d1 = sub(q1, p1), d2 = sub(q2, p2), r = sub(p1, p2);
  const a = dot(d1, d1), e = dot(d2, d2), f = dot(d2, r);
  let s = 0, t = 0;
  if (a < 1e-9 && e < 1e-9) return [p1, p2];
  if (a < 1e-9) t = clamp(f / e);
  else {
    const c = dot(d1, r);
    if (e < 1e-9) s = clamp(-c / a);
    else {
      const b = dot(d1, d2), den = a * e - b * b;
      s = den > 1e-9 ? clamp((b * f - c * e) / den) : 0;
      t = (b * s + f) / e;
      if (t < 0) { t = 0; s = clamp(-c / a); } else if (t > 1) { t = 1; s = clamp((b - c) / a); }
    }
  }
  return [add(p1, mul(d1, s)), add(p2, mul(d2, t))];
};
type Pose = ReturnType<typeof poseAt>;
/** body capsules [name, a, b, radius] from a pose (radii scaled by the player's size; torso = elliptic -> mean radius) */
const capsules = (p: Pose): [string, V3, V3, number][] => {
  const k = p.dims.H / 2;
  const b = p.dims.build;
  const out: [string, V3, V3, number][] = [
    ['torso', p.pelvis, p.chest, 0.15 * k * b],
    ['head', p.head, p.head, p.dims.headR],
  ];
  for (const i of [0, 1]) {
    const s = i === 0 ? 'L' : 'R';
    out.push([`upperArm${s}`, p.shoulder[i], p.elbow[i], 0.05 * k * b], [`forearm${s}`, p.elbow[i], p.wrist[i], 0.042 * k * b],
      [`hand${s}`, p.wrist[i], p.hand[i], 0.04 * k], [`thigh${s}`, p.hip[i], p.knee[i], 0.075 * k * b], [`shin${s}`, p.knee[i], p.ankle[i], 0.055 * k * b]);
  }
  return out;
};
const closest = (A: Pose, B: Pose, only?: RegExp) => {
  let best = {d: 9, a: '', b: '', at: [0, 0, 0] as V3};
  for (const [na, a0, a1, ra] of capsules(A))
    for (const [nb, b0, b1, rb] of capsules(B)) {
      if (only && !(only.test(na) && only.test(nb))) continue;
      const [pa, pb] = segSeg(a0, a1, b0, b1);
      const d = len(sub(pa, pb)) - ra - rb;
      if (d < best.d) {
        const u = sub(pb, pa);
        const l = len(u) || 1;
        best = {d, a: na, b: nb, at: add(pa, mul(u, (ra + (l - ra - rb) / 2) / l))};
      }
    }
  return best;
};
/** X1's cylinder in the floor plane: centre between the feet, oriented by the hips; front = palms in the stance
 *  (~0.45 m), rear = buttocks (~0.2 m), sides = outer edge of arms/legs (~0.42 m). Returns how far a point is OUTSIDE
 *  it (m, < 0 = inside), the same egg shape E2A_CylinderVisualizer draws. */
const CYL = {front: 0.45, rear: 0.2, side: 0.42};
const outsideCyl = (p: Pose, feetMid: V3, heading: number, q: V3) => {
  const v = sub(q, feetMid);
  const f = dot(v, fwd(heading)), s = dot(v, right(heading));
  const rf = f >= 0 ? CYL.front : CYL.rear;
  const r = Math.hypot(f / rf, s / CYL.side);
  return (r - 1) * Math.min(rf, CYL.side);
};

const dt = 1 / 120;
const X = 'X1', O = 'O1';
const cx = play.choreo[X];
const co = play.choreo[O];
const release = co.ev.release ?? Infinity;
const rows: {t: number; d: number; a: string; b: string; at: V3}[] = [];
const trows: {t: number; d: number; a: string; b: string; at: V3}[] = [];
let setFrom = -1, setDur = 0, maxSet = 0;
let maxPen = 0, minSemi = 99, heldFail = 0;
let take = -1;
const P = (id: string, t: number) => {
  const f = sample(play, t);
  return poseAt(play, id, t, {holder: f.ball.holder, pos: f.ball.pos as V3}, RIM);
};
for (let t = 0; t <= play.duration + 1e-9; t += dt) {
  const po = P(O, t), px = P(X, t);
  const c = closest(po, px);
  rows.push({t, ...c});
  trows.push({t, ...closest(po, px, /torso|head/)});
  const fl = [footAt(cx, 0, t), footAt(cx, 1, t)];
  // legal guarding position: both feet down and facing the attacker
  const toO = Math.atan2(po.pelvis[1] - px.pelvis[1], po.pelvis[0] - px.pelvis[0]);
  let dh = Math.abs(toO - px.heading);
  while (dh > Math.PI) dh = Math.abs(dh - 2 * Math.PI);
  const lgp = fl[0].planted && fl[1].planted && dh < (35 * Math.PI) / 180;
  if (lgp) {
    if (setFrom < 0) setFrom = t;
    setDur = t - setFrom;
    maxSet = Math.max(maxSet, setDur);
  } else setFrom = -1;
  if (take < 0 && !fl[0].planted && !fl[1].planted) take = t;
  for (const f of fl) minSemi = Math.min(minSemi, Math.hypot(f.c[0] - FIBA.basket[0], f.c[1] - FIBA.basket[1]));
  if (t < release && t >= (co.ev.gather ?? 0)) {
    const f = sample(play, t);
    const b = f.ball.pos as V3;
    // palm to ball surface: distance from the ball centre to the wrist->fingertip segment, minus the ball radius
    const seg = (i: number) => { const [, h] = segSeg(b, b, po.wrist[i], po.hand[i]); return len(sub(b, h)) - 0.121; };
    const dh2 = Math.min(seg(0), seg(1));
    if (dh2 > 0.06) { heldFail++; if (process.env.DBG) console.error("held", t.toFixed(3), dh2.toFixed(3)); }
  }
}
const first = rows.find((r) => r.d <= 0.01);
if (first) for (const r of rows) if (r.t >= first.t && r.t <= first.t + 0.5) maxPen = Math.max(maxPen, -r.d);
const tf = trows.find((r) => r.d <= 0.01);
const legal = play.id.includes('legal') && !play.id.includes('illegal');
const res: Record<string, unknown> = {play: play.id, legal};
const checks: Record<string, boolean> = {};
if (first) {
  const t = first.t;
  const po = P(O, t), px = P(X, t);
  const fm: V3 = [(footAt(cx, 0, t).c[0] + footAt(cx, 1, t).c[0]) / 2, (footAt(cx, 0, t).c[1] + footAt(cx, 1, t).c[1]) / 2, 0];
  // where the defender's feet were when he set (his cylinder does not move with a lean)
  const fm0: V3 = [(cx.feet0[0][0] + cx.feet0[1][0]) / 2, 0, 0];
  const stepsBefore = (cx.steps as {land: number; at: [number, number]}[]).filter((s) => s.land <= t);
  const lastL = [...stepsBefore].reverse().find((s, i) => i >= 0);
  void fm0; void lastL;
  const hOut = [0, 1].map((i) => outsideCyl(px, fm, px.heading, px.hand[i]));
  const pelT = px.pelvis;
  const pelTake = take >= 0 ? P(X, take).pelvis : pelT;
  const drift = Math.hypot(pelT[0] - pelTake[0], pelT[1] - pelTake[1]);
  const oAir = footAt(co, 0, t).planted === false && footAt(co, 1, t).planted === false;
  const vO = sub(P(O, t).pelvis, P(O, t - 0.05).pelvis);
  const towardX = dot(vO, sub(px.pelvis, po.pelvis)) > 0;
  res.contact = {t: +t.toFixed(3), parts: [`${O}.${first.a}`, `${X}.${first.b}`], at: first.at.map((v) => +v.toFixed(3)), maxPenetration_cm: +(maxPen * 100).toFixed(1)};
  res.x1 = {setFor_s: +maxSet.toFixed(2), takeoff: take >= 0 ? +take.toFixed(3) : null, driftToContact_cm: +(drift * 100).toFixed(1),
    handOutside_cm: hOut.map((v) => +(v * 100).toFixed(1)), airborneAtContact: !footAt(cx, 0, t).planted && !footAt(cx, 1, t).planted};
  res.o1 = {airborneAtContact: oAir, movingTowardX1: towardX, release: release};
  checks.legalPosition = maxSet >= 0.4;
  checks.semicircle = minSemi >= 1.25 + 0.3;
  checks.penetration = maxPen <= 0.08; // limbs (a swipe, a hand on a hand): <= 8 cm, the trunks below: <= 3.5 cm
  checks.ballHeld = heldFail === 0;
  if (legal) {
    checks.vertical = take >= 0 && take < t && drift <= 0.03;
    checks.handsInside = hOut.every((v) => v <= 0.02);
    checks.attackerCaused = oAir && towardX;
    checks.torsoContact = !!tf && /torso/.test(tf.a) && /torso/.test(tf.b) && tf.t - t < 0.12; // chest to chest right after the hands meet
  } else {
    checks.reachOutside = Math.max(...hOut) > 0.08;
    checks.armOnArm = /hand|forearm/.test(first.b) && /forearm|hand|upperArm/.test(first.a);
    checks.beforeRelease = t <= release + 0.02;
  }
} else checks.contact = false;
res.body = tf ? {t: +tf.t.toFixed(3), parts: [tf.a, tf.b], at: tf.at.map((v) => +v.toFixed(3)), maxPen_cm: +(Math.max(...trows.filter((r) => r.t >= tf.t && r.t < tf.t + 0.4).map((r) => -r.d)) * 100).toFixed(1)} : {minGap_cm: +(Math.min(...trows.map((r) => r.d)) * 100).toFixed(1)};
res.minFootToBasket_m = +minSemi.toFixed(2);
if (tf) checks.bodyPenetration = Math.max(...trows.filter((r) => r.t >= tf.t && r.t < tf.t + 0.4).map((r) => -r.d)) <= 0.035;
res.heldFailFrames = heldFail;
res.checks = checks;
res.pass = Object.values(checks).every(Boolean);
const out = arg('--out');
if (out) fs.writeFileSync(out, JSON.stringify(res, null, 1));
console.log(JSON.stringify(res, null, 1));

if (process.argv.includes('--solve-reach')) {
  const t = play.marks.contactIllegal;
  const po = P(O, t), px = P(X, t);
  const fa: V3 = add(po.elbow[1], mul(sub(po.wrist[1], po.elbow[1]), 0.6)); // O1 right forearm, wrist side
  const sh = px.shoulder[0]; // X1's LEFT arm faces O1's right (shooting) arm
  const cy = px.chestYaw;
  const R = right(cy), F = fwd(cy);
  // the palm (hand tip side) touches the forearm from above: wrist target 7 cm short of it, 4 cm above
  const toward = sub(fa, sh);
  const w: V3 = add(sub(fa, mul(toward, 0.07 / (len(toward) || 1))), [0, 0, 0.04]);
  const v = sub(w, sh);
  const hit = [+(-dot(v, R)).toFixed(3), +dot(v, F).toFixed(3), +v[2].toFixed(3)];
  fs.writeFileSync('tactical/specs/_cylinder-reach.json', JSON.stringify({hit, t, forearm: fa.map((x) => +x.toFixed(3)), armLen: +(px.dims.upper + px.dims.fore).toFixed(3)}));
  console.log('reach', hit, 'armLen', (px.dims.upper + px.dims.fore).toFixed(3), 'dist', len(v).toFixed(3));
}

// V2 (2026-12-01 18:03Z brief): --solve-dwell t1,t2,... = the same palm-on-forearm wrist target at several play times
// (the hand STAYS on the shooting forearm and follows it down), written to tactical/specs/_cylinder-dwell.json
if (arg('--solve-dwell')) {
  const out: {t: number; hit: number[]; dist: number}[] = [];
  for (const ts of arg('--solve-dwell')!.split(',')) {
    const t = +ts;
    const po = P(O, t), px = P(X, t);
    const fa: V3 = add(po.elbow[1], mul(sub(po.wrist[1], po.elbow[1]), 0.6));
    const sh = px.shoulder[0];
    const R = right(px.chestYaw), F = fwd(px.chestYaw);
    const toward = sub(fa, sh);
    const w: V3 = add(sub(fa, mul(toward, 0.07 / (len(toward) || 1))), [0, 0, 0.04]);
    const v = sub(w, sh);
    out.push({t, hit: [+(-dot(v, R)).toFixed(3), +dot(v, F).toFixed(3), +v[2].toFixed(3)], dist: +len(v).toFixed(3)});
  }
  fs.writeFileSync('tactical/specs/_cylinder-dwell.json', JSON.stringify(out));
  console.log('dwell', JSON.stringify(out));
}
