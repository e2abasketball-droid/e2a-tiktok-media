// E2A Learn DESIGN LAB: pure, deterministic episode transforms (return a NEW episode; inputs are never mutated).
// They only set options the engine already supports (shot.split, play.kitById, episode/shot env, camera rig values), so
// they need no engine change. Used by E2ALearnDesign / E2ALearnVertical through props.design.
import type {V3} from '../../tactical/geometry.ts';
import {localResolver, makeTacticalResolver, remapAt, resolveRemap} from '../../tactical/edit.ts';
import type {RemapKey} from '../../tactical/edit.ts';
import {posAt} from '../../tactical/play.ts';
import {toCam} from '../../t3d/camera3d.ts';
import {layoutShots, projector} from './clock';
import type {EpisodeLike} from './clock';

/* eslint-disable @typescript-eslint/no-explicit-any */
const clone = <X,>(x: X): X => JSON.parse(JSON.stringify(x));

// ------------------------------------------------------------------ P04 split A/B
export type SplitSpec = {shot: string; play: string; ratio?: number; /** multiply both cameras' distance (half-width views need ~1.35) */ distK?: number;
  /** keep the left view's ov3 (default true); the right view gets `ov3B` */ keepOv3?: boolean; ov3B?: any[];
  /** keep the shot's 2D screen pins (default false: the engine projects them with the FULL-frame camera, so in a split they
   *  land on the wrong half; seen in the 004 test, 'LATE' pin over view B) */ keepPins?: boolean};
export const splitShots = <E extends EpisodeLike>(ep: E, specs: SplitSpec[] = []): E => {
  if (!specs.length) return ep;
  const out = clone(ep);
  for (const sp of specs) {
    const shot = out.shots.find((s: any) => s.id === sp.shot);
    if (!shot || !out.plays[sp.play]) continue;
    const k = sp.distK ?? 1.35;
    const cam = (shot.camera as any[]).map((c) => (c.rig?.type === 'orbit' ? {...c, rig: {...c.rig, dist: c.rig.dist * k}} : c));
    shot.camera = cam;
    if (sp.keepOv3 === false) shot.ov3 = [];
    if (!sp.keepPins && shot.screen) shot.screen = (shot.screen as any[]).filter((x) => x.type !== 'pin');
    shot.split = {play: sp.play, remap: shot.remap, camera: cam, dir: 'h', ratio: sp.ratio ?? 0.5, seam: 'brand', ov3: sp.ov3B ?? []};
  }
  return out;
};

// ------------------------------------------------------------------ P10 kits
export type Kit = {jersey: string; trim: string; number: string; shorts: string; shoe: string; sole: string; sock: string; full?: string};
/** 'contrast' (P10): attack stays light (IQ kit), defence moves from navy #0E2147 (contrast 1.2:1 against the cinema floor
 *  shadow side) to a lighter steel blue with white numbers. Brand-safe (no red, no gold on defence: gold = overlays/attack). */
export const KIT_PRESETS: Record<string, {O: Kit; X: Kit}> = {
  contrast: {
    O: {jersey: '#F3F1EC', trim: '#C9A24D', number: '#A9842F', shorts: '#F3F1EC', shoe: '#F2F2F0', sole: '#1A1A1A', sock: '#F4F4F4', full: '1'},
    X: {jersey: '#3E6FB8', trim: '#FFFFFF', number: '#FFFFFF', shorts: '#3E6FB8', shoe: '#1D1F24', sole: '#F2F2F2', sock: '#1D1F24', full: '1'},
  },
  /** variant: defence in deep gold trimmed navy (tested and documented as weaker: gold collides with gold overlays) */
  goldD: {
    O: {jersey: '#F3F1EC', trim: '#0B1C3D', number: '#0B1C3D', shorts: '#F3F1EC', shoe: '#F2F2F0', sole: '#1A1A1A', sock: '#F4F4F4', full: '1'},
    X: {jersey: '#A9842F', trim: '#0B1C3D', number: '#0B1C3D', shorts: '#A9842F', shoe: '#1D1F24', sole: '#F2F2F2', sock: '#1D1F24', full: '1'},
  },
};
export const applyKits = <E extends EpisodeLike>(ep: E, preset?: string): E => {
  const p = preset ? KIT_PRESETS[preset] : undefined;
  if (!p) return ep;
  const out = clone(ep);
  for (const pl of Object.values(out.plays) as any[]) {
    const ids: string[] = (pl.players ?? []).map((x: any) => x.id).concat(Object.keys(pl.tracks ?? {}));
    pl.kitById = Object.fromEntries([...new Set(ids)].map((id) => [id, id.startsWith('X') ? p.X : p.O]));
  }
  return out;
};

