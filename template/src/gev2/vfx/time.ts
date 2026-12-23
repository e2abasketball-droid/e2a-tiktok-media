// E2A Graphics Engine V2, tactical effects: the time map as an instrument (slow down, stand still, go on). Pure. Same curve as timeAt() in World.ts
// (monotone cubic through the keys), so a clip second found here is the one that is rendered.
export type Key = [number, number];
export const playAt = (keys: Key[] | undefined, c: number): number => {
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
/** first clip second at which the play has reached t */
export const clipAt = (keys: Key[], t: number): number => { let a = keys[0][0], b = keys[keys.length - 1][0]; if (t <= keys[0][1]) return a; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; if (playAt(keys, m) < t - 1e-6) a = m; else b = m; } return b; };

/** writes a time map: run to a play second at a speed, hold */
export class Timeline {
  keys: Key[];
  c = 0;
  t: number;
  constructor(t: number) { this.t = t; this.keys = [[0, t]]; }
  run(to: number, speed = 1) { if (to <= this.t + 1e-4) return this; this.c += (to - this.t) / Math.max(0.05, speed); this.t = to; this.keys.push([round(this.c), round(to)]); return this; }
  hold(s: number) { if (s <= 1e-3) return this; this.c += s; this.keys.push([round(this.c), round(this.t)]); return this; }
}
export const round = (x: number) => Math.round(x * 1000) / 1000;
/** Freeze & Explain by hand: time map that stands still at some play seconds, with a short slow-down before and a ramp back */
export const freezeMap = (from: number, to: number, stops: {at: number; hold: number}[], speed = 1, ramp = 0.16): Key[] => {
  const l = new Timeline(from);
  for (const s of [...stops].sort((a, b) => a.at - b.at)) l.run(s.at - ramp, speed).run(s.at, speed * 0.5).hold(s.hold).run(s.at + ramp, speed * 0.5);
  return l.run(to, speed).keys;
};
