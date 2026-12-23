// E2A Graphics Engine V2 · editing layer: what a title or a graphic may know. Everything comes from the play, its intelligence file and
// the baked bodies of the shot it lies on; positions go through the same camera as the 3D picture, so nothing drifts.
import type {Play} from '../../tactical/play.ts';
import type {Anim} from '../anim';
import {ballAt, hipsAt} from '../anim';
import type {Intel, IntelEvent} from '../intel';
import type {Gev2Spec, V3} from '../World';
import {defaultNum, projector, timeAt} from '../World';
import type {Safe} from './design';

export type EditShot = Gev2Spec & {/** <play>.intel.json: object or public path */ intel?: Intel | string; /** picture instead of the 3D render (path, URL or data URI); camera and play still place the graphics. A path with #### is a moving
  *  picture, one file per frame (another engine, a path-traced hold): first number, files per frame of the piece, number of files (the last one stands) */
  still?: string; stillFrom?: number; stillStep?: number; stillN?: number};
export type ShotData = {spec: EditShot; anim: Anim; play?: Play; intel?: Intel};
export type Px = {x: number; y: number; visible: boolean};
export type On = string | [number, number] | V3;
export type Shot = ShotData & {i: number; /** seconds of the shot */ clip: number; /** seconds of the play */ pt: number; px: (p: V3, clip?: number) => Px;
  /** steady point (play metres) of a player, the ball or a place */ at: (on: On, z?: number, pt?: number) => V3; num: (id: string) => string; event: (e: string | {type: string; players?: string[]}) => IntelEvent; speed: () => number};
export type LayerCtx = {t: number; since: number; left: number; dur: number; /** 1 while it stands, falls to 0 in the last moments */ k: number; W: number; H: number; /** 1 unit = short side / 1080 */ u: number;
  safe: {x0: number; y0: number; x1: number; y1: number; /** right limit in the lower half */ xLow: number}; shot: Shot; fps: number};

/** hips of a player averaged over 0.36 s: graphics must not shake with every step */
export const calm = (a: Anim, id: string, t: number, w = 0.36): V3 => {
  let x = 0, y = 0, z = 0;
  const n = 9;
  for (let i = 0; i < n; i++) { const p = hipsAt(a, id, Math.max(0, Math.min(a.duration, t - w / 2 + (w * i) / (n - 1)))); x += p[0]; y += p[1]; z += p[2]; }
  return [x / n, y / n, z / n];
};
export const makeShot = (d: ShotData, i: number, clip: number, W: number, H: number): Shot => {
  const cache = new Map<number, ReturnType<typeof projector>>();
  const pt = Math.max(0, Math.min(d.anim.duration, timeAt(d.spec.time, clip)));
  const s: Shot = {...d, i, clip, pt,
    px: (p, c = clip) => { const k = Math.round(c * 1000); let f = cache.get(k); if (!f) { f = projector(d.spec, d.play, c, W, H); cache.set(k, f); } return f(p); },
    at: (on, z, t = s.pt) => {
      if (Array.isArray(on)) return [on[0], on[1], (on as V3)[2] ?? z ?? 0];
      if (on === 'ball') return ballAt(d.anim, t);
      if (on === 'rim') return [0, 1.575, 3.05];
      if (!d.anim.players[on]) throw new Error(`gev2 edit: "${on}" is not in play ${d.anim.play}`);
      const p = calm(d.anim, on, t);
      return [p[0], p[1], z ?? 1.15];
    },
    num: (id) => d.spec.players?.[id]?.num ?? defaultNum(id),
    event: (e) => {
      const ev = d.intel?.events.find((v) => (typeof e === 'string' ? v.id === e || v.type === e : v.type === e.type && (!e.players || e.players.every((p) => v.players.includes(p)))));
      if (!ev) throw new Error(`gev2 edit: no event ${JSON.stringify(e)} in the intelligence file of ${d.anim.play}`);
      return ev;
    },
    speed: () => (timeAt(d.spec.time, clip + 0.05) - timeAt(d.spec.time, clip - 0.05)) / 0.1};
  return s;
};
export const safeRect = (W: number, H: number, s: Safe) => ({x0: s.left * W, y0: s.top * H, x1: W - s.right * W, y1: H - s.bottom * H, xLow: W - s.rightLow * W});
