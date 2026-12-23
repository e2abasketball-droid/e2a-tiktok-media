// E2A Graphics Engine V2, cameras: a shot list as simple figures on the court, for quick looks at a camera (no render, no browser). Drawn by
// tools/gev2/qc/previs.py.
import {FIBA} from '../../tactical/geometry.ts';
import type {Play} from '../../tactical/play.ts';
import type {V3} from './math.ts';
import {timeAt, viewOf} from './math.ts';
import {camera3At, fromPosTarget} from '../../t3d/camera3d.ts';
import type {Cam3, Orbit} from '../../t3d/camera3d.ts';
import type {CamKey3} from './math.ts';
import type {Stage} from './stage.ts';
import {PORTRAIT} from './rules.ts';
import {cueAt, overOf} from './over.ts';

const arc = (cx: number, cy: number, r: number, a: number, b: number, n = 24): V3[] => Array.from({length: n + 1}, (_, i) => { const q = ((a + ((b - a) * i) / n) * Math.PI) / 180; return [cx + r * Math.cos(q), cy + r * Math.sin(q), 0]; });
const J = Math.sqrt(FIBA.threeR ** 2 - FIBA.cornerX ** 2), A = (Math.atan2(J, FIBA.cornerX) * 180) / Math.PI, K = FIBA.keyHalfW, W = FIBA.halfW;
export const LINES: V3[][] = [[[-W, 0, 0], [W, 0, 0], [W, 14, 0], [-W, 14, 0], [-W, 0, 0]], [[-K, 0, 0], [-K, 5.8, 0], [K, 5.8, 0], [K, 0, 0]], [[FIBA.cornerX, 0, 0], ...arc(0, 1.575, FIBA.threeR, A, 180 - A), [-FIBA.cornerX, 0, 0]],
  arc(0, 5.8, 1.8, 0, 180), arc(0, 1.575, 0.225, 0, 360, 12).map((p) => [p[0], p[1], 3.05] as V3), [[-0.9, 1.2, 2.9], [0.9, 1.2, 2.9], [0.9, 1.2, 3.95], [-0.9, 1.2, 3.95], [-0.9, 1.2, 2.9]]];
export type ShotLite = {spec: {camera: CamKey3[]; time?: [number, number][]; duration?: number; fps?: number; width?: number; height?: number}; stage: Stage};
export const aspectOf = (s: ShotLite['spec']) => (s.width && s.height ? s.width / s.height : PORTRAIT);
/** camera of the renderer at a clip second (World.ts camAt) */
export const camOf = (x: ShotLite, clip: number) => camera3At(x.stage.play as Play, x.spec.camera, clip, timeAt(x.spec.time, clip));

export const fromCam = (c: Cam3): Orbit => fromPosTarget(c.pos, c.target, c.fov, c.roll ?? 0);

type P2 = [number, number];
const ring = (c: V3, r: number, n = 14): V3[] => Array.from({length: n}, (_, i) => { const q = (i / n) * 2 * Math.PI; return [c[0] + r * Math.cos(q), c[1] + r * Math.sin(q), 0]; });
/** what is painted on the floor, in this order */
const PAINT: [string, V3[]][] = [['apron', [[-W - 3, -2.5, 0], [W + 3, -2.5, 0], [W + 3, 17, 0], [-W - 3, 17, 0]]], ['wood', LINES[0].slice(0, 4)], ['paint', LINES[1]]];
const BOARD: V3[] = LINES[5].slice(0, 4), POST: V3[] = [[0, 1.0, 3.3], [0, -0.6, 3.0], [0, -1.3, 0.2]];

