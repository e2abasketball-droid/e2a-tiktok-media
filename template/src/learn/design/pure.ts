// E2A Learn DESIGN LAB: pure decision logic of the automatic proposals (no React, no engine imports -> unit-testable).
import {resolveRemap} from '../../tactical/edit.ts';
import type {RemapKey} from '../../tactical/edit.ts';
import {clamp} from './tokens';
import type {ClockState} from './clock';

export type FreezeOpts = {
  /** shortest freeze treated, s (default 0.8) */ minDur?: number;
  /** saturation while frozen (default 0.55) and brightness (default 0.9) */ saturate?: number; brightness?: number;
  /** bracket label (default 'FREEZE') */ label?: string;
  /** white flash at the stop (default true) */ flash?: boolean;
};

export type SpotlightOpts = {
  /** darkness at the frame edge, 0..1 (default 0.4; 0.55 measured too dark: surrounding floor -72 %) */ strength?: number;
  /** clear radius = projected body height x this (default 1.0; full darkness at 2.4x) */ radiusK?: number;
  /** only rings that pulse (the edit's "look here" cue); default false = any ring */ pulseOnly?: boolean;
  /** min ring duration in s to earn a spotlight (default 1.2; short flashes are ignored) */ minDur?: number;
  /** explicit targets instead of the automatic ones: GLOBAL seconds */ manual?: {player: string; from: number; to: number}[];
};

/* eslint-disable @typescript-eslint/no-explicit-any */
export const spotTarget = (shot: any, lt: number, toLocal: (a: any) => number, end: number, opts: SpotlightOpts) => {
  const rings = ((shot.ov3 ?? []) as any[]).filter((o) => o.type === 'ring' && o.player && (!opts.pulseOnly || o.pulse))
    .map((o) => ({player: o.player as string, from: toLocal(o.from), to: o.to !== undefined ? toLocal(o.to) : end}))
    .filter((o) => o.to - o.from >= (opts.minDur ?? 1.2) && lt >= o.from && lt < o.to);
  // only an UNAMBIGUOUS focus earns a spotlight: exactly one ringed player (2+ rings = a group idea, e.g. 'five defenders
  // crash', where a single light would mislead)
  return rings.length === 1 ? rings[0] : null;
};


/** play speed below which a remap segment READS as a freeze. Learn edits often "freeze" with a 0.03x crawl (004 shot
 *  02-2v2: 0.05 play s over 1.5 s, under a hand-placed FREEZE badge), so exact equality would miss them. */
export const FREEZE_SPEED = 0.1;
/** freeze windows of the current shot in LOCAL seconds: remap segments whose mean speed is below FREEZE_SPEED */
export const freezeWindows = (ck: Pick<ClockState, 'laid' | 'play' | 'toLocal'>): [number, number][] => {
  const rm = resolveRemap(ck.laid.shot.remap as RemapKey[], ck.play, ck.toLocal);
  const out: [number, number][] = [];
  for (let i = 0; i + 1 < rm.length; i++) if (rm[i + 1][0] > rm[i][0] && Math.abs(rm[i + 1][1] - rm[i][1]) / (rm[i + 1][0] - rm[i][0]) < FREEZE_SPEED) {
    if (out.length && Math.abs(out[out.length - 1][1] - rm[i][0]) < 1e-4) out[out.length - 1][1] = rm[i + 1][0];
    else out.push([rm[i][0], rm[i + 1][0]]);
  }
  return out;
};

export const activeFreeze = (ck: Pick<ClockState, 'laid' | 'play' | 'toLocal' | 'lt'>, opts: FreezeOpts = {}, learn: {type: string; text?: string; from: number; to: number}[] = [], t = -1) => {
  if (((ck.laid.shot.screen ?? []) as any[]).some((s) => s.type === 'freeze')) return null;
  // a hand-placed Learn badge already says FREEZE: do not say it twice
  if (learn.some((s) => s.type === 'badge' && /FREEZE/i.test(s.text ?? '') && t >= s.from && t < s.to)) return null;
  const w = freezeWindows(ck).find(([a, b]) => b - a >= (opts.minDur ?? 0.8) && ck.lt >= a && ck.lt < b);
  return w ? {age: ck.lt - w[0], dur: w[1] - w[0]} : null;
};

/** CSS filter for the 3D layer (empty string when not frozen) */
export const freezeFilter = (f: {age: number; dur: number} | null, opts: FreezeOpts = {}) => {
  if (!f) return '';
  // long holds (Learn has 20 s 'board' freezes, 020 shot 03-read) relax to 40 % of the effect after 3 s, so a long
  // explanation is not watched in grey
  const relax = f.age < 3 ? 1 : Math.max(0.4, 1 - ((f.age - 3) / 1.5) * 0.6);
  const u = clamp(Math.min(f.age / 0.2, (f.dur - f.age) / 0.2)) * relax;
  const s = 1 - (1 - (opts.saturate ?? 0.55)) * u, b = 1 - (1 - (opts.brightness ?? 0.9)) * u;
  return `saturate(${s.toFixed(3)}) brightness(${b.toFixed(3)})`;
};

