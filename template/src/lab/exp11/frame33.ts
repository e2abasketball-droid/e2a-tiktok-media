// E2A INNOVATION LAB S2 (2026-12-21) - WAVE 3 "chrono33": pure framing maths for exp11 (no React, no three).
//
// 1. project(): the exact pinhole of Scene3D's CameraSync (pos / up / lookAt, vertical fov, aspect W/H), same formula as
//    scripts/frame-fit.mts, so a node test sees what the render shows.
// 2. Decision-tree labels as floor rectangles (labelRects) + treeCamFit(): the chase camera of the decision-tree clip,
//    pulled back (only ever farther, never closer) until EVERY branch label, the root label and every branch end projects
//    inside the safe area, with a windowed max so the pull-back is smooth (no per-frame breathing).
// 3. Cover mode: chronoPoints() (every ghost head/feet, ball beads, every live player at t1) + fitOrbit(): finds the orbit
//    target / distance for a given pitch / yaw / fov so the whole time-slice sits in the CONTENT zone of a 1080x1920 cover
//    and the TITLE zone (top) stays empty of players / ball.
import type {Play} from '../../tactical/play.ts';
import {sample} from '../../tactical/play.ts';
import type {Cam3, Orbit} from '../../t3d/camera3d.ts';
import {blendOrbit, fromPosTarget, toCam} from '../../t3d/camera3d.ts';
import type {V2} from '../vi/analytics.ts';
import type {ChronoPlan} from './chrono.ts';
import type {Tree} from './dtree.ts';
import {along, labelAnchors, revealAt} from './dtree.ts';

export type V3 = [number, number, number];
export type Box = {x0: number; x1: number; y0: number; y1: number};
const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const nrm = (a: V3): V3 => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const smooth = (x: number) => { const u = clamp(x); return u * u * (3 - 2 * u); };

/** screen position (px) of a court point (metres) through camera `cam`; z = depth along the view axis (<= 0: behind) */
export const project = (cam: Cam3, P: V3, W = 1080, H = 1920): {x: number; y: number; z: number} => {
  const fw = nrm(sub(cam.target, cam.pos)), rt = nrm(cross(fw, cam.up)), up = cross(rt, fw);
  const th = Math.tan((cam.fov * Math.PI) / 360);
  const d = sub(P, cam.pos), z = dot(d, fw);
  return {x: ((dot(d, rt) / (z * th * (W / H))) + 1) / 2 * W, y: (1 - dot(d, up) / (z * th)) / 2 * H, z};
};
export const inBox = (q: {x: number; y: number; z: number}, b: Box) => q.z > 0.2 && q.x >= b.x0 && q.x <= b.x1 && q.y >= b.y0 && q.y <= b.y1;
/** worst overshoot (px) of a point set outside a box (0 = all inside) */
export const overshoot = (cam: Cam3, pts: V3[], b: Box, W = 1080, H = 1920) => {
  let m = 0;
  for (const P of pts) {
    const q = project(cam, P, W, H);
    if (q.z <= 0.2) return 1e6;
    m = Math.max(m, b.x0 - q.x, q.x - b.x1, b.y0 - q.y, q.y - b.y1);
  }
  return Math.max(0, m);
};

// ===================================================================== decision tree labels + camera
/** label safe area for the decision-tree clip: under the tag / legend lines (top ~230 px), clear of the right-hand reel
 *  buttons and of the bottom caption strip */
export const TREE_SAFE: Box = {x0: 60, x1: 1000, y0: 250, y1: 1580};
export const LABEL_H = {root: 0.62, chosen: 0.72, other: 0.6};
/** plate aspect (w/h) of a textTex() label: (text width + 0.7 em) / 1.5 em. Text width is ESTIMATED conservatively
 *  (Anton caps <= 0.55 em; '→' falls back to a ~1 em glyph) because canvas measureText does not exist in node */
