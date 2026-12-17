// E2A_HighMidcourt_TacticalCam evaluator (2026-12-05, Ram Spain V2).
// For each candidate orbit (yaw/pitch/fov/target; dist auto-fitted unless given) it projects every player (feet, head,
// both shoulders +-0.3 m), the ball, the rim and court landmarks (both corners, both wings, top of the key) through
// the real camera maths (toCam) over every 1/30 s of the listed plays, and reports:
//   dist + camera world position (height, distance from the baseline), min safe-frame margin, flagged frames,
//   mean/min player height in px (mobile readability), court band (px), pairwise head-overlap count.
// Run: node --experimental-strip-types scripts/hmc-camera-eval.mts <cands.json> <play1,play2> [--top 300 --bottom 1500 --side 24]
// cands.json: [{"name":"A","yaw":0,"pitch":40,"fov":50,"target":[0,5.5,0.6],"dist"?:20}]
import fs from 'node:fs';
import {toCam} from '../src/t3d/camera3d.ts';
import {sample} from '../src/tactical/play.ts';
const a = process.argv.slice(2);
const opt = (k: string, d: string) => (a.includes(k) ? a[a.indexOf(k) + 1] : d);
const cands = JSON.parse(fs.readFileSync(a[0], 'utf8'));
const plays = a[1].split(',').map((id) => JSON.parse(fs.readFileSync(`tactical/plays/${id}.json`, 'utf8')));
const TOP = +opt('--top', '300'), BOT = +opt('--bottom', '1500'), SIDE = +opt('--side', '24');
const W = 1080, H = 1920;
const sub = (p: number[], q: number[]) => [p[0] - q[0], p[1] - q[1], p[2] - q[2]];
const dot = (p: number[], q: number[]) => p[0] * q[0] + p[1] * q[1] + p[2] * q[2];
const cross = (p: number[], q: number[]) => [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]];
const nrm = (p: number[]) => { const l = Math.hypot(...p); return p.map((v) => v / l); };
// landmarks (engine coords; x is symmetric so the mirror does not matter)
const LAND: [string, number[]][] = [['cornerL', [-7.0, 0.3, 0]], ['cornerR', [7.0, 0.3, 0]], ['wingL', [-5.4, 6.0, 0]], ['wingR', [5.4, 6.0, 0]],
  ['top', [0, 8.6, 0]], ['rim', [0, 1.575, 3.05]], ['board', [0, 1.2, 3.95]], ['baseL', [-7.5, 0, 0]], ['baseR', [7.5, 0, 0]]];
const frames: any[] = [];
for (const pl of plays) for (let t = 0; t <= pl.duration + 1e-6; t += 1 / 30) frames.push(sample(pl, t));
const proj0 = (c: any) => {
  const cam = toCam(c); const fw = nrm(sub(cam.target, cam.pos)); const rt = nrm(cross(fw, cam.up)); const up = cross(rt, fw);
  const th = Math.tan((c.fov * Math.PI) / 360);
  return {cam, p: (P: number[]) => { const d = sub(P, cam.pos); const z = dot(d, fw); return [((dot(d, rt) / (z * th * (W / H))) + 1) / 2 * W, (1 - dot(d, up) / (z * th)) / 2 * H]; }};
};
const evalC = (c: any) => {
  const {cam, p} = proj0(c);
  let minM = 1e9, bad = 0, hs: number[] = [], y0 = 1e9, y1 = -1e9, ovl = 0;
  const landOut: string[] = [];
  for (const [n, L] of LAND) { const q = p(L); const m = Math.min(q[0] - SIDE, W - SIDE - q[0], q[1] - TOP, BOT - q[1]); if (m < 0) landOut.push(n); else y0 = Math.min(y0, q[1]), y1 = Math.max(y1, q[1]); }
  for (const fr of frames) {
    let fb = false; const heads: number[][] = []; const boxes: number[][] = [];
    for (const [id, P] of Object.entries<any>(fr.players)) {
      const [x, y] = P.pos; const f = p([x, y, 0]), h = p([x, y, 2.0]);
      const s1 = p([x - 0.3, y, 1.5]), s2 = p([x + 0.3, y, 1.5]);
      for (const q of [f, h, s1, s2]) { const m = Math.min(q[0] - SIDE, W - SIDE - q[0], q[1] - TOP, BOT - q[1]); minM = Math.min(minM, m); if (m < 0) fb = true; }
      hs.push(f[1] - h[1]); heads.push(h);
      const half = Math.abs(s2[0] - s1[0]) * 0.42 + 2; boxes.push([Math.min(f[0], h[0]) - half, h[1], Math.max(f[0], h[0]) + half, f[1]]);
    }
    // occlusion: two bodies (feet->head boxes, ~0.5 m wide) covering each other by > 35 % of the smaller box
    for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
      const A = boxes[i], B = boxes[j];
      const ix = Math.max(0, Math.min(A[2], B[2]) - Math.max(A[0], B[0])), iy = Math.max(0, Math.min(A[3], B[3]) - Math.max(A[1], B[1]));
      const ar = Math.min((A[2] - A[0]) * (A[3] - A[1]), (B[2] - B[0]) * (B[3] - B[1]));
      if (ix * iy > 0.35 * ar) ovl++;
    }
    const b = p(fr.ball.pos); if (b[0] < SIDE || b[0] > W - SIDE || b[1] < TOP - 120 || b[1] > BOT) fb = true;
    if (fb) bad++;
  }
  hs.sort((x, y) => x - y);
  return {name: c.name, yaw: c.yaw, pitch: c.pitch, fov: c.fov, target: c.target, dist: +c.dist.toFixed(2), camPos: cam.pos.map((v: number) => +v.toFixed(1)),
    elevationDeg: 90 - c.pitch, minMargin: Math.round(minM), flaggedFrames: bad, of: frames.length, landmarksOut: landOut,
    playerPx: {min: Math.round(hs[0]), median: Math.round(hs[hs.length >> 1])}, courtBandPx: [Math.round(y0), Math.round(y1)], occludedPairFrames: ovl};
};
const out = cands.map((c: any) => {
  if (c.dist) return evalC(c);
  let best: any = null;
  for (let d = 8; d <= 45; d += 0.25) { const r = evalC({...c, dist: d}); if (r.flaggedFrames === 0 && r.landmarksOut.length === 0) { best = r; break; } }
  return best ?? {...evalC({...c, dist: 45}), note: 'no fit <= 45'};
});
console.log(JSON.stringify(out, null, 1));
