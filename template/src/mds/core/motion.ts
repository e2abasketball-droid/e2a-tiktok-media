// MDS v1 — deterministic motion helpers. Everything is a pure function of the frame number:
// no Date, no unseeded random, no CSS animation, no requestAnimationFrame (Remotion renders frames out of order,
// in several tabs; any time-dependent code produces flicker or different renders).
import {interpolate, spring} from 'remotion';
import {DUR, EASE, EaseName, exitOf} from './tokens';

const CL = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** 0 -> 1 between frame `from` and `from + dur` with an MDS ease. */
export const ramp = (frame: number, from: number, dur: number, ease: EaseName | ((t: number) => number) = 'enter') =>
  interpolate(frame, [from, from + Math.max(1, dur)], [0, 1], {...CL, easing: typeof ease === 'string' ? EASE[ease] : ease});

export const mix = (a: number, b: number, t: number) => a + (b - a) * t;
export const clamp01 = (t: number) => Math.max(0, Math.min(1, t));

/**
 * Standard life cycle of an element on screen: enter at `inAt`, leave at `outAt`.
 * Returns k (0..1 visibility), inK and outK so a component can map them to position/scale/opacity.
 */
export const life = (frame: number, inAt: number, outAt: number, inDur: number = DUR.std, outDur?: number, inEase: EaseName = 'enter', outEase: EaseName = 'exit') => {
  const od = outDur ?? exitOf(inDur);
  const inK = ramp(frame, inAt, inDur, inEase);
  const outK = ramp(frame, outAt - od, od, outEase);
  const k = Math.min(inK, 1 - outK);
  return {k, inK, outK, visible: frame >= inAt && frame < outAt};
};

/** stagger budget rule (LottieFiles): total stagger <= `budget` frames whatever the count. */
export const stagger = (i: number, n: number, step: number = 3, budget: number = 15) => {
  const s = n > 1 ? Math.min(step, budget / (n - 1)) : 0;
  return Math.round(i * s);
};

/** seeded PRNG (mulberry32): same seed -> same sequence in every render tab */
export const rng = (seed: number) => {
  let a = seed >>> 0;
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};

/** physically plausible springs, named by feel */
export const SPRING = {
  firm: {damping: 26, stiffness: 320, mass: 1},
  standard: {damping: 20, stiffness: 220, mass: 1},
  soft: {damping: 22, stiffness: 120, mass: 1},
  bouncy: {damping: 12, stiffness: 200, mass: 1},
} as const;
export const springAt = (frame: number, fps: number, at: number, feel: keyof typeof SPRING = 'standard') =>
  spring({frame: frame - at, fps, config: SPRING[feel]});

/** count-up for numbers, landing on an exact value (no float garbage on the last frame) */
export const countUp = (frame: number, from: number, dur: number, value: number, decimals = 0, ease: EaseName = 'enter') => {
  const k = ramp(frame, from, dur, ease);
  const v = value * k;
  return k >= 1 ? value.toFixed(decimals) : v.toFixed(decimals);
};

/** draw-on for SVG strokes: returns strokeDasharray/offset for a path of length L */
export const drawOn = (k: number, L: number) => ({strokeDasharray: `${L} ${L}`, strokeDashoffset: L * (1 - clamp01(k))});

/** clip-path inset reveal, direction of travel */
export const insetReveal = (k: number, dir: 'up' | 'down' | 'left' | 'right' = 'up') => {
  const r = (1 - clamp01(k)) * 100;
  return dir === 'up' ? `inset(${r}% 0 0 0)` : dir === 'down' ? `inset(0 0 ${r}% 0)` : dir === 'left' ? `inset(0 0 0 ${r}%)` : `inset(0 ${r}% 0 0)`;
};

/** time in seconds -> frame, and word timing helpers for narration sync */
export type Word = {text: string; start: number; end: number};
export const wordFrame = (words: Word[], phrase: string, fps: number, which: 'start' | 'end' = 'start'): number | null => {
  const toks = phrase.toLowerCase().split(/\s+/).filter(Boolean);
  const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9%$€']/g, '');
  for (let i = 0; i + toks.length <= words.length; i++) {
    let ok = true;
    for (let j = 0; j < toks.length; j++) if (norm(words[i + j].text) !== norm(toks[j])) { ok = false; break; }
    if (ok) return Math.round((which === 'start' ? words[i].start : words[i + toks.length - 1].end) * fps);
  }
  return null;
};
