// E2A Innovation Lab S2 wave 3 "vis3polish" - per-frame track of the vis3 SUPERIORITY label of a Tactical3D props file, computed
// with the engine's own math (shot layout, remap, camera3At, viState, hold, label layout) - NO rendering.
// Reports, per frame, the label's screen displacement from its anchor and the frame-to-frame jump, for the base layout
// (avoidPlayers push-up branch) and the near-anchor layout (nearLabels), with and without supHold.
//   node --experimental-strip-types scripts/lab/vis3-label-track.mts PROPS.json [OUT.json] [fps=30]
// Plates episodes only (numeric shot times). Label box width is ESTIMATED (Anton glyph width ~0.45 em; no canvas in node).
import fs from 'node:fs';
import {remapAt, resolveRemap} from '../../src/tactical/edit.ts';
import {camera3At} from '../../src/t3d/camera3d.ts';
import {SAFE_9x16, makeProjector} from '../../src/lab/project3d.ts';
import type {V2} from '../../src/lab/project3d.ts';
import {viState} from '../../src/lab/vi/analytics.ts';
import {vis3StateAt, vis3Timeline} from '../../src/lab/vis3/layers.ts';
import {heldGroup, heldStateAt, holdTrack} from '../../src/lab/vis3/hold.ts';
import {labelDisplacement, layoutVis3Labels, layoutVis3LabelsNear} from '../../src/lab/vis3/labels.ts';

const [inp, out, fpsA] = process.argv.slice(2);
const ep = (JSON.parse(fs.readFileSync(inp, 'utf8')).episode);
const fps = Number(fpsA ?? ep.fps ?? 30), W = 1080, H = 1920;
const yawAxes = (yawDeg: number) => { const y = (yawDeg * Math.PI) / 180; return {right: [-Math.cos(y), -Math.sin(y)] as V2, up: [Math.sin(y), -Math.cos(y)] as V2}; };
const shots = ep.shots as any[];
const starts = shots.map((s, i) => (i === 0 ? 0 : Number(s.at)));
let total = 0;
for (const s of shots) total = Math.max(total, Number(s.at) + s.remap[s.remap.length - 1][0]);
const rows: any[] = [];
const stats = {base: {maxJump: 0, maxDisp: 0, n: 0}, near: {maxJump: 0, maxDisp: 0, n: 0}};
let prev: Record<string, V2 | undefined> = {};
for (let f = 0; f < Math.round(total * fps); f++) {
  const t = f / fps;
  let k = shots.length - 1;
  for (let i = 0; i < shots.length; i++) if (t >= starts[i] && t < (starts[i + 1] ?? total)) { k = i; break; }
  const shot = shots[k], lt = t - starts[k];
  if (!shot.vis3 || !shot.vis3.layers.includes('superiority')) { prev = {}; continue; }
  const play = ep.plays[shot.play];
  const pt = remapAt(resolveRemap(shot.remap, play, ((a: unknown) => Number(a)) as any), lt);
  const cam = camera3At(play, shot.camera.map((c: any) => ({...c, at: Number(c.at)})), lt, pt);
  const pr = makeProjector(cam, W, H);
  const tl = vis3Timeline(play, 15), tt = Math.max(0, Math.min(play.duration, pt)), i = Math.max(0, Math.min(tl.n - 1, Math.round(tt * tl.hz)));
  const held = holdTrack(tl.tracks.sup ?? [], tl.hz);
  const hs = heldStateAt(held, tl.hz, tt, 0.3, 0.35), st = vis3StateAt(tl, 'sup', tt, 0.3, 0.35);
  const lab = hs.state ?? hs.last;
  const sup = heldGroup(tl.ticks.map((x) => x.sup), lab, i);
  if (!sup || hs.alpha < 0.01) { prev = {}; rows.push({f, alpha_hold: 0, alpha_base: +st.alpha.toFixed(3)}); continue; }
  const s = viState(play, tt);
  const yaw = shot.vis3.yaw ?? (Math.atan2(-(cam.pos[0] - cam.target[0]), cam.pos[1] - cam.target[1]) * 180) / Math.PI;
  const {right, up} = yawAxes(yaw), K = shot.vis3.scale ?? 1;
  const att = sup.att.map((id: string) => s.pos[id]);
  const cA: V2 = [att.reduce((u: number, q: V2) => u + q[0], 0) / att.length, att.reduce((u: number, q: V2) => u + q[1], 0) / att.length];
  const c: V2 = [cA[0] - up[0] * 1.6 * K, cA[1] - up[1] * 1.6 * K];
  const size = 0.62 * K, txt = sup.label.replace('v', ' v '), aspect = (0.45 * txt.length + 0.7) / 1.5;
  const it = {key: 'sup:l', c, right, up, hw: (size * aspect * 0.98 + 0.22) / 2, hh: (size * 1.25) / 2, z: 0.02, prio: 50};
  const bodies = s.off.concat(s.def).map((id) => s.pos[id]);
  const row: any = {f, label: sup.label, alpha_hold: +hs.alpha.toFixed(3), alpha_base: +st.alpha.toFixed(3)};
  for (const [name, fn] of [['base', layoutVis3Labels], ['near', layoutVis3LabelsNear]] as const) {
    const pos = fn(pr, [it], SAFE_9x16, {bodies})['sup:l'];
    const d = labelDisplacement(pr, it, pos, SAFE_9x16);
    const p0 = pr.project([pos[0], pos[1], 0.02]);
    const jump = prev[name] ? Math.hypot(p0.x - prev[name]![0], p0.y - prev[name]![1]) : 0;
    prev[name] = [p0.x, p0.y];
    row[name] = {x: Math.round(p0.x), y: Math.round(p0.y), disp: Math.round(d), jump: Math.round(jump)};
    const S = stats[name]; S.maxJump = Math.max(S.maxJump, jump); S.maxDisp = Math.max(S.maxDisp, d); S.n++;
  }
  rows.push(row);
}
const res = {props: inp, estimate: 'label width estimated (Anton ~0.45 em)', stats: {base: {...stats.base, maxJump: Math.round(stats.base.maxJump), maxDisp: Math.round(stats.base.maxDisp)},
  near: {...stats.near, maxJump: Math.round(stats.near.maxJump), maxDisp: Math.round(stats.near.maxDisp)}}, rows};
if (out) fs.writeFileSync(out, JSON.stringify(res, null, 1));
console.log(JSON.stringify(res.stats));