/** one picture: shot k (from 0) at clip second c; at = second of the piece at which the shot starts */
const figure = (x: ShotLite, k: number, c: number, at: number): any => {
  const t = Math.min(x.stage.duration, timeAt(x.spec.time, c)), cam = camOf(x, c), v = viewOf(cam, aspectOf(x.spec));
  const xy = (p: V3): P2 => { const q = v(p); return [+q.x.toFixed(4), +q.y.toFixed(4)]; };
  // everything is cut at a plane 0.25 m in front of the lens
  const cut = (a: V3, b: V3): V3 => { const p = v(a).d, q = v(b).d, u = (0.25 - p) / (q - p); return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u]; };
  const area = (P: V3[]) => { const o: V3[] = []; P.forEach((p, j) => { const q = P[(j + 1) % P.length], a = v(p).d > 0.25, b = v(q).d > 0.25; if (a) o.push(p); if (a !== b) o.push(cut(p, q)); }); return o.map(xy); };
  const line = (P: V3[]) => { const o: (P2 | null)[] = []; P.forEach((p, j) => { if (!j) return; const q = P[j - 1], a = v(q).d > 0.25, b = v(p).d > 0.25; if (!a && !b) return void o.push(null); if (!o.length || o[o.length - 1] === null || !a) o.push(null, xy(a ? q : cut(q, p))); o.push(xy(b ? p : cut(p, q))); }); return o; };
  const capsOf = (id: string) => x.stage.capsules(id, t).map(([a, b, r]) => { const p = v(a), q = v(b), z = (p.d + q.d) / 2; return {d: z, a: [p.x, p.y], b: [q.x, q.y], r: r / Math.max(0.2, z)}; }).filter((q) => q.d > 0.25);
  const need = new Set((((x.spec as any).cam?.essential ?? []) as {ids: string[]; t0: number; t1: number}[]).filter((e) => t >= e.t0 - 0.05 && t <= e.t1 + 0.05).flatMap((e) => e.ids));
  const bodies = x.stage.ids.map((id) => { const b = x.stage.body(id, t), caps = capsOf(id), top = v(b.top); return {id, d: v(b.chest).d, need: need.has(id), caps, top: [top.x, top.y], shadow: area(ring(b.hips, 0.42))}; }).filter((b) => b.caps.length === 10).sort((a, b) => b.d - a.d);
  const B = x.stage.ball(t), b = v(B);
  return {shot: k + 1, clip: at + c, t, need: need.size > 0, floor: PAINT.map(([c2, P]) => [c2, area(P)]), lines: LINES.slice(0, 4).map(line), rim: line(LINES[4]), board: area(BOARD), post: line(POST), hoopD: v([0, 1.4, 3.2]).d, bodies, ball: [b.x, b.y, 0.121 / Math.max(0.2, b.d), b.d], ballShadow: area(ring(B, 0.14)), k: 0.5 / Math.tan((cam.fov * Math.PI) / 360), aspect: aspectOf(x.spec)};
};

/** n pictures spread over the piece, or every frame of it when fps is given (clip). `piece`: second at which every shot starts, subtitles and closing line of the edit;
 *  with it a clip has the length of the finished piece (a transition = a hard cut in its middle, a shot without a court = a navy card) */
export const previs = (shots: ShotLite[], n: number, fps?: number, piece: {starts?: number[]; cues?: {t0: number; t1: number; text: string}[]; line?: string} = {}) => {
  const total = shots.reduce((a, s) => a + (s.spec.duration ?? 5), 0), frames: any[] = [];
  let at = 0;
  for (const [k, x] of shots.entries()) {
    const d = x.spec.duration ?? 5, m = x.stage ? Math.max(1, Math.round(fps ? d * fps : (n * d) / total)) : 0, over = m ? overOf(x) : null, from = piece.starts?.[k] ?? at;      // a closing card has no court
    // half of the overlap of a transition belongs to each side
    const S = piece.starts, over2 = (j: number) => (S && S[j] !== undefined && j > 0 ? S[j] + ((S[j - 1] + (shots[j - 1].spec.duration ?? 5)) - S[j]) / 2 : j ? Infinity : -1), a = fps ? over2(k) - 1e-6 : -1, b = fps ? over2(k + 1) - 1e-6 : Infinity;
    for (let i = 0; i < m; i++) { const c = fps ? i / fps : (m === 1 ? 0.5 : i / (m - 1)) * (d - 1e-3); if (from + c >= a && from + c < b) frames.push({...figure(x, k, c, from), over: {...over!(c), cue: cueAt(piece.cues ?? [], from + c)}}); }
    if (!x.stage && fps && S) for (let i = 0; i < Math.round(d * fps); i++) frames.push({shot: k + 1, clip: from + i / fps, t: 0, aspect: aspectOf(x.spec), card: i / fps > 0.4 ? piece.line ?? '' : ''});
    at += d;
  }
  return frames;
};
/** pictures of chosen moments: [shot from 0, clip second] */
export const figuresAt = (shots: ShotLite[], when: [number, number][]) => when.map(([k, c]) => figure(shots[k], k, c, shots.slice(0, k).reduce((a, s) => a + (s.spec.duration ?? 5), 0)));
