// E2A Weekly — Motion Graphics Library v1: theme layer (3 art directions + competition themes + shared pure helpers).
// Every component reads the active look from <ThemeProvider look="premium|fastbreak|global"> (default PREMIUM).
// Brand rule 4: navy #0B1C3D, gold #C9A24D, deep gold #A9842F, white; RED only for defence errors (C.red); Anton + Inter.
import React, {createContext, useContext} from 'react';
import {Easing, useCurrentFrame, useVideoConfig} from 'remotion';
import '../../theme'; // registers Anton + Inter (bundled woff2, same as kit.tsx)

export const C = {
  navy: '#0B1C3D', navyDeep: '#06122A', navyLift: '#132A55', gold: '#C9A24D', goldDeep: '#A9842F', goldSoft: 'rgba(201,162,77,0.18)',
  white: '#FFFFFF', black: '#05070D', grey: 'rgba(255,255,255,0.58)', faint: 'rgba(255,255,255,0.16)',
  /** red is reserved for DEFENCE ERRORS only (brand rule 4) */
  red: '#E0303A',
} as const;
export const DISPLAY = 'Anton, Impact, sans-serif';
export const BODY = 'Inter, Arial, sans-serif';
export const W = 1080, H = 1920;
/** IG Reels / TikTok / Shorts safe zone (px) — same values as kit.tsx */
export const SAFE = {top: 200, bottom: 1560, left: 70, right: 1010} as const;

export type LookId = 'premium' | 'fastbreak' | 'global';

/** Art-direction tokens. A component never hard-codes a look: it asks useLook() for these. */
export type Look = {
  id: LookId; code: 'A' | 'B' | 'C'; name: string; tagline: string;
  bg: string; bgDeep: string; ink: string; muted: string; accent: string; accent2: string; rule: string;
  /** display font settings */
  display: string; displaySize: number; displayTrack: number; skew: number;
  body: string; bodyWeight: number; labelTrack: number;
  /** panels: radius, slanted cut (px), thin rule width, panel fill */
  radius: number; cut: number; ruleW: number; panel: string; panelBorder: string;
  /** motion: easing + speed multiplier (>1 = faster) */
  ease: (x: number) => number; speed: number;
  grid: boolean; shadow: string;
};

export const LOOKS: Record<LookId, Look> = {
  premium: {
    id: 'premium', code: 'A', name: 'PREMIUM', tagline: 'navy · white · gold · high contrast · photographic',
    bg: C.navy, bgDeep: C.navyDeep, ink: C.white, muted: C.grey, accent: C.gold, accent2: C.goldDeep, rule: C.gold,
    display: DISPLAY, displaySize: 1, displayTrack: 0.5, skew: 0,
    body: BODY, bodyWeight: 700, labelTrack: 5,
    radius: 4, cut: 0, ruleW: 4, panel: 'linear-gradient(180deg, rgba(19,42,85,0.94) 0%, rgba(6,18,42,0.96) 100%)', panelBorder: 'rgba(255,255,255,0.10)',
    ease: Easing.bezier(0.16, 1, 0.3, 1), speed: 1, grid: false, shadow: '0 24px 60px rgba(0,0,0,0.55)',
  },
  fastbreak: {
    id: 'fastbreak', code: 'B', name: 'FASTBREAK', tagline: 'expressive Anton · slanted cuts · fast easing',
    bg: C.navy, bgDeep: '#040C1E', ink: C.white, muted: 'rgba(255,255,255,0.66)', accent: C.gold, accent2: C.goldDeep, rule: C.gold,
    display: DISPLAY, displaySize: 1.14, displayTrack: 0, skew: -8,
    body: BODY, bodyWeight: 900, labelTrack: 2,
    radius: 0, cut: 34, ruleW: 8, panel: C.gold, panelBorder: 'transparent',
    ease: Easing.bezier(0.05, 0.9, 0.1, 1.15), speed: 1.45, grid: false, shadow: '10px 12px 0 rgba(0,0,0,0.45)',
  },
  global: {
    id: 'global', code: 'C', name: 'GLOBAL', tagline: 'map / data editorial · thin rules · grid',
    bg: '#0A1934', bgDeep: '#071226', ink: C.white, muted: 'rgba(255,255,255,0.55)', accent: C.gold, accent2: C.goldDeep, rule: 'rgba(255,255,255,0.32)',
    display: DISPLAY, displaySize: 0.9, displayTrack: 2, skew: 0,
    body: BODY, bodyWeight: 500, labelTrack: 6,
    radius: 0, cut: 0, ruleW: 1, panel: 'rgba(7,18,38,0.72)', panelBorder: 'rgba(255,255,255,0.28)',
    ease: Easing.bezier(0.45, 0, 0.2, 1), speed: 0.9, grid: true, shadow: 'none',
  },
};

