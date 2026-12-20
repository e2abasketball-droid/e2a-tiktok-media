// E2A Learn DESIGN LAB (V004, workstream 06): shared design tokens + phone-legibility maths.
// Opt-in only: nothing here is imported by E2ALearn.tsx or Tactical3D; masters are unchanged.
// Brand (CLAUDE.md rule 4): navy #0B1C3D, gold #C9A24D, deep gold #A9842F, white; red ONLY for defensive errors.
export const C = {
  navy: '#0B1C3D',
  navyRgb: '11,28,61',
  navyDeep: '#060F22',
  gold: '#C9A24D',
  goldRgb: '201,162,77',
  goldDeep: '#A9842F',
  goldLight: '#E6C374',
  white: '#FFFFFF',
  red: '#E5483A',
} as const;

export const F = {
  display: 'Anton, Impact, sans-serif',
  body: 'Inter, Arial, sans-serif',
} as const;

export type Tone = 'gold' | 'white' | 'red';
export const toneColor = (t?: Tone) => (t === 'red' ? C.red : t === 'white' ? C.white : C.gold);

/** Reference phone viewports (CSS px) used to judge legibility of a composition pixel size.
 *  portraitInline = 16:9 video inside a portrait feed (390 px wide); landscapeFull = phone turned sideways (video 693 px wide,
 *  iPhone 14 844x390 viewport letterboxed); vertical = 9:16 composition full screen (390 px wide). */
export const PHONE = {portraitInline: 390, landscapeFull: 693, vertical: 390} as const;

/** CSS px on the phone for a size given in composition px (compWidth = 1920 for 16:9 Learn, 1080 for 9:16) */
export const phonePx = (compPx: number, compWidth: number, phoneWidth: number) => (compPx * phoneWidth) / compWidth;

/** Design floor (lab rule, documented in PROPOSALS.md): body text >= 11 CSS px on the TARGET viewport, display caps >= 14. */
export const MIN_PHONE_BODY = 11;
export const MIN_PHONE_DISPLAY = 14;

/** WCAG relative luminance + contrast ratio (hex #RRGGBB) */
export const luminance = (hex: string) => {
  const v = hex.replace('#', '');
  const ch = [0, 2, 4].map((i) => parseInt(v.slice(i, i + 2), 16) / 255).map((c) => (c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4)));
  return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2];
};
export const contrast = (a: string, b: string) => {
  const la = luminance(a), lb = luminance(b);
  return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
};

export const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const easeOut = (u: number) => 1 - Math.pow(1 - clamp(u), 3);
export const easeInOut = (u: number) => {
  const x = clamp(u);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};
/** 0..1 envelope: fade in over `i` s, out over `o` s, for an item `age` s old that lasts `dur` s */
export const fade = (age: number, dur: number, i = 0.3, o = 0.3) => clamp(Math.min(age / i, (dur - age) / o));
