// E2A Graphics Engine V2, cameras: pure camera mathematics (no three.js, runs in node and in the browser).
// Same rig language as src/t3d/camera3d.ts: an orbit = target, distance, pitch from straight down, yaw (0 = behind half court,
// basket at the top), vertical field of view. Play metres, z up. Screen = 0..1, x to the right, y DOWN.
import type {Cam3, CamKey3, Orbit} from '../../t3d/camera3d.ts';

export type V3 = [number, number, number];
export type {Cam3, CamKey3, Orbit};
/** clip second -> camera */
export type Path = (clip: number) => Orbit;

export const rad = (d: number) => (d * Math.PI) / 180;
export const deg = (r: number) => (r * 180) / Math.PI;
export const clamp = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x));
export const mix = (a: number, b: number, u: number) => a + (b - a) * u;
export const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
export const add = (a: V3, b: V3, k = 1): V3 => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
export const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const len = (a: V3) => Math.hypot(a[0], a[1], a[2]);
export const unit = (a: V3): V3 => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
export const dist = (a: V3, b: V3) => len(sub(a, b));
export const wrap = (d: number) => { let x = d % 360; if (x > 180) x -= 360; if (x <= -180) x += 360; return x; };

/** right, up and forward axis of a camera with this yaw and pitch (degrees) */
export const axes = (yaw: number, pitch: number) => {
  const p = rad(pitch), y = rad(yaw), bx = -Math.sin(y), by = Math.cos(y);
  const f: V3 = [-Math.sin(p) * bx, -Math.sin(p) * by, -Math.cos(p)], u: V3 = [-Math.cos(p) * bx, -Math.cos(p) * by, Math.sin(p)];
  return {f, u, r: cross(f, u)};
};
export const posOf = (o: Orbit): V3 => add(o.target, axes(o.yaw, o.pitch).f, -o.dist);

export type Shot2 = {x: number; y: number; d: number};
/** world point -> screen (0..1, y down) and depth, exactly the picture of World.ts applyCam (test: cam.test) */
export const viewOf = (c: Cam3, aspect: number) => {
  const f = unit(sub(c.target, c.pos));
  let r = unit(cross(f, c.up)), u = cross(r, f);
  if (c.roll) { const a = rad(c.roll), r2 = add([r[0] * Math.cos(a), r[1] * Math.cos(a), r[2] * Math.cos(a)], u, Math.sin(a)); u = add([u[0] * Math.cos(a), u[1] * Math.cos(a), u[2] * Math.cos(a)], r, -Math.sin(a)); r = r2; }
  const T = Math.tan(rad(c.fov) / 2);
  return (p: V3): Shot2 => { const q = sub(p, c.pos), d = dot(q, f), k = 1 / (Math.max(1e-3, d) * T); return {x: 0.5 + (0.5 * dot(q, r) * k) / aspect, y: 0.5 - 0.5 * dot(q, u) * k, d}; };
};

// ---------------------------------------------------------------- easing: speed and acceleration start and end at zero, no overshoot
/** 0..1, quintic: a camera that starts and stops like a heavy dolly */
export const ease = (u: number) => { const x = clamp(u, 0, 1); return x * x * x * (x * (x * 6 - 15) + 10); };
/** 0..1 with a constant middle part: ramps of length a (0..0.5) at both ends; for moves that last the whole shot */
export const cruise = (u: number, a = 0.3) => {
  const x = clamp(u, 0, 1), k = clamp(a, 1e-3, 0.5), I = (s: number) => s * s * s * s * (s * (s - 3) + 2.5); // integral of the quintic ease, I(1) = 0.5
  const v = 1 / (1 - k);
  if (x < k) return v * k * I(x / k);
  if (x > 1 - k) return 1 - v * k * I((1 - x) / k);
  return v * (0.5 * k + (x - k));
};

/** clip seconds -> play seconds: the same monotone cubic as World.ts timeAt (the test compares both) */
export const timeAt = (keys: [number, number][] | undefined, c: number): number => {
  if (!keys || !keys.length) return c;
  if (keys.length === 1) return keys[0][1] + (c - keys[0][0]);
  const n = keys.length, d = keys.slice(1).map((k, i) => (k[1] - keys[i][1]) / Math.max(1e-6, k[0] - keys[i][0]));
  if (c <= keys[0][0]) return keys[0][1];
  if (c >= keys[n - 1][0]) return keys[n - 1][1];
  const m = keys.map((_, i) => (i === 0 ? d[0] : i === n - 1 ? d[n - 2] : d[i - 1] * d[i] <= 0 ? 0 : (2 * d[i - 1] * d[i]) / (d[i - 1] + d[i])));
  let i = 0;
  while (c > keys[i + 1][0]) i++;
  const h = keys[i + 1][0] - keys[i][0], u = (c - keys[i][0]) / h, u2 = u * u, u3 = u2 * u;
  return keys[i][1] * (2 * u3 - 3 * u2 + 1) + m[i] * h * (u3 - 2 * u2 + u) + keys[i + 1][1] * (3 * u2 - 2 * u3) + m[i + 1] * h * (u3 - u2);
};

const R4 = (x: number) => Math.round(x * 1e4) / 1e4;
/** any path -> camera3d.ts keys, one per frame (linear in between = exactly this path in every frame): World.ts needs no change */
export const bake = (path: Path, seconds: number, fps = 30): CamKey3[] => {
  const n = Math.max(1, Math.round(seconds * fps)), K: CamKey3[] = [];
  let last = '';
  for (let i = 0; i <= n; i++) {
    const o = path(i / fps), rig = {type: 'orbit' as const, target: o.target.map(R4) as V3, dist: R4(o.dist), pitch: R4(o.pitch), yaw: R4(o.yaw), fov: R4(o.fov), ...(o.roll ? {roll: R4(o.roll)} : {})};
    const s = JSON.stringify(rig);
    if (s === last && i < n) { const p = K[K.length - 1]; if (K.length > 1 && JSON.stringify(K[K.length - 2].rig) === s) { p.at = R4(i / fps); continue; } }
    K.push({at: R4(i / fps), rig, ease: 'linear'});
    last = s;
  }
  // a still camera is one key
  return K.every((k) => JSON.stringify(k.rig) === JSON.stringify(K[0].rig)) ? [{at: 0, rig: K[0].rig}] : K;
};

/** shortest distance between the segments p-q and a-b, and where on p-q (0..1) */
export const segSeg = (p: V3, q: V3, a: V3, b: V3): [number, number] => {
  const d1 = sub(q, p), d2 = sub(b, a), r = sub(p, a), A = dot(d1, d1), E = dot(d2, d2), F = dot(d2, r), C = dot(d1, r);
  let s = 0, t = 0;
  if (E < 1e-9) s = clamp(-C / Math.max(1e-9, A), 0, 1);
  else {
    const B = dot(d1, d2), D = A * E - B * B;
    s = D > 1e-9 ? clamp((B * F - C * E) / D, 0, 1) : 0;
    t = (B * s + F) / E;
    if (t < 0) { t = 0; s = clamp(-C / Math.max(1e-9, A), 0, 1); } else if (t > 1) { t = 1; s = clamp((B - C) / Math.max(1e-9, A), 0, 1); }
  }
  return [len(sub(add(p, d1, s), add(a, d2, t))), s];
};