const LookCtx = createContext<Look>(LOOKS.premium);

/** <ThemeProvider look="fastbreak"> … </ThemeProvider> — every library component inside reads this look. */
export const ThemeProvider: React.FC<{look?: LookId | Look; children: React.ReactNode}> = ({look = 'premium', children}) =>
  React.createElement(LookCtx.Provider, {value: typeof look === 'string' ? LOOKS[look] : look}, children);

export const useLook = () => useContext(LookCtx);

// ───────────────────────── competition themes (no league logos: trademarks; text label + accent + optional pattern)
export type CompetitionId = 'NBA' | 'EUROLEAGUE' | 'FIBA' | 'WNBA' | 'ACB' | 'NCAA' | 'NBL' | 'OTHER';
export type Pattern = 'none' | 'stripes' | 'dots' | 'chevrons' | 'grid' | 'waves';
export type Competition = {id: CompetitionId; label: string; short: string; accent: string; pattern: Pattern; region: string};
/** Accent = secondary colour only; navy + gold stay the identity. No accent is red (red = defence errors). */
export const COMPETITIONS: Record<CompetitionId, Competition> = {
  NBA: {id: 'NBA', label: 'NBA', short: 'NBA', accent: '#4A7BE0', pattern: 'stripes', region: 'USA / CANADA'},
  EUROLEAGUE: {id: 'EUROLEAGUE', label: 'EUROLEAGUE', short: 'EL', accent: '#E5862F', pattern: 'chevrons', region: 'EUROPE'},
  FIBA: {id: 'FIBA', label: 'FIBA', short: 'FIBA', accent: '#3FB6A8', pattern: 'grid', region: 'WORLD'},
  WNBA: {id: 'WNBA', label: 'WNBA', short: 'WNBA', accent: '#9B7BE8', pattern: 'dots', region: 'USA'},
  ACB: {id: 'ACB', label: 'LIGA ACB', short: 'ACB', accent: '#6EC1E4', pattern: 'waves', region: 'SPAIN'},
  NCAA: {id: 'NCAA', label: 'NCAA', short: 'NCAA', accent: '#8A9BB8', pattern: 'stripes', region: 'USA · COLLEGE'},
  NBL: {id: 'NBL', label: 'NBL', short: 'NBL', accent: '#2E9E6B', pattern: 'dots', region: 'AUSTRALIA'},
  OTHER: {id: 'OTHER', label: 'BASKETBALL', short: 'BBALL', accent: C.gold, pattern: 'none', region: 'WORLD'},
};
export const comp = (id?: CompetitionId | string) => COMPETITIONS[(id as CompetitionId) ?? 'OTHER'] ?? COMPETITIONS.OTHER;

// ───────────────────────── pure helpers (deterministic: frame-based, seeded RNG only)
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
/** progress 0..1 between a and b seconds with easing */
export const prog = (t: number, a: number, b: number, ease: (x: number) => number = (x) => x) => ease(clamp01((t - a) / Math.max(1e-6, b - a)));
/** mulberry32 seeded PRNG: same seed → same sequence on every render (never Math.random) */
export const rng = (seed: number) => {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let r = Math.imul(s ^ (s >>> 15), 1 | s);
    r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r;
    return ((r ^ (r >>> 14)) >>> 0) / 4294967296;
  };
};
export const fmtNum = (n: number, decimals = 0) =>
  n.toLocaleString('en-US', {minimumFractionDigits: decimals, maximumFractionDigits: decimals});

/** local time helper: t = local seconds (inside a Sequence), and P(a, b) = look-eased progress where durations shrink with look.speed */
export const useClock = (at = 0) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const look = useLook();
  const t = f / fps;
  const s = look.speed;
  /** progress of a phase that starts `a` s after `at` and lasts `d` s (scaled by the look speed) */
  const P = (a: number, d = 0.4, ease = look.ease) => prog(t, at + a / s, at + (a + d) / s, ease);
  return {t, f, fps, look, P, s};
};
