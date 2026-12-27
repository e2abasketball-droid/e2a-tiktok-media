// MDS tactical — the court space every overlay draws in.
// Overlays never know about pixels directly: they ask the TacticalSpace for player positions (court metres, coach frame:
// x across, + = offence right; y from the baseline; rim at (0, 1.575)) at the current PLAY time and project them to the
// screen. The default projector is a basket-up overhead court (E2A Visual System V2); any other projector (e.g. the
// camera of an existing render) can be passed to <TacticalStage project={...}/> and every overlay follows it.
import React, {createContext, useContext} from 'react';
import {C, E2A_PALETTE, Palette} from '../core/tokens';
import twirl from './data/twirl-v2.json';

export type Pt = [number, number];
export type BallEvent =
  | {type: 'hold'; player: string; from: number; to: number; dribble?: boolean}
  | {type: 'pass'; from: string; to: string; t0: number; t1: number; style?: string}
  | {type: 'shot' | 'layup'; player: string; t0: number; t1: number; make?: boolean; three?: boolean};

export type BranchData = {
  play: string;
  label: string;
  duration: number;
  dt: number;
  tracks: Record<string, Pt[]>;
  nums: Record<string, string>;
  ball: BallEvent[];
  marks: Record<string, number>;
};

export const TWIRL = twirl as unknown as {
  fps: number;
  rim: Pt;
  branches: {A: BranchData; B: BranchData};
  demoB: {
    excerpt: [number, number];
    frames: number;
    timemap: [number, number][];
    subtitles: {start: number; end: number; text: string}[];
    cues: Cue[];
  };
  gallery: GallerySeg[];
};

export type Cue = {
  id: string;
  comp: string;
  props: Record<string, unknown>;
  in: number;
  out: number;
  anchor_in: {event: string; t_play: number; t_edit?: number};
  anchor_out: {event: string; t_play: number | null; t_edit?: number};
};
export type GallerySeg = Cue & {index: number; name: string; note: string; branch: 'A' | 'B'; window: [number, number]; frames: number};

export const RIM: Pt = [0, 1.575];
export const IDS = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5'];
export const isDef = (id: string) => id.startsWith('X');

/** linear sample of a 20 Hz track (clamped to the play) */
export const samplePos = (br: BranchData, id: string, t: number): Pt => {
  const tr = br.tracks[id];
  const k = Math.max(0, Math.min(tr.length - 1, t / br.dt));
  const i = Math.min(tr.length - 2, Math.floor(k));
  const f = k - i;
  return [tr[i][0] + f * (tr[i + 1][0] - tr[i][0]), tr[i][1] + f * (tr[i + 1][1] - tr[i][1])];
};

/** where the ball is (court metres) and how high (0..1 visual lift for passes / shots) */
export const sampleBall = (br: BranchData, t: number): {p: Pt; lift: number; holder: string | null; phase: string} => {
  for (const e of br.ball) {
    if (e.type === 'hold' && t >= e.from && t <= e.to) {
      const h = samplePos(br, e.player, t);
      // carried on the ball side (toward the court centre line): a small fixed offset, never on top of the disc
      const side = h[0] > 0 ? -1 : 1;
      return {p: [h[0] + side * 0.36, h[1] - 0.12], lift: 0, holder: e.player, phase: 'hold'};
    }
    if (e.type === 'pass' && t >= e.t0 && t <= e.t1) {
      const a = samplePos(br, e.from, e.t0), b = samplePos(br, e.to, e.t1);
      const k = (t - e.t0) / (e.t1 - e.t0);
      return {p: [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k], lift: Math.sin(Math.PI * k) * 0.35, holder: null, phase: 'pass'};
    }
    if ((e.type === 'shot' || e.type === 'layup') && t >= e.t0 && t <= e.t1) {
      const a = samplePos(br, e.player, e.t0);
      const k = (t - e.t0) / (e.t1 - e.t0);
      return {p: [a[0] + (RIM[0] - a[0]) * k, a[1] + (RIM[1] - a[1]) * k], lift: Math.sin(Math.PI * k) * (e.type === 'shot' ? 1 : 0.4), holder: null, phase: e.type};
    }
  }
  const last = br.ball[br.ball.length - 1];
  return {p: t > (('t1' in last && last.t1) || 0) ? RIM : samplePos(br, 'O1', t), lift: 0, holder: null, phase: 'done'};
};

