// E2A Graphics Engine V2 · editing layer: the design system as data (docs/graphics-engine-v2/EDIT.md). Pure module: runs in node too.
// Sizes are pixels of a frame whose short side is 1080 (one unit = short side / 1080).

/** white of the subtitles standard; red exists only for a defensive error */
export const INK = {navy: '#0B1C3D', night: '#050D1F', gold: '#C9A24D', goldLight: '#EBCB83', goldDeep: '#A9842F', white: '#FAFAF7', red: '#E5383B'};

/** cap heights that still read on a phone 360 px wide: nothing under 34 px (11.3 px there) */
export const TYPE = {hook: 176, word: 236, number: 268, card: 300, chapter: 74, value: 92, callout: 56, sub: 50, label: 37, small: 34, track: 0.16};
export const LINE = {hair: 3, bold: 5};
export const GRID = {margin: 72, col: 78, gap: 12, base: 8};

export type Safe = {top: number; bottom: number; left: number; right: number; rightLow: number};
/** share of the frame that text must leave free; rightLow = right margin of the lower half (buttons of the apps) */
export const FORMATS = {
  reel: {w: 1080, h: 1920, safe: {top: 0.12, bottom: 0.2, left: 0.0667, right: 0.0667, rightLow: 0.12} as Safe},
  learn: {w: 1920, h: 1080, safe: {top: 0.07, bottom: 0.09, left: 0.05, right: 0.05, rightLow: 0.05} as Safe},
  square: {w: 1080, h: 1350, safe: {top: 0.06, bottom: 0.08, left: 0.0667, right: 0.0667, rightLow: 0.0667} as Safe},
};
export type FormatName = keyof typeof FORMATS;
/** what each app draws over a 1080 x 1920 video, in px (working values, to be checked on a phone when the apps change their buttons).
 *  The `reel` safe area above contains all three. */
export const PLATFORMS = {
  instagram: {top: 220, bottom: 320, right: 120, note: 'account and caption at the bottom left, buttons at the right of the lower half'},
  tiktok: {top: 130, bottom: 370, right: 120, note: 'tabs at the top, caption and sound at the bottom, buttons at the right of the lower half'},
  shorts: {top: 120, bottom: 300, right: 96, note: 'title and channel at the bottom, buttons at the right of the lower half'},
};

// ---------------------------------------------------------------- time
/** seconds: how long things take. read(): shortest time a text must stand still to be read */
export const DUR = {in: 0.42, quick: 0.26, out: 0.24, stagger: 0.07, letter: 0.028, pulse: 0.46, logo: 1.8, min: 0.9};
export const read = (text: string) => Math.max(DUR.min, 0.45 + 0.055 * text.replace(/\s+/g, ' ').trim().length);

const clamp = (x: number) => Math.max(0, Math.min(1, x));
/** cubic bezier like CSS, as a function of 0..1 */
export const bezier = (x1: number, y1: number, x2: number, y2: number) => (x: number) => {
  if (x <= 0) return 0;
  if (x >= 1) return 1;
  const f = (a: number, b: number, s: number) => ((1 - 3 * b + 3 * a) * s + (3 * b - 6 * a)) * s * s + 3 * a * s;
  let lo = 0, hi = 1, s = x;
  for (let i = 0; i < 26; i++) { if (f(x1, x2, s) < x) lo = s; else hi = s; s = (lo + hi) / 2; }
  return f(y1, y2, s);
};
/** three curves for everything: out = arrive, in = leave, io = move from A to B */
export const EASE = {out: bezier(0.16, 1, 0.3, 1), in: bezier(0.7, 0, 0.84, 0), io: bezier(0.65, 0, 0.35, 1)};
export type Ease = keyof typeof EASE;
/** eased progress of t between a and a + d */
export const go = (t: number, a: number, d: number, e: Ease = 'out') => EASE[e](clamp(d <= 0 ? (t >= a ? 1 : 0) : (t - a) / d));
export const mix = (a: number, b: number, k: number) => a + (b - a) * k;
export {clamp};
/** how a word comes and goes, for every letter: 1 = stands, 0 = under the floor. Tested: starts at 0, ends at 0, never above 1 */
export const riseOf = (clip: number, i: number, n: number, a: {from?: number; to?: number; in?: number; out?: number; stagger?: number; every?: number}) => {
  const from = a.from ?? 0, st = a.every ?? Math.min(a.stagger ?? 0.055, 0.5 / Math.max(1, n)),   // every: exact seconds between two letters (one per beat)
    u = go(clip, from + i * st, a.in ?? 0.7, 'out');
  const so = a.every === undefined ? st * 0.4 : 0;               // letters that came one by one with `every` go out together
  return a.to === undefined ? u : u * (1 - go(clip, a.to - (a.out ?? 0.4) - so * n + i * so, a.out ?? 0.4, 'in'));
};
