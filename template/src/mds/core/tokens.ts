// E2A MOTION DESIGN SYSTEM (MDS) v1 — design tokens.
// Single source for colour, type, timing, easing, spacing and safe zones. Every MDS component reads from here,
// so a brand or rhythm change is one edit. Values follow the owner rules in CLAUDE.md (palette, fonts,
// red only for defence errors) and the Elite Sports Editing Standard (Barlow system B, white subtitles).
import {Easing} from 'remotion';

// ---------------------------------------------------------------- colour
export const C = {
  navy: '#0B1C3D',
  navyDeep: '#06112A',
  navyLift: '#132B57',
  gold: '#C9A24D',
  goldDeep: '#A9842F',
  goldLight: '#E2C47F',
  white: '#FFFFFF',
  ink: '#0A0F1A',
  mist: 'rgba(255,255,255,0.72)',
  haze: 'rgba(255,255,255,0.42)',
  hairline: 'rgba(255,255,255,0.16)',
  shade: 'rgba(6,17,42,0.72)',
  /** defence errors ONLY (owner rule) */
  error: '#D64545',
  /** correct read / open space (used sparingly, tactical only) */
  open: '#3FBF8A',
} as const;

export type Palette = {bg: string; surface: string; accent: string; accentDeep: string; text: string; textSoft: string; line: string};
export const E2A_PALETTE: Palette = {bg: C.navy, surface: C.navyLift, accent: C.gold, accentDeep: C.goldDeep, text: C.white, textSoft: C.mist, line: C.hairline};

// ---------------------------------------------------------------- typography
// Local OFL fonts in public/fonts/e2a (see core/fonts.ts). Anton/Inter stay for legacy looks.
export const FONT = {
  display: '"Barlow Condensed", "Anton", sans-serif',
  sub: '"Barlow Semi Condensed", "Inter", sans-serif',
  impact: '"Anton", "Barlow Condensed", sans-serif',
  body: '"Inter Tight", "Inter", sans-serif',
  heavy: '"Archivo Black", "Anton", sans-serif',
} as const;

/** px at 1080 px frame width. Hierarchy: 1 main info > 2 secondary > 3 subtitles > 4 auxiliary. */
export const TYPE = {
  hero: 176, // one-word impact (hook)
  h1: 124, // main information
  h2: 86, // secondary information
  h3: 62,
  sub: 64, // subtitles (56-72 auto)
  label: 36, // auxiliary labels, tags
  micro: 26, // credits, sources
} as const;
export const LEVEL = {main: 1, secondary: 2, subtitle: 3, aux: 4} as const;
export type Level = (typeof LEVEL)[keyof typeof LEVEL];
export const TRACK = {display: '-0.01em', caps: '0.04em', label: '0.12em'} as const;

// ---------------------------------------------------------------- timing (frames at 30 fps; use sec() for other fps)
export const FPS = 30;
export const sec = (s: number, fps = FPS) => Math.round(s * fps);
/** Duration palette (LottieFiles "3 durations" rule, adapted to video reading speed). */
export const DUR = {
  micro: 4, // 133 ms: tick, flash of a marker
  quick: 7, // 233 ms: labels, chips
  std: 11, // 367 ms: titles, cards
  slow: 18, // 600 ms: hero reveals, scene changes
  dramatic: 30, // 1 s: cinematic reveal (stories, hooks)
} as const;
/** exits are ~70 % of entrances (viewers care about what appears) */
export const exitOf = (enter: number) => Math.max(3, Math.round(enter * 0.7));

// ---------------------------------------------------------------- easing (one signature curve for ~80 % of moves)
export const EASE = {
  /** E2A signature: decisive entrance, long soft landing */
  enter: Easing.bezier(0.16, 1, 0.3, 1),
  /** exits accelerate away */
  exit: Easing.bezier(0.5, 0, 0.75, 0),
  /** on-screen moves (camera, layout changes) */
  move: Easing.bezier(0.65, 0, 0.35, 1),
  /** premium / documentary: no overshoot, slower settle */
  calm: Easing.bezier(0.4, 0, 0.2, 1),
  /** energetic punch (weekly, hooks) */
  punch: Easing.bezier(0.05, 0.7, 0.1, 1),
  /** small controlled overshoot (scoreboards, numbers landing) */
  settle: Easing.bezier(0.175, 0.885, 0.32, 1.12),
  linear: Easing.linear,
} as const;
export type EaseName = keyof typeof EASE;

// ---------------------------------------------------------------- space & safe zones
export const SPACE = {xs: 8, s: 16, m: 24, l: 40, xl: 64, xxl: 96} as const;

export type Box = {x: number; y: number; w: number; h: number};
/** 9:16 1080x1920: zones Instagram Reels / TikTok UI cover (caption block, right rail, top bar). */
export const SAFE_9x16 = {top: 230, bottom: 470, left: 64, right: 150} as const;
export const SAFE_16x9 = {top: 54, bottom: 90, left: 96, right: 96} as const;
export const safeBox = (w: number, h: number): Box => {
  const s = h > w ? SAFE_9x16 : SAFE_16x9;
  return {x: s.left, y: s.top, w: w - s.left - s.right, h: h - s.top - s.bottom};
};
/** title-safe = the box where main information may live */
export const titleBox = (w: number, h: number): Box => safeBox(w, h);
