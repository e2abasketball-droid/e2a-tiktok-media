// E2A Graphics Engine V2 · editing layer: figures from the REAL baked motion (hips and ball of e2a.anim/v1). Pure functions, no imports
// at run time, so the same code runs in the browser, in tests and in scripts. Nothing here is ever typed in by hand.
type A = {fps: number; n: number; duration: number; players: Record<string, {hips: ArrayLike<number>}>; ball: {holder: [number, string | null][]}};
const hip = (a: A, id: string, t: number): [number, number] => {
  const p = a.players[id].hips, f = Math.max(0, Math.min(a.n - 1, t * a.fps)), i = Math.min(Math.max(0, a.n - 2), Math.floor(f)), u = f - i;
  return [p[i * 3] + (p[i * 3 + 3] - p[i * 3]) * u, p[i * 3 + 1] + (p[i * 3 + 4] - p[i * 3 + 1]) * u];
};
/** floor position averaged over `w` seconds: takes the sway of the steps out */
const mean = (a: A, id: string, t: number, w: number): [number, number] => {
  const n = 9;
  let x = 0, y = 0;
  for (let i = 0; i < n; i++) { const p = hip(a, id, t - w / 2 + (w * i) / (n - 1)); x += p[0] / n; y += p[1] / n; }
  return [x, y];
};
/** speed over the floor in km/h at play second t (half a second of motion, as tracking systems smooth it) */
export const speedOf = (a: A, id: string, t: number, w = 0.3) => {
  const d = 0.12, t0 = Math.max(0, t - d), t1 = Math.min(a.duration, t + d), p = mean(a, id, t0, w), q = mean(a, id, t1, w);
  return t1 <= t0 ? 0 : (Math.hypot(q[0] - p[0], q[1] - p[1]) / (t1 - t0)) * 3.6;
};
/** metres covered between two play seconds (path of the smoothed hips) */
export const distanceOf = (a: A, id: string, t0: number, t1: number, w = 0.3) => {
  const st = 0.04, n = Math.max(1, Math.ceil((t1 - t0) / st));
  let s = 0, p = mean(a, id, t0, w);
  for (let i = 1; i <= n; i++) { const q = mean(a, id, t0 + ((t1 - t0) * i) / n, w); s += Math.hypot(q[0] - p[0], q[1] - p[1]); p = q; }
  return t1 > t0 ? s : 0;
};
export const peakOf = (a: A, id: string, t0: number, t1: number) => { let v = 0, at = t0; for (let t = t0; t <= t1 + 1e-9; t += 0.04) { const s = speedOf(a, id, t); if (s > v) { v = s; at = t; } } return {v, t: at}; };
/** who had the ball and for how long until play second t: [{id, t0, t1}], one entry per spell */
export const spellsOf = (a: A, t: number) => {
  const out: {id: string; t0: number; t1: number}[] = [];
  a.ball.holder.forEach(([f, id], i) => {
    const t0 = f / a.fps, t1 = Math.min(t, i + 1 < a.ball.holder.length ? a.ball.holder[i + 1][0] / a.fps : a.duration);
    if (!id || t0 > t || t1 <= t0) return;
    const l = out[out.length - 1];
    if (l && l.id === id) l.t1 = t1; else out.push({id, t0, t1});
  });
  return out;
};
/** m:ss above a minute, s.t under it, like the clock of the hall */
export const clockText = (s: number) => { const v = Math.max(0, s); return v >= 60 ? `${Math.floor(v / 60)}:${String(Math.floor(v % 60)).padStart(2, '0')}` : v.toFixed(1); };
