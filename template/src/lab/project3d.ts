// E2A INNOVATION LAB (2026-12-20, integration wave) - 3D -> screen helper for the screen-space Motion Graphics library.
//
// Reproduces, WITHOUT three.js or a browser, the projection the engine uses to draw a frame:
//   Tactical3D: shot at time t -> local time -> play time (resolveRemap / remapAt) -> camera3At(play, keys, lt, pt)
//   Scene.tsx CameraSync: PerspectiveCamera(vertical fov, aspect W/H), position = W3(pos), up = W3(up), lookAt(W3(target)),
//   optional rotateZ(roll).
// W3 ([x, y, z] -> [x, z, -y]) is a proper rotation, so the projection is computed directly in COURT coordinates
// (x -7.5..7.5, y 0 at the endline, z up), exactly as template/scripts/lab-camera-parity.mts does with three.js.
// Verified against three.js in src/lab/project3d.test.mts (max |dNDC| < 1e-9 on the parity cases).
//
// Use in a composition (MG components take 1080x1920 pixels):
//   const at = playerScreen(episode, t, 'O3', {W: 1080, H: 1920});   // {x, y, visible} or null
//   <OpenPlayerCallout at={[at.x, at.y]} ... />
import type {Play} from '../tactical/play.ts';
import {sample} from '../tactical/play.ts';
import type {Anchor, RemapKey} from '../tactical/edit.ts';
import {localResolver, makeTacticalResolver, remapAt, resolveRemap} from '../tactical/edit.ts';
import type {Cam3, CamKey3} from '../t3d/camera3d.ts';
import {camera3At} from '../t3d/camera3d.ts';

export type V3 = [number, number, number];
export type V2 = [number, number];
export type ScreenPt = {x: number; y: number; /** NDC */ nx: number; ny: number; /** distance in front of the camera (m) */ depth: number; visible: boolean};
export type Projector = {
  project: (p: V3) => ScreenPt;
  /** pixel (x, y) -> point on the horizontal plane z (court coords), or null if the ray does not hit it in front */
  unproject: (x: number, y: number, z?: number) => V2 | null;
  W: number; H: number; cam: Cam3;
};

const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = (a: V3): V3 => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };

/** camera basis exactly like THREE.Object3D.lookAt for a camera (+ rotateZ(roll)) */
export const cameraBasis = (cam: Cam3) => {
  const z = norm(sub(cam.pos, cam.target));             // camera looks down -z
  let x = cross(cam.up, z);
  if (Math.hypot(x[0], x[1], x[2]) < 1e-12) x = cross([cam.up[0] + 1e-4, cam.up[1], cam.up[2]], z); // three nudges z; equivalent for non-degenerate cams
  x = norm(x);
  let y = cross(z, x);
  if (cam.roll) {
    const r = (cam.roll * Math.PI) / 180, c = Math.cos(r), s = Math.sin(r);
    const x2: V3 = [x[0] * c + y[0] * s, x[1] * c + y[1] * s, x[2] * c + y[2] * s];
    const y2: V3 = [-x[0] * s + y[0] * c, -x[1] * s + y[1] * c, -x[2] * s + y[2] * c];
    x = x2; y = y2;
  }
  return {x, y, z};
};

export const makeProjector = (cam: Cam3, W: number, H: number, near = 0.1, far = 120): Projector => {
  const {x, y, z} = cameraBasis(cam);
  const ty = Math.tan(((cam.fov * Math.PI) / 180) / 2);
  const tx = ty * (W / H);
  const project = (p: V3): ScreenPt => {
    const d = sub(p, cam.pos);
    const xc = dot(d, x), yc = dot(d, y), zc = dot(d, z);
    const depth = -zc;
    const nx = xc / (depth * tx), ny = yc / (depth * ty);
    return {x: ((nx + 1) / 2) * W, y: ((1 - ny) / 2) * H, nx, ny, depth, visible: depth > near && depth < far};
  };
  const unproject = (px: number, py: number, zp = 0): V2 | null => {
    const nx = (px / W) * 2 - 1, ny = 1 - (py / H) * 2;
    const dir: V3 = [-z[0] + x[0] * nx * tx + y[0] * ny * ty, -z[1] + x[1] * nx * tx + y[1] * ny * ty, -z[2] + x[2] * nx * tx + y[2] * ny * ty];
    if (Math.abs(dir[2]) < 1e-9) return null;
    const s = (zp - cam.pos[2]) / dir[2];
    if (s <= 0) return null;
    return [cam.pos[0] + dir[0] * s, cam.pos[1] + dir[1] * s];
  };
  return {project, unproject, W, H, cam};
};

// ------------------------------------------------------------------ episode timing (same rules as Tactical3D.tsx layout)
type Word = {text: string; start: number; end: number};
type ShotLike = {id: string; at: Anchor; play: string; remap: RemapKey[]; camera: (CamKey3 & {at: Anchor})[] | {at: Anchor; rig: unknown}[]};
export type EpisodeLike = {words: Word[]; tail: number; plays: Record<string, Play>; shots: ShotLike[]};