export type Projector = (p: Pt) => Pt;
export type TacticalSpaceT = {
  /** play seconds now */
  t: number;
  br: BranchData;
  /** other branch (for "what if" ghosts), optional */
  alt?: BranchData;
  project: Projector;
  /** px per metre near a court point (overhead: constant) */
  scale: (p: Pt) => number;
  pos: (id: string, t?: number) => Pt;
  /** screen position of a player now */
  px: (id: string, t?: number) => Pt;
  palette: Palette;
  /** court rectangle in metres used to clip soft fills */
  bounds: {x0: number; x1: number; y0: number; y1: number};
  /** frame size for label placement (default 1080x1920; 16:9 stages pass 1920x1080) */
  frame?: {w: number; h: number};
};

export type OverheadOpts = {cx?: number; baselineY?: number; pxPerM?: number};
/** basket-up overhead court: baseline at the top, offence attacks upward, offence right = screen right */
export const overhead = ({cx = 540, baselineY = 400, pxPerM = 68}: OverheadOpts = {}) => {
  const project: Projector = ([x, y]) => [cx + x * pxPerM, baselineY + y * pxPerM];
  return {project, scale: () => pxPerM, cx, baselineY, pxPerM};
};

export type SidelineOpts = {x0?: number; yc?: number; pxPerM?: number};
/**
 * basket-LEFT overhead court, oriented like the approved Twirl render's decision camera (camH, yaw 275: baseline on the
 * left, the offence's right side (+x) far = top of the screen). On 9:16 it shows all 10 players ~18 % bigger than basket-up.
 */
export const sideline = ({x0 = 96, yc = 700, pxPerM = 80}: SidelineOpts = {}) => {
  const project: Projector = ([x, y]) => [x0 + y * pxPerM, yc - x * pxPerM];
  return {project, scale: () => pxPerM, pxPerM};
};

export const makeSpace = (br: BranchData, t: number, opts: {project?: Projector; scale?: (p: Pt) => number; alt?: BranchData; palette?: Palette; bounds?: TacticalSpaceT['bounds']; frame?: {w: number; h: number}} = {}): TacticalSpaceT => {
  const ov = sideline();
  const project = opts.project ?? ov.project;
  const pos = (id: string, tt = t) => samplePos(br, id, tt);
  return {
    t, br, alt: opts.alt, project, scale: opts.scale ?? ov.scale, pos,
    px: (id, tt = t) => project(pos(id, tt)),
    palette: opts.palette ?? E2A_PALETTE,
    bounds: opts.bounds ?? {x0: -7.5, x1: 7.5, y0: 0, y1: 11},
    frame: opts.frame,
  };
};

const Ctx = createContext<TacticalSpaceT | null>(null);
/** Default space: the Twirl HELP branch at the decision frame, overhead. Lets every overlay render alone (<X/>). */
const DEFAULT = () => makeSpace(TWIRL.branches.A, 2.6, {alt: TWIRL.branches.B});
export const useSpace = (): TacticalSpaceT => useContext(Ctx) ?? DEFAULT();
export const TacticalStage: React.FC<{space: TacticalSpaceT; children: React.ReactNode}> = ({space, children}) => <Ctx.Provider value={space}>{children}</Ctx.Provider>;

/** Anchor: a player id (now), a player at a given play time, or a fixed court point */
export type Anchor = string | Pt | {id: string; t: number};
export const resolve = (s: TacticalSpaceT, a: Anchor): Pt => (typeof a === 'string' ? s.pos(a) : Array.isArray(a) ? a : s.pos(a.id, a.t));

