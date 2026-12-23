// E2A Graphics Engine V2, cameras: wire frames of a shot list for quick looks and for the report of the validator (no render needed).
import {FIBA} from '../../tactical/geometry.ts';
import type {Play} from '../../tactical/play.ts';
import type {V3} from './math.ts';
import {timeAt, viewOf} from './math.ts';
import {camera3At, fromPosTarget} from '../../t3d/camera3d.ts';
import type {Cam3, Orbit} from '../../t3d/camera3d.ts';
import type {CamKey3} from './math.ts';
import {HOOP} from './stage.ts';
import type {Stage} from './stage.ts';
import {PORTRAIT} from './rules.ts';

const arc = (cx: number, cy: number, r: number, a: number, b: number, n = 24): V3[] => Array.from({length: n + 1}, (_, i) => { const q = ((a + ((b - a) * i) / n) * Math.PI) / 180; return [cx + r * Math.cos(q), cy + r * Math.sin(q), 0]; });
const J = Math.sqrt(FIBA.threeR ** 2 - FIBA.cornerX ** 2), A = (Math.atan2(J, FIBA.cornerX) * 180) / Math.PI, K = FIBA.keyHalfW, W = FIBA.halfW;
export const LINES: V3[][] = [[[-W, 0, 0], [W, 0, 0], [W, 14, 0], [-W, 14, 0], [-W, 0, 0]], [[-K, 0, 0], [-K, 5.8, 0], [K, 5.8, 0], [K, 0, 0]], [[FIBA.cornerX, 0, 0], ...arc(0, 1.575, FIBA.threeR, A, 180 - A), [-FIBA.cornerX, 0, 0]],
  arc(0, 5.8, 1.8, 0, 180), arc(0, 1.575, 0.225, 0, 360, 12).map((p) => [p[0], p[1], 3.05] as V3), [[-0.9, 1.2, 2.9], [0.9, 1.2, 2.9], [0.9, 1.2, 3.95], [-0.9, 1.2, 3.95], [-0.9, 1.2, 2.9]]];
export type ShotLite = {spec: {camera: CamKey3[]; time?: [number, number][]; duration?: number; fps?: number; width?: number; height?: number}; stage: Stage};
export const aspectOf = (s: ShotLite['spec']) => (s.width && s.height ? s.width / s.height : PORTRAIT);
/** camera of the renderer at a clip second (World.ts camAt) */
export const camOf = (x: ShotLite, clip: number) => camera3At(x.stage.play as Play, x.spec.camera, clip, timeAt(x.spec.time, clip));

export const fromCam = (c: Cam3): Orbit => fromPosTarget(c.pos, c.target, c.fov, c.roll ?? 0);

/** n frames spread over the piece, or every frame of it when fps is given (wire-frame clip) */
export const previs = (shots: ShotLite[], n: number, fps?: number) => {
  const total = shots.reduce((a, s) => a + (s.spec.duration ?? 5), 0), frames: any[] = [];
  let at = 0;
  for (const [k, x] of shots.entries()) {
    const d = x.spec.duration ?? 5, m = Math.max(1, Math.round(fps ? d * fps : (n * d) / total));
    for (let i = 0; i < m; i++) {
      const c = fps ? i / fps : (m === 1 ? 0.5 : i / (m - 1)) * (d - 1e-3), t = Math.min(x.stage.duration, timeAt(x.spec.time, c)), v = viewOf(camOf(x, c), aspectOf(x.spec));
      // clip lines at the near plane by dropping points behind the camera
      const L = (P: V3[]) => { const f: V3[] = []; P.forEach((p, i2) => { if (i2) { const q = P[i2 - 1], m2 = Math.max(1, Math.ceil(Math.hypot(p[0] - q[0], p[1] - q[1]) / 0.6)); for (let j = 1; j <= m2; j++) f.push([q[0] + ((p[0] - q[0]) * j) / m2, q[1] + ((p[1] - q[1]) * j) / m2, q[2] + ((p[2] - q[2]) * j) / m2]); } else f.push(p); }); return f.map(v).map((q) => (q.d > 0.3 ? [+q.x.toFixed(4), +q.y.toFixed(4)] : null)); };
      const caps = x.stage.ids.flatMap((id) => x.stage.capsules(id, t).map(([a, b, r]) => { const p = v(a), q = v(b); return {id, d: (p.d + q.d) / 2, a: [p.x, p.y], b: [q.x, q.y], r: r / Math.max(0.2, (p.d + q.d) / 2)}; })).filter((q) => q.d > 0.25).sort((a, b) => b.d - a.d);
      const b = v(x.stage.ball(t)), fov = camOf(x, c).fov;
      frames.push({shot: k + 1, clip: at + c, t, lines: LINES.map(L), hoop: HOOP.map(v).map((q) => [q.x, q.y]), caps, ball: [b.x, b.y, 0.121 / Math.max(0.2, b.d), b.d], k: 0.5 / Math.tan((fov * Math.PI) / 360), aspect: aspectOf(x.spec)});
    }
    at += d;
  }
  return frames;
};
