// E2A Graphics Engine V2 · editing layer: World Type that fits the frame. "fit": 0.9 in the args = the word fills 90 % of the free width
// of the frame at second `fitAt` of the shot, centred, however the camera stands; the letters stay fixed on the court afterwards.
// "top": 2.75 = the upper edge of the word hangs at this height (m), whatever its size: numbers behind a player show beside his head, not beside his knees.
import type {V3} from '../World';
import {camAt, projector} from '../World';
import type {EditShot, LayerCtx, ShotData} from './ctx';
import {setLine} from './worldType';

type Safe = LayerCtx['safe'];
/** args with the solved `at` and cap height (`h` for standing letters, `size` for letters on the floor) */
export const fitWorld = (d: ShotData, a: any, W: number, H: number, safe: Safe, floor: boolean): any => {
  if (!a.fit) return a;
  const lines: string[] = floor ? [String(a.text ?? 'E2A')] : a.lines ?? [a.text ?? 'E2A'], wide = Math.max(...lines.map((l) => setLine(l, a.track ?? (floor ? 0.02 : 0.012)).width));
  const clip = a.fitAt ?? (a.from ?? 0) + 0.7, f = projector(d.spec, d.play, clip, W, H), k0 = camAt(d.spec, d.play, clip);
  // without a yaw the word faces the camera of that second, and keeps this direction
  const deg = a.yaw ?? (Math.atan2(k0.target[0] - k0.pos[0], k0.pos[1] - k0.target[1]) * 180) / Math.PI, yaw = (deg * Math.PI) / 180, dir = [-Math.cos(yaw), -Math.sin(yaw)];
  const base = [...(a.at ?? (floor ? [0, 10.4] : [0, -0.9]))] as [number, number], x0 = safe.x0, x1 = safe.x1, goal = (a.fit as number) * (x1 - x0), mid = (x0 + x1) / 2;
  const P = (s: number, z: number): V3 => [base[0] + dir[0] * s, base[1] + dir[1] * s, z], X = (s: number, z: number) => f(P(s, z)).x;
  let s0 = 0, h = a.h ?? a.size ?? 1;
  const foot = () => (floor ? 0 : a.top !== undefined ? Math.max(0, a.top - h * (lines.length + (lines.length - 1) * (a.leading ?? 0.14))) : a.z ?? 0);
  const zero = (g: (x: number) => number, lo: number, hi: number) => { for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; if (g(m) < 0) lo = m; else hi = m; } return (lo + hi) / 2; };
  for (let k = 0; k < 5; k++) {
    // letters on the floor: their foot stays inside the safe area, so the word may have to lie nearer to the basket
    for (let j = 0; floor && j < 80 && Math.max(f(P(s0 - (wide * h) / 2, 0)).y, f(P(s0 + (wide * h) / 2, 0)).y) > safe.y1; j++) { base[0] += Math.sin(yaw) * 0.05; base[1] -= Math.cos(yaw) * 0.05; }
    const z = floor ? 0 : foot() + h * 0.5 * lines.length;
    // the word is centred by its two ends (perspective makes one half look longer than the other)
    s0 = zero((s) => (X(s - (wide * h) / 2, z) + X(s + (wide * h) / 2, z)) / 2 - mid, -9, 9);
    h = zero((q) => X(s0 + (wide * q) / 2, z) - X(s0 - (wide * q) / 2, z) - goal, 0.15, a.maxH ?? (floor ? 3.2 : 2.6 / lines.length));   // the word stays under the glass (2.9 m)
  }
  const at = [base[0] + dir[0] * s0, base[1] + dir[1] * s0];
  return floor ? {...a, at, yaw: deg, size: h} : {...a, at, yaw: deg, h, z: foot()};
};
/** spec with every World Type item solved */
export const fitShot = (d: ShotData, W: number, H: number, safe: Safe): EditShot => {
  const {fx, floor} = d.spec;
  if (!fx?.some((x) => x.fx === 'worldType' && x.args?.fit) && !floor?.some((x) => x.painter === 'worldTypeFloor' && x.args?.fit)) return d.spec;
  return {...d.spec, fx: fx?.map((x) => (x.fx === 'worldType' ? {...x, args: fitWorld(d, x.args ?? {}, W, H, safe, false)} : x)), floor: floor?.map((x) => (x.painter === 'worldTypeFloor' ? {...x, args: fitWorld(d, x.args ?? {}, W, H, safe, true)} : x))};
};