// ---------------------------------------------------------------- geometry helpers
export const sub = (a: Pt, b: Pt): Pt => [a[0] - b[0], a[1] - b[1]];
export const add = (a: Pt, b: Pt): Pt => [a[0] + b[0], a[1] + b[1]];
export const mul = (a: Pt, k: number): Pt => [a[0] * k, a[1] * k];
export const len = (a: Pt) => Math.hypot(a[0], a[1]);
export const dist = (a: Pt, b: Pt) => len(sub(a, b));
export const norm = (a: Pt): Pt => {
  const l = len(a) || 1;
  return [a[0] / l, a[1] / l];
};
export const perp = (a: Pt): Pt => [-a[1], a[0]];
export const lerpPt = (a: Pt, b: Pt, k: number): Pt => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
/** distance from p to segment ab, and the projection parameter */
export const segDist = (p: Pt, a: Pt, b: Pt) => {
  const ab = sub(b, a);
  const L2 = ab[0] * ab[0] + ab[1] * ab[1] || 1;
  const k = Math.max(0, Math.min(1, ((p[0] - a[0]) * ab[0] + (p[1] - a[1]) * ab[1]) / L2));
  return {d: dist(p, lerpPt(a, b, k)), k};
};
export const pathD = (pts: Pt[], close = false) => pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ') + (close ? ' Z' : '');
/** convex hull (monotone chain) */
export const hull = (pts: Pt[]): Pt[] => {
  const P = [...pts].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  if (P.length < 3) return P;
  const cross = (o: Pt, a: Pt, b: Pt) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo: Pt[] = [], up: Pt[] = [];
  for (const p of P) {
    while (lo.length >= 2 && cross(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop();
    lo.push(p);
  }
  for (const p of P.slice().reverse()) {
    while (up.length >= 2 && cross(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop();
    up.push(p);
  }
  return lo.slice(0, -1).concat(up.slice(0, -1));
};

/**
 * Label placement that never covers a player disc: tries candidate offsets around an anchor (screen px) and keeps the one
 * with the largest clearance from every player (and inside the frame). Returns the top-left-agnostic centre point.
 */
export const placeLabel = (s: TacticalSpaceT, anchor: Pt, w: number, h: number, prefer: Pt[] = [[0, -1], [1, -0.6], [-1, -0.6], [1, 0.6], [-1, 0.6], [0, 1]], gap = 46, frame: {w: number; h: number} = s.frame ?? {w: 1080, h: 1920}, avoid: Pt[] = []) => {
  const R = 0.34 * s.scale(s.pos('O1'));
  const players = IDS.map((id) => s.px(id)).concat(avoid);
  const dirs: Pt[] = [...prefer];
  for (let i = 0; i < 12; i++) dirs.push([Math.cos((i / 12) * 2 * Math.PI), Math.sin((i / 12) * 2 * Math.PI)]);
  let best = {c: anchor, score: -Infinity};
  dirs.forEach((d, di) => {
    for (const extra of [0, 40, 90]) {
      const n = norm(d);
      const c: Pt = [anchor[0] + n[0] * (gap + extra + (w / 2) * Math.abs(n[0])), anchor[1] + n[1] * (gap + extra + (h / 2) * Math.abs(n[1]))];
      const box = {x0: c[0] - w / 2, x1: c[0] + w / 2, y0: c[1] - h / 2, y1: c[1] + h / 2};
      let clear = Infinity;
      for (const p of players) {
        const dx = Math.max(box.x0 - p[0], 0, p[0] - box.x1), dy = Math.max(box.y0 - p[1], 0, p[1] - box.y1);
        clear = Math.min(clear, Math.hypot(dx, dy) - R);
      }
      // safe zone of the frame shape (9:16 Reels UI / 16:9 title-safe)
      const sf = frame.h > frame.w ? {t: 230, b: 470} : {t: 54, b: 90};
      const out = box.x0 < 40 || box.x1 > frame.w - 40 || box.y0 < sf.t || box.y1 > frame.h - sf.b ? 5000 : 0;
      // clean placements (clearance >= 10 px) win; among them the preferred direction and the nearest distance
      const score = (clear >= 10 ? 1000 : clear * 5) - out - (di < prefer.length ? di * 3 : 30 + di) - extra * 0.5;
      if (score > best.score) best = {c, score};
    }
  });
  return best.c;
};

export const STROKE = {thin: 2.5, mid: 3.5, bold: 5} as const;
export const FILL = {soft: 0.14, mid: 0.22} as const;
export const LABEL = {size: 28, track: '0.12em'} as const;
export const ink = C;
