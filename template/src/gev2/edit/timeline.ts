// E2A Graphics Engine V2 · editing layer: where shots, cuts and layers sit in time. Pure functions of the frame (no React, no three.js).
export type Cut = {/** index of the shot before the cut */ after: number; type: string; frames?: number; args?: any};
export type Slot = {i: number; from: number; n: number};
export type Trans = {i: number; from: number; n: number; type: string; args: any; cut: number};
export type Timeline = {fps: number; slots: Slot[]; trans: Trans[]; total: number};
export const MIN_FRAMES = 8, MAX_FRAMES = 14;

/** shots one after the other; a cut with n frames lets the next shot start n frames before the end of the previous one */
export const layout = (shots: {duration?: number}[], cuts: Cut[] = [], fps = 30, defaults: Record<string, number> = {}): Timeline => {
  const by = new Map<number, Cut>();
  for (const c of cuts) {
    if (!Number.isInteger(c.after) || c.after < 0 || c.after >= shots.length - 1) throw new Error(`gev2 edit: cut after shot ${c.after}, but the piece has ${shots.length} shots`);
    if (by.has(c.after)) throw new Error(`gev2 edit: two cuts after shot ${c.after}`);
    by.set(c.after, c);
  }
  const slots: Slot[] = [], trans: Trans[] = [];
  let at = 0;
  shots.forEach((s, i) => {
    const n = Math.max(1, Math.round((s.duration ?? 5) * fps));
    slots.push({i, from: at, n});
    const c = by.get(i), k = c && c.type !== 'cut' ? Math.round(c.frames ?? defaults[c.type] ?? 12) : 0;
    if (c && c.type !== 'cut') {
      if (k < MIN_FRAMES || k > MAX_FRAMES) throw new Error(`gev2 edit: transition ${c.type} has ${k} frames, allowed ${MIN_FRAMES}-${MAX_FRAMES}`);
      trans.push({i, from: at + n - k, n: k, type: c.type, args: c.args ?? {}, cut: cuts.indexOf(c)});
    }
    at += n - k;
  });
  trans.forEach((t, j) => {
    const next = trans[j + 1];
    if (next && next.i === t.i + 1 && t.from + t.n > next.from) throw new Error(`gev2 edit: shot ${t.i + 1} is shorter than its two transitions`);
    if (t.from < slots[t.i].from) throw new Error(`gev2 edit: shot ${t.i} is shorter than its transition`);
  });
  const last = slots[slots.length - 1];
  return {fps, slots, trans, total: last ? last.from + last.n : 0};
};
export const transAt = (tl: Timeline, f: number) => tl.trans.find((t) => f >= t.from && f < t.from + t.n);
/** progress 0..1 (never exactly 0 or 1: every overlapped frame shows something new) */
export const progress = (t: Trans, f: number) => (f - t.from + 1) / (t.n + 1);
/** the shot a layer talks about: the newest one that has started, seen from the middle of a transition on */
export const shotAt = (tl: Timeline, f: number) => {
  const t = transAt(tl, f);
  if (t) return progress(t, f) < 0.5 ? t.i : t.i + 1;
  let i = 0;
  for (const s of tl.slots) if (f >= s.from) i = s.i;
  return i;
};

/** for every frame a text with everything that can change its picture: the shots that are on screen with their place, their transitions, the graphics
 *  of that moment (0.6 s margin for fades) and the settings of the whole piece. Two versions of an edit have the same text = the same picture. */