export const labelAspect = (text: string) => {
  let em = 0;
  for (const ch of text) em += ch === '→' ? 1.0 : ch === ' ' ? 0.3 : ch === '.' ? 0.3 : 0.55;
  return (em + 0.7) / 1.5;
};
/** screen axes of a floor label for a camera yaw (same as telestration3d yawAxes) */
export const yawAxes2 = (yawDeg: number): {right: V2; up: V2} => {
  const y = (yawDeg * Math.PI) / 180;
  return {right: [-Math.cos(y), -Math.sin(y)], up: [Math.sin(y), -Math.cos(y)]};
};
export type LabelRect = {key: string; text: string; c: V2; w: number; h: number; corners: V3[]};
/** the floor label plates of the decision tree exactly as TreeLayer draws them (x clamped to |x| <= halfW) */
export const labelRects = (tree: Tree, chosen: string, yaw: number, halfW = 5.4): LabelRect[] => {
  const {right, up} = yawAxes2(yaw);
  const rect = (key: string, text: string, at0: V2, h: number): LabelRect => {
    const w = h * labelAspect(text), w2 = w / 2;
    const c: V2 = [Math.max(-halfW + w2, Math.min(halfW - w2, at0[0])), at0[1]];
    const corners = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([sx, sy]) =>
      [c[0] + right[0] * sx * w2 + up[0] * sy * h / 2, c[1] + right[1] * sx * w2 + up[1] * sy * h / 2, 0.03] as V3);
    return {key, text, c, w, h, corners};
  };
  const anchors = labelAnchors(tree);
  return [rect('root', `DECISION ${tree.T.toFixed(2)} s`, [tree.root[0], tree.root[1] + 1.05], LABEL_H.root),
    ...tree.branches.map((b, i) => rect(b.id, b.label, anchors[i], b.id === chosen ? LABEL_H.chosen : LABEL_H.other))];
};
/** every point the tree camera must keep in the safe area: label corners + branch ends + root */
export const treeKeepPoints = (tree: Tree, chosen: string, yaw: number): V3[] => [
  ...labelRects(tree, chosen, yaw).flatMap((r) => r.corners),
  ...tree.branches.map((b) => { const e = b.path[b.path.length - 1]; return [e[0], e[1], 0.02] as V3; }),
  [tree.root[0], tree.root[1], 0.02],
];
export const yawOf = (cam: Cam3) => (Math.atan2(-(cam.pos[0] - cam.target[0]), cam.pos[1] - cam.target[1]) * 180) / Math.PI;

/** calm chase orbit (wave 3): the target drifts from the tree centre 25 % of the way toward the point just ahead of the
 *  reveal on the chosen branch; yaw turns at most +-24 deg toward the branch end side (one smooth swing, never a reverse
 *  shot: the wave-2 chase swung ~120 deg on the blitz branch); pitch 40, fov 46. Distance is left to fitDist. */
export const chaseOrbit = (tree: Tree, chosen: string, pt: number): Orbit => {
  const b = tree.branches.find((x) => x.id === chosen)!;
  const u = revealAt(b, tree.T, pt);
  const pts = treeKeepPoints(tree, chosen, 0);
  const cx = (Math.min(...pts.map((p) => p[0])) + Math.max(...pts.map((p) => p[0]))) / 2, cy = (Math.min(...pts.map((p) => p[1])) + Math.max(...pts.map((p) => p[1]))) / 2;
  const ah = along(b.path, Math.min(1, u + 0.1)).at;
  const k = 0.25 * smooth(u * 1.4);
  const end = b.path[b.path.length - 1];
  const yawEnd = clamp((end[0] - tree.root[0]) * 6, -24, 24);   // branch ends to the right (x > 0) -> orbit to the right
  return {target: [cx + (ah[0] - cx) * k, cy + (ah[1] - cy) * k, 0.3], dist: 14, pitch: 40, yaw: yawEnd * smooth(u * 1.2), fov: 46};
};
/** smallest distance >= o.dist at which every keep point is inside `safe` (log bisection; capped at 6x) */
export const fitDist = (o: Orbit, keep: (yaw: number) => V3[], safe: Box, W = 1080, H = 1920): number => {
  const pts = keep(o.yaw);
  const ok = (d: number) => overshoot(toCam({...o, dist: d}), pts, safe, W, H) === 0;
  if (ok(o.dist)) return o.dist;
  let lo = o.dist, hi = o.dist * 6;
  if (!ok(hi)) return hi;
  for (let i = 0; i < 30; i++) { const m = Math.sqrt(lo * hi); if (ok(m)) hi = m; else lo = m; }
  return hi;
};
/** FIXED decision-tree chase camera: wave-2 chase blended in orbit space from the overview, then pulled back until the
 *  whole tree (labels, ends, root) is in TREE_SAFE. The pull-back is the max over a +-0.6 s window of play time so it
 *  eases instead of breathing; the current frame is always in the window, so every frame fits by construction. */
