// 2026-12-03 (FBCV pilot): per-episode brand theme for the Tactical3D engine. Opt-in with episode.brand = 'fbcv'.
// Without episode.brand every value below equals the literal the engine used before, so E2A renders are unchanged.
// The theme is a mutable object set at the top of the Tactical3D render (before any child reads it); every
// composition render sets it again, so nothing leaks between episodes.
import {setProPalette} from '../pro/brand';

export type BrandTheme = {
  name: string;
  navy: string; navyRgb: string; gold: string; goldRgb: string; amber: string; amberRgb: string;
  /** 3D overlay gold (rings, routes) and telestration gold */ gold3: string; telGold: string; telGoldSoft: string;
  /** end-card / screen logo and the centre-court logo (public/ paths) */ logo: string; courtLogo: string; courtLogoAlpha: number;
  /** pro/brand palette (titles, stamps, pins, subtitles) */ pro: {NAVY: string; NAVY_DEEP: string; GOLD: string; GOLD_LIGHT: string; GOLD_DEEP: string};
};

export const E2A_THEME: BrandTheme = {
  name: 'e2a', navy: '#0B1C3D', navyRgb: '11,28,61', gold: '#C9A24D', goldRgb: '201,162,77', amber: '#FFC447', amberRgb: '255,196,71',
  gold3: '#E0B455', telGold: '#F2C76A', telGoldSoft: '#FFE3A3',
  logo: 'brand/e2a-logo-2026.png', courtLogo: 'brand/e2a-logo-2026.png', courtLogoAlpha: 0.5,
  pro: {NAVY: '#0B1C3D', NAVY_DEEP: '#060F22', GOLD: '#C9A24D', GOLD_LIGHT: '#E6C374', GOLD_DEEP: '#A9842F'},
};

/** FBCV demo palette: blue #003882 + orange #F24F00 + white, taken from official FBCV artwork (Copa 26-27 poster),
 *  NOT from a brand manual (none is public). Orange is lifted slightly (#FF6A1A) where it is text on dark blue, for
 *  contrast. Logos: official rasters from fbcv.es (see scripts/fbcv-brand-assets.sh), never redrawn. */
export const FBCV_THEME: BrandTheme = {
  name: 'fbcv', navy: '#003882', navyRgb: '0,40,95', gold: '#F24F00', goldRgb: '242,79,0', amber: '#FF6A1A', amberRgb: '255,106,26',
  gold3: '#FF6A1A', telGold: '#FF8A4C', telGoldSoft: '#FFC9A8',
  logo: 'brand/fbcv/fbcv_symbol_white.png', courtLogo: 'brand/fbcv/fbcv_symbol_white.png', courtLogoAlpha: 0.42,
  pro: {NAVY: '#00285F', NAVY_DEEP: '#00183A', GOLD: '#FF6A1A', GOLD_LIGHT: '#FF9A5C', GOLD_DEEP: '#F24F00'},
};

export const THEMES: Record<string, BrandTheme> = {e2a: E2A_THEME, fbcv: FBCV_THEME};
export const T: BrandTheme = {...E2A_THEME, pro: {...E2A_THEME.pro}};

export const applyBrandTheme = (name?: string) => {
  const th = THEMES[name ?? 'e2a'] ?? E2A_THEME;
  if (T.name === th.name) return T;
  Object.assign(T, th, {pro: {...th.pro}});
  setProPalette(th.pro);
  return T;
};