export type ShotView = {shotId: string; index: number; start: number; end: number; lt: number; pt: number; play: Play; cam: Cam3};

/** which shot is on screen at composition time t, its local time, play time and engine camera (Tactical3D rules) */
export const shotViewAt = (ep: EpisodeLike, t: number): ShotView => {
  const T = makeTacticalResolver(ep.words);
  const total = ep.words[ep.words.length - 1].end + ep.tail;
  const starts = ep.shots.map((s, i) => (i === 0 ? 0 : T(s.at)));
  let i = ep.shots.findIndex((_, k) => t >= starts[k] && t < (k + 1 < starts.length ? starts[k + 1] : total));
  if (i < 0) i = ep.shots.length - 1;
  const shot = ep.shots[i];
  const start = starts[i], end = i + 1 < starts.length ? starts[i + 1] : total;
  const lt = t - start;
  const toLocal = localResolver(T, start, end);
  const play = ep.plays[shot.play];
  const pt = remapAt(resolveRemap(shot.remap, play, toLocal), lt);
  const keys = (shot.camera as (CamKey3 & {at: Anchor})[]).map((k) => ({...k, at: toLocal(k.at)})) as CamKey3[];
  const cam = camera3At(play, keys, lt, pt);
  return {shotId: shot.id, index: i, start, end, lt, pt, play, cam};
};

export type AnchorOpts = {W?: number; H?: number; /** height on the body: 0 = floor at the feet, 1.0 = waist, 2.05 = above the head */ z?: number};

/** screen pixel of a player (court position at the shot's play time) at composition time t */
export const playerScreen = (ep: EpisodeLike, t: number, id: string, o: AnchorOpts = {}): (ScreenPt & {court: V2}) | null => {
  const v = shotViewAt(ep, t);
  return playerScreenAt(v.play, v.pt, v.cam, id, o);
};

/** same, from an explicit play / play time / camera (Lab comps like VILab3D that do not use an Episode3) */
export const playerScreenAt = (play: Play, pt: number, cam: Cam3, id: string, o: AnchorOpts = {}): (ScreenPt & {court: V2}) | null => {
  const f = sample(play, pt);
  const p = f.players[id];
  if (!p) return null;
  const pr = makeProjector(cam, o.W ?? 1080, o.H ?? 1920);
  return {...pr.project([p.pos[0], p.pos[1], o.z ?? 0]), court: [p.pos[0], p.pos[1]]};
};

/** a court-space polyline (e.g. routeOf(play, id, t0, t1)) to screen pixels, for PathReveal */
export const pathScreen = (cam: Cam3, pts: V2[], o: AnchorOpts = {}): V2[] => {
  const pr = makeProjector(cam, o.W ?? 1080, o.H ?? 1920);
  return pts.map((q) => { const s = pr.project([q[0], q[1], o.z ?? 0]); return [s.x, s.y] as V2; });
};

export type SafeRect = {left: number; top: number; right: number; bottom: number};
/** the MG library safe area for 1080x1920 (src/lab/mg/core.ts SAFE), as a rect */
export const SAFE_9x16: SafeRect = {left: 60, top: 220, right: 1080 - 150, bottom: 1920 - 420};

/**
 * Clamp a FLOOR label into a screen safe rect: label = rectangle on the floor plane z, centre c, half-extents hw (along
 * `right`) and hh (along `up`). Its projected bounding box is shifted in screen space so it fits inside `safe`, and the
 * shifted centre is unprojected back onto the floor. Returns the original centre if it already fits.
 */
export const clampFloorLabel = (pr: Projector, c: V2, right: V2, up: V2, hw: number, hh: number, z: number, safe: SafeRect): V2 => {
  let cc: V2 = c;
  for (let it = 0; it < 3; it++) {
    const corners = [[1, 1], [1, -1], [-1, 1], [-1, -1]].map(([a, b]) =>
      pr.project([cc[0] + right[0] * hw * a + up[0] * hh * b, cc[1] + right[1] * hw * a + up[1] * hh * b, z]));
    if (corners.some((q) => !q.visible)) return cc;
    const x0 = Math.min(...corners.map((q) => q.x)), x1 = Math.max(...corners.map((q) => q.x));
    const y0 = Math.min(...corners.map((q) => q.y)), y1 = Math.max(...corners.map((q) => q.y));
    // wider than the safe area: centre it; else push the overflowing side in
    const dx = x1 - x0 > safe.right - safe.left ? (safe.left + safe.right) / 2 - (x0 + x1) / 2 : x0 < safe.left ? safe.left - x0 : x1 > safe.right ? safe.right - x1 : 0;
    const dy = y1 - y0 > safe.bottom - safe.top ? (safe.top + safe.bottom) / 2 - (y0 + y1) / 2 : y0 < safe.top ? safe.top - y0 : y1 > safe.bottom ? safe.bottom - y1 : 0;
    if (Math.abs(dx) < 0.5 && Math.abs(dy) < 0.5) return cc;
    const s = pr.project([cc[0], cc[1], z]);
    const n = pr.unproject(s.x + dx, s.y + dy, z);
    if (!n) return cc;
    cc = n;
  }
  return cc;
};
