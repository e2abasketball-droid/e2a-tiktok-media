// iSPORTCOACH prototype (28 Dec 2026): two floor marks for the technique breakdown of one player. Both are data from the bodies (written by
// tools/gev2/pieces/isportcoach.py from the drawn animation), so the graphic stands exactly where the body is.
//   spotRing  {at: [x, y], r?, color?, pulse?}         a ring on the floor under a planted foot (the pivot foot): it grows in, then breathes
//   facing    {keys: [[t, x, y, yaw], ...], len?, color?}  an arrow along the facing of the chest, at play second t (keys interpolated)
import {path, pulse, registerPainter, ring} from '../floorLayer';

const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
registerPainter('spotRing', (g, c, a) => {
  const on = 1 - (1 - clamp01(c.since / 0.35)) ** 3, [x, y] = a.at as [number, number], col = a.color ?? c.pal.attack;
  ring(g, x, y, (a.r ?? 0.3) * (0.6 + 0.4 * on), {color: col, width: a.width ?? 0.045, fill: (a.fill ?? 0.42) * on, glow: 1});
  if (a.pulse) pulse(g, x, y, c.since % 1.1, {color: col, r: (a.r ?? 0.3) * 1.9, rings: 1, life: 1.1});
});
registerPainter('facing', (g, c, a) => {
  const K = a.keys as [number, number, number, number][];
  if (!K?.length) return;
  let i = K.findIndex((k) => k[0] >= c.t);
  if (i < 0) i = K.length - 1;
  const k1 = K[i], k0 = K[Math.max(0, i - 1)], u = k1[0] > k0[0] ? clamp01((c.t - k0[0]) / (k1[0] - k0[0])) : 1;
  let dy = k1[3] - k0[3];
  dy = Math.atan2(Math.sin(dy), Math.cos(dy));
  const x = k0[1] + (k1[1] - k0[1]) * u, y = k0[2] + (k1[2] - k0[2]) * u, yaw = k0[3] + dy * u, r0 = a.from ?? 0.45, L = (a.len ?? 1.5) * (1 - (1 - clamp01(c.since / 0.4)) ** 3);
  if (L < 0.05) return;
  path(g, [[x + Math.cos(yaw) * r0, y + Math.sin(yaw) * r0], [x + Math.cos(yaw) * (r0 + L), y + Math.sin(yaw) * (r0 + L)]], 1, {color: a.color ?? c.pal.ink, width: a.width ?? 0.06, arrow: true, ribbon: false});
});