export const treeCamFit = (tree: Tree, chosen: string, pt: number, overview: Cam3, safe: Box = TREE_SAFE, W = 1080, H = 1920): Cam3 => {
  const ov = fromPosTarget(overview.pos, overview.target, overview.fov);
  const keep = (yaw: number) => treeKeepPoints(tree, chosen, yaw);
  const orbitAt = (t: number) => blendOrbit(ov, chaseOrbit(tree, chosen, t), smooth((t - tree.T) / 0.9));
  const o = orbitAt(pt);
  let d = fitDist(o, keep, safe, W, H);
  for (let k = -4; k <= 4; k++) {
    if (k === 0) continue;
    const on = orbitAt(pt + k * 0.15);
    d = Math.max(d, fitDist(on, keep, safe, W, H)); // neighbour requirement (absolute metres)
  }
  // the neighbour distance was measured on the neighbour's orbit: re-check the current frame and only grow
  d = Math.max(d, fitDist({...o, dist: d}, keep, safe, W, H));
  return toCam({...o, dist: d});
};

// ===================================================================== cover mode
export const COVER = {W: 1080, H: 1920,
  /** must stay EMPTY of players / ball: the title lives here */ title: {x0: 0, x1: 1080, y0: 0, y1: 720} as Box,
  /** the whole time-slice must project in here */ content: {x0: 80, x1: 1000, y0: 790, y1: 1690} as Box,
  /** fill target of the content zone (0..1) */ fill: 0.94};
/** the points a cover must frame: every ghost (feet + head), ball beads, the ball at t1, the live key players at t1 and
 *  every OTHER live player within `near` m of any of those (the defenders on the action). Far weak-side players are not
 *  framed (framing the whole half court pushes the camera into the cinema fog and the action becomes tiny); they may fall
 *  under the title plate, which is 94 % navy there. allLive = true frames everybody. */
export const chronoPoints = (play: Play, plan: ChronoPlan, allLive: boolean | number = 2.0): V3[] => {
  const out: V3[] = [];
  const body = (p: number[]) => { out.push([p[0], p[1], 0], [p[0], p[1], 2.05]); };
  for (const g of plan.ghosts) body(sample(play, g.t).players[g.id].pos);
  const f1 = sample(play, plan.t1);
  for (const id of plan.players) body(f1.players[id].pos);
  for (const b of plan.beads) out.push(b.p);
  out.push(f1.ball.pos as V3);
  const core = out.slice();
  for (const [id, s] of Object.entries(f1.players)) {
    if (plan.players.includes(id)) continue;
    if (allLive === true || (typeof allLive === 'number' && core.some((q) => Math.hypot(q[0] - s.pos[0], q[1] - s.pos[1]) < allLive))) body(s.pos);
  }
  return out;
};
/** fit an orbit (fixed pitch / yaw / fov) so `pts` fill `zone`: damped Newton on (target shift, distance). Returns the
 *  orbit and the final screen bbox. Deterministic. */
export const fitOrbit = (pts: V3[], base: {pitch: number; yaw: number; fov: number}, zone: Box, fill = COVER.fill, W = COVER.W, H = COVER.H) => {
  const n = pts.length;
  let target: V3 = [pts.reduce((s, p) => s + p[0], 0) / n, pts.reduce((s, p) => s + p[1], 0) / n, 0.8];
  let dist = 18;
  let bb = {x0: 0, x1: 0, y0: 0, y1: 0};
  for (let it = 0; it < 80; it++) {
    const cam = toCam({target, dist, pitch: base.pitch, yaw: base.yaw, fov: base.fov});
    const q = pts.map((p) => project(cam, p, W, H));
    bb = {x0: Math.min(...q.map((a) => a.x)), x1: Math.max(...q.map((a) => a.x)), y0: Math.min(...q.map((a) => a.y)), y1: Math.max(...q.map((a) => a.y))};
    const s = Math.max((bb.x1 - bb.x0) / ((zone.x1 - zone.x0) * fill), (bb.y1 - bb.y0) / ((zone.y1 - zone.y0) * fill));
    const dxp = (bb.x0 + bb.x1) / 2 - (zone.x0 + zone.x1) / 2, dyp = (bb.y0 + bb.y1) / 2 - (zone.y0 + zone.y1) / 2;
    const fw = nrm(sub(cam.target, cam.pos)), rt = nrm(cross(fw, cam.up)), up = cross(rt, fw);
    const k = (2 * dist * Math.tan((base.fov * Math.PI) / 360)) / H;
    target = [target[0] + (rt[0] * dxp - up[0] * dyp) * k * 0.8, target[1] + (rt[1] * dxp - up[1] * dyp) * k * 0.8, target[2] + (rt[2] * dxp - up[2] * dyp) * k * 0.8];
    dist *= Math.pow(s, 0.6);
    if (Math.abs(s - 1) < 0.004 && Math.abs(dxp) < 1 && Math.abs(dyp) < 1) break;
  }
  return {orbit: {target, dist, pitch: base.pitch, yaw: base.yaw, fov: base.fov} as Orbit, bbox: bb};
};
