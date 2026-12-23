// E2A Motion Graphics Library (Innovation Lab, project 06, 2026-12-20). Shared brand tokens + timing helpers.
// Every MG component is screen-space 2D (px in a 1080x1920 frame by default), takes seconds, and never reads a play file,
// so it can be layered over any video, 3D plate or 2D board. Lab-only: nothing in production imports this folder.
import {Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import '../../theme'; // loads Anton + Inter from public/ (no network)

/** owner palette (CLAUDE.md rule 4). RED only for defensive errors. */
export const MG = {
  navy: '#0B1C3D',
  navyDeep: '#060F22',
  gold: '#C9A24D',
  goldDeep: '#A9842F',
  goldLight: '#E6C374',
  white: '#FFFFFF',
  soft: '#FAFAF7',
  muted: 'rgba(255,255,255,0.68)',
  red: '#E4572E',
  display: 'Anton, Impact, sans-serif',
  body: 'Inter, Arial, sans-serif',
} as const;

/** Reels / TikTok / Shorts safe area in a 1080x1920 frame: keep text out of the top 220, bottom 420, right 150 px. */
export const SAFE = {top: 220, bottom: 1920 - 420, left: 60, right: 1080 - 150, subtitleY: 1290} as const;

/** soft legibility shadow (same as the minimal white subtitle standard) */
export const SHADOW = '0 1px 2px rgba(0,0,0,.55), 0 2px 10px rgba(0,0,0,.35)';

/** seconds since the component's Sequence started */
export const useT = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  return f / fps;
};

export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
/** 0..1 progress of t between a and b with an ease-out cubic */
export const prog = (t: number, a: number, b: number, ease: (x: number) => number = Easing.out(Easing.cubic)) =>
  ease(clamp01((t - a) / Math.max(1e-6, b - a)));
/** fade-in at the start, fade-out at the end of a `dur`-second element */
export const inOut = (t: number, dur: number, fin = 0.25, fout = 0.25) =>
  Math.min(clamp01(t / fin), clamp01((dur - t) / fout));
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const sec = (s: number, fps: number) => Math.max(1, Math.round(s * fps));
export const mix = (k: number, range: [number, number], out: [number, number]) =>
  interpolate(k, range, out, {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});

/** standard duration helper: every component exports `<name>Duration(props, fps)` built on this */
export const durationOf = (p: {duration?: number}, fallback: number, fps = 30) => sec(p.duration ?? fallback, fps);
