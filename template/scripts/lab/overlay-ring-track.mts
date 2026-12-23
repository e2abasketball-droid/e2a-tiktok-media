// E2A Innovation Lab - Overlay Stability (2026-12-20). Expected screen track of every floor ring of a Tactical3D episode,
// computed with the engine's own math (shot layout, remap, camera3At, posAt, ring fade/grow) - NO rendering.
// Used by tools/lab/qc/overlay_flicker.py to measure a delivered mp4 exactly where each ring must be.
//   node --experimental-strip-types scripts/lab/overlay-ring-track.mts PLATES_PROPS.json OUT.json [fps=30] [W=1080] [H=1920]
// Plates episodes only (numeric shot times; narration anchors are not resolved here).
import fs from 'node:fs';
import * as THREE from 'three';
import {posAt} from '../../src/tactical/play.ts';
import {remapAt, resolveRemap} from '../../src/tactical/edit.ts';
import {camera3At} from '../../src/t3d/camera3d.ts';

const [inp, out, fpsA, wA, hA] = process.argv.slice(2);
const props = JSON.parse(fs.readFileSync(inp, 'utf8'));
const ep = props.episode ?? props;
const fps = Number(fpsA ?? ep.fps ?? 30), W = Number(wA ?? 1080), H = Number(hA ?? 1920);
const W3 = (p: number[]): [number, number, number] => [p[0], p[2], -p[1]];
const easeOut = (x: number) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
const fade = (age: number, dur: number, fin = 0.25, fout = 0.25) => Math.min(fin > 0 ? easeOut(age / fin) : 1, fout > 0 ? easeOut((dur - age) / fout) : 1);
const shots = ep.shots as any[];
const starts = shots.map((s, i) => (i === 0 ? 0 : Number(s.at)));
let total = 0;
for (const s of shots) total = Math.max(total, Number(s.at) + s.remap[s.remap.length - 1][0]);
const nF = Math.round(total * fps);
const frames: any[] = [];
for (let f = 0; f < nF; f++) {
  const t = f / fps;
  let k = shots.length - 1;
  for (let i = 0; i < shots.length; i++) if (t >= starts[i] && t < (starts[i + 1] ?? total)) { k = i; break; }
  const shot = shots[k], start = starts[k], end = starts[k + 1] ?? total;
  const lt = t - start;
  const toLocal = (a: unknown) => Number(a);
  const play = ep.plays[shot.play];
  const pt = remapAt(resolveRemap(shot.remap, play, toLocal as any), lt);
  const cam = camera3At(play, shot.camera.map((c: any) => ({...c, at: Number(c.at)})), lt, pt);
  const c = new THREE.PerspectiveCamera(cam.fov, W / H, 0.1, 120);
  c.position.set(...W3(cam.pos as number[]));
  c.up.set(...W3(cam.up as number[]));
  c.lookAt(...W3(cam.target as number[]));
  if (cam.roll) c.rotateZ((cam.roll * Math.PI) / 180);
  c.updateMatrixWorld();
  c.updateProjectionMatrix();
  const proj = (p: number[]) => { const v = new THREE.Vector3(...W3(p)).project(c); return [((v.x + 1) / 2) * W, ((1 - v.y) / 2) * H, v.z]; };
  const camPos = new THREE.Vector3(...W3(cam.pos as number[]));
  const rings: any[] = [];
  (shot.ov3 ?? []).forEach((o: any, idx: number) => {
    if (o.type !== 'ring') return;
    const from = Number(o.from), to = o.to !== undefined ? Number(o.to) : end - start;
    const age = lt - from, dur = to - from;
    if (!(age >= 0 && age < dur)) return;
    const a = fade(age, dur, o.fin ?? 0.25, o.fout ?? 0.25);
    const pp = posAt(play.tracks[o.player], Math.max(0, Math.min(play.duration, pt)));
    let scale: number, rOut: number, alpha: number;
    if (o.lite) { scale = (o.size ?? 1) * (0.85 + 0.15 * easeOut(age / 0.35)); rOut = 0.405; alpha = Math.min(1, age / 0.3) * a * 0.85; }
    else { const pulse = o.pulse ? 1 + 0.12 * Math.sin(age * 7) : 1; scale = (0.6 + 0.4 * easeOut(age / 0.3)) * (o.size ?? 1) * pulse; rOut = 0.56; alpha = 0.95 * a; }
    const ctr = proj([pp[0], pp[1], 0.015]);
    const R = rOut * scale;
    const ex = proj([pp[0] + R, pp[1], 0.015]), ey = proj([pp[0], pp[1] + R, 0.015]);
    const exn = proj([pp[0] - R, pp[1], 0.015]), eyn = proj([pp[0], pp[1] - R, 0.015]);
    const wp = new THREE.Vector3(...W3([pp[0], pp[1], 0.015]));
    rings.push({idx, player: o.player, color: o.color ?? null, edge: !!o.edge, lite: !!o.lite, alpha: +alpha.toFixed(4), scale: +scale.toFixed(4),
      cx: +ctr[0].toFixed(1), cy: +ctr[1].toFixed(1), ndcZ: ctr[2], dist: +wp.distanceTo(camPos).toFixed(3),
      rx: +(Math.abs(ex[0] - exn[0]) / 2).toFixed(1), ry: +(Math.abs(ey[1] - eyn[1]) / 2).toFixed(1), xy: [+pp[0].toFixed(3), +pp[1].toFixed(3)]});
  });
  frames.push({f, t: +t.toFixed(4), shot: shot.id, lt: +lt.toFixed(4), pt: +pt.toFixed(4), rings});
}
fs.writeFileSync(out, JSON.stringify({fps, W, H, frames}));
console.log(`wrote ${out}: ${frames.length} frames`);
