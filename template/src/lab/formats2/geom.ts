// E2A Innovation Lab S2 (formatsfix): PURE geometry of the Format2 composite (no React, no remotion import), shared by
// Format2.tsx (render) and probe.mts (layout check in node). Same numbers in both, so the Python text-collision / safe-area check
// (tools/lab/formats/build_format2.py check_layout) validates exactly what is rendered.
import type {Play} from '../../tactical/play.ts';
import {sample} from '../../tactical/play.ts';
import type {CamKey3} from '../../t3d/camera3d.ts';
import {camera3At} from '../../t3d/camera3d.ts';
import {makeProjector} from '../project3d.ts';

export type Pt = [number, number];
export const W = 1080, H = 1920, FPS = 30;
// mirrors src/lab/mg/core.ts SAFE and mg2/core2.ts ZOOM_MAX (that module imports remotion, so it cannot load in node)
const SAFE = {top: 220, bottom: 1920 - 420, left: 60, right: 1080 - 150};
const ZOOM_MAX = 1.6;

export type GSeq = {dir: string; t0: number; n: number; cams: CamKey3[]};
export type GStill = {src: string; pt: number; cams: CamKey3[]};
export type GZoom = {focus: string; scale: number; at: number; zin?: number; hold: number; zout?: number};
export type GSeg = {t0: number; t1: number; plate: 'seq' | 'still' | 'board'; pt0: number; pt1: number; still?: string; zoom?: GZoom;
  push?: {scale: number; focus: string}; slow?: {rate: number; tag: string}};
export type GProps = {play: Play; seq?: GSeq; stills?: Record<string, GStill>; segs: GSeg[]; boardScale?: number};

/** board of the euro format: size = W * boardScale, centred, top so the court is vertically centred (never edge-to-edge) */
export const boardBox = (p: {boardScale?: number}) => {
  const size = Math.round(W * (p.boardScale ?? 1));
  const h = size * (14 / 15);
  return {size, left: Math.round((W - size) / 2), top: Math.round((H - h) / 2), h};
};
const toPx = (size: number) => (x: number, y: number): Pt => [((x + 7.5) / 15) * size, (y / 14) * size * (14 / 15)];
/** board mapping in the SAME orientation as the 3D cameras (viewer behind the offence, basket up => court +x on screen LEFT) */
export const boardPx = (size: number) => { const px = toPx(size); return (x: number, y: number): Pt => px(-x, y); };

export const slowSource = (f: number, rate: number) => Math.floor(f * Math.max(0.05, Math.min(1, rate)));
export const zoomAmount = (t: number, at: number, zin: number, hold: number, zout: number) => {
  const ss = (x: number) => { const c = Math.max(0, Math.min(1, x)); return c * c * (3 - 2 * c); };
  if (t < at) return 0;
  if (t < at + zin) return ss((t - at) / zin);
  if (t < at + zin + hold) return 1;
  return 1 - ss((t - at - zin - hold) / zout);
};
export const zoomTransform = (focus: Pt, scale: number) => {
  const s = Math.max(1, Math.min(ZOOM_MAX, scale));
  const cx = (SAFE.left + SAFE.right) / 2, cy = (SAFE.top + SAFE.bottom) / 2;
  let tx = cx - focus[0] * s, ty = cy - focus[1] * s;
  tx = Math.min(0, Math.max(W - W * s, tx));
  ty = Math.min(0, Math.max(H - H * s, ty));
  return {s, tx, ty};
};

/** play time at comp time t inside a segment (slow segments: SlowMoTreatment's integer source-frame mapping) */
export const segPt = (s: GSeg, t: number) => {
  if (s.slow) return s.pt0 + slowSource(Math.round((t - s.t0) * FPS), s.slow.rate) / FPS;
  if (s.t1 <= s.t0 || s.pt1 === s.pt0) return s.pt0;
  return s.pt0 + ((t - s.t0) / (s.t1 - s.t0)) * (s.pt1 - s.pt0);
};
export const segAt = (p: GProps, t: number) => p.segs.find((x) => t >= x.t0 && t < x.t1) ?? p.segs[p.segs.length - 1];

export type Anchor = (id: string, z?: number) => Pt;
export const anchorFor = (p: GProps, s: GSeg, pt: number): Anchor => {
  const f = sample(p.play, pt);
  const posOf = (id: string): [number, number, number] => (id === 'ball' ? [f.ball.pos[0], f.ball.pos[1], f.ball.pos[2]] : [f.players[id].pos[0], f.players[id].pos[1], 0]);
  if (s.plate === 'board') {
    const B = boardBox(p);
    const px = boardPx(B.size);
    return (id) => { const q = posOf(id); const [x, y] = px(q[0], q[1]); return [x + B.left, y + B.top]; };
  }
  const cams = s.plate === 'still' && s.still ? p.stills![s.still].cams : p.seq!.cams;
  const pr = makeProjector(camera3At(p.play, cams, pt, pt), W, H);
  return (id, z = 0) => { const q = posOf(id); const r = pr.project([q[0], q[1], id === 'ball' ? q[2] : z]); return [r.x, r.y]; };
};
export const courtAnchor = (p: GProps, s: GSeg, pt: number) => {
  if (s.plate === 'board') {
    const B = boardBox(p);
    const px = boardPx(B.size);
    return (x: number, y: number): Pt => { const [a, b] = px(x, y); return [a + B.left, b + B.top]; };
  }
  const cams = s.plate === 'still' && s.still ? p.stills![s.still].cams : p.seq!.cams;
  const pr = makeProjector(camera3At(p.play, cams, pt, pt), W, H);
  return (x: number, y: number): Pt => { const r = pr.project([x, y, 0]); return [r.x, r.y]; };
};
/** 2D camera of the composite at comp time t (tactical zoom or slow push; plate and overlays move together) */
export const frameTransform = (s: GSeg, t: number, A: Anchor) => {
  if (s.zoom) {
    const z = zoomAmount(t - s.t0, s.zoom.at, s.zoom.zin ?? 0.5, s.zoom.hold, s.zoom.zout ?? 0.5);
    return zoomTransform(A(s.zoom.focus), 1 + (Math.min(1.35, s.zoom.scale) - 1) * z);
  }
  if (s.push) {
    const k = (t - s.t0) / Math.max(0.1, s.t1 - s.t0);
    return zoomTransform(A(s.push.focus), 1 + (Math.min(1.08, s.push.scale) - 1) * k * k * (3 - 2 * k));
  }
  return {s: 1, tx: 0, ty: 0};
};