// ------------------------------------------------------------------ P11 court look
export type Env = 'practice' | 'game' | 'academy' | 'cinema' | 'arena';
export const applyEnv = <E extends EpisodeLike>(ep: E, env?: Env): E => {
  if (!env) return ep;
  const out = clone(ep) as any;
  out.env = env;
  for (const s of out.shots) delete s.env;
  return out;
};

// ------------------------------------------------------------------ P12 9:16 camera adaptation
export type Adapt916 = {/** widest vertical fov allowed (default 50) */ fovMax?: number; /** fov multiplier (default 1.3) */ fovK?: number;
  /** fit static-target orbit keys to the players that were visible in the 16:9 frame (default true) */ fit?: boolean;
  /** safe box as fractions [left, right, top, bottom] of 1080x1920 (default IG/TikTok safe: 0.05, 0.12, 0.16, 0.26) */ safe?: [number, number, number, number]};

export type AdaptReport = {shot: string; key: number; dist0: number; dist1: number; fov0: number; fov1: number; fitted: boolean; inFrame: number};

const fitsBox = (cam: ReturnType<typeof toCam>, pts: V3[], W: number, H: number, safe: [number, number, number, number]) => {
  const pr = projector(cam, W, H);
  let ok = 0;
  for (const p of pts) {
    const q = pr(p);
    if (q.visible && q.x >= safe[0] * W && q.x <= (1 - safe[1]) * W && q.y >= safe[2] * H && q.y <= (1 - safe[3]) * H) ok++;
  }
  return ok / Math.max(1, pts.length);
};

export const adaptTo916 = <E extends EpisodeLike>(ep: E, o: Adapt916 = {}, report?: AdaptReport[]): E => {
  const out = clone(ep);
  const T = makeTacticalResolver(out.words);
  const laid = layoutShots(out);
  const safe = o.safe ?? [0.05, 0.12, 0.16, 0.26];
  const fovMax = o.fovMax ?? 50, fovK = o.fovK ?? 1.3;
  laid.forEach(({shot, start, end}) => {
    const play = out.plays[shot.play];
    const toLocal = localResolver(T, start, end);
    const rm = resolveRemap(shot.remap as RemapKey[], play, toLocal);
    (shot.camera as any[]).forEach((k, ki) => {
      const r = k.rig;
      if (!r) return;
      if (r.type === 'pov') { r.fov = Math.min(fovMax + 8, r.fov * fovK); return; }
      if (r.type !== 'orbit') return;
      const fov0 = r.fov, d0 = r.dist;
      const fov1 = Math.min(fovMax, fov0 * fovK);
      // width-coverage factor: keep ~82 % of the 16:9 horizontal coverage at the target distance
      const th = Math.tan((fov0 * Math.PI) / 360) * (16 / 9), tn = Math.tan((fov1 * Math.PI) / 360) * (9 / 16);
      let d1 = d0 * Math.min(2.4, (0.82 * th) / tn);
      let fitted = false, inFrame = -1;
      if ((o.fit ?? true) && Array.isArray(r.target)) {
        const lt = toLocal(k.at);
        const pt = remapAt(rm, Math.max(0, Math.min(end - start, lt)));
        const pts: V3[] = [];
        const cam0 = toCam({target: r.target, dist: d0, pitch: r.pitch, yaw: r.yaw, fov: fov0, roll: r.roll});
        const pr0 = projector(cam0, 1920, 1080);
        for (let s = -2; s <= 2; s++) {
          const tt = Math.max(0, Math.min(play.duration, pt + s * 0.5));
          for (const id of Object.keys(play.tracks ?? {})) {
            const p = posAt(play.tracks[id], tt);
            const q = pr0([p[0], p[1], 1.0]);
            if (q.visible && q.x >= 0 && q.x <= 1920 && q.y >= 0 && q.y <= 1080) pts.push([p[0], p[1], 0.05], [p[0], p[1], 1.95]);
          }
        }
        if (pts.length) {
          const f = (d: number) => fitsBox(toCam({target: r.target, dist: d, pitch: r.pitch, yaw: r.yaw, fov: fov1, roll: r.roll}), pts, 1080, 1920, safe);
          let lo = d0 * 0.6, hi = d0 * 3.0;
          if (f(hi) < 1) { d1 = hi; } else {
            for (let i = 0; i < 24; i++) { const m = (lo + hi) / 2; if (f(m) >= 1) hi = m; else lo = m; }
            d1 = hi;
          }
          inFrame = f(d1);
          fitted = true;
        }
      }
      r.fov = Math.round(fov1 * 100) / 100;
      r.dist = Math.round(d1 * 1000) / 1000;
      report?.push({shot: shot.id, key: ki, dist0: d0, dist1: r.dist, fov0, fov1: r.fov, fitted, inFrame});
    });
    // a split shot cannot be read at 1080 px wide: keep only the main view
    if (shot.split) delete shot.split;
  });
  return out;
};