export const signatures = (e: any, defaults: Record<string, number> = {}): string[] => {
  // each part is reduced to a short hash first: a long Learn edit (12,546 frames, 2.7 MB of props) built one full JSON string per frame
  // and ran node out of memory (8 GB) before the first picture
  const H = (x: string) => { let a = 0x811c9dc5, b = 0x9e3779b9; for (let i = 0; i < x.length; i++) { const c = x.charCodeAt(i); a = Math.imul(a ^ c, 16777619); b = Math.imul(b ^ c, 2246822519); } return `${(a >>> 0).toString(36)}${(b >>> 0).toString(36)}.${x.length}`; };
  const {shots, cuts, layers, audio, ...rest} = e, fps = e.fps ?? 30, tl = layout(shots, cuts, fps, defaults), J = (x: any) => H(JSON.stringify(x));
  const S = tl.slots.map((s) => J([s.from, s.n, shots[s.i], tl.trans.filter((t) => t.i === s.i || t.i === s.i - 1)])), L = (layers ?? []).map((l: any) => ({a: (l.t0 ?? 0) - 0.6, b: (l.t1 ?? tl.total / fps) + 0.6, s: J([l, l.t1 === undefined ? tl.total : 0])}));
  // each part is hashed once: a 16:9 Learn edit (1.8 MB, 14k frames) ran the exporter out of heap when every frame joined the full JSON
  const h = (x: string) => { let a = 0xdeadbeef, b = 0x41c6ce57; for (let i = 0; i < x.length; i++) { const c = x.charCodeAt(i); a = Math.imul(a ^ c, 2654435761); b = Math.imul(b ^ c, 1597334677); } a = Math.imul(a ^ (a >>> 16), 2246822507) ^ Math.imul(b ^ (b >>> 13), 3266489909); b = Math.imul(b ^ (b >>> 16), 2246822507) ^ Math.imul(a ^ (a >>> 13), 3266489909); return `${(b >>> 0).toString(36)}${(a >>> 0).toString(36)}:${x.length}`; };
  const all = h(J(rest)), SH = S.map(h);
  L.forEach((l: any) => { l.s = h(l.s); });
  return Array.from({length: tl.total}, (_, f) => [all, ...tl.slots.filter((s) => f >= s.from && f < s.from + s.n).map((s) => SH[s.i]), ...L.filter((l: any) => f / fps >= l.a && f / fps <= l.b).map((l: any) => l.s)].join('|'));
};

type Time = [number, number][];
/** speed ramp into (side 'end') or out of (side 'start') a cut: play time runs up to `gain` times faster at the cut, over `sec` seconds.
 *  Works on the time map of the shot, so bodies, ball, net and graphics accelerate together. */
export const ramp = (time: Time | undefined, dur: number, side: 'start' | 'end', sec = 0.4, gain = 2.4): Time => {
  const base: Time = time && time.length ? time.map((k) => [k[0], k[1]] as [number, number]) : [[0, 0], [dur, dur]];
  const at = (c: number) => {
    if (c <= base[0][0]) return base[0][1] + (base.length === 1 ? c - base[0][0] : 0);
    for (let i = 1; i < base.length; i++) if (c <= base[i][0]) { const u = (c - base[i - 1][0]) / (base[i][0] - base[i - 1][0]); return base[i - 1][1] + u * (base[i][1] - base[i - 1][1]); }
    const l = base[base.length - 1];
    return l[1] + (base.length === 1 ? c - l[0] : 0);
  };
  const speed = (c: number) => (at(Math.min(dur, c + 0.05)) - at(Math.max(0, c - 0.05))) / (Math.min(dur, c + 0.05) - Math.max(0, c - 0.05));
  const N = 4, out: Time = [];
  if (side === 'end') {
    const c0 = Math.max(0, dur - sec), v = speed(c0);
    for (const k of base) if (k[0] < c0 - 1e-6) out.push(k);
    let p = at(c0);
    out.push([c0, p]);
    for (let i = 1; i <= N; i++) { const u = (i - 0.5) / N; p += (sec / N) * v * (1 + (gain - 1) * u * u); out.push([c0 + (sec * i) / N, p]); }
    return out;
  }
  // start: the ramp eats play time BEFORE the old start, so the action after it stays where the author put it
  const c1 = Math.min(dur, sec), v = speed(c1);
  let p = at(c1);
  const head: Time = [[c1, p]];
  for (let i = N; i >= 1; i--) { const u = 1 - (i - 0.5) / N; p -= (sec / N) * v * (1 + (gain - 1) * u * u); head.unshift([(sec * (i - 1)) / N, p]); }
  if (head[0][1] < 0) { const d = -head[0][1]; for (const k of head) k[1] = Math.max(0, k[1] + d * (1 - k[0] / c1)); }
  for (const k of head) out.push(k);
  for (const k of base) if (k[0] > c1 + 1e-6) out.push(k);
  return out;
};
